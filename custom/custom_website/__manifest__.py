{
    'name': 'Web Flipbook',
    'version': '1.0',
    'author': 'Pradeep Naraniya',
    'license': 'LGPL-3',
    'category': 'custom',
    'summary': 'Flipbook PDF/Image viewer using Turn.js',
    'depends': ['base', 'website', 'auth_signup', 'crm', 'website_sale','stock','portal'],
    'data': [
        'views/custom_shop_all_each_product_tile.xml',
        "views/custom_crm.xml",
        "views/custom_auth_signup_login_template.xml",
        "views/custom_search_header_icon.xml",
        # "views/custom_self_collect.xml",
        "views/custom_portal_side_content.xml",
        "views/custom_auth_login_mobile_template.xml",
        "views/otp_template.xml"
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
