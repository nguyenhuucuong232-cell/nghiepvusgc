# -*- coding: utf-8 -*-
{
    'name': "Vận hành Giám sát (LIMS)", # Tên bạn đã đổi
    'summary': """
        Module lõi để quản lý quy trình giám sát và phòng thí nghiệm (LIMS)
        dựa trên 12 sheet dữ liệu.
    """,
    'author': "SGC Company",
    'website': "https://www.yourcompany.com",
    'category': 'Industries/LIMS',
    'version': '19.0.1.0.0',

    'depends': [
        'base',
        'product',        
        'maintenance',    
        'hr',             
    ],

    # === PHẦN SỬA LỖI NẰM Ở ĐÂY ===
    # Đảm bảo bạn chỉ nạp file security từ thư mục 'security/'
    # và KHÔNG nạp bất cứ thứ gì tên là 'sgc_monitoring_security.xml' từ 'data/'
    'data': [
        'security/sgc_monitoring_security.xml', # <-- FILE MỚI, ĐÚNG
    'security/ir.model.access.csv',

    # Add employee and department data
    'data/res_users_data.xml',
    'data/res_users_data_atmtnv.xml',
    'data/hr_department_data.xml',
    'data/hr_department_data_atmtnv.xml',
    'data/hr_employee_data.xml',
    'data/hr_employee_data_atmtnv.xml',

    # Temporarily skip wizard view and missing report during initial install so
    # models and security can register without view conversion errors. Re-add
    # these files after the module is successfully installed.
    'wizard/sgc_equipment_action_wizard_views.xml',
    # 'reports/sgc_equipment_label_report.xml',
        'views/sgc_monitoring_test_views.xml',
        'views/sgc_inherited_views.xml',
        'views/sgc_config_views.xml',
        'views/sgc_menus.xml',
    ],
    # === KẾT THÚC PHẦN SỬA LỖI ===

    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'OEEL-1',
}