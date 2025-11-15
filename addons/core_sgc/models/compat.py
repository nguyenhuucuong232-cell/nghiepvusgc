# Compatibility shims to help port legacy module to Odoo 19.
# This file injects small fallbacks for symbols that used to exist in older
# Odoo versions and which the addon expects at import time.

import sys
import types

try:
    import odoo
except Exception:
    odoo = None

# 1) Provide a no-op `api.returns` decorator if missing (older addons may use it).
try:
    if odoo is not None and not hasattr(odoo.api, 'returns'):
        def _returns(ret_type, transform=None):
            def _decorator(func):
                # keep function unchanged; the decorator only affected RPC return handling in old API
                return func
            return _decorator
        # attach to odoo.api
        odoo.api.returns = _returns
except Exception:
    # keep silent; shim best-effort only
    pass

# 2) Ensure `odoo.registry` attribute exists (some legacy code imports registry from odoo)
try:
    if odoo is not None and not hasattr(odoo, 'registry'):
        # registry may be available as a module; try to import and attach
        try:
            from odoo import registry as _registry_mod  # type: ignore
            setattr(odoo, 'registry', _registry_mod)
        except Exception:
            # not critical; leave as-is
            pass
except Exception:
    pass

# 3) Provide a tiny module shim for `odoo.addons.decimal_precision` if code imports it.
# Many older addons do `from odoo.addons import decimal_precision as dp` and call dp.get_precision(name).
if 'odoo.addons.decimal_precision' not in sys.modules:
    try:
        dp_mod = types.ModuleType('odoo.addons.decimal_precision')
        # Provide a get_precision(name) that returns a digits tuple; conservative default (16, 2)
        def get_precision(name_or_field=None):
            # return a tuple (digits, precision) or an object depending on callers; the safest
            # is to return a callable-like object when code expects dp.get_precision(...)(None)
            return lambda record=None: (16, 2)
        dp_mod.get_precision = get_precision
        sys.modules['odoo.addons.decimal_precision'] = dp_mod
    except Exception:
        pass

# End of compat shims
