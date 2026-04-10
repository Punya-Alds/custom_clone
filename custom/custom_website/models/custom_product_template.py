from odoo import models, fields

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    protein_meter_image = fields.Image("Protein Meter Image", max_width=512, max_height=512)
    gi_impact_meter_image = fields.Image("GI Impact Meter Image", max_width=512, max_height=512)
    gut_health_meter_image = fields.Image("Gut Health Meter Image", max_width=512, max_height=512)
    fibre_meter_image = fields.Image("Fibre Meter Image", max_width=512, max_height=512)