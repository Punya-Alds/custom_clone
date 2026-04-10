from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.addons.product.models.product_template import ProductTemplate

class CustomProductTemplateAttributeValue(models.Model):
    _inherit = 'product.template.attribute.value'
    
    fake_original_price = fields.Float(string='Fake Original Price', store=True)
    fake_discount_percentage = fields.Float(string='Fake Discount Percentage', store=True)