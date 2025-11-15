# -*- coding: utf-8 -*-
{
    'name': "SGC Monitoring (LIMS)",
    'summary': """
        Module lõi để quản lý quy trình giám sát và phòng thí nghiệm (LIMS)
        dựa trên 12 sheet dữ liệu.
    """,
    'description': """
        - Quản lý Chỉ tiêu (Tests)
        - Quản lý Định mức vật tư (BOM) cho từng chỉ tiêu
        - Quản lý Thiết bị (Equipment) và Phụ kiện (Accessories)
        - Quản lý Quy trình (SOPs) và Công đoạn (Stages)
        - Quản lý Vật tư, Dụng cụ, Hóa chất (Products)
        - Quản lý Chủng vi sinh (Micro Strains)
    """,
    'author': "SGC Company (do Gemini hỗ trợ)",
    'website': "https://www.yourcompany.com",
    'category': 'Industries/LIMS',
    'version': '19.0.1.0.0',
    'depends': [
        'base',
        'product',
        'maintenance',
        'hr',
    ],
    'data': [
        # Load security rules first so record rules are available before access CSV
        'security/sgc_monitoring_security.xml',
        'data/record_rules.xml',
        'security/ir.model.access.csv',
        'data/hr_department_data.xml',
        'data/res_users_data.xml',
        'data/hr_employee_data.xml',
        'data/hr_department_data_nv.xml',
        'data/res_users_data_nv.xml',
        'data/hr_employee_data_nv.xml',
        'data/hr_department_data_atmtnv.xml',
        'data/res_users_data_atmtnv_clean.xml',
        'data/hr_employee_data_atmtnv.xml',
        'views/sgc_monitoring_test_views.xml',
        'views/sgc_inherited_views.xml',
        'views/sgc_config_views.xml',
        'views/sgc_menus.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'OEEL-1',
}
