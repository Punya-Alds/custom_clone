from odoo import models, fields, api
from odoo.tools import SQL, clean_context, _
from random import choice
from string import digits
from odoo.exceptions import UserError
from odoo.addons.custom_website.controllers.utils import send_message_on_mail
from odoo.addons.custom_website.data.become_auric_initiator_mail_template import subject, body



class CustomHrApplicant(models.Model):
    _inherit = 'hr.applicant'

    profession = fields.Char(string="Profession")
    address = fields.Char(string="Address")
    fee = fields.Float(string="Fee")
    degree = fields.Binary(string="Degree")
    agreement = fields.Binary(string="Agreement", attachment=True)
    applicant_user_id = fields.Many2one(
        'res.users',
        string="Applicant User",
        required=False,
        ondelete='set null'
    )
    experience = fields.Char(string="Experience")
    state = fields.Char(string="State")
    city = fields.Char(string="City")
    country = fields.Char(string="Country")


    def create_employee_from_applicant(self):
        """ Create an employee from applicant """
        self.ensure_one()
        self._check_interviewer_access()

        if not self.partner_id:
            if not self.partner_name:
                raise UserError(_('Please provide an applicant name.'))
            self.partner_id = self.env['res.partner'].create({
                'is_company': False,
                'name': self.partner_name,
                'email': self.email_from,
            })

        action = self.env['ir.actions.act_window']._for_xml_id('hr.open_view_employee_list')
        employee = self.env['hr.employee'].with_context(clean_context(self.env.context)).create(self._get_employee_create_vals())
        action['res_id'] = employee.id
        employee_attachments = self.env['ir.attachment'].search([('res_model', '=','hr.employee'), ('res_id', '=', employee.id)])
        unique_attachments = self.attachment_ids.filtered(
            lambda attachment: attachment.datas not in employee_attachments.mapped('datas')
        )
        unique_attachments.copy({'res_model': 'hr.employee', 'res_id': employee.id})

        department_obj = self.env['hr.department'].sudo().search(
            [
                ("name",'=','Auric Initiator')
            ],
            limit=1
        )

        state_obj = self.env['res.country.state'].sudo().search(
            [
                ("name",'=',self.state)
            ],
            limit=1
        )
        
        country_obj = self.env['res.country'].sudo().search(
            [
                ("name",'=',self.country)
            ],
            limit=1
        )


        employee.write({
            'job_id': self.job_id.id,
            'job_title': self.job_id.name,
            'department_id': self.department_id.id,
            'work_email': self.email_from or self.department_id.company_id.email,
            'work_phone': self.partner_phone,
            'wage': self.fee,
            "address": self.address,
            "study_field": self.profession,
            "image_1920": self.x_avatar_image,
            "user_id": self.applicant_user_id.id,
            "experience": self.experience,
            "private_city": self.city,
            "private_state_id": state_obj.id,
            "private_country_id": country_obj.id,
            "private_phone": self.partner_phone,
            "private_email": self.email_from,
            "barcode": '041'+"".join(choice(digits) for i in range(9))
        })

        self.env['hr.resume.line'].sudo().create({
            "name": self.profession if self.profession else "Expert",
            "certificate_file": self.degree,
            "employee_id": employee.id,
            "description": self.applicant_notes
        }
        )
        
        send_message_on_mail(
                email=self.email_from,
                subject=subject,
                body=body
            )
        return action





class CustomHrEmployee(models.Model):
    _inherit = 'hr.employee'
    

    address = fields.Char(string="Address")
    experience = fields.Char(string="Experience")
    



