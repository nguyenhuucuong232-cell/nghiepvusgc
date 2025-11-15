#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script cập nhật công ty mặc định thành SGC với đầy đủ thông tin
"""

def update_default_company():
    """Cập nhật công ty mặc định thành SGC"""

    # Import odoo modules
    from odoo import api, SUPERUSER_ID
    from odoo.api import Environment

    # Khởi tạo environment
    registry = api.Environment.manage()
    env = Environment(registry, SUPERUSER_ID, {})

    print("Bat dau cap nhat cong ty mac dinh thanh SGC...")

    # Lấy công ty mặc định
    default_company = env.company
    print(f"Cong ty mac dinh hien tai: {default_company.name} (ID: {default_company.id})")

    # Cập nhật thông tin công ty thành SGC
    default_company.write({
        'name': 'Cong Ty Co Phan Dich Vu Cong Nghe Sai Gon',
        'company_registry': '0312345678',
        'vat': '0312345678',
        'email': 'info@hsevn.com.vn',
        'phone': '0986709307',
        'website': 'https://hsevn.com.vn/',
        'street': '412 Nguyen Thi Minh Khai',
        'street2': 'Tang 14, Toa nha HM Town, P.5, Quan 3',
        'city': 'TP. Ho Chi Minh',
        'country_id': env.ref('base.vn').id,
        'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Ho Chi Minh')], limit=1).id,
        'zip': '700000',
    })

    # Cập nhật partner của công ty
    if default_company.partner_id:
        default_company.partner_id.write({
            'name': 'Cong Ty Co Phan Dich Vu Cong Nghe Sai Gon',
            'email': 'info@hsevn.com.vn',
            'phone': '0986709307',
            'website': 'https://hsevn.com.vn/',
            'street': '412 Nguyen Thi Minh Khai',
            'street2': 'Tang 14, Toa nha HM Town, P.5, Quan 3',
            'city': 'TP. Ho Chi Minh',
            'country_id': env.ref('base.vn').id,
            'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Ho Chi Minh')], limit=1).id,
            'zip': '700000',
        })

    print(f"Da cap nhat cong ty thanh: {default_company.name}")

    # Xóa các phòng ban cũ nếu có
    old_departments = env['hr.department'].search([('company_id', '=', default_company.id)])
    if old_departments:
        print(f"Xoa {len(old_departments)} phong ban cu...")
        old_departments.unlink()

    # Xóa các nhân viên cũ (trừ admin)
    old_employees = env['hr.employee'].search([
        ('company_id', '=', default_company.id),
        ('user_id', '!=', env.ref('base.user_admin').id)
    ])
    if old_employees:
        print(f"Xoa {len(old_employees)} nhan vien cu...")
        old_employees.unlink()

    # Tạo phòng ban cho công ty SGC
    departments_data = [
        {'name': 'Ban Lanh Dao', 'code': 'BLD', 'manager_name': 'Nguyen Huu Duong'},
        {'name': 'Phong Quan Trac (PQT)', 'code': 'PQT', 'manager_name': 'Tran Van Lam'},
        {'name': 'Phong Thi Nghiem - Phan Tich Sinh (PTS)', 'code': 'PTS', 'manager_name': 'Le Thi Hong'},
        {'name': 'Phong Thi Nghiem - Phan Tich Hoa (PTH)', 'code': 'PTH', 'manager_name': 'Pham Van Duc'},
        {'name': 'Phong Tu Van Moi Truong', 'code': 'TVMT', 'manager_name': 'Hoang Thi Lan'},
        {'name': 'Phong Xu Ly Nuoc Thai', 'code': 'XLNT', 'manager_name': 'Do Van Tung'},
        {'name': 'Phong Ke Toan', 'code': 'KT', 'manager_name': 'Vo Thi Kim'},
        {'name': 'Phong Hanh Chinh Nhan Su', 'code': 'HCNS', 'manager_name': 'Ngo Thi Thanh'},
        {'name': 'Phong Kinh Doanh', 'code': 'KD', 'manager_name': 'Bui Van Hai'},
        {'name': 'Phong ISO & Chung Nhan', 'code': 'ISO', 'manager_name': 'Trinh Thi Mai'},
    ]

    created_departments = []
    for dept_data in departments_data:
        department = env['hr.department'].create({
            'name': dept_data['name'],
            'company_id': default_company.id,
            'code': dept_data['code'],
        })
        created_departments.append((department, dept_data))
        print(f"Tao phong ban: {department.name}")

    # Tạo trưởng phòng và nhân viên
    for department, dept_data in created_departments:
        # Tạo trưởng phòng
        manager = env['hr.employee'].create({
            'name': dept_data['manager_name'],
            'company_id': default_company.id,
            'department_id': department.id,
            'job_title': f'Truong {dept_data["name"]}',
            'work_email': f'{dept_data["code"].lower()}@hsevn.com.vn',
            'work_phone': f'028{random_phone()}',
        })

        department.manager_id = manager.id
        print(f"Tao truong phong: {manager.name}")

        # Tạo nhân viên mẫu cho từng phòng
        if dept_data['code'] == 'PQT':
            # Phòng Quan Trắc - 8 nhân viên
            for i in range(1, 9):
                env['hr.employee'].create({
                    'name': f'Nguyen Van Quan Trac SGC {i}',
                    'company_id': default_company.id,
                    'department_id': department.id,
                    'job_title': 'Nhan vien Quan trac',
                    'work_email': f'qt{i}@hsevn.com.vn',
                    'work_phone': f'028{random_phone()}',
                    'parent_id': manager.id,
                })

        elif dept_data['code'] in ['PTS', 'PTH']:
            # Phòng thí nghiệm - 5 nhân viên mỗi phòng
            for i in range(1, 6):
                env['hr.employee'].create({
                    'name': f'Tran Thi Phan Tich {dept_data["code"]} SGC {i}',
                    'company_id': default_company.id,
                    'department_id': department.id,
                    'job_title': f'Nhan vien Phan tich {dept_data["code"]}',
                    'work_email': f'pt{dept_data["code"].lower()}{i}@hsevn.com.vn',
                    'work_phone': f'028{random_phone()}',
                    'parent_id': manager.id,
                })

        elif dept_data['code'] == 'TVMT':
            # Phòng Tư Vấn - 4 nhân viên
            for i in range(1, 5):
                env['hr.employee'].create({
                    'name': f'Ly Van Tu Van {i}',
                    'company_id': default_company.id,
                    'department_id': department.id,
                    'job_title': 'Chuyen vien Tu van Moi truong',
                    'work_email': f'tv{i}@hsevn.com.vn',
                    'work_phone': f'028{random_phone()}',
                    'parent_id': manager.id,
                })

    # Tạo công ty thứ hai (NV) để test
    print("\nTao cong ty thu hai: Nam Viet...")
    company_nv = env['res.company'].create({
        'name': 'CONG TY CP AN TOAN-SUC KHOE-MOI TRUONG NAM VIET',
        'company_registry': '0311234567',
        'vat': '0311234567',
        'email': 'contact@moitruongnamviet.vn',
        'phone': '0982097050',
        'website': 'https://quantracmoitruong.com.vn/',
        'street': '128 Nguyen Thi Xinh',
        'street2': 'P.Thoi An',
        'city': 'TP. Ho Chi Minh',
        'country_id': env.ref('base.vn').id,
        'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Ho Chi Minh')], limit=1).id,
        'zip': '700000',
    })

    # Tạo partner cho công ty NV
    env['res.partner'].create({
        'name': 'CONG TY CP AN TOAN-SUC KHOE-MOI TRUONG NAM VIET',
        'company_id': company_nv.id,
        'is_company': True,
        'type': 'contact',
        'street': '128 Nguyen Thi Xinh',
        'street2': 'P.Thoi An',
        'city': 'TP. Ho Chi Minh',
        'country_id': env.ref('base.vn').id,
        'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Ho Chi Minh')], limit=1).id,
        'zip': '700000',
        'phone': '0982097050',
        'email': 'contact@moitruongnamviet.vn',
        'website': 'https://quantracmoitruong.com.vn/',
    })

    # Tạo phòng ban cơ bản cho NV
    nv_departments = [
        {'name': 'Ban Lanh Dao', 'code': 'BLD', 'manager_name': 'Nguyen Van An'},
        {'name': 'Phong Quan Trac (PQT)', 'code': 'PQT', 'manager_name': 'Tran Thi Linh'},
        {'name': 'Phong Thi Nghiem - Phan Tich Sinh (PTS)', 'code': 'PTS', 'manager_name': 'Le Van Minh'},
        {'name': 'Phong Thi Nghiem - Phan Tich Hoa (PTH)', 'code': 'PTH', 'manager_name': 'Pham Thi Hoa'},
    ]

    for dept_data in nv_departments:
        department = env['hr.department'].create({
            'name': dept_data['name'],
            'company_id': company_nv.id,
            'code': dept_data['code'],
        })

        manager = env['hr.employee'].create({
            'name': dept_data['manager_name'],
            'company_id': company_nv.id,
            'department_id': department.id,
            'job_title': f'Truong {dept_data["name"]}',
            'work_email': f'{dept_data["code"].lower()}@moitruongnamviet.vn',
            'work_phone': f'028{random_phone()}',
        })

        department.manager_id = manager.id

        # Tạo 3 nhân viên cho mỗi phòng
        for i in range(1, 4):
            if dept_data['code'] == 'PQT':
                emp_name = f'Nguyen Van Quan Trac {i}'
                job_title = 'Nhan vien Quan trac'
            elif dept_data['code'] in ['PTS', 'PTH']:
                emp_name = f'Tran Thi Phan Tich {dept_data["code"]} {i}'
                job_title = f'Nhan vien Phan tich {dept_data["code"]}'
            else:
                emp_name = f'Nhan Vien {dept_data["code"]} {i}'
                job_title = f'Nhan vien {dept_data["code"]}'

            env['hr.employee'].create({
                'name': emp_name,
                'company_id': company_nv.id,
                'department_id': department.id,
                'job_title': job_title,
                'work_email': f'{dept_data["code"].lower()}{i}@moitruongnamviet.vn',
                'work_phone': f'028{random_phone()}',
                'parent_id': manager.id,
            })

    # Thống kê kết quả
    total_depts = env['hr.department'].search_count([])
    total_employees = env['hr.employee'].search_count([])

    sgc_depts = env['hr.department'].search([('company_id', '=', default_company.id)])
    sgc_emps = env['hr.employee'].search([('company_id', '=', default_company.id)])

    nv_depts = env['hr.department'].search([('company_id', '=', company_nv.id)])
    nv_emps = env['hr.employee'].search([('company_id', '=', company_nv.id)])

    print("\nHOAN THANH!")
    print(f"Tong so phong ban: {total_depts}")
    print(f"Tong so nhan vien: {total_employees}")
    print(f"\nCong ty SGC: {len(sgc_depts)} phong ban, {len(sgc_emps)} nhan vien")
    print(f"Cong ty NV: {len(nv_depts)} phong ban, {len(nv_emps)} nhan vien")

def random_phone():
    """Tạo số điện thoại ngẫu nhiên"""
    import random
    return str(random.randint(1000000, 9999999))