#!/usr/bin/env python3
"""
Validate tất cả Python files trong sgc_core
"""
import os
import re
import sys

MODELS_DIR = '/home/sgc/odoo-19-docker-compose/custom_addons/sgc_core/models'

print("=" * 70)
print("🔍 VALIDATE SGC_CORE PYTHON FILES")
print("=" * 70)

errors = []

# Check tất cả files .py
for filename in os.listdir(MODELS_DIR):
    if not filename.endswith('.py'):
        continue
    
    filepath = os.path.join(MODELS_DIR, filename)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        lines = content.split('\n')
    
    # Check 1: @api.depends() rỗng hoặc None
    if re.search(r'@api\.depends\(\s*\)', content):
        errors.append(f"❌ {filename}: @api.depends() rỗng")
    
    # Check 2: related trỏ đến Many2many
    for i, line in enumerate(lines, 1):
        if 'related=' in line and '_ids.' in line and 'Many2many' not in line:
            # Check xem field này có phải Many2many không
            errors.append(f"⚠️  {filename}:{i}: Có thể related đến Many2many - {line.strip()[:60]}")
    
    # Check 3: fields.Char() nhưng không có string hoặc compute
    for i, line in enumerate(lines, 1):
        if 'fields.Char(' in line:
            if 'compute=' in line and 'string=' not in line:
                # OK - computed field không cần string
                pass
    
    # Check 4: @api.depends với line break không đúng
    for i, line in enumerate(lines, 1):
        if line.strip().startswith('@api.depends(') and not line.strip().endswith(')'):
            # Multi-line depends, check next lines
            j = i
            found_close = False
            while j < len(lines) and j < i + 20:
                if ')' in lines[j]:
                    found_close = True
                    break
                j += 1
            
            if not found_close:
                errors.append(f"❌ {filename}:{i}: @api.depends( không đóng ngoặc")

if errors:
    print("\n🔴 CÓ VẤN ĐỀ:")
    for error in errors:
        print(f"   {error}")
    print("\n" + "=" * 70)
    sys.exit(1)
else:
    print("\n✅ TẤT CẢ FILES HỢP LỆ!")
    print("=" * 70)
    sys.exit(0)
