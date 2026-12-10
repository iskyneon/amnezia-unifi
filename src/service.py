#!/usr/bin/env python3
"""Experimental multi-connection AWG service; native UniFi owns PBR profiles."""
import concurrent.futures
import hashlib
import hmac
import ipaddress
import json
import os
from pathlib import Path
import re
import shutil
import signal
import socketserver
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit
from config_parser import parse
from compatibility import valid_network_id

ROOT = Path('/data/awg-native')
NS = 'awgm'
GO = str(ROOT / 'bin/amneziawg-go')
AWG = str(ROOT / 'bin/awg')
MAX_CONNECTIONS = 4
DEFAULT_HEALTH_URL = 'https://1.1.1.1/cdn-cgi/trace'

def validate_health_url(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 1024 or any(ord(x) <= 32 or ord(x) == 127 for x in value):
        raise ValueError('Enter a valid HTTPS URL')
    try:
        u = urlsplit(value)
        if u.scheme != 'https' or not u.hostname or u.username or u.password or u.fragment or u.port not in (None, 443):
            raise ValueError()
    except ValueError:
        raise ValueError('Use an HTTPS URL without credentials, fragment or custom port')
    return value

STOP = threading.Event()
WAKE = threading.Event()
MUTATION = threading.RLock()


def run(*args, input=None, timeout=15, check=True):
    result = subprocess.run(args, input=input, text=True, capture_output=True, timeout=timeout)
    if check and result.returncode:
        raise RuntimeError('Failed to execute ' + Path(args[0]).name)
    return result.stdout


def ns(*args, **kwargs):
    return run('ip', 'netns', 'exec', NS, *args, **kwargs)


def save(path, text):
    temporary = path.with_suffix(path.suffix + '.tmp')
    with open(temporary, 'w') as stream:
        os.chmod(temporary, 0o600)
        stream.write(text)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def reserved_slots(clients):
    """UDAPI IDs are not slot IDs; reserve by actual loopback endpoint."""
    slots = set()
    for item in clients:
        for peer in item.get('remotePeers') or []:
            port = peer.get('port')
            if peer.get('address') == '127.0.0.1' and type(port) is int and 52001 <= port <= 52004:
                slots.add(str(port - 52000))
    return slots


def validate_native_binding(connection, clients):
    """Verify cryptographic identity and actual provisioned endpoint, never guess."""
    key = (connection.path / 'client.key').read_text().strip()
    public = (connection.path / 'bridge.pub').read_text().strip()
    matches = [item for item in clients if item.get('privateKey') == key]
    owners = [item for item in clients if connection.id in reserved_slots([item])]
    if not matches:
        if owners:
            raise ValueError('Slot ' + connection.id + ': existing native endpoint belongs to another key')
        return []
    if len(matches) != 1 or len(owners) != 1 or owners[0] is not matches[0]:
        raise ValueError('Slot ' + connection.id + ': duplicate profile or endpoint mismatch')
    item = matches[0]
    peers = item.get('remotePeers') or []
    if (len(peers) != 1 or peers[0].get('address') != '127.0.0.1'
            or peers[0].get('port') != connection.port or peers[0].get('publicKey') != public
            or item.get('interfaceIPs') != [connection.client_ip + '/32']):
        raise ValueError('Slot ' + connection.id + ': native tunnel identity mismatch')
    return matches


def validate_name(value):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 64 or any(ord(c) < 32 for c in value):
        raise ValueError('Enter a name of up to 64 characters')
    return value.strip()


def validate_graph(items, source, target):
    if not target:
        return
    if target not in items:
        raise ValueError('Backup connection not found')
    seen = {source}
    while target:
        if target in seen:
            raise ValueError('Connections cannot form a failover cycle')
        seen.add(target)
        target = items[target].meta.get('backup', '')


def choose_exit(connection, items):
    """Use only a candidate's own health; never recursively follow its fallback."""
    own = connection.id if connection.healthy else ''
    backup = items.get(connection.meta.get('backup'))
    reserve = backup.id if backup and backup.enabled and backup.healthy else ''
    if not connection.enabled:
        return ''
    if connection.active_exit == reserve and reserve:
        if own and connection.meta.get('auto_return', True) and connection.successes >= 3:
            return own
        return reserve
    return own or reserve


class Connection:
    def __init__(self, manager, ident, meta):
        self.manager, self.id, self.meta = manager, str(ident), meta
        self.path = ROOT / 'connections' / self.id
        self.out, self.br = 'awgo' + self.id, 'awgb' + self.id
        self.port = 52000 + int(self.id)
        block = ipaddress.ip_network('10.254.240.0/24')
        self.bridge_ip = str(block.network_address + int(self.id) * 4 + 1)
        self.client_ip = str(block.network_address + int(self.id) * 4 + 2)
        self.exit_table, self.ingress_table = 1000 + int(self.id), 2000 + int(self.id)
        self.healthy = False
        self.successes = self.failures = 0
        self.checked = self.handshake = self.latency = self.received = self.sent = 0
        self.ip = self.active_exit = ''
        self.enabled = False
        self.bound = False
        self.preparing_until = 0
        self.phase = 'unbound'
        self.message = ''
        self.generation = 0
        self.next_probe = 0
        self.connecting = False
        self.binding_error = ''

    def persist(self):
        save(self.path / 'meta.json', json.dumps(self.meta, ensure_ascii=False))

    def initialize(self):
        self.path.mkdir(mode=0o700, parents=True, exist_ok=True)
        for name in ('bridge', 'client'):
            if not (self.path / (name + '.key')).exists():
                save(self.path / (name + '.key'), run('wg', 'genkey').strip())
            public = run('wg', 'pubkey', input=(self.path / (name + '.key')).read_text()).strip()
            save(self.path / (name + '.pub'), public)
        bridge_key = (self.path / 'bridge.key').read_text().strip()
        client_public = (self.path / 'client.pub').read_text().strip()
        save(self.path / 'bridge.conf', f'[Interface]\nPrivateKey = {bridge_key}\nListenPort = {self.port}\nListenIP = 127.0.0.1\n[Peer]\nPublicKey = {client_public}\nAllowedIPs = {self.client_ip}/32\n')
        self.persist()

    def client_config(self):
        private = (self.path / 'client.key').read_text().strip()
        public = (self.path / 'bridge.pub').read_text().strip()
        return f'[Interface]\nPrivateKey = {private}\nAddress = {self.client_ip}/32\nDNS = 1.1.1.1\nMTU = 1280\n[Peer]\nPublicKey = {public}\nAllowedIPs = 0.0.0.0/0\nEndpoint = 127.0.0.1:{self.port}\nPersistentKeepalive = 15\n'

    def bridge(self, enabled):
        ns('ip', 'link', 'set', self.br, 'up' if enabled else 'down', check=False)

    def ensure(self):
        try:
            ns('ip', 'link', 'show', self.br)
        except RuntimeError:
            run('ip', 'link', 'add', self.br, 'type', 'wireguard')
            try:
                run('wg', 'setconf', self.br, str(self.path / 'bridge.conf'))
                run('ip', 'link', 'set', self.br, 'netns', NS)
            except Exception:
                run('ip', 'link', 'del', self.br, check=False)
                raise
        ns('ip', 'addr', 'replace', self.bridge_ip + '/30', 'dev', self.br)
        ns('ip', 'link', 'set', self.br, 'mtu', '1280')
        rules = ns('ip', '-j', 'rule', 'show')
        parsed = json.loads(rules)
        if not any(r.get('iif') == self.br for r in parsed):
            ns('ip', 'rule', 'add', 'pref', str(100 + int(self.id)), 'iif', self.br, 'lookup', str(self.ingress_table))
        if not any(r.get('oif') == self.out for r in parsed):
            ns('ip', 'rule', 'add', 'pref', str(10 + int(self.id)), 'oif', self.out, 'lookup', str(self.exit_table))
        try:
            ns('iptables', '-t', 'nat', '-C', 'POSTROUTING', '-o', self.out, '-j', 'MASQUERADE')
        except RuntimeError:
            ns('iptables', '-t', 'nat', '-A', 'POSTROUTING', '-o', self.out, '-j', 'MASQUERADE')

    def alive(self):
        try:
            pid = int((self.path / 'engine.pid').read_text())
            # /data can resolve to another mount path. Compare executable file
            # identity, retaining the exact tunnel argument ownership check.
            return os.path.samefile(f'/proc/{pid}/exe', GO) and self.out.encode() in Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')
        except (OSError, ValueError):
            return False

    def stop(self):
        # Results from a probe started before this stop must never revive it.
        self.generation += 1
        self.connecting = False
        if self.alive():
            pid = int((self.path / 'engine.pid').read_text())
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            for _ in range(30):
                if not self.alive():
                    break
                time.sleep(.1)
            if self.alive():
                raise RuntimeError('AWG engine did not stop')
        ns('ip', 'link', 'del', self.out, check=False)
        self.healthy = False
        self.successes = self.failures = 0
        self.ip = ''
        self.latency = 0

    def start(self, text):
        address, engine = parse(text)
        if ipaddress.ip_interface(address).ip in ipaddress.ip_network('10.254.240.0/24'):
            raise ValueError('AWG address overlaps internal tunnels')
        self.stop()
        save(self.path / 'engine.conf', engine)
        with open(self.path / 'engine.log', 'w') as log:
            process = subprocess.Popen([GO, '-f', self.out], stdin=subprocess.DEVNULL, stdout=log, stderr=log)
        save(self.path / 'engine.pid', str(process.pid))
        for _ in range(50):
            if process.poll() is not None:
                raise RuntimeError('AWG engine failed to start')
            if Path('/run/amneziawg/' + self.out + '.sock').exists():
                break
            time.sleep(.1)
        run(AWG, 'setconf', self.out, str(self.path / 'engine.conf'))
        run('ip', 'link', 'set', self.out, 'netns', NS)
        ns('ip', 'addr', 'replace', str(ipaddress.ip_interface(address).ip) + '/32', 'dev', self.out, 'noprefixroute')
        ns('ip', 'link', 'set', self.out, 'mtu', '1280', 'up')
        ns('sysctl', '-qw', 'net.ipv4.conf.' + self.out + '.rp_filter=0')
        ns('ip', 'route', 'replace', 'default', 'dev', self.out, 'table', str(self.exit_table))
        self.connecting = True
        self.next_probe = 0

    def probe(self):
        output = ns('curl', '-4', '--interface', self.out, '--connect-timeout', '4', '--max-time', '7', '--fail', '--silent',
                    '--write-out', '\nawg_time=%{time_starttransfer}', self.manager.health_url, timeout=9)
        values = dict(line.split('=', 1) for line in output.splitlines() if '=' in line)
        ip = ''
        try:
            ip = str(ipaddress.ip_address(values.get('ip', '')))
        except ValueError:
            # Custom health endpoints need not return Cloudflare trace fields.
            # Public IP remains a separate best-effort measurement through this tunnel.
            if self.manager.health_url != DEFAULT_HEALTH_URL:
                try:
                    trace = ns('curl', '-4', '--interface', self.out, '--connect-timeout', '3', '--max-time', '5', '--fail', '--silent', DEFAULT_HEALTH_URL, timeout=7)
                    ip = str(ipaddress.ip_address(dict(line.split('=', 1) for line in trace.splitlines() if '=' in line).get('ip', '')))
                except Exception:
                    pass
        handshake = max([int(line.split()[1]) for line in run(AWG, 'show', self.out, 'latest-handshakes').splitlines()] or [0])
        if not handshake:
            raise ValueError('No handshake')
        transfer = run(AWG, 'show', self.out, 'transfer').splitlines()
        counters = [line.split() for line in transfer]
        return {'ip': ip, 'handshake': handshake, 'latency': round(float(values.get('awg_time', 0)) * 1000),
                'received': sum(int(x[1]) for x in counters), 'sent': sum(int(x[2]) for x in counters)}

    def set_result(self, result):
        self.connecting = False
        self.checked = time.time()
        if result is None:
            self.failures += 1
            self.successes = 0
            if self.failures >= 2:
                self.healthy = False
                self.ip = ''
        else:
            self.failures = 0
            self.successes += 1
            self.healthy = True
            for key, value in result.items():
                setattr(self, key, value)

    def route(self, target):
        if target:
            ns('ip', 'route', 'replace', 'default', 'dev', self.manager.items[target].out, 'table', str(self.ingress_table))
        else:
            ns('ip', 'route', 'replace', 'blackhole', 'default', 'table', str(self.ingress_table))
        if self.active_exit != target:
            ns('conntrack', '-D', '-s', self.client_ip, check=False)
            previous = self.active_exit
            self.active_exit = target
            self.manager.event(self, 'Connected to primary server' if target == self.id else 'Switching to backup: ' + self.manager.items[target].meta['name'] if target else 'Connection unavailable' if self.enabled else 'Connection disabled')
        # Keep the local WG session alive during an upstream outage. Resetting
        # this interface strands the native peer on its old key until rekey.
        # An empty target installs a blackhole route in this connection's table.
        self.bridge(self.enabled)
        self.phase = ('active' if target == self.id else 'fallback' if target else 'pending' if self.connecting else 'error') if self.enabled else ('disabled' if self.bound else 'unbound')
        if self.enabled and self.meta.get('pending_enabled') is True:
            self.phase = 'pending'

    def public(self):
        return {**{k: self.meta.get(k) for k in ('name', 'filename', 'backup', 'auto_return', 'network_id')},
                'id': self.id, 'enabled': self.enabled, 'bound': self.bound, 'phase': self.phase,
                'healthy': self.healthy, 'active_exit': self.active_exit, 'checked': self.checked,
                'last_handshake': self.handshake, 'ip': self.ip, 'latency': self.latency,
                'received': self.received, 'sent': self.sent, 'message': self.message}


class Manager:
    def __init__(self):
        self.items = {}
        self.events = []
        self.error = ''
        self.probes = {}
        self.health_url = DEFAULT_HEALTH_URL
        settings = ROOT / 'health-check.json'
        if settings.is_file():
            try:
                self.health_url = validate_health_url(json.loads(settings.read_text())['url'])
            except (ValueError, KeyError, OSError, TypeError):
                pass
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=MAX_CONNECTIONS)
        (ROOT / 'connections').mkdir(mode=0o700, exist_ok=True)
        for path in sorted((ROOT / 'connections').glob('*/meta.json')):
            if re.fullmatch(r'[1-4]', path.parent.name):
                self.items[path.parent.name] = Connection(self, path.parent.name, json.loads(path.read_text()))

    def event(self, connection, message):
        self.events.insert(0, {'time': time.time(), 'id': connection.id, 'name': connection.meta['name'], 'message': message})
        self.events = self.events[:100]

    def ensure_ns(self):
        if NS not in [line.split()[0] for line in run('ip', 'netns', 'list').splitlines()]:
            run('ip', 'netns', 'add', NS)
        ns('ip', 'link', 'set', 'lo', 'up')
        ns('sysctl', '-qw', 'net.ipv4.ip_forward=1', 'net.ipv4.conf.all.rp_filter=0', 'net.ipv4.conf.default.rp_filter=0')
        ns('ip', 'route', 'replace', 'blackhole', 'default')
        ns('iptables', '-P', 'FORWARD', 'DROP')
        for rule in (['-i', 'awgb+', '-o', 'awgo+', '-j', 'ACCEPT'],
                     ['-i', 'awgo+', '-o', 'awgb+', '-m', 'conntrack', '--ctstate', 'ESTABLISHED,RELATED', '-j', 'ACCEPT']):
            try:
                ns('iptables', '-C', 'FORWARD', *rule)
            except RuntimeError:
                ns('iptables', '-A', 'FORWARD', *rule)

    def native(self):
        clients = json.loads(run('ubios-udapi-client', '-r', 'GET', '/vpn/wireguard/clients'))
        if not isinstance(clients, list):
            raise ValueError('Failed to read UniFi VPN profiles')
        return clients

    def matches(self, connection, clients):
        return validate_native_binding(connection, clients)

    def request_enabled(self, connection, enabled):
        # Called only after the native profile update was accepted. UDAPI may
        # still report the old value while UniFi provisions the profile.
        connection.meta['pending_enabled'] = enabled
        connection.persist()
        connection.preparing_until = 0
        if enabled:
            if not connection.enabled:
                connection.connecting = True
                connection.next_probe = 0
            connection.enabled = True
            connection.route(choose_exit(connection, self.items))
        else:
            connection.enabled = False
            connection.phase = 'stopping'
            connection.healthy = False
            # Block this ingress and move dependants off this exit before
            # waiting for the userspace engine to terminate.
            for c in self.items.values():
                c.route(choose_exit(c, self.items))
            connection.stop()
        WAKE.set()

    def finish_probes(self):
        for ident, (future, connection, generation) in list(self.probes.items()):
            if not future.done():
                continue
            del self.probes[ident]
            if self.items.get(ident) is not connection or not connection.enabled or connection.generation != generation:
                continue
            try:
                connection.set_result(future.result())
                connection.message = ''
            except Exception:
                connection.set_result(None)
            connection.next_probe = time.monotonic() + 10

    def tick(self):
        clients = self.native()
        pending = []
        self.ensure_ns()
        for connection in self.items.values():
            if time.monotonic() < connection.preparing_until:
                continue
            try:
                matches = self.matches(connection, clients)
            except (ValueError, OSError):
                connection.binding_error = 'Native profile identity or endpoint conflict. Existing profile retained.'
                connection.bound = False
                connection.enabled = False
                connection.healthy = False
                connection.generation += 1
                connection.bridge(False)
                continue
            if connection.binding_error:
                connection.next_probe = 0
            connection.binding_error = ''
            connection.bound = bool(matches)
            native_enabled = any(item.get('enabled') is True for item in matches)
            requested = connection.meta.get('pending_enabled')
            if isinstance(requested, bool) and native_enabled == requested:
                del connection.meta['pending_enabled']
                connection.persist()
            enabled = requested if isinstance(requested, bool) else native_enabled
            if enabled and not connection.enabled:
                connection.connecting = True
                connection.next_probe = 0
            connection.enabled = enabled
            connection.ensure()
            if not connection.enabled:
                connection.route('')
                if connection.alive():
                    connection.stop()
                continue
            try:
                if not connection.alive():
                    connection.start((connection.path / 'active.conf').read_text())
                pending.append(connection)
            except Exception:
                connection.healthy = False
                connection.message = 'Failed to start AWG. Check the configuration.'
        # Never wait for network probes while holding the command lock.
        self.finish_probes()
        for connection in pending:
            if connection.id not in self.probes and time.monotonic() >= connection.next_probe:
                self.probes[connection.id] = (self.pool.submit(connection.probe), connection, connection.generation)
        for connection in self.items.values():
            if connection.binding_error:
                connection.phase = 'error'
                connection.message = connection.binding_error
            elif time.monotonic() >= connection.preparing_until:
                connection.route(choose_exit(connection, self.items))

    def monitor(self):
        while not STOP.is_set():
            try:
                with MUTATION:
                    self.tick()
                    self.error = ''
            except Exception:
                self.error = 'Failed to refresh UniFi state. Retrying automatically.'
                with MUTATION:
                    for connection in self.items.values():
                        try:
                            connection.route('')
                        except Exception:
                            connection.bridge(False)
                        connection.phase = 'error'
            WAKE.wait(2)
            WAKE.clear()

    def prepare(self, data):
        text = data.get('config')
        if not isinstance(text, str):
            raise ValueError('Upload an AmneziaWG configuration')
        parse(text)
        private = re.search(r'^\s*PrivateKey\s*=\s*(\S+)', text, re.M).group(1)
        fingerprint = hashlib.sha256(private.encode()).hexdigest()
        ident = str(data.get('id', ''))
        if ident and ident not in self.items:
            raise ValueError('Connection not found')
        for c in self.items.values():
            if c.id != ident and c.meta.get('fingerprint') == fingerprint:
                raise ValueError('This AWG key is already in use. Another connection requires a separate client configuration.')
        new = not ident
        name = validate_name(data.get('name', self.items[ident].meta['name'] if ident else None))
        if new:
            occupied = reserved_slots(self.native())
            ident = next((str(i) for i in range(1, MAX_CONNECTIONS + 1)
                          if str(i) not in self.items and str(i) not in occupied
                          and not (ROOT / 'connections' / str(i)).exists()), '')
            if not ident:
                raise ValueError('The experimental version supports four connections')
            c = Connection(self, ident, {'name': name, 'backup': '', 'auto_return': True, 'network_id': ''})
            c.initialize()
            self.items[ident] = c
        else:
            c = self.items[ident]
            self.matches(c, self.native())
        old = (c.path / 'active.conf').read_text() if (c.path / 'active.conf').exists() else None
        self.ensure_ns()
        try:
            c.ensure()
            c.preparing_until = time.monotonic() + 180
            c.route('')
            c.start(text)
            c.set_result(c.probe())
            if old:
                save(c.path / 'previous.conf', old)
            save(c.path / 'active.conf', text)
            c.meta.update(name=name, filename=Path(str(data.get('filename', 'amnezia.conf'))).name[:128], fingerprint=fingerprint)
            c.persist()
            c.enabled = True
            c.route(c.id)
            self.event(c, 'Configuration verified and saved')
            return {'id': c.id, 'config': c.client_config(), 'filename': 'amneziawg-' + c.id + '.conf'}
        except Exception as error:
            c.preparing_until = 0
            if old:
                try:
                    c.start(old)
                    c.set_result(c.probe())
                    c.route(choose_exit(c, self.items))
                except Exception:
                    c.healthy = False
                    c.route('')
            else:
                self.remove(c.id, check_native=False)
            if isinstance(error, ValueError):
                raise error
            raise ValueError('AWG connectivity check failed. Check the configuration and server availability. Previous configuration retained.')

    def remove(self, ident, check_native=True):
        c = self.items[ident]
        if any(x.meta.get('backup') == ident for x in self.items.values()):
            raise ValueError('This connection is used as a backup. Change the backup for dependent connections first.')
        if check_native and self.matches(c, self.native()):
            raise ValueError('UniFi is still applying profile removal. Wait and retry deletion.')
        c.bridge(False)
        c.stop()
        ns('ip', 'link', 'del', c.br, check=False)
        ns('ip', 'rule', 'del', 'pref', str(100 + int(ident)), check=False)
        ns('ip', 'rule', 'del', 'pref', str(10 + int(ident)), check=False)
        for table in (c.exit_table, c.ingress_table):
            ns('ip', 'route', 'flush', 'table', str(table), check=False)
        ns('iptables', '-t', 'nat', '-D', 'POSTROUTING', '-o', c.out, '-j', 'MASQUERADE', check=False)
        self.event(c, 'Connection deleted')
        shutil.rmtree(c.path)
        del self.items[ident]


