from odoo import models, fields, api

class CustomResCurrency(models.Model):
    _inherit = "res.currency"

    display_rounding_warning = fields.Boolean(
        string="Display Rounding Warning",
        compute="_compute_display_rounding_warning"
    )

    @api.depends('rounding')
    def _compute_display_rounding_warning(self):
        for record in self:
            record.display_rounding_warning = (
                record._origin.id and record._origin.rounding != record.rounding
            )

    # Override core validation
    def _has_accounting_entries(self):
        return False