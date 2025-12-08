{
    'name': 'Web Flipbook',
    'version': '1.0',
    'author': 'Pradeep Naraniya',
    'license': 'LGPL-3',
    'category': 'Website',
    'summary': 'Flipbook PDF/Image viewer using Turn.js',
    'depends': ['base', 'website'],
    'data': [
        # Optional, only if you later add QWeb or templates
        # 'views/flipbook_template.xml',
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
