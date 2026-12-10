"""UDR7 regression: a model-specific native VPN limit warning is not an import.

Keep strict validation of React/Button/Input and all other referenced UniFi
components. The independent native VPN API enforces the actual client limit.
"""
import unittest
import ui_adapter
from test_hiddify_handoff import STOCK

ENTRY = "usr/lib/unifi/webapps/ROOT/app-unifi/react/js/swai.fixture.js"


class Udr7NativeLimitTests(unittest.TestCase):
    def index(self):
        return ui_adapter.module_index({"swai.fixture.js": STOCK[ENTRY]})

    def test_known_network_11_1_61_contract(self):
        self.assertIs(ui_adapter.split_bindings(self.index()), ui_adapter.BINDINGS11_1_61)

    def test_native_limit_module_can_be_absent(self):
        modules = self.index()
        self.assertIn(135502, modules)
        del modules[135502]
        self.assertIs(ui_adapter.split_bindings(modules), ui_adapter.BINDINGS11_1_61)

    def test_native_limit_module_markup_can_change(self):
        modules = self.index()
        body, file, loader = modules[135502]
        modules[135502] = (body.replace("values:{max:8}", "values:{max:4}")
                             .replace("F<8", "J<4"), file, loader)
        self.assertIs(ui_adapter.split_bindings(modules), ui_adapter.BINDINGS11_1_61)

    def test_required_react_binding_still_fails_closed(self):
        modules = self.index()
        del modules[902503]
        with self.assertRaisesRegex(ValueError, "Required Network component changed"):
            ui_adapter.split_bindings(modules)


if __name__ == "__main__":
    unittest.main()
