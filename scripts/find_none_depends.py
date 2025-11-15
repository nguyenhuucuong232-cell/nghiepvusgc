#!/usr/bin/env python3
"""
Tìm field nào có @api.depends() với None hoặc rỗng
"""
import os
import re

MODELS_DIR = '/home/sgc/odoo-19-docker-compose/custom_addons/sgc_core/models'

print("=" * 80)
print("🔍 TÌM FIELD CÓ @api.depends() VỚI None")
print("=" * 80)

issues = []

for filename in sorted(os.listdir(MODELS_DIR)):
    if not filename.endswith('.py') or filename == '__init__.py':
        continue
    
    filepath = os.path.join(MODELS_DIR, filename)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        lines = content.split('\n')
    
    in_depends = False
    depends_start = 0
    depends_lines = []
    
    for i, line in enumerate(lines, 1):
        # Bắt đầu @api.depends
        if '@api.depends(' in line:
            in_depends = True
            depends_start = i
            depends_lines = [line]
            
            # Check nếu đóng ngoặc luôn trên cùng dòng
            if line.count('(') == line.count(')'):
                # Single line depends
                in_depends = False
                
                # Extract parameters
                match = re.search(r'@api\.depends\((.*?)\)', line)
                if match:
                    params = match.group(1).strip()
                    
                    # Check empty
                    if not params or params == '':
                        issues.append({
                            'file': filename,
                            'line': i,
                            'type': 'EMPTY_DEPENDS',
                            'code': line.strip()
                        })
                    
                    # Check None
                    elif 'None' in params:
                        issues.append({
                            'file': filename,
                            'line': i,
                            'type': 'NONE_IN_DEPENDS',
                            'code': line.strip()
                        })
                    
                    # Check single quotes without content
                    elif re.search(r"['\"][\s]*['\"]", params):
                        issues.append({
                            'file': filename,
                            'line': i,
                            'type': 'EMPTY_STRING',
                            'code': line.strip()
                        })
        
        elif in_depends:
            depends_lines.append(line)
            
            # Check đóng ngoặc
            if ')' in line:
                in_depends = False
                
                # Combine all lines
                full_depends = ' '.join(depends_lines)
                
                # Extract parameters
                match = re.search(r'@api\.depends\((.*?)\)', full_depends, re.DOTALL)
                if match:
                    params = match.group(1).strip()
                    
                    # Remove comments and whitespace
                    params_clean = re.sub(r'#.*', '', params)
                    params_clean = params_clean.strip()
                    
                    # Check empty
                    if not params_clean or params_clean == '':
                        issues.append({
                            'file': filename,
                            'line': depends_start,
                            'type': 'EMPTY_DEPENDS_MULTILINE',
                            'code': '\n'.join(depends_lines)
                        })
                    
                    # Check None
                    elif 'None' in params_clean:
                        issues.append({
                            'file': filename,
                            'line': depends_start,
                            'type': 'NONE_IN_DEPENDS_MULTILINE',
                            'code': '\n'.join(depends_lines)
                        })
    
    # Check for related fields with issues
    for i, line in enumerate(lines, 1):
        if 'related=' in line:
            # Extract related value
            match = re.search(r"related=['\"]([^'\"]*)['\"]", line)
            if match:
                related_path = match.group(1)
                
                # Check empty
                if not related_path or related_path.strip() == '':
                    issues.append({
                        'file': filename,
                        'line': i,
                        'type': 'EMPTY_RELATED',
                        'code': line.strip()
                    })
                
                # Check ends with dot (incomplete path)
                elif related_path.endswith('.'):
                    issues.append({
                        'file': filename,
                        'line': i,
                        'type': 'INCOMPLETE_RELATED',
                        'code': line.strip()
                    })

if issues:
    print(f"\n🔴 TÌM THẤY {len(issues)} VẤN ĐỀ:\n")
    
    for issue in issues:
        print(f"📁 {issue['file']}:{issue['line']}")
        print(f"   ⚠️  {issue['type']}")
        print(f"   📝 {issue['code'][:100]}")
        print()
    
    print("=" * 80)
    print("❌ CẦN SỬA CÁC VẤN ĐỀ TRÊN")
    print("=" * 80)
else:
    print("\n✅ KHÔNG TÌM THẤY VẤN ĐỀ VỚI @api.depends() HOẶC related=")
    print("=" * 80)
    print("\n💡 Nếu vẫn lỗi KeyError: None, có thể do:")
    print("   1. Field inherited từ module khác có vấn đề")
    print("   2. Lỗi trong XML views (xpath không đúng)")
    print("   3. Lỗi trong data files")
    print("\n📝 KIỂM TRA THÊM:")
    print("   - Check views/*.xml cho xpath expressions")
    print("   - Check data/*.xml cho field references")
    print("=" * 80)
