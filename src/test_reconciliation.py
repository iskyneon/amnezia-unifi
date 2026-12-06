import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import service as s

class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        p = patch.object(s, 'ROOT', Path(self.temp.name))
        p.start()
        self.addCleanup(p.stop)
        self.c = s.Connection(None, '2', {})
        self.c.path.mkdir(parents=True)
        (self.c.path / 'client.key').write_text('client-fixture')
        (self.c.path / 'bridge.pub').write_text('bridge-fixture')
        self.profile = {'id':'9','privateKey':'client-fixture','enabled':True,
            'interfaceIPs':['10.254.240.10/32'],'remotePeers':[{'address':'127.0.0.1','port':52002,'publicKey':'bridge-fixture'}]}
    def test_sparse_slot_kept(self):
        self.assertEqual(s.validate_native_binding(self.c,[self.profile]),[self.profile])
        self.assertEqual(s.reserved_slots([self.profile]),{'2'})
    def test_wrong_endpoint_rejected(self):
        self.profile['remotePeers'][0]['port']=52001
        with self.assertRaises(ValueError): s.validate_native_binding(self.c,[self.profile])
    def test_orphan_port_reserved(self):
        self.profile['privateKey']='different'
        self.assertEqual(s.reserved_slots([self.profile]),{'2'})
        with self.assertRaises(ValueError): s.validate_native_binding(self.c,[self.profile])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): s.validate_native_binding(self.c,[self.profile,dict(self.profile)])
    def test_wrong_peer_key_rejected(self):
        self.profile['remotePeers'][0]['publicKey']='different'
        with self.assertRaises(ValueError): s.validate_native_binding(self.c,[self.profile])
    def test_absent_profile_retained(self):
        self.assertEqual(s.validate_native_binding(self.c,[]),[])