MANAGER = None


class API(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def authorized(self):
        return bool(self.headers.get('X-UserId')) and self.headers.get('X-UserRole', '').lower() in ('owner', 'super_admin', 'admin')

    def do_GET(self):
        if not self.authorized():
            return self.reply({'error': 'UniFi administrator privileges required'}, 403)
        if self.path not in ('/state', '/status'):
            return self.reply({'error': 'Not found'}, 404)
        # Immutable snapshots of scalar fields; never include configs or keys.
        return self.reply({'version': '0.5.3', 'limit': MAX_CONNECTIONS, 'error': MANAGER.error,
                           'health_url': MANAGER.health_url, 'connections': [c.public() for c in list(MANAGER.items.values())], 'events': list(MANAGER.events)})

    def do_POST(self):
        if not self.authorized():
            return self.reply({'error': 'UniFi administrator privileges required'}, 403)
        expected = self.headers.get('X-Expected-Csrf-Token', '')
        provided = self.headers.get('X-Provided-Csrf-Token', '')
        if not expected or not hmac.compare_digest(expected, provided):
            return self.reply({'error': 'Refresh the page: CSRF token expired'}, 403)
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 100000:
                raise ValueError('Invalid request size')
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError('Invalid request')
            with MUTATION:
                if self.path == '/health-check':
                    url = validate_health_url(data.get('url'))
                    save(ROOT / 'health-check.json', json.dumps({'url': url}))
                    MANAGER.health_url = url
                    for connection in MANAGER.items.values():
                        connection.generation += 1
                        connection.successes = connection.failures = 0
                        connection.next_probe = 0
                    WAKE.set()
                    return self.reply({'ok': True, 'health_url': url})
                if self.path == '/prepare':
                    return self.reply(MANAGER.prepare(data))
                ident = str(data.get('id', ''))
                if ident not in MANAGER.items:
                    raise ValueError('Connection not found')
                c = MANAGER.items[ident]
                if self.path == '/profile':
                    return self.reply({'id': ident, 'config': c.client_config(), 'filename': 'amneziawg-' + ident + '.conf'})
                elif self.path == '/attach':
                    network_id = data.get('network_id', '')
                    if not valid_network_id(network_id):
                        raise ValueError('Invalid UniFi VPN ID')
                    if c.meta.get('network_id') and c.meta['network_id'] != network_id:
                        raise ValueError('Existing UniFi profile association cannot be replaced automatically')
                    if any(x is not c and x.meta.get('network_id') == network_id for x in MANAGER.items.values()):
                        raise ValueError('UniFi profile already associated with another connection')
                    c.meta['network_id'] = network_id
                    c.preparing_until = 0
                    c.persist()
                elif self.path == '/settings':
                    name = validate_name(data.get('name', c.meta['name']))
                    backup = str(data.get('backup', ''))
                    validate_graph(MANAGER.items, ident, backup)
                    if not isinstance(data.get('auto_return', True), bool):
                        raise ValueError('Invalid auto-return setting')
                    if 'enabled' in data and not isinstance(data['enabled'], bool):
                        raise ValueError('Invalid connection state')
                    c.meta.update(name=name, backup=backup, auto_return=data.get('auto_return', True))
                    c.persist()
                    if 'enabled' in data:
                        MANAGER.request_enabled(c, data['enabled'])
                    else:
                        c.route(choose_exit(c, MANAGER.items))
                elif self.path == '/prefer-primary':
                    if not c.healthy or not c.enabled:
                        raise ValueError('Primary server is not yet available')
                    c.route(c.id)
                elif self.path in ('/delete', '/discard'):
                    MANAGER.remove(ident)
                else:
                    return self.reply({'error': 'Not found'}, 404)
                WAKE.set()
                return self.reply({'ok': True})
        except (ValueError, TypeError, KeyError, AttributeError) as error:
            return self.reply({'error': str(error) if isinstance(error, ValueError) else 'Invalid request'}, 400)
        except Exception:
            return self.reply({'error': 'Failed to apply setting. Refresh the page and check connection status.'}, 500)


class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True


if __name__ == '__main__':
    import grp
    import sys
    os.umask(0o077)
    if '--check-existing' in sys.argv and not (ROOT / 'connections').exists():
        clients = json.loads(run('ubios-udapi-client', '-r', 'GET', '/vpn/wireguard/clients'))
        if not isinstance(clients, list):
            raise SystemExit('Failed to read UniFi VPN profiles')
        for slot in sorted(reserved_slots(clients)):
            print('Slot ' + slot + ': existing native profile reserved')
        sys.exit(0)
    MANAGER = Manager()
    if '--check-existing' in sys.argv:
        try:
            clients = MANAGER.native()
            for c in MANAGER.items.values():
                matches = MANAGER.matches(c, clients)
                print('Slot ' + c.id + ' / UDP ' + str(c.port) + ': ' +
                      ('existing native profile verified' if matches else 'local configuration retained; native profile absent'))
            for slot in sorted(reserved_slots(clients) - set(MANAGER.items)):
                print('Slot ' + slot + ': existing native profile without local configuration; reserved')
        except (ValueError, OSError, RuntimeError) as error:
            raise SystemExit('Existing connection verification failed: ' + str(error))
        finally:
            MANAGER.pool.shutdown(wait=True)
        sys.exit(0)
    if '--cleanup' in sys.argv:
        for c in MANAGER.items.values():
            c.bridge(False)
            c.stop()
        run('ip', 'netns', 'del', NS, check=False)
        sys.exit(0)
    MANAGER.ensure_ns()
    socket = Path('/run/awg-native/api.sock')
    socket.unlink(missing_ok=True)
    server = Server(str(socket), API)
    os.chown(socket, 0, grp.getgrnam('nginx').gr_gid)
    os.chmod(socket, 0o660)
    def shutdown(*_):
        STOP.set()
        WAKE.set()
        threading.Thread(target=server.shutdown, daemon=True).start()
    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    threading.Thread(target=MANAGER.monitor, daemon=True).start()
    try:
        server.serve_forever()
    finally:
        STOP.set()
        with MUTATION:
            for c in MANAGER.items.values():
                c.bridge(False)
                c.stop()
        server.server_close()
        MANAGER.pool.shutdown(wait=True)
