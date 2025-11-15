#!/usr/bin/env python3
"""
Tìm tất cả Many2one/Many2many/One2many không có comodel_name
"""
import os
import re

MODELS_DIR = '/home/sgc/odoo-19-docker-compose/custom_addons/sgc_core/models'

print("=" * 80)
print("🔍 TÌM RELATIONAL FIELDS KHÔNG CÓ COMODEL_NAME")
print("=" * 80)

issues = []

for filename in sorted(os.listdir(MODELS_DIR)):
    if not filename.endswith('.py') or filename == '__init__.py':
        continue
    
    filepath = os.path.join(MODELS_DIR, filename)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    for i, line in enumerate(lines, 1):
        # Skip comments
        if line.strip().startswith('#'):
            continue
        
        # Check for relational fields
        # Pattern: fields.Many2one( không có string đầu tiên
        # hoặc có related=/compute= mà không có comodel_name
        
        # Case 1: fields.Many2one(related= hoặc compute= TRỰC TIẾP (không có comodel)
        if re.search(r'fields\.(Many2one|Many2many|One2many)\s*\(\s*(related|compute|string)\s*=', line):
            # Check if it's NOT commented
            if not line.strip().startswith('#'):
                # This is suspicious!
                issues.append({
                    'file': filename,
                    'line': i,
                    'type': 'MISSING_COMODEL_DIRECT',
                    'code': line.strip()
                })
        
        # Case 2: fields.Many2one() với param đầu không phải string
        match = re.search(r'fields\.(Many2one|Many2many|One2many)\s*\(\s*([^,\)]+)', line)
        if match and not line.strip().startswith('#'):
            first_param = match.group(2).strip()
            
            # Check if first param is NOT a string
            if not (first_param.startswith("'") or first_param.startswith('"')):
                # Could be keyword arg, which means no comodel_name!
                if '=' in first_param:
                    issues.append({
                        'file': filename,
                        'line': i,
                        'type': 'NO_COMODEL_KEYWORD_ARG',
                        'code': line.strip()
                    })

if issues:
    print(f"\n🔴 TÌM THẤY {len(issues)} FIELD KHẢ NGHI:\n")
    
    for issue in issues:
        print(f"📁 {issue['file']}:{issue['line']}")
        print(f"   ⚠️  {issue['type']}")
        print(f"   📝 {issue['code'][:120]}")
        print()
    
    print("=" * 80)
    print("❌ CẦN KIỂM TRA CÁC FIELD TRÊN")
    print("=" * 80)
else:
    print("\n✅ KHÔNG TÌM THẤY FIELD KHẢ NGHI")
    print("=" * 80)
    print("\n💡 Có thể lỗi từ:")
    print("   1. Field inherited từ base Odoo có vấn đề")
    print("   2. Dynamic comodel_name trong code")
    print("   3. Lỗi trong Odoo core với module dependencies")
