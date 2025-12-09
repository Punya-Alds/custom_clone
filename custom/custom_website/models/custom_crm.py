from odoo import models, fields, api

class CustomCrmLead(models.Model):
    _inherit = "crm.lead"

    # contact_name = fields.Char(string="contact_name")
    # phone = fields.Char(string="Mobile No")
    # email = fields.Char(string="Email")
    age = fields.Integer(string="Age")
    # gender = fields.Selection([
    #     ('male', 'Male'),
    #     ('female', 'Female'),
    #     ('other', 'Other'),
    # ], string="Gender")

    # health_goal = fields.Selection([
    #     ('weight_loss', 'Weight loss'),
    #     ('better_energy', 'Better energy'),
    #     ('digestion', 'Digestion'),
    #     ('fitness', 'Fitness'),
    #     ('diabetic_control', 'Diabetic Control'),
    #     ('others', 'Others'),
    # ], string="Primary Health Goal")

    # medical_conditions = fields.Char(string="Existing Medical Conditions")
    # flour_type = fields.Char(string="Flour Type Used")
    # personalized_blend = fields.Selection([
    #     ('yes', 'Yes'),
    #     ('no', 'No')
    # ], string="Personalized Blend?")
    # description = fields.Text(string="Main Query")