#!/usr/bin/env python3
"""
Test import từng file Python trong sgc_core để tìm file lỗi
"""
import os
import sys
import importlib.util

MODELS_DIR = '/home/sgc/odoo-19-docker-compose/custom_addons/sgc_core/models'

print("=" * 80)
print("🔍 TEST IMPORT TỪNG FILE")
print("=" * 80)

# Fake odoo module để có thể import
class FakeOdoo:
    class models:
        class Model:
            pass
    class fields:
        @staticmethod
        def Char(*args, **kwargs):
            return None
        @staticmethod
        def Many2one(*args, **kwargs):
            return None
        @staticmethod
        def Many2many(*args, **kwargs):
            return None
        @staticmethod
        def One2many(*args, **kwargs):
            return None
        @staticmethod
        def Integer(*args, **kwargs):
            return None
        @staticmethod
        def Float(*args, **kwargs):
            return None
        @staticmethod
        def Boolean(*args, **kwargs):
            return None
        @staticmethod
        def Text(*args, **kwargs):
            return None
        @staticmethod
        def Html(*args, **kwargs):
            return None
        @staticmethod
        def Date(*args, **kwargs):
            return None
        @staticmethod
        def Datetime(*args, **kwargs):
            return None
        @staticmethod
        def Binary(*args, **kwargs):
            return None
        @staticmethod
        def Selection(*args, **kwargs):
            return None
        @staticmethod
        def Monetary(*args, **kwargs):
            return None
        @staticmethod
        def Json(*args, **kwargs):
            return None
    class api:
        @staticmethod
        def depends(*args):
            def decorator(func):
                # Check if any arg is None or empty
                for arg in args:
                    if arg is None or arg == '':
                        print(f"⚠️  FOUND: @api.depends() với None hoặc rỗng trong {func.__name__}")
                return func
            return decorator
        @staticmethod
        def onchange(*args):
            def decorator(func):
                return func
            return decorator
        @staticmethod
        def model(*args):
            def decorator(func):
                return func
            return decorator
        @staticmethod
        def constrains(*args):
            def decorator(func):
                return func
            return decorator
    class exceptions:
        class ValidationError(Exception):
            pass
    class _:
        pass

sys.modules['odoo'] = FakeOdoo
sys.modules['odoo.models'] = FakeOdoo.models
sys.modules['odoo.fields'] = FakeOdoo.fields
sys.modules['odoo.api'] = FakeOdoo.api
sys.modules['odoo.exceptions'] = FakeOdoo.exceptions

errors = []

for filename in sorted(os.listdir(MODELS_DIR)):
    if not filename.endswith('.py') or filename == '__init__.py':
        continue
    
    filepath = os.path.join(MODELS_DIR, filename)
    
    print(f"📝 {filename}...", end=' ')
    
    try:
        # Try to compile
        with open(filepath, 'r', encoding='utf-8') as f:
            code = f.read()
        
        compile(code, filepath, 'exec')
        print("✅")
        
    except SyntaxError as e:
        print(f"❌ SYNTAX ERROR")
        errors.append({
            'file': filename,
            'error': str(e),
            'line': e.lineno
        })
    except Exception as e:
        print(f"⚠️  {type(e).__name__}")
        errors.append({
            'file': filename,
            'error': str(e),
            'line': None
        })

if errors:
    print("\n" + "=" * 80)
    print(f"🔴 TÌM THẤY {len(errors)} LỖI:")
    print("=" * 80)
    for err in errors:
        print(f"\n📁 {err['file']}")
        if err['line']:
            print(f"   Line: {err['line']}")
        print(f"   Error: {err['error']}")
else:
    print("\n" + "=" * 80)
    print("✅ TẤT CẢ FILES COMPILE OK!")
    print("=" * 80)
    print("\n💡 Lỗi KeyError: None không phải từ syntax Python")
    print("   Có thể từ:")
    print("   1. Field definition với comodel_name động (runtime)")
    print("   2. XML views/data có vấn đề")
    print("   3. __manifest__.py có vấn đề")
