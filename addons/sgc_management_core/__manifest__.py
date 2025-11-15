{
    'name': 'Nghiệp vụ SGC',
    'summary': """
        Module nghiệp vụ SGC.
        (Xây dựng mới cho Odoo 19)
    """,
    'version': '19.0.1.0.0',
    'author': 'hsevn.com.vn',
    'website': 'https://hsevn.com.vn/',
    'category': 'HSEVN/Services',         # (Sửa lại category cho hợp lệ)

    # Icon cho ứng dụng SGC
    'icon': 'static/description/icon.png',

    # Các module Odoo mà module này cần để chạy
    'depends': [
        'base',
        'mail',                 # Cần cho tính năng chatter (lịch sử trao đổi)
        'crm',                  # Cần để liên kết với Lead/Cơ hội
        'sale_management',      # Cần để liên kết với Đơn hàng (Sale Order)
        'project',              # Cần cho nghiệp vụ dự án (từ file thiết kế)
        'hr_expense',           # Cần cho Tạm ứng
        'account',              # Cần cho nghiệp vụ kế toán (từ file thiết kế)
        'hr',                   # Cần để liên kết với hr.employee
    ],

    # Các file dữ liệu/giao diện sẽ được tải (hiện tại chỉ có file security)
    'data': [
        'security/security.xml', 
        'security/ir.model.access.csv',
        
        # --- THÊM DÒNG NÀY (Tải data trước) ---
        'data/project_data.xml',
        'data/company_data.xml',
        'data/department_data.xml',
        'data/product_data.xml',
        # ------------------------------------
        
        # --- THÊM CÁC DÒNG NÀY (Thứ tự quan trọng) ---
        # 1. Tải Report Actions
        'report/report_actions.xml',
        # 2. Tải Report Templates
        'report/report_signed_contract_template.xml',
        'report/report_expense_advance_template.xml',
        # ---------------------------------------------
        
        'views/signed_contract_views.xml',
        # --- THÊM DÒNG NÀY (Thứ tự quan trọng) ---
        'views/sgc_expense_advance_views.xml',
        # ----------------------------------------
        'views/menus.xml',
        'views/sale_order_views.xml',
        
        # --- THÊM DÒNG NÀY ---
        'views/project_project_views.xml',
        # ---------------------
        
        # --- THÊM DÒNG NÀY VÀO CUỐI ---
        'views/hr_expense_views.xml',
        # -------------------------------
    ],

    'installable': True,
    'application': True,        # Đánh dấu đây là một "Ứng dụng"
    'license': 'LGPL-3',
}