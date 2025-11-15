{
    'name': 'core_sgc',
    'summary': """Module for HSE/SCG""",
    'description': """Module for HSE/SCG""",
    "version": "1.3",
    "website": "https://www.bizapps.vn",
    "author": "support@bizapps.vn",
    'category': 'Sales',
    'depends': [
        'base', 'mail', 'crm', 'sale', 'sale_management'
    ],
    'data': [
        # 1. SECURITY (Quyền)
        'security/ir.model.access.csv',
        'security/security.xml',
        'security/sale_security.xml',

        # 2. DATA (Dữ liệu)
        'data/ir_sequence.xml',
        'data/ir_sequence_data.xml',
        'data/ir_sequence_internal_contract_code.xml',
        'data/cron.xml',

        # 3. WIZARDS (Popup)
        'wizard/wizard_create_sample_view.xml',
        'wizard/wizard_confirm_acceptance_view.xml',
        'wizard/start_signed_contract_view.xml',

        # 4. VIEWS (Giao diện & Menu)
        'views/res_partner_view.xml',
        'views/signed_contract_view.xml',
        'views/sampling_record_view.xml',
        'views/handover_document_view.xml',
        'views/recommend_payment_view.xml',
        'views/acceptance_minute_view.xml',
        'views/sale_views.xml',
        'views/menu_item.xml',

        # 5. REPORTS (Mẫu in)
        'report/report_saleorder_template.xml',
        'report/report_action.xml',
        'report/purchase_reports.xml',
        'report/purchase_order_templates.xml',
        'report/external_layout_standard_custom.xml',
        'report/bg_mau_mtld_template.xml',
        'report/bg_mau_qtmt_template.xml',
    ],
    'installable': True,
    'application': True,
    'assets': {
        'web.assets_frontend': [
            # 'biz_client_hsevn/static/src/scss/note.scss',
        ],
        'web.assets_backend': [
            # 'biz_client_hsevn/static/src/js/tax_field.js',
            # 'biz_client_hsevn/static/src/xml/tax_totals.xml',
            # 'biz_client_hsevn/static/src/js/inherit_partner.js',
        ]
    },
    'license': 'LGPL-3',
    'sequence': 1,
}
