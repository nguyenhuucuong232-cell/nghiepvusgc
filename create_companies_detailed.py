#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tạo 2 công ty với đầy đủ thông tin để test luồng nghiệp vụ SGC
"""

import sys
import os

# Thêm path để import odoo
sys.path.insert(0, '/usr/lib/python3/dist-packages')

def create_companies():
    """Tạo 2 công ty với đầy đủ thông tin và phòng ban"""

    # Import odoo modules
    from odoo import api, SUPERUSER_ID
    from odoo.api import Environment

    # Khởi tạo registry và environment
    from odoo.tools import config
    from odoo.service.db import _create_empty_database
    from odoo.modules.registry import Registry

    # Load registry
    registry = Registry(config['db_name'])

    # Khởi tạo environment với registry
    env = api.Environment(registry.cursor(), SUPERUSER_ID, {})

    print("🚀 Bắt đầu tạo 2 công ty với đầy đủ thông tin...")

    # === CÔNG TY 1: CÔNG TY CP AN TOÀN-SỨC KHỎE-MÔI TRƯỜNG NAM VIỆT (NV) ===
    print("\n📋 Tạo Công ty 1: CÔNG TY CP AN TOÀN-SỨC KHỎE-MÔI TRƯỜNG NAM VIỆT (NV)")

    company_nv = env['res.company'].create({
        'name': 'CÔNG TY CP AN TOÀN-SỨC KHỎE-MÔI TRƯỜNG NAM VIỆT',
        'company_registry': '0311234567',
        'vat': '0311234567',
        'email': 'contact@moitruongnamviet.vn',
        'phone': '0982097050',
        'website': 'https://quantracmoitruong.com.vn/',
        'street': '128 Nguyễn Thị Xinh',
        'street2': 'P.Thới An',
        'city': 'TP. Hồ Chí Minh',
        'country_id': env.ref('base.vn').id,
        'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Hồ Chí Minh')], limit=1).id,
        'zip': '700000',
    })

    # Tạo địa chỉ công ty
    env['res.partner'].create({
        'name': 'CÔNG TY CP AN TOÀN-SỨC KHỎE-MÔI TRƯỜNG NAM VIỆT',
        'company_id': company_nv.id,
        'is_company': True,
        'type': 'contact',
        'street': '128 Nguyễn Thị Xinh',
        'street2': 'P.Thới An',
        'city': 'TP. Hồ Chí Minh',
        'country_id': env.ref('base.vn').id,
        'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Hồ Chí Minh')], limit=1).id,
        'zip': '700000',
        'phone': '0982097050',
        'email': 'contact@moitruongnamviet.vn',
        'website': 'https://quantracmoitruong.com.vn/',
    })

    # Tạo phòng ban cho công ty NV
    departments_nv = [
        {'name': 'Ban Lãnh Đạo', 'code': 'BLD', 'manager_name': 'Nguyễn Văn An'},
        {'name': 'Phòng Quan Trắc (PQT)', 'code': 'PQT', 'manager_name': 'Trần Thị Linh'},
        {'name': 'Phòng Thí Nghiệm - Phân Tích Sinh (PTS)', 'code': 'PTS', 'manager_name': 'Lê Văn Minh'},
        {'name': 'Phòng Thí Nghiệm - Phân Tích Hóa (PTH)', 'code': 'PTH', 'manager_name': 'Phạm Thị Hoa'},
        {'name': 'Phòng Kế Toán', 'code': 'KT', 'manager_name': 'Hoàng Văn Tài'},
        {'name': 'Phòng Hành Chính Nhân Sự', 'code': 'HCNS', 'manager_name': 'Đỗ Thị Mai'},
        {'name': 'Phòng Kinh Doanh', 'code': 'KD', 'manager_name': 'Võ Thị Thanh'},
    ]

    for dept_data in departments_nv:
        department = env['hr.department'].create({
            'name': dept_data['name'],
            'company_id': company_nv.id,
            'code': dept_data['code'],
        })

        # Tạo trưởng phòng
        manager = env['hr.employee'].create({
            'name': dept_data['manager_name'],
            'company_id': company_nv.id,
            'department_id': department.id,
            'job_title': f'Trưởng {dept_data["name"]}',
            'work_email': f'{dept_data["code"].lower()}@moitruongnamviet.vn',
            'work_phone': f'028{fake_phone_number()}',
        })

        department.manager_id = manager.id

        # Tạo nhân viên mẫu cho từng phòng
        if dept_data['code'] == 'PQT':
            # Phòng Quan Trắc - 5 nhân viên
            for i in range(1, 6):
                env['hr.employee'].create({
                    'name': f'Nguyễn Văn Quan Trắc {i}',
                    'company_id': company_nv.id,
                    'department_id': department.id,
                    'job_title': 'Nhân viên Quan Trắc',
                    'work_email': f'qt{i}@moitruongnamviet.vn',
                    'work_phone': f'028{fake_phone_number()}',
                    'parent_id': manager.id,
                })

        elif dept_data['code'] in ['PTS', 'PTH']:
            # Phòng thí nghiệm - 3 nhân viên mỗi phòng
            for i in range(1, 4):
                env['hr.employee'].create({
                    'name': f'Trần Thị Phân Tích {dept_data["code"]} {i}',
                    'company_id': company_nv.id,
                    'department_id': department.id,
                    'job_title': f'Nhân viên Phân Tích {dept_data["code"]}',
                    'work_email': f'pt{dept_data["code"].lower()}{i}@moitruongnamviet.vn',
                    'work_phone': f'028{fake_phone_number()}',
                    'parent_id': manager.id,
                })

    # === CÔNG TY 2: CÔNG TY CP DỊCH VỤ CÔNG NGHỆ SÀI GÒN (SGC) ===
    print("\n📋 Tạo Công ty 2: Công Ty Cổ Phần Dịch Vụ Công Nghệ Sài Gòn (SGC)")

    company_sgc = env['res.company'].create({
        'name': 'Công Ty Cổ Phần Dịch Vụ Công Nghệ Sài Gòn',
        'company_registry': '0312345678',
        'vat': '0312345678',
        'email': 'info@hsevn.com.vn',
        'phone': '0986709307',
        'website': 'https://hsevn.com.vn/',
        'street': '412 Nguyễn Thị Minh Khai',
        'street2': 'Tầng 14, Tòa nhà HM Town, P.5, Quận 3',
        'city': 'TP. Hồ Chí Minh',
        'country_id': env.ref('base.vn').id,
        'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Hồ Chí Minh')], limit=1).id,
        'zip': '700000',
    })

    # Tạo địa chỉ công ty SGC
    env['res.partner'].create({
        'name': 'Công Ty Cổ Phần Dịch Vụ Công Nghệ Sài Gòn',
        'company_id': company_sgc.id,
        'is_company': True,
        'type': 'contact',
        'street': '412 Nguyễn Thị Minh Khai',
        'street2': 'Tầng 14, Tòa nhà HM Town, P.5, Quận 3',
        'city': 'TP. Hồ Chí Minh',
        'country_id': env.ref('base.vn').id,
        'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Hồ Chí Minh')], limit=1).id,
        'zip': '700000',
        'phone': '0986709307',
        'email': 'info@hsevn.com.vn',
        'website': 'https://hsevn.com.vn/',
    })

    # Tạo địa chỉ VPĐD SGC
    env['res.partner'].create({
        'name': 'VPĐD Công Ty Cổ Phần Dịch Vụ Công Nghệ Sài Gòn',
        'company_id': company_sgc.id,
        'parent_id': company_sgc.partner_id.id,
        'type': 'other',
        'street': '65/17 Đường Nguyễn Thị Xinh',
        'street2': 'P.Thới An, Quận 12',
        'city': 'TP. Hồ Chí Minh',
        'country_id': env.ref('base.vn').id,
        'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Hồ Chí Minh')], limit=1).id,
        'zip': '700000',
        'phone': '02812345678',
        'email': 'vpdd@hsevn.com.vn',
    })

    # Tạo địa chỉ VP Hà Nội
    env['res.partner'].create({
        'name': 'VP Hà Nội Công Ty Cổ Phần Dịch Vụ Công Nghệ Sài Gòn',
        'company_id': company_sgc.id,
        'parent_id': company_sgc.partner_id.id,
        'type': 'other',
        'street': '08-DG2, 125 phố Đại Linh',
        'street2': 'P. Trung Văn, Nam Từ Liêm',
        'city': 'Hà Nội',
        'country_id': env.ref('base.vn').id,
        'state_id': env['res.country.state'].search([('country_id', '=', env.ref('base.vn').id), ('name', 'ilike', 'Hà Nội')], limit=1).id,
        'zip': '100000',
        'phone': '02412345678',
        'email': 'hanoi@hsevn.com.vn',
    })

    # Tạo phòng ban cho công ty SGC
    departments_sgc = [
        {'name': 'Ban Lãnh Đạo', 'code': 'BLD', 'manager_name': 'Nguyễn Hữu Dương'},
        {'name': 'Phòng Quan Trắc (PQT)', 'code': 'PQT', 'manager_name': 'Trần Văn Lâm'},
        {'name': 'Phòng Thí Nghiệm - Phân Tích Sinh (PTS)', 'code': 'PTS', 'manager_name': 'Lê Thị Hồng'},
        {'name': 'Phòng Thí Nghiệm - Phân Tích Hóa (PTH)', 'code': 'PTH', 'manager_name': 'Phạm Văn Đức'},
        {'name': 'Phòng Tư Vấn Môi Trường', 'code': 'TVMT', 'manager_name': 'Hoàng Thị Lan'},
        {'name': 'Phòng Xử Lý Nước Thải', 'code': 'XLNT', 'manager_name': 'Đỗ Văn Tùng'},
        {'name': 'Phòng Kế Toán', 'code': 'KT', 'manager_name': 'Võ Thị Kim'},
        {'name': 'Phòng Hành Chính Nhân Sự', 'code': 'HCNS', 'manager_name': 'Ngô Thị Thanh'},
        {'name': 'Phòng Kinh Doanh', 'code': 'KD', 'manager_name': 'Bùi Văn Hải'},
        {'name': 'Phòng ISO & Chứng Nhận', 'code': 'ISO', 'manager_name': 'Trịnh Thị Mai'},
    ]

    for dept_data in departments_sgc:
        department = env['hr.department'].create({
            'name': dept_data['name'],
            'company_id': company_sgc.id,
            'code': dept_data['code'],
        })

        # Tạo trưởng phòng
        manager = env['hr.employee'].create({
            'name': dept_data['manager_name'],
            'company_id': company_sgc.id,
            'department_id': department.id,
            'job_title': f'Trưởng {dept_data["name"]}',
            'work_email': f'{dept_data["code"].lower()}@hsevn.com.vn',
            'work_phone': f'028{fake_phone_number()}',
        })

        department.manager_id = manager.id

        # Tạo nhân viên mẫu cho từng phòng
        if dept_data['code'] == 'PQT':
            # Phòng Quan Trắc - 8 nhân viên
            for i in range(1, 9):
                env['hr.employee'].create({
                    'name': f'Nguyễn Văn Quan Trắc SGC {i}',
                    'company_id': company_sgc.id,
                    'department_id': department.id,
                    'job_title': 'Nhân viên Quan Trắc',
                    'work_email': f'qt{i}@hsevn.com.vn',
                    'work_phone': f'028{fake_phone_number()}',
                    'parent_id': manager.id,
                })

        elif dept_data['code'] in ['PTS', 'PTH']:
            # Phòng thí nghiệm - 5 nhân viên mỗi phòng
            for i in range(1, 6):
                env['hr.employee'].create({
                    'name': f'Trần Thị Phân Tích {dept_data["code"]} SGC {i}',
                    'company_id': company_sgc.id,
                    'department_id': department.id,
                    'job_title': f'Nhân viên Phân Tích {dept_data["code"]}',
                    'work_email': f'pt{dept_data["code"].lower()}{i}@hsevn.com.vn',
                    'work_phone': f'028{fake_phone_number()}',
                    'parent_id': manager.id,
                })

        elif dept_data['code'] == 'TVMT':
            # Phòng Tư Vấn - 4 nhân viên
            for i in range(1, 5):
                env['hr.employee'].create({
                    'name': f'Lý Văn Tư Vấn {i}',
                    'company_id': company_sgc.id,
                    'department_id': department.id,
                    'job_title': 'Chuyên viên Tư Vấn Môi Trường',
                    'work_email': f'tv{i}@hsevn.com.vn',
                    'work_phone': f'028{fake_phone_number()}',
                    'parent_id': manager.id,
                })

    print("\nHOAN THANH!")
    print(f"Da tao 2 cong ty voi day du thong tin:")
    print(f"   1. {company_nv.name} (ID: {company_nv.id})")
    print(f"   2. {company_sgc.name} (ID: {company_sgc.id})")

    # Dem phong ban va nhan vien
    total_depts = env['hr.department'].search_count([('company_id', 'in', [company_nv.id, company_sgc.id])])
    total_employees = env['hr.employee'].search_count([('company_id', 'in', [company_nv.id, company_sgc.id])])

    print(f"Tong so phong ban: {total_depts}")
    print(f"Tong so nhan vien: {total_employees}")

    print("\nChi tiet cong ty NV:")
    nv_depts = env['hr.department'].search([('company_id', '=', company_nv.id)])
    nv_emps = env['hr.employee'].search([('company_id', '=', company_nv.id)])
    print(f"   - Phong ban: {len(nv_depts)}")
    print(f"   - Nhan vien: {len(nv_emps)}")

    print("\nChi tiet cong ty SGC:")
    sgc_depts = env['hr.department'].search([('company_id', '=', company_sgc.id)])
    sgc_emps = env['hr.employee'].search([('company_id', '=', company_sgc.id)])
    print(f"   - Phong ban: {len(sgc_depts)}")
    print(f"   - Nhan vien: {len(sgc_emps)}")

def fake_phone_number():
    """Tạo số điện thoại giả"""
    import random
    return f"{random.randint(1000000, 9999999)}"

if __name__ == '__main__':
    create_companies()