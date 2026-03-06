from odoo import http, fields
from odoo.http import request
import base64
import json
from datetime import datetime, timedelta
import secrets
from .utils import get_image_url_doc


class CustomAuricInitiatorHandler(http.Controller):


    @http.route('/api/get-user-status', type='http', auth='public', csrf=False)
    def get_user_status_api(self):
        user = request.env.user
        is_member = bool(user.partner_id.grade_id)

        return http.Response(
                json.dumps(
                    {
                        "success": 200,
                        "is_auric_member": is_member
                    }
                ),
                content_type='application/json',
                status=200
            )


    @http.route('/api/get-initiators', type='http', auth='public', csrf=False)
    def get_all_initiators(self):

        department_obj = request.env['hr.department'].sudo().search(
            [
                ("name", '=', 'Auric Initiator')
            ], limit=1
        )

        if not department_obj:

            http.Response(
                json.dumps(
                    {
                        "success": 400,
                        "message": "No department found for initiators."
                    }
                ),
                content_type='application/json',
                status=200
            )

        
        initiators_objs = request.env['hr.employee'].sudo().search(
            [
                ("department_id",'=',department_obj.id)
            ]
        )

        in_house = []
        paid_initiators = []

        for initiator in initiators_objs:
            payload = {
                "name": initiator.name,
                "service": initiator.job_title,
                "wage": initiator.wage,
                "employee_id": initiator.id,
                "user_id": initiator.user_id.id,
                "image": get_image_url_doc(initiator, 'hr.employee')
            }
            if initiator.job_title == 'In House':
                in_house.append(payload)
            else:
                paid_initiators.append(payload)

        return http.Response(
                json.dumps(
                    {
                        "success": 200,
                        "in_house": in_house,
                        "paid_initiators": paid_initiators
                    }
                ),
                content_type='application/json',
                status=200
            )


    
    @http.route('/api/create-appointment', type='jsonrpc', auth='user', csrf=False)
    def create_appointment(self, **kwargs):
        try:

            print(F"Kwargs: {kwargs}")

            user = request.env.user

            payload = {
                "name": f"Advice for {user.partner_id.name}",
                "schedule_based_on": "users",
                "x_studio_customer": user.partner_id.id,
                "event_videocall_source": "discuss",
                "appointment_duration": 00.50,
                "staff_user_ids": [(6, 0, [int(kwargs.get("advisor_user_id"))])],
                "x_studio_consult_charge": kwargs.get("fee")
            }

            appointment_obj = request.env['appointment.type'].sudo().create(payload)

            new_name_for_appointment = f"Advice for {user.partner_id.name} #{appointment_obj.id}"
            appointment_obj.write(
                {
                    "name": new_name_for_appointment
                }
            )

            # Kwargs: {
            #     'employee_id': 2, 
            #     'advisor_user_id': 40, 
            #     'service': 'Auric Initiator', 
            #     'fee': 500, 
            #     'date': '2026-02-18', 
            #     'time': '9:00', 
            #     'query': 'huiii'
            #     }

            date_str = kwargs.get("date")
            time_str = kwargs.get("time")

            start_datetime = datetime.strptime(f"{date_str} {time_str}","%Y-%m-%d %H:%M")
            stop_datetime = start_datetime + timedelta(minutes=30)


            calendar_payload = {
                "user_id": int(kwargs.get("advisor_user_id")),
                "name": f"Booking - {new_name_for_appointment}",
                "location": "Online Meeting",
                "start_date": kwargs.get("date"),
                "stop_date": kwargs.get("date"),
                "active": True,
                "allday": False,
                "start": start_datetime,
                "stop": stop_datetime,
                "duration": 0.5,
                "appointment_type_id": appointment_obj.id,
            }

            request.env['calendar.event'].sudo().create(calendar_payload)

            return {
                "status": 200,
                "appointment": appointment_obj.id
            }

        except Exception as e:
            return {
                "status": 400,
                "error": f"Error in create appointment: {e}"
            }
    


