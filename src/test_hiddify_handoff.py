"""Install-order regression: Hiddify 0.3.5 native UI -> shared AWG composition.

The small fixture below was generated with Hiddify 0.3.5's actual stage/sync
implementation from original synthetic Network 11.1.61 chunks. It contains no
vendor JavaScript, credentials or runtime dependency on the Hiddify repository.
The tests run this repository's actual discover/prepare/maintain transaction.
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import hiddify_handoff
import install_handoff
import maintain
import prepare_install
import ui_adapter
from portal_compatibility import CACHE_SCRIPT

PACKAGE = Path(__file__).resolve().parent
BASE = "usr/lib/unifi/webapps/ROOT/app-unifi/react/js"
SETTINGS = BASE + "/settings.fixture.js"
LAYOUT = BASE + "/settings-vpn-layout.fixture.js"
CLIENT = BASE + "/settings-vpn-client.fixture.js"
PORTAL = ui_adapter.PORTAL.lstrip("/")
NGINX = "data/unifi-core/config/http/shared-runnable-network.conf"
HID_ROOT = "data/hiddify-native"
HID_OWNED = HID_ROOT + "/native-ui"
HID_LOADER = "usr/share/hiddify-unifi-panel/cache-loader.js"
HID_SCRIPT = '<script src="/proxy/network/hiddify-native/cache-loader.js" data-hiddify-native="cache"></script>'
VERSIONS = ("6.0.19", "11.1.61")

STOCK = {'data/unifi-core/config/http/shared-runnable-network.conf': '# Untouched vendor route\n'
                                                             'location /foreign { return 204; }\n'
                                                             '\n'
                                                             '# HIDDIFY-NATIVE-BEGIN\n'
                                                             '# Separate from AWG-NATIVE-BEGIN; never modify '
                                                             "AWG's nginx or JS blocks.\n"
                                                             'location /proxy/network/hiddify-native/api/ {\n'
                                                             '    include '
                                                             '/usr/share/unifi-core/http/security.conf;\n'
                                                             '    include '
                                                             '/usr/share/unifi-core/http/auth.conf;\n'
                                                             '    include '
                                                             '/usr/share/unifi-core/http/proxy.conf;\n'
                                                             '    client_max_body_size 8k;\n'
                                                             '    proxy_read_timeout 180s;\n'
                                                             '    proxy_pass '
                                                             'http://unix:/run/hiddify-unifi-panel/admin.sock:/;\n'
                                                             '}\n'
                                                             'location = /proxy/network/hiddify-native/ui {\n'
                                                             '    return 404;\n'
                                                             '}\n'
                                                             'location ^~ /proxy/network/hiddify-native/ui/ '
                                                             '{\n'
                                                             '    return 404;\n'
                                                             '}\n'
                                                             '# HIDDIFY-NATIVE-END\n',
 'usr/lib/unifi/webapps/ROOT/app-unifi/manifest.json': '{"uiIndex": "react/js/swai.fixture.js", "prefetch": '
                                                       '["react/js/settings.fixture.js", '
                                                       '"react/js/settings-vpn-layout.fixture.js", '
                                                       '"react/js/settings-vpn-client.fixture.js"]}\n',
 'usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings-vpn-client.fixture.js': '(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[715],{800003(e,t,i){\n'
                                                                                 'const '
                                                                                 'n={jsx:(component,props)=>({component,props})},l={sA:"translation"},row={original:{protocol:"wireguard"}};\n'
                                                                                 'const '
                                                                                 'render=e=>({children:(0,n.jsx)(l.sA,{id:e.original.protocol||"COMMON_FALLBACK"})});\n'
                                                                                 'i.d(t,{default:()=>render(row)});\n'
                                                                                 '}}]);\n',
 'usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings-vpn-layout.fixture.js': '(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[714],{800002(e,t,i){\n'
                                                                                 'const '
                                                                                 'x={jsx:(component,props)=>({component,props})},y={A:"card"},p={sA:"translation"};\n'
                                                                                 'const '
                                                                                 'cards=[(0,x.jsx)(y.A,{title:(0,x.jsx)(p.sA,{id:"COMMON_SITE_TO_SITE_VPN"})})];\n'
                                                                                 'const '
                                                                                 'tabs=["server","client","siteToSite"];\n'
                                                                                 'const '
                                                                                 'paths={siteToSite:"[site]/settings/vpn/site-to-site"};\n'
                                                                                 'i.d(t,{default:()=>({cards,tabs,paths})});\n'
                                                                                 '}}]);\n',
 'usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings.fixture.js': '(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[713],{800001(e,t,i){\n'
                                                                      'const '
                                                                      'bb={lazy:loader=>loader},cc=i,lay=()=>null,ac={};\n'
                                                                      'let '
                                                                      'abc;abc=(0,bb.lazy)(()=>cc.e(1).then(cc.bind(cc,8)));\n'
                                                                      'const '
                                                                      'routes=[{id:"[site]/settings/vpn/client",routerPath:":site/settings/vpn/client",bracketPath:"[site]/settings/vpn/client",page:abc,layouts:[lay],ancestorConfigs:[ac]}];\n'
                                                                      'const '
                                                                      'rr=i,tt=t,ee=()=>routes;rr.r(tt),rr.d(tt,{default:ee});\n'
                                                                      '}}]);\n',
 'usr/lib/unifi/webapps/ROOT/app-unifi/react/js/swai.fixture.js': '(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[1],{902503(e,t,i){i.d(t,{});/* '
                                                                  'exports= '
                                                                  '*/},828193(e,t,i){i.d(t,{wA:()=>null,d4:()=>null});/* '
                                                                  'react.element '
                                                                  '*/},896348(e,t,i){i.d(t,{A:()=>null});/* '
                                                                  'stateIcon variant '
                                                                  '*/},215216(e,t,i){i.d(t,{A:()=>null});/* '
                                                                  'arrowSize onChange placeholder '
                                                                  '*/},561928(e,t,i){i.d(t,{A:()=>null});/* '
                                                                  '.Link themeName '
                                                                  '*/},974983(e,t,i){i.d(t,{Sk:()=>null,VS:()=>null,ux:()=>null,wR:()=>null});/* '
                                                                  'idField: remove_references=true '
                                                                  '*/},47674(e,t,i){i.d(t,{Zl:()=>null});/* '
                                                                  'vpn '
                                                                  '*/},9794(e,t,i){i.d(t,{EO:()=>null});/* '
                                                                  'trafficroutes '
                                                                  '*/},949340(e,t,i){i.d(t,{iE:()=>null});/* '
                                                                  'target_devices network_id '
                                                                  '*/},458001(e,t,i){i.d(t,{rR:()=>null,hS:()=>null,dY:()=>null});/* '
                                                                  'VPN_CLIENT="vpn-client" FILE="file" '
                                                                  '*/},386856(e,t,i){i.d(t,{EF:()=>null});/* '
                                                                  'WIREGUARD_CLIENT '
                                                                  '*/},834967(e,t,i){i.d(t,{A:()=>null,N:()=>null});/* '
                                                                  'URLSearchParams useCallback split("/") '
                                                                  '*/},541992(e,t,i){i.d(t,{u:()=>null});/* '
                                                                  'useContext '
                                                                  '*/},252914(e,t,i){i.d(t,{Ay:()=>null});/* '
                                                                  'desktop-color-ublue-06-dark '
                                                                  '*/},526393(e,t,i){i.d(t,{kc:()=>null});/* '
                                                                  'desktop-spacing-base-02 '
                                                                  '*/},793876(e,t,i){i.d(t,{A:()=>null});/* '
                                                                  'speedTestData animationBuffer '
                                                                  '*/},297933(e,t,i){i.d(t,{A:()=>null});/* '
                                                                  'Icon: desktop-color-aqua-06- '
                                                                  '*/},556222(e,t,i){i.d(t,{A:()=>null});/* '
                                                                  'Icon: desktop-color-purple-06- '
                                                                  '*/},378929(e,t,i){i.d(t,{b_:()=>null});/* '
                                                                  'hsla */},368340(e,t,i){i.d(t,{});/* '
                                                                  'createElement= useState= useContext= '
                                                                  '*/},186815(e,t,i){i.d(t,{A2:()=>null,gI:()=>null,RR:()=>null});/* '
                                                                  'networkconf "_id" '
                                                                  '*/},135502(e,t,i){i.d(t,{A:()=>null});/* '
                                                                  'SETTINGS_VPN_CLIENT_LIMIT_REACHED '
                                                                  'values:{max:8} F<8 */}}]);\n',
 'usr/share/unifi-core/app/node_modules/@ubnt/unifi-portal/dist/local/index.html': '<!doctype '
                                                                                   'html><html><head><title>Synthetic '
                                                                                   'UniFi fixture</title>\n'
                                                                                   '<script>window.UNIFI_OS_MANIFEST '
                                                                                   '= '
                                                                                   '{"model":{"id":"fixture","shortName":"UDM '
                                                                                   'Pro","longName":"Synthetic '
                                                                                   'UDM '
                                                                                   'Pro"},"images":[{"size":128,"url":"/assets/images/1.png?fixture"}]}</script>\n'
                                                                                   '</head><body '
                                                                                   'id="portal-root"></body></html>\n'}

HIDDIFY_SNAPSHOT = {'data/hiddify-native/native-ui/backup/portal-index.html': ('<!doctype html><html><head><title>Synthetic '
                                                            'UniFi fixture</title>\n'
                                                            '<script>window.UNIFI_OS_MANIFEST = '
                                                            '{"model":{"id":"fixture","shortName":"UDM '
                                                            'Pro","longName":"Synthetic UDM '
                                                            'Pro"},"images":[{"size":128,"url":"/assets/images/1.png?fixture"}]}</script>\n'
                                                            '</head><body id="portal-root"></body></html>\n',
                                                            384),
 'data/hiddify-native/native-ui/backup/settings.js': ('(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[713],{800001(e,t,i){\n'
                                                      'const '
                                                      'bb={lazy:loader=>loader},cc=i,lay=()=>null,ac={};\n'
                                                      'let '
                                                      'abc;abc=(0,bb.lazy)(()=>cc.e(1).then(cc.bind(cc,8)));\n'
                                                      'const '
                                                      'routes=[{id:"[site]/settings/vpn/client",routerPath:":site/settings/vpn/client",bracketPath:"[site]/settings/vpn/client",page:abc,layouts:[lay],ancestorConfigs:[ac]}];\n'
                                                      'const '
                                                      'rr=i,tt=t,ee=()=>routes;rr.r(tt),rr.d(tt,{default:ee});\n'
                                                      '}}]);\n',
                                                      384),
 'data/hiddify-native/native-ui/backup/vpn-layout.js': ('(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[714],{800002(e,t,i){\n'
                                                        'const '
                                                        'x={jsx:(component,props)=>({component,props})},y={A:"card"},p={sA:"translation"};\n'
                                                        'const '
                                                        'cards=[(0,x.jsx)(y.A,{title:(0,x.jsx)(p.sA,{id:"COMMON_SITE_TO_SITE_VPN"})})];\n'
                                                        'const tabs=["server","client","siteToSite"];\n'
                                                        'const '
                                                        'paths={siteToSite:"[site]/settings/vpn/site-to-site"};\n'
                                                        'i.d(t,{default:()=>({cards,tabs,paths})});\n'
                                                        '}}]);\n',
                                                        384),
 'data/hiddify-native/native-ui/cache-loader.js': ('/* Hiddify native interface cache versions */\n'
                                                   '(()=>{const '
                                                   'versions={"/app-assets/network/react/js/settings.fixture.js": '
                                                   '"8b520b57dfad5c55", '
                                                   '"/app-assets/network/react/js/settings-vpn-layout.fixture.js": '
                                                   '"9b41ce28a1da2896"};const versioned=value=>{try{const '
                                                   'url=new '
                                                   "URL(value,document.baseURI);if(url.origin===location.origin&&versions[url.pathname]){url.searchParams.set('hiddify',versions[url.pathname]);return "
                                                   'url.href;}}catch(_){}return value;};const '
                                                   "descriptor=Object.getOwnPropertyDescriptor(HTMLScriptElement.prototype,'src');if(descriptor?.set&&descriptor.configurable){Object.defineProperty(HTMLScriptElement.prototype,'src',{...descriptor,set(value){descriptor.set.call(this,versioned(value));}});}const "
                                                   'setAttribute=HTMLScriptElement.prototype.setAttribute;HTMLScriptElement.prototype.setAttribute=function(name,value){return '
                                                   "setAttribute.call(this,name,String(name).toLowerCase()==='src'?versioned(value):value);};})();\n",
                                                   384),
 'data/hiddify-native/native-ui/manifest.json': ('[\n'
                                                 '  {\n'
                                                 '    "allowed": [\n'
                                                 '      '
                                                 '"f9224d01cb644adfedde9a133e38fbea49a60e9d66edeb520c50f931c3684f41",\n'
                                                 '      '
                                                 '"8b520b57dfad5c556f370327e6a8596c1cff4f80eef37e3215bdc0d9e1eb50b5"\n'
                                                 '    ],\n'
                                                 '    "original": '
                                                 '"f9224d01cb644adfedde9a133e38fbea49a60e9d66edeb520c50f931c3684f41",\n'
                                                 '    "source": "settings.js",\n'
                                                 '    "target": '
                                                 '"/usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings.fixture.js"\n'
                                                 '  },\n'
                                                 '  {\n'
                                                 '    "allowed": [\n'
                                                 '      '
                                                 '"783a8d2eebf2ff943eefbac8ee8e18696d3f5ad11f0545aeee7d7fc4e3e69786",\n'
                                                 '      '
                                                 '"9b41ce28a1da2896c12d6ae42c87b93c3de68431cd3f5b3ebe2123af2186f83e"\n'
                                                 '    ],\n'
                                                 '    "original": '
                                                 '"783a8d2eebf2ff943eefbac8ee8e18696d3f5ad11f0545aeee7d7fc4e3e69786",\n'
                                                 '    "source": "vpn-layout.js",\n'
                                                 '    "target": '
                                                 '"/usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings-vpn-layout.fixture.js"\n'
                                                 '  },\n'
                                                 '  {\n'
                                                 '    "allowed": [\n'
                                                 '      '
                                                 '"36656f0d65f8bfb3f8fdcffd95d9258e351e0e4e6bc4b86e6e2333171e7b759d",\n'
                                                 '      '
                                                 '"f61a279be1edf98136d2b0ff68b79bb602ed262738408a88030244f6f216146f"\n'
                                                 '    ],\n'
                                                 '    "original": '
                                                 '"36656f0d65f8bfb3f8fdcffd95d9258e351e0e4e6bc4b86e6e2333171e7b759d",\n'
                                                 '    "source": "portal-index.html",\n'
                                                 '    "target": '
                                                 '"/usr/share/unifi-core/app/node_modules/@ubnt/unifi-portal/dist/local/index.html"\n'
                                                 '  }\n'
                                                 ']\n',
                                                 384),
 'data/hiddify-native/native-ui/portal-index.html': ('<!doctype html><html><head><script '
                                                     'src="/proxy/network/hiddify-native/cache-loader.js" '
                                                     'data-hiddify-native="cache"></script><title>Synthetic '
                                                     'UniFi fixture</title>\n'
                                                     '<script>window.UNIFI_OS_MANIFEST = '
                                                     '{"model":{"id":"fixture","shortName":"UDM '
                                                     'Pro","longName":"Synthetic UDM '
                                                     'Pro"},"images":[{"size":128,"url":"/assets/images/1.png?fixture"}]}</script>\n'
                                                     '</head><body id="portal-root"></body></html>\n',
                                                     384),
 'data/hiddify-native/native-ui/route.conf': ('\n'
                                              '# HIDDIFY-UI-BEGIN\n'
                                              'location = /app-assets/network/react/js/settings.fixture.js '
                                              '{\n'
                                              '    include /usr/share/unifi-core/http/cors.conf;\n'
                                              '    include /usr/share/unifi-core/http/security.conf;\n'
                                              '    include /usr/share/unifi-core/http/auth.conf;\n'
                                              '    include /usr/share/unifi-core/http/proxy.conf;\n'
                                              '    alias '
                                              '/usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings.fixture.js;\n'
                                              '    default_type application/javascript;\n'
                                              '    expires off;\n'
                                              '    add_header Cache-Control "no-store" always;\n'
                                              '}\n'
                                              'location = '
                                              '/app-assets/network/react/js/settings-vpn-layout.fixture.js '
                                              '{\n'
                                              '    include /usr/share/unifi-core/http/cors.conf;\n'
                                              '    include /usr/share/unifi-core/http/security.conf;\n'
                                              '    include /usr/share/unifi-core/http/auth.conf;\n'
                                              '    include /usr/share/unifi-core/http/proxy.conf;\n'
                                              '    alias '
                                              '/usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings-vpn-layout.fixture.js;\n'
                                              '    default_type application/javascript;\n'
                                              '    expires off;\n'
                                              '    add_header Cache-Control "no-store" always;\n'
                                              '}\n'
                                              'location = /proxy/network/hiddify-native/cache-loader.js {\n'
                                              '    include /usr/share/unifi-core/http/cors.conf;\n'
                                              '    include /usr/share/unifi-core/http/security.conf;\n'
                                              '    include /usr/share/unifi-core/http/auth.conf;\n'
                                              '    include /usr/share/unifi-core/http/proxy.conf;\n'
                                              '    alias /usr/share/hiddify-unifi-panel/cache-loader.js;\n'
                                              '    default_type application/javascript;\n'
                                              '    expires off;\n'
                                              '    add_header Cache-Control "no-store" always;\n'
                                              '}\n'
                                              '# HIDDIFY-UI-END\n',
                                              384),
 'data/hiddify-native/native-ui/settings.js': ('/* HIDDIFY-NATIVE-ADAPTER '
                                               '*/(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[713],{790004(e,t,i){"use '
                                               'strict";\n'
                                               'i.d(t,{A:()=>Panel});\n'
                                               'const '
                                               'React=i(902503),Button=i(896348).A,Input=i(215216).A;function '
                                               'Panel(){return "HIDDIFY-035-FIXTURE";}\n'
                                               '},800001(e,t,i){\n'
                                               'const bb={lazy:loader=>loader},cc=i,lay=()=>null,ac={};\n'
                                               'let abc;abc=(0,bb.lazy)(()=>cc.e(1).then(cc.bind(cc,8)));\n'
                                               'const '
                                               'routes=[{id:"[site]/settings/vpn/client",routerPath:":site/settings/vpn/client",bracketPath:"[site]/settings/vpn/client",page:abc,layouts:[lay],ancestorConfigs:[ac]},{id:"[site]/settings/vpn/hiddify",routerPath:":site/settings/vpn/hiddify",bracketPath:"[site]/settings/vpn/hiddify",page:(0,bb.lazy)(()=>Promise.all([cc.e(1).then(cc.bind(cc,8)),...[1].map(x=>rr.e(x))]).then(()=>({default:rr(790004).A}))),layouts:[lay],ancestorConfigs:[ac]}];\n'
                                               'const '
                                               'rr=i,tt=t,ee=()=>routes;rr.r(tt),rr.d(tt,{default:ee});\n'
                                               '}}]);\n',
                                               384),
 'data/hiddify-native/native-ui/ui-build.json': ('{"assets": {"portal-index.html": '
                                                 '"f61a279be1edf98136d2b0ff68b79bb602ed262738408a88030244f6f216146f", '
                                                 '"settings.js": '
                                                 '"8b520b57dfad5c556f370327e6a8596c1cff4f80eef37e3215bdc0d9e1eb50b5", '
                                                 '"vpn-layout.js": '
                                                 '"9b41ce28a1da2896c12d6ae42c87b93c3de68431cd3f5b3ebe2123af2186f83e"}, '
                                                 '"context": {"entry": "react/js/swai.fixture.js", "sha256": '
                                                 '"8c4b4580936ffeea42c07d4263acf91f561ed8bbe7a9b33fcef781c82e829087"}, '
                                                 '"loader_sha256": '
                                                 '"3416fb17b7685de35f13123bda55316ceafc7c0956e104a823a4155fb25b1188", '
                                                 '"manifest_sha256": '
                                                 '"348f87cda80ec861350be7ab902d33276c86d46905ca024747a6e34736cdded0", '
                                                 '"module_sha256": '
                                                 '"b8ec774812dbff2a62eb67cf7449a0125d088f14787623957ff6fd1160456af2", '
                                                 '"owner": "hiddify-unifi-native-ui", "route_sha256": '
                                                 '"47af91590504c7ecd6b5a919d15e5060033f8eee82c4ecab25bfdeed5b242f5d", '
                                                 '"schema": 1}\n',
                                                 384),
 'data/hiddify-native/native-ui/vpn-layout.js': ('/* HIDDIFY-NATIVE-ADAPTER '
                                                 '*/(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[714],{800002(e,t,i){\n'
                                                 'const '
                                                 'x={jsx:(component,props)=>({component,props})},y={A:"card"},p={sA:"translation"};\n'
                                                 'const cards=[(0,x.jsx)(y.A,{title:"Hiddify '
                                                 'Client",description:"Hiddify subscriptions and '
                                                 'connections.",to:"[site]/settings/vpn/hiddify"}),(0,x.jsx)(y.A,{title:(0,x.jsx)(p.sA,{id:"COMMON_SITE_TO_SITE_VPN"})})];\n'
                                                 'const tabs=["server","client","siteToSite","hiddify"];\n'
                                                 'const '
                                                 'paths={siteToSite:"[site]/settings/vpn/site-to-site",hiddify:"[site]/settings/vpn/hiddify"};\n'
                                                 'i.d(t,{default:()=>({cards,tabs,paths})});\n'
                                                 '}}]);\n',
                                                 384),
 'data/hiddify-native/ui/native-panel.js': ('"use strict";\n'
                                            'i.d(t,{A:()=>Panel});\n'
                                            'const '
                                            'React=i(602086),Button=i(997872).A,Input=i(206725).A;function '
                                            'Panel(){return "HIDDIFY-035-FIXTURE";}\n',
                                            384),
 'data/hiddify-native/ui/native-panel.json': ('{"name": "iskyneon/hiddify-unifi", "schema": 1, "sha256": '
                                              '"b8ec774812dbff2a62eb67cf7449a0125d088f14787623957ff6fd1160456af2"}\n',
                                              384),
 'data/unifi-core/config/http/shared-runnable-network.conf': ('# Untouched vendor route\n'
                                                              'location /foreign { return 204; }\n'
                                                              '\n'
                                                              '# HIDDIFY-NATIVE-BEGIN\n'
                                                              '# Separate from AWG-NATIVE-BEGIN; never '
                                                              "modify AWG's nginx or JS blocks.\n"
                                                              'location /proxy/network/hiddify-native/api/ '
                                                              '{\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/security.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/auth.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/proxy.conf;\n'
                                                              '    client_max_body_size 8k;\n'
                                                              '    proxy_read_timeout 180s;\n'
                                                              '    proxy_pass '
                                                              'http://unix:/run/hiddify-unifi-panel/admin.sock:/;\n'
                                                              '}\n'
                                                              'location = /proxy/network/hiddify-native/ui '
                                                              '{\n'
                                                              '    return 404;\n'
                                                              '}\n'
                                                              'location ^~ /proxy/network/hiddify-native/ui/ '
                                                              '{\n'
                                                              '    return 404;\n'
                                                              '}\n'
                                                              '# HIDDIFY-NATIVE-END\n'
                                                              '\n'
                                                              '# HIDDIFY-UI-BEGIN\n'
                                                              'location = '
                                                              '/app-assets/network/react/js/settings.fixture.js '
                                                              '{\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/cors.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/security.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/auth.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/proxy.conf;\n'
                                                              '    alias '
                                                              '/usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings.fixture.js;\n'
                                                              '    default_type application/javascript;\n'
                                                              '    expires off;\n'
                                                              '    add_header Cache-Control "no-store" '
                                                              'always;\n'
                                                              '}\n'
                                                              'location = '
                                                              '/app-assets/network/react/js/settings-vpn-layout.fixture.js '
                                                              '{\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/cors.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/security.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/auth.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/proxy.conf;\n'
                                                              '    alias '
                                                              '/usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings-vpn-layout.fixture.js;\n'
                                                              '    default_type application/javascript;\n'
                                                              '    expires off;\n'
                                                              '    add_header Cache-Control "no-store" '
                                                              'always;\n'
                                                              '}\n'
                                                              'location = '
                                                              '/proxy/network/hiddify-native/cache-loader.js '
                                                              '{\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/cors.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/security.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/auth.conf;\n'
                                                              '    include '
                                                              '/usr/share/unifi-core/http/proxy.conf;\n'
                                                              '    alias '
                                                              '/usr/share/hiddify-unifi-panel/cache-loader.js;\n'
                                                              '    default_type application/javascript;\n'
                                                              '    expires off;\n'
                                                              '    add_header Cache-Control "no-store" '
                                                              'always;\n'
                                                              '}\n'
                                                              '# HIDDIFY-UI-END\n',
                                                              420),
 'usr/lib/unifi/webapps/ROOT/app-unifi/manifest.json': ('{"uiIndex": "react/js/swai.fixture.js", "prefetch": '
                                                        '["react/js/settings.fixture.js", '
                                                        '"react/js/settings-vpn-layout.fixture.js", '
                                                        '"react/js/settings-vpn-client.fixture.js"]}\n',
                                                        420),
 'usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings-vpn-client.fixture.js': ('(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[715],{800003(e,t,i){\n'
                                                                                  'const '
                                                                                  'n={jsx:(component,props)=>({component,props})},l={sA:"translation"},row={original:{protocol:"wireguard"}};\n'
                                                                                  'const '
                                                                                  'render=e=>({children:(0,n.jsx)(l.sA,{id:e.original.protocol||"COMMON_FALLBACK"})});\n'
                                                                                  'i.d(t,{default:()=>render(row)});\n'
                                                                                  '}}]);\n',
                                                                                  420),
 'usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings-vpn-layout.fixture.js': ('/* HIDDIFY-NATIVE-ADAPTER '
                                                                                  '*/(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[714],{800002(e,t,i){\n'
                                                                                  'const '
                                                                                  'x={jsx:(component,props)=>({component,props})},y={A:"card"},p={sA:"translation"};\n'
                                                                                  'const '
                                                                                  'cards=[(0,x.jsx)(y.A,{title:"Hiddify '
                                                                                  'Client",description:"Hiddify '
                                                                                  'subscriptions and '
                                                                                  'connections.",to:"[site]/settings/vpn/hiddify"}),(0,x.jsx)(y.A,{title:(0,x.jsx)(p.sA,{id:"COMMON_SITE_TO_SITE_VPN"})})];\n'
                                                                                  'const '
                                                                                  'tabs=["server","client","siteToSite","hiddify"];\n'
                                                                                  'const '
                                                                                  'paths={siteToSite:"[site]/settings/vpn/site-to-site",hiddify:"[site]/settings/vpn/hiddify"};\n'
                                                                                  'i.d(t,{default:()=>({cards,tabs,paths})});\n'
                                                                                  '}}]);\n',
                                                                                  420),
 'usr/lib/unifi/webapps/ROOT/app-unifi/react/js/settings.fixture.js': ('/* HIDDIFY-NATIVE-ADAPTER '
                                                                       '*/(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[713],{790004(e,t,i){"use '
                                                                       'strict";\n'
                                                                       'i.d(t,{A:()=>Panel});\n'
                                                                       'const '
                                                                       'React=i(902503),Button=i(896348).A,Input=i(215216).A;function '
                                                                       'Panel(){return '
                                                                       '"HIDDIFY-035-FIXTURE";}\n'
                                                                       '},800001(e,t,i){\n'
                                                                       'const '
                                                                       'bb={lazy:loader=>loader},cc=i,lay=()=>null,ac={};\n'
                                                                       'let '
                                                                       'abc;abc=(0,bb.lazy)(()=>cc.e(1).then(cc.bind(cc,8)));\n'
                                                                       'const '
                                                                       'routes=[{id:"[site]/settings/vpn/client",routerPath:":site/settings/vpn/client",bracketPath:"[site]/settings/vpn/client",page:abc,layouts:[lay],ancestorConfigs:[ac]},{id:"[site]/settings/vpn/hiddify",routerPath:":site/settings/vpn/hiddify",bracketPath:"[site]/settings/vpn/hiddify",page:(0,bb.lazy)(()=>Promise.all([cc.e(1).then(cc.bind(cc,8)),...[1].map(x=>rr.e(x))]).then(()=>({default:rr(790004).A}))),layouts:[lay],ancestorConfigs:[ac]}];\n'
                                                                       'const '
                                                                       'rr=i,tt=t,ee=()=>routes;rr.r(tt),rr.d(tt,{default:ee});\n'
                                                                       '}}]);\n',
                                                                       420),
 'usr/lib/unifi/webapps/ROOT/app-unifi/react/js/swai.fixture.js': ('(self.webpackChunkunifi=self.webpackChunkunifi||[]).push([[1],{902503(e,t,i){i.d(t,{});/* '
                                                                   'exports= '
                                                                   '*/},828193(e,t,i){i.d(t,{wA:()=>null,d4:()=>null});/* '
                                                                   'react.element '
                                                                   '*/},896348(e,t,i){i.d(t,{A:()=>null});/* '
                                                                   'stateIcon variant '
                                                                   '*/},215216(e,t,i){i.d(t,{A:()=>null});/* '
                                                                   'arrowSize onChange placeholder '
                                                                   '*/},561928(e,t,i){i.d(t,{A:()=>null});/* '
                                                                   '.Link themeName '
                                                                   '*/},974983(e,t,i){i.d(t,{Sk:()=>null,VS:()=>null,ux:()=>null,wR:()=>null});/* '
                                                                   'idField: remove_references=true '
                                                                   '*/},47674(e,t,i){i.d(t,{Zl:()=>null});/* '
                                                                   'vpn '
                                                                   '*/},9794(e,t,i){i.d(t,{EO:()=>null});/* '
                                                                   'trafficroutes '
                                                                   '*/},949340(e,t,i){i.d(t,{iE:()=>null});/* '
                                                                   'target_devices network_id '
                                                                   '*/},458001(e,t,i){i.d(t,{rR:()=>null,hS:()=>null,dY:()=>null});/* '
                                                                   'VPN_CLIENT="vpn-client" FILE="file" '
                                                                   '*/},386856(e,t,i){i.d(t,{EF:()=>null});/* '
                                                                   'WIREGUARD_CLIENT '
                                                                   '*/},834967(e,t,i){i.d(t,{A:()=>null,N:()=>null});/* '
                                                                   'URLSearchParams useCallback split("/") '
                                                                   '*/},541992(e,t,i){i.d(t,{u:()=>null});/* '
                                                                   'useContext '
                                                                   '*/},252914(e,t,i){i.d(t,{Ay:()=>null});/* '
                                                                   'desktop-color-ublue-06-dark '
                                                                   '*/},526393(e,t,i){i.d(t,{kc:()=>null});/* '
                                                                   'desktop-spacing-base-02 '
                                                                   '*/},793876(e,t,i){i.d(t,{A:()=>null});/* '
                                                                   'speedTestData animationBuffer '
                                                                   '*/},297933(e,t,i){i.d(t,{A:()=>null});/* '
                                                                   'Icon: desktop-color-aqua-06- '
                                                                   '*/},556222(e,t,i){i.d(t,{A:()=>null});/* '
                                                                   'Icon: desktop-color-purple-06- '
                                                                   '*/},378929(e,t,i){i.d(t,{b_:()=>null});/* '
                                                                   'hsla */},368340(e,t,i){i.d(t,{});/* '
                                                                   'createElement= useState= useContext= '
                                                                   '*/},186815(e,t,i){i.d(t,{A2:()=>null,gI:()=>null,RR:()=>null});/* '
                                                                   'networkconf "_id" '
                                                                   '*/},135502(e,t,i){i.d(t,{A:()=>null});/* '
                                                                   'SETTINGS_VPN_CLIENT_LIMIT_REACHED '
                                                                   'values:{max:8} F<8 */}}]);\n',
                                                                   420),
 'usr/share/hiddify-unifi-panel/cache-loader.js': ('/* Hiddify native interface cache versions */\n'
                                                   '(()=>{const '
                                                   'versions={"/app-assets/network/react/js/settings.fixture.js": '
                                                   '"8b520b57dfad5c55", '
                                                   '"/app-assets/network/react/js/settings-vpn-layout.fixture.js": '
                                                   '"9b41ce28a1da2896"};const versioned=value=>{try{const '
                                                   'url=new '
                                                   "URL(value,document.baseURI);if(url.origin===location.origin&&versions[url.pathname]){url.searchParams.set('hiddify',versions[url.pathname]);return "
                                                   'url.href;}}catch(_){}return value;};const '
                                                   "descriptor=Object.getOwnPropertyDescriptor(HTMLScriptElement.prototype,'src');if(descriptor?.set&&descriptor.configurable){Object.defineProperty(HTMLScriptElement.prototype,'src',{...descriptor,set(value){descriptor.set.call(this,versioned(value));}});}const "
                                                   'setAttribute=HTMLScriptElement.prototype.setAttribute;HTMLScriptElement.prototype.setAttribute=function(name,value){return '
                                                   "setAttribute.call(this,name,String(name).toLowerCase()==='src'?versioned(value):value);};})();\n",
                                                   420),
 'usr/share/unifi-core/app/node_modules/@ubnt/unifi-portal/dist/local/index.html': ('<!doctype '
                                                                                    'html><html><head><script '
                                                                                    'src="/proxy/network/hiddify-native/cache-loader.js" '
                                                                                    'data-hiddify-native="cache"></script><title>Synthetic '
                                                                                    'UniFi fixture</title>\n'
                                                                                    '<script>window.UNIFI_OS_MANIFEST '
                                                                                    '= '
                                                                                    '{"model":{"id":"fixture","shortName":"UDM '
                                                                                    'Pro","longName":"Synthetic '
                                                                                    'UDM '
                                                                                    'Pro"},"images":[{"size":128,"url":"/assets/images/1.png?fixture"}]}</script>\n'
                                                                                    '</head><body '
                                                                                    'id="portal-root"></body></html>\n',
                                                                                    420)}


class HiddifyHandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.fs = Path(self.temp.name)
        self.awg = self.fs / "data/awg-native"
        self.hiddify = self.fs / HID_ROOT
        self.owned = self.fs / HID_OWNED
        self.nginx = self.fs / NGINX
        self.loader = self.fs / HID_LOADER
        self.package = self.fs / "package"
        self.package.mkdir()
        for name in ("panel-module.js", "settings-panel.js", "statistics-panel.js",
                     "route.conf", "cache-loader.js"):
            shutil.copy2(PACKAGE / name, self.package / name)
        for name, (content, mode) in HIDDIFY_SNAPSHOT.items():
            self.write(name, content, mode)
        for path in (self.hiddify, self.owned, self.owned / "backup", self.hiddify / "ui"):
            path.chmod(0o700)
        self.calls = []

    def write(self, name, text, mode=0o644):
        path = self.fs / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        path.chmod(mode)
        return path

    def snapshot(self):
        result = {}
        for path in sorted(self.fs.rglob("*")):
            relative = path.relative_to(self.fs).as_posix()
            if path.is_symlink():
                result[relative] = ("symlink", str(path.readlink()))
            elif path.is_file():
                result[relative] = ("file", path.read_bytes(), path.stat().st_mode & 0o777)
            elif path.is_dir():
                result[relative] = ("directory", path.stat().st_mode & 0o777)
        return result

    def prepare(self, check_only=False):
        return prepare_install.prepare(self.package, self.awg, check_only=check_only,
                                       filesystem=self.fs, versions=VERSIONS)

    def publish(self, runner=None):
        # These are the package copies between prepare_install and maintain in
        # the real installer. Source composition and publication are unmocked.
        shutil.copy2(self.package / "cache-loader.js", self.awg / "cache-loader.js")
        shutil.copy2(self.package / "route.conf", self.awg / "route.conf.template")

        def successful_run(argv, **kwargs):
            self.calls.append(tuple(argv))
            self.assertIn(tuple(argv), (("nginx", "-t"), ("systemctl", "reload", "nginx")))
            return SimpleNamespace(returncode=0)

        with patch.object(maintain, "check_system", return_value=VERSIONS), \
             patch.object(maintain.subprocess, "run", side_effect=runner or successful_run):
            return maintain.maintain(self.awg, self.nginx, filesystem=self.fs)

    def assert_joint_ui(self):
        settings = (self.fs / SETTINGS).read_text()
        layout = (self.fs / LAYOUT).read_text()
        for name, module in (("amnezia", "790001"), ("hiddify", "790004")):
            self.assertEqual(settings.count('id:"[site]/settings/vpn/' + name + '"'), 1)
            self.assertEqual(settings.count(module + "(e,t,i){"), 1)
        for title in ("AmneziaWG Client", "Hiddify Client"):
            self.assertEqual(layout.count('title:"' + title + '"'), 1)
        self.assertIn("HIDDIFY-035-FIXTURE", settings)
        self.assertNotIn("/* HIDDIFY-NATIVE-ADAPTER */", settings + layout)
        portal = (self.fs / PORTAL).read_text()
        self.assertEqual(portal.count(CACHE_SCRIPT), 1)
        self.assertNotIn(HID_SCRIPT, portal)
        nginx = self.nginx.read_text()
        self.assertEqual(nginx.count("# AWG-NATIVE-BEGIN"), 1)
        self.assertNotIn("# HIDDIFY-UI-BEGIN", nginx)
        # Preserve the API block byte-for-byte, including its authentication
        # and socket destination. It is not part of the compositor handoff.
        api = re.search(r"# HIDDIFY-NATIVE-BEGIN\n.*?# HIDDIFY-NATIVE-END\n",
                        STOCK[NGINX], re.S).group(0)
        self.assertEqual(nginx.count(api), 1)
        locations = re.findall(r"location\s+(?:=\s+|\^~\s+)?([^\s{]+)\s*\{", nginx)
        self.assertEqual(len(locations), len(set(locations)), "Duplicate nginx locations")
        for asset in (SETTINGS, LAYOUT, CLIENT):
            url = "/app-assets/network/react/js/" + Path(asset).name
            self.assertEqual(locations.count(url), 1)
        self.assertEqual(locations.count("/awg-native-cache.js"), 1)
        self.assertNotIn("/proxy/network/hiddify-native/cache-loader.js", locations)
        self.assertFalse(self.loader.exists())
        for source, target in (("settings.js", SETTINGS), ("vpn-layout.js", LAYOUT),
                               ("vpn-client.js", CLIENT), ("portal-index.html", PORTAL)):
            self.assertEqual((self.awg / "backup" / source).read_text(), STOCK[target])

    def assert_rejected_without_changes(self):
        before = self.snapshot()
        for check_only in (True, False):
            with self.subTest(check_only=check_only), self.assertRaises((ValueError, OSError)):
                self.prepare(check_only=check_only)
            self.assertEqual(self.snapshot(), before, "Rejected handoff changed the filesystem")
        self.assertFalse(self.awg.exists())

    def test_exact_hiddify_first_install_publishes_one_shared_compositor(self):
        self.assertIn("/* HIDDIFY-NATIVE-ADAPTER */", (self.fs / SETTINGS).read_text())
        self.assertNotIn("/vpn/amnezia", (self.fs / SETTINGS).read_text())
        self.assertTrue(self.loader.is_file())
        self.assertFalse(self.awg.exists())
        before = self.snapshot()
        self.assertIsNotNone(hiddify_handoff.inspect(filesystem=self.fs))
        self.prepare(check_only=True)
        self.assertEqual(self.snapshot(), before, "Read-only compatibility check changed files")
        staged = (self.hiddify / "ui/native-panel.js").read_bytes()
        self.prepare()
        # prepare may save a private transfer plan, but vendor assets and nginx
        # must stay on the working Hiddify interface until actual publication.
        for asset in (SETTINGS, LAYOUT, CLIENT, PORTAL, NGINX, HID_LOADER):
            self.assertEqual((self.fs / asset).read_text(), HIDDIFY_SNAPSHOT[asset][0])
        self.publish()
        self.assert_joint_ui()
        self.assertEqual((self.hiddify / "ui/native-panel.js").read_bytes(), staged)
        self.assertIn(("nginx", "-t"), self.calls)
        self.assertIn(("systemctl", "reload", "nginx"), self.calls)

    def test_existing_shared_awg_upgrade_remains_supported(self):
        # Old AWG-first installations already have the Hiddify extension but
        # no independent Hiddify owner of the vendor files.
        shutil.rmtree(self.owned)
        self.loader.unlink()
        for path, content in STOCK.items():
            self.write(path, content)
        self.assertIsNone(hiddify_handoff.inspect(filesystem=self.fs))
        self.prepare()
        self.publish()
        self.assert_joint_ui()
        originals = {path.name: path.read_bytes() for path in (self.awg / "backup").iterdir()}
        panel = self.package / "panel-module.js"
        panel.write_text(panel.read_text() + "\n// AWG-UPGRADE-FIXTURE\n")
        self.prepare()
        self.publish()
        self.assert_joint_ui()
        self.assertIn("AWG-UPGRADE-FIXTURE", (self.fs / SETTINGS).read_text())
        self.assertEqual({path.name: path.read_bytes() for path in (self.awg / "backup").iterdir()}, originals)

    def test_corrupted_ownership_record_rejected_before_mutation(self):
        path = self.owned / "ui-build.json"
        record = json.loads(path.read_text())
        record["owner"] = "foreign-owner"
        path.write_text(json.dumps(record))
        self.assert_rejected_without_changes()

    def test_corrupt_backup_rejected_before_mutation(self):
        (self.owned / "backup/settings.js").write_text("unknown original")
        self.assert_rejected_without_changes()

    def test_modified_live_asset_rejected_before_mutation(self):
        path = self.fs / SETTINGS
        path.write_text(path.read_text() + "\n/* foreign modification */")
        self.assert_rejected_without_changes()

    def test_unknown_file_in_owned_directory_is_preserved(self):
        (self.owned / "administrator.txt").write_text("do not delete")
        self.assert_rejected_without_changes()

    def test_symlinked_backup_rejected_before_mutation(self):
        path = self.owned / "backup/settings.js"
        other = self.fs / "other-settings.js"
        path.rename(other)
        path.symlink_to(other)
        self.assert_rejected_without_changes()

    def test_symlinked_owner_directory_rejected_before_mutation(self):
        other = self.hiddify / "other-native-ui"
        self.owned.rename(other)
        self.owned.symlink_to(other, target_is_directory=True)
        self.assert_rejected_without_changes()

    def test_corrupt_staged_module_rejected_before_mutation(self):
        path = self.hiddify / "ui/native-panel.js"
        path.write_text(path.read_text() + "\n/* source changed after staging */")
        self.assert_rejected_without_changes()

    def test_changed_active_runtime_rejected_before_mutation(self):
        path = self.fs / BASE / "swai.fixture.js"
        path.write_text(path.read_text() + "\n/* different Network build */")
        self.assert_rejected_without_changes()

    def assert_failed_publication_restores_hiddify(self, failure):
        before = {name: ((self.fs / name).read_bytes(), (self.fs / name).stat().st_mode & 0o777)
                  for name in HIDDIFY_SNAPSHOT}
        self.prepare()
        observed_joint = []

        def runner(argv, **kwargs):
            self.calls.append(tuple(argv))
            if tuple(argv) == ("nginx", "-t"):
                observed_joint.append('id:"[site]/settings/vpn/amnezia"' in (self.fs / SETTINGS).read_text())
                return SimpleNamespace(returncode=1 if failure == "validation" else 0)
            if tuple(argv) == ("systemctl", "reload", "nginx"):
                if failure == "reload" and self.calls.count(tuple(argv)) == 1:
                    raise subprocess.CalledProcessError(1, argv)
                return SimpleNamespace(returncode=0)
            self.fail("Unexpected system call: " + repr(argv))

        with self.assertRaises((ValueError, OSError, subprocess.CalledProcessError)):
            self.publish(runner)
        self.assertIn(True, observed_joint, "Failure must occur after joint assets were written")
        for name, value in before.items():
            path = self.fs / name
            self.assertTrue(path.is_file() and not path.is_symlink(), name)
            self.assertEqual((path.read_bytes(), path.stat().st_mode & 0o777), value, name)
        self.assertNotIn("# AWG-NATIVE-BEGIN", self.nginx.read_text())
        self.assertIn("# HIDDIFY-UI-BEGIN", self.nginx.read_text())
        self.assertIn(HID_SCRIPT, (self.fs / PORTAL).read_text())

    def test_nginx_validation_failure_restores_exact_pre_handoff_files(self):
        self.assert_failed_publication_restores_hiddify("validation")

    def test_nginx_reload_failure_restores_exact_pre_handoff_files(self):
        self.assert_failed_publication_restores_hiddify("reload")

    def test_late_install_failure_restores_hiddify_and_retains_new_awg_data_privately(self):
        before = {name: ((self.fs / name).read_bytes(), (self.fs / name).stat().st_mode & 0o777)
                  for name in HIDDIFY_SNAPSHOT}
        backup = self.fs / "installer-rollback"
        backup.mkdir(mode=0o700)
        self.assertTrue(install_handoff.begin(backup, filesystem=self.fs))
        self.prepare()
        self.publish()
        self.assert_joint_ui()
        for name in install_handoff.UNITS:
            self.write("etc/systemd/system/" + name, "[Unit]\nDescription=AWG test fixture\n")
        added = self.awg / "connections/1"
        added.mkdir(parents=True)
        (added / "meta.json").write_text('{"name":"Entered during installation"}\n')
        (added / "active.conf").write_text("new AWG configuration fixture\n")
        calls = []

        def runner(argv, **kwargs):
            calls.append(tuple(argv))
            if argv[:3] == ["systemctl", "is-active", "--quiet"]:
                return SimpleNamespace(returncode=3)
            if argv == ["nginx", "-t"]:
                self.assertEqual(self.nginx.read_bytes(), before[NGINX][0])
                self.assertIn(HID_SCRIPT, (self.fs / PORTAL).read_text())
            return SimpleNamespace(returncode=0)

        install_handoff.rollback(backup, filesystem=self.fs, run=runner)
        self.assertEqual(calls[0][:3], ("systemctl", "disable", "--now"))
        self.assertEqual(calls[1][:3], ("systemctl", "is-active", "--quiet"))
        self.assertEqual(calls[-1], ("systemctl", "daemon-reload"))
        self.assertFalse(self.awg.exists())
        for name in install_handoff.UNITS:
            self.assertFalse((self.fs / "etc/systemd/system" / name).exists())
            self.assertTrue((backup / "failed-units" / name).is_file())
        saved = backup / "failed-awg/connections/1"
        self.assertEqual((saved / "active.conf").read_text(), "new AWG configuration fixture\n")
        self.assertEqual(json.loads((saved / "meta.json").read_text()),
                         {"name": "Entered during installation"})
        self.assertEqual(backup.stat().st_mode & 0o777, 0o700)
        self.assertEqual((backup / "state.json").stat().st_mode & 0o777, 0o600)
        for name, value in before.items():
            path = self.fs / name
            self.assertEqual((path.read_bytes(), path.stat().st_mode & 0o777), value, name)

    def test_existing_awg_manifest_skips_installer_handoff_snapshot(self):
        self.awg.mkdir(parents=True)
        (self.awg / "manifest.json").write_text("[]\n")
        destination = self.fs / "unused-install-snapshot"
        destination.mkdir(mode=0o700)
        before = self.snapshot()
        self.assertFalse(install_handoff.begin(destination, filesystem=self.fs))
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
