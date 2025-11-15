#!/usr/bin/env python3
"""
Simple XML-RPC installer for the core_sgc module.
Usage:
  ODOO_HOST=localhost ODOO_PORT=10019 ODOO_DB=postgres ODOO_USER=admin ODOO_PASS=admin python3 scripts/install_core_sgc_xmlrpc.py

The script will:
 - authenticate with the provided user
 - refresh module list if core_sgc cannot be found
 - attempt to install core_sgc via button_immediate_install
 - write logs to logs/xmlrpc_install.log

Notes:
 - You need a valid Odoo user (login/password) with rights to install modules.
 - Default host=localhost port=10019 db=postgres (match docker-compose.yml mapping).
"""

import os
import sys
import xmlrpc.client
import time
from datetime import datetime

LOGDIR = os.path.join(os.path.dirname(__file__), '..', 'logs')
os.makedirs(LOGDIR, exist_ok=True)
LOGFILE = os.path.join(LOGDIR, 'xmlrpc_install.log')

HOST = os.environ.get('ODOO_HOST', 'localhost')
PORT = int(os.environ.get('ODOO_PORT', '10019'))
DB = os.environ.get('ODOO_DB', 'postgres')
USER = os.environ.get('ODOO_USER')
PASS = os.environ.get('ODOO_PASS')
MODULE = os.environ.get('MODULE_NAME', 'core_sgc')

URL = f'http://{HOST}:{PORT}'
COMMON = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common")
MODELS = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object")

def log(msg):
    line = f"{datetime.utcnow().isoformat()}Z - {msg}"
    print(line)
    with open(LOGFILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

if not USER or not PASS:
    log('ERROR: ODOO_USER and ODOO_PASS environment variables must be set to a valid Odoo user.')
    log('Example: ODOO_USER=admin ODOO_PASS=admin python3 scripts/install_core_sgc_xmlrpc.py')
    sys.exit(2)

log(f"Connecting to Odoo at {URL} (db={DB}) as {USER}")
try:
    uid = COMMON.authenticate(DB, USER, PASS, {})
except Exception as e:
    log(f"Authentication call failed: {e}")
    sys.exit(3)

if not uid:
    log('Authentication failed: invalid credentials')
    sys.exit(4)

log(f'Authenticated, uid={uid}')

# helper to search module
def find_module(name):
    try:
        res = MODELS.execute_kw(DB, uid, PASS, 'ir.module.module', 'search', [[['name', '=', name]]])
        return res
    except Exception as e:
        log(f'Error searching for module {name}: {e}')
        return []

module_ids = find_module(MODULE)
if not module_ids:
    log(f'Module {MODULE} not found in module list, attempting to update module list...')
    try:
        MODELS.execute_kw(DB, uid, PASS, 'ir.module.module', 'update_list', [])
        time.sleep(2)
    except Exception as e:
        log(f'update_list failed: {e}')

    module_ids = find_module(MODULE)

if not module_ids:
    log(f'ERROR: Module {MODULE} still not found after update_list. Check that the addon is in addons_path and server has been restarted.')
    sys.exit(5)

log(f'Found module {MODULE} with ids={module_ids}. Attempting install...')
try:
    MODELS.execute_kw(DB, uid, PASS, 'ir.module.module', 'button_immediate_install', [module_ids])
    log('Install command issued. Waiting up to 120s for module to reach installed state...')
except Exception as e:
    log(f'Install command failed: {e}')
    sys.exit(6)

# Poll module state
for i in range(24):
    time.sleep(5)
    try:
        states = MODELS.execute_kw(DB, uid, PASS, 'ir.module.module', 'read', [module_ids, ['state']])
        state = states[0].get('state') if states else None
        log(f'Poll {i}: state={state}')
        if state == 'installed':
            log('Module installed successfully')
            sys.exit(0)
        if state in ('to upgrade', 'installed', 'uninstalled'):
            # continue polling
            pass
    except Exception as e:
        log(f'Error reading module state: {e}')

log('Timeout waiting for module to become installed. Check server logs for tracebacks.')
sys.exit(7)
