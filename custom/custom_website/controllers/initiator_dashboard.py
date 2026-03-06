import json
import base64
from odoo import http
from odoo.http import request
from .utils import get_image_url_doc


class InitiatorDashboardController(http.Controller):

    @http.route('/api/initiator/dashboard', type='http', auth='user', csrf=False)
    def get_initiator_dashboard_data(self):

        user_obj = request.env.user

        applicant_obj = request.env['hr.applicant'].sudo().search(
            [
                ("partner_id",'=',user_obj.partner_id.id)
            ]
            , limit=1
        )

        if not applicant_obj:
            return request.redirect("/auric-initiators")

        

        return http.Response(
            json.dumps({
                "status": 200,
                "total_bookings": 0,
                "total_payouts": 0,
                "total_referrals": 0,
                "active": applicant_obj.active,
                "employee_id": applicant_obj.employee_id.id

            }),
            content_type="application/json",
            status=200
        )


    # @http.route('/api/initiator-profile', type='http', auth='user', csrf=False)
    # def get_initiator_profile_data(self):

    #     user_obj = request.env.user
    #     partner_obj = user_obj.partner_id

    #     employee_obj = request.env['hr.employee'].sudo().search(
    #         [
    #             ("user_id",'=',user_obj.id)
    #         ]
    #     )

    #     if not employee_obj:
    #         return request.redirect("/my")


        
    #     employee_data = {
    #         "id": employee_obj.id,
    #         "partner_id": partner_obj.id,
    #         "user_id": user_obj.id,
    #         "name": employee_obj.name,
    #         "work_email": employee_obj.work_email,
    #         "work_phone": employee_obj.work_phone,
    #         "profession": employee_obj.study_field,
    #         "experience": employee_obj.experience,
    #         "wage": employee_obj.wage,
    #         "state": employee_obj.private_street,
    #         "city": employee_obj.private_city,
    #         "profile_image": get_image_url_doc(employee_obj, 'hr.employee')
    #     }

    #     resume_line_obj = request.env['hr.resume.line'].sudo().search(
    #         [
    #             ("employee_id",'=',employee_obj.id)
    #         ],
    #         limit=1
    #     )

    #     if resume_line_obj:
    #         profession_obj = {
    #             "name": resume_line_obj.name,
    #             "description": resume_line_obj.description,
    #             "date_start": resume_line_obj.date_start,
    #         }
    #         employee_data['profession_info'] = profession_obj


    #     print(f"Employee data: {employee_data}")


    #     return http.Response(
    #         json.dumps({
    #             "status": 200,
    #             "employee": employee_data,
    #         }),
    #         content_type="application/json",
    #         status=200
    #     )






    