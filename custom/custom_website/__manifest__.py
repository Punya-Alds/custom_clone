{
    'name': 'Web Flipbook',
    'version': '1.0',
    'author': 'Pradeep Naraniya',
    'license': 'LGPL-3',
    'category': 'custom',
    'summary': 'Flipbook PDF/Image viewer using Turn.js',
    'depends': ['base', 'website', 'auth_signup', 'crm'],
    'data': [
        # "views/custom_auth_signup_login_template.xml",
        "views/custom_crm.xml",
        # "views/otp_template.xml"
    ],
    'assets': {
        'web.assets_frontend': [
            '/web_flipbook/static/src/js/turn.min.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}
