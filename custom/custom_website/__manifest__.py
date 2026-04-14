{
    'name': 'Web Flipbook',
    'version': '1.0',
    'author': 'Pradeep Naraniya',
    'license': 'LGPL-3',
    'category': 'custom',
    'summary': 'Flipbook PDF/Image viewer using Turn.js',
    'depends': ['base', 'website', 'auth_signup', 'crm', 'website_sale','stock','portal'],
    'data': [
        "security/ir.model.access.csv",
        
        
        "views/custom_home_template.xml",
        "views/custom_shop_template.xml",
        "views/custom_quick_buy_template.xml",
        "views/custom_our_story_template.xml",
        "views/custom_connect_us_template.xml",
        "views/custom_auric_circle_template.xml",

        "views/custom_portal_searchbar_alignment.xml",
        "views/custom_orders_template.xml",

        
        
        "views/custom_crm_menu.xml",
        "views/custom_crm.xml",
        
        
        "views/custom_auric_initiator_advisor.xml",
        "views/custom_auric_initiator_handler.xml",
        
        
        "views/custom_product_template_sales_tab.xml",
        'views/custom_shop_all_each_product_tile.xml',
        "views/custom_auth_signup_login_template.xml",
        "views/custom_search_header_icon.xml",
        "views/custom_hr_employee.xml",
        # "views/custom_self_collect.xml",
        "views/custom_portal_side_content.xml",
        "views/custom_auth_login_mobile_template.xml",
        "views/otp_template.xml",
        "views/custom_Invoice_template.xml"
    ],
    'assets': {
        'web.assets_frontend': [
            '/custom_website/static/src/js/turn.min.js',

            # '/custom_website/static/src/js/pickup_slot.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}
