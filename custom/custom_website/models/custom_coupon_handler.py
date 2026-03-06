from odoo import models, fields


class CustomCouponHandler(models.Model):
    _name = "coupon.handler"
    _description = "Custom Coupon Handler"

    phone = fields.Char(string="Mobile", tracking=True)
    partner_id = fields.Many2one("res.partner", string="Partner", tracking=True)
    coupon_id = fields.Char(string="Coupon", readonly=True, tracking=True)