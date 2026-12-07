"""Regression tests: native Hiddify extension shares AWG-managed UniFi patches."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ui_adapter import hiddify_module, inject_modules, patch11, BINDINGS11

MODULE = '"use strict";\ni.d(t,{A:()=>Panel});\nconst React=i(602086),h=React.createElement;function Panel(){}'


class HiddifyExtensionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.ui = self.root / "data/hiddify-native/ui"
        self.ui.mkdir(parents=True)

    def test_absence_does_not_change_awg(self):
        self.assertIsNone(hiddify_module(self.root))

    def test_integrity_gates_are_fail_closed(self):
        panel = self.ui / "native-panel.js"
        meta = self.ui / "native-panel.json"
        panel.write_text(MODULE)
        with self.assertRaises(ValueError):
            hiddify_module(self.root)
        digest = hashlib.sha256(MODULE.encode()).hexdigest()
        meta.write_text(json.dumps({"schema": 1, "name": "iskyneon/hiddify-unifi",
                                    "sha256": digest}))
        self.assertEqual(hiddify_module(self.root), MODULE)
        panel.write_text(MODULE + "\n// changed")
        with self.assertRaisesRegex(ValueError, "integrity"):
            hiddify_module(self.root)
        panel.unlink()
        panel.symlink_to("/etc/passwd")
        with self.assertRaises(ValueError):
            hiddify_module(self.root)

    def test_module_injection_never_overwrites_awg_ids(self):
        text = '.push([[713],{1(a,b,c){}}])'
        patches = inject_modules(text, ["AAA", "BBB", "CCC", "DDD"])
        self.assertIn("790001(e,t,i){AAA}", patches)
        self.assertIn("790004(e,t,i){DDD}", patches)
        with self.assertRaisesRegex(ValueError, "already in use"):
            inject_modules(text + '790004(e,t,i){}',
                           ["AAA", "BBB", "CCC", "DDD"])

    def test_composed_routes_retain_awg_and_add_native_hiddify(self):
        settings = (
            '{id:"[site]/settings/vpn/client",routerPath:":site/settings/vpn/client",'
            'bracketPath:"[site]/settings/vpn/client",page:abc,'
            'layouts:[lay],ancestorConfigs:[ac]}'
            'abc=(0,bb.lazy)(()=>cc.e(1).then(cc.bind(cc,8)));'
            'rr.r(tt),rr.d(tt,{default:ee});'
            '.push([[713],{1(a,b,c){}}])'
        )
        layout = (
            '(0,x.jsx)(y.A,{title:(0,x.jsx)(p.sA,{id:"COMMON_SITE_TO_SITE_VPN"})'
            '["server","client","siteToSite"]'
            'siteToSite:"[site]/settings/vpn/site-to-site"'
        )
        client = (
            'children:(0,n.jsx)(l.sA,{id:e.original.protocol||"COMMON_FALLBACK"})'
        )
        originals = {"settings.js": settings.encode(),
                     "vpn-layout.js": layout.encode(),
                     "vpn-client.js": client.encode()}
        with patch("ui_adapter.adapt_modules11", lambda modules, files: modules), \
             patch("ui_adapter.split_bindings", lambda index: BINDINGS11):
            pure = patch11(originals, ["AAA", "BBB", "CCC"], {})
            combined = patch11(originals, ["AAA", "BBB", "CCC", "DDD"], {})
        self.assertIn("/vpn/amnezia", combined["settings.js"].decode())
        self.assertIn("/vpn/hiddify", combined["settings.js"].decode())
        self.assertIn("790001(e,t,i)", combined["settings.js"].decode())
        self.assertIn("790004(e,t,i)", combined["settings.js"].decode())
        self.assertIn("AmneziaWG Client", combined["vpn-layout.js"].decode())
        self.assertIn("Hiddify Client", combined["vpn-layout.js"].decode())
        self.assertNotIn("Hiddify Client", pure["vpn-layout.js"].decode())
        self.assertEqual(
            combined["vpn-client.js"], pure["vpn-client.js"],
            "Native Hiddify registration must not change existing WG labels"
        )


if __name__ == "__main__":
    unittest.main()
