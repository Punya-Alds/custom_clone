from odoo import models, fields

class CustomStockPicking(models.Model):
    _inherit = 'stock.picking'

    pickup_date = fields.Date()
    pickup_time = fields.Selection([
        ('10_13', '10 AM – 1 PM'),
        ('13_16', '1 PM – 4 PM'),
        ('16_19', '4 PM – 7 PM'),
    ])


