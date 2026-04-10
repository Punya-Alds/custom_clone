{
    'name': 'Custom Accounts',
    'version': '1.0',
    'author': 'Pradeep Naraniya',
    'license': 'LGPL-3',
    'category': 'custom',
    'summary': 'Custom Accounts related changes',
    'depends': ['base', 'account'],
    'data': [
        "views/custom_invoice_template.xml",
        "views/custom_account_move.xml"
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
