from odoo import models, fields 
class CustomAppointmentType(models.Model):
    _inherit = 'appointment.type'


    staff_user_ids = fields.Many2many(
        'res.users',
        'appointment_type_res_users_rel',
        domain="[('employee_ids.department_id.name', '=', 'Auric Initiator'), ('share', '=', False) ]",
        string="Users", default=lambda self: self.env.user,
        compute="_compute_staff_user_ids", store=True, readonly=False, tracking=True)

    