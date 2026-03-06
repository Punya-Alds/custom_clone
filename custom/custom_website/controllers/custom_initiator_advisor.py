import json
import base64
from odoo import http
from odoo.http import request
from .utils import get_image_url_doc, get_auric_initiator_data, get_inititator_working_hours
from datetime import datetime
import requests


class InitiatorAdvisorController(http.Controller):


    @http.route('/initiator', type='http', auth='user', website=True)
    def auric_initiators_apply_page(self, **kwargs):
        return request.render('custom_website.auric_initiators_template')


    @http.route('/advisor/<int:employee_id>', type='http', auth='user', website=True)
    def advisor_detail(self, employee_id, **kwargs):

        employee_obj = request.env['hr.employee'].sudo().browse(int(employee_id))

        if not employee_obj:
            return

        employee_data = get_auric_initiator_data(employee_obj)
        employee_data['working_hours'] = get_inititator_working_hours(employee_obj)

        print(F"Employee data: {employee_data}")
        
        return request.render('custom_website.auric_initiators_advisor_profile_template', employee_data)


    @http.route('/book-advice-template', type='http', auth='user', website=True)
    def render_book_advice_template(self, **kwargs):

        employee_id = kwargs.get("employee_id")

        print(f"Employee ID: {employee_id}")

        return request.render(
            'custom_website.auric_initiators_advisor_booking_template',
            {
                "employee_id": employee_id
            }
        )


    @http.route('/api/prefill-appointment-data', type='jsonrpc', auth='user', csrf=False)
    def prefill_appointment(self, **kwargs):
        user_obj = request.env.user
        employee_id = int(kwargs.get("employee_id"))

        employee_obj = request.env['hr.employee'].sudo().browse(employee_id)

        final_data = {
            "user_name": user_obj.partner_id.name,
            "user_email": user_obj.partner_id.email,
            "user_phone": user_obj.partner_id.phone,
            "customer_user_id": user_obj.id,
            "wage": employee_obj.wage,
            "advisor_name": employee_obj.name,
            "advisor_emp_id": employee_obj.id,
            "working_hours": json.dumps(get_inititator_working_hours(employee_obj))
        }

        return {
            "status": 200,
            "data": final_data
        }


    @http.route('/api/check-slot', type='jsonrpc', auth='user', csrf=False)
    def check_slot(self, **kwargs):

        employee_id = int(kwargs.get("employee_id"))
        emp_obj = request.env['hr.employee'].sudo().browse(employee_id)

        if not emp_obj:
            return {
                "available": False
            }

        date = kwargs.get("date")
        time = kwargs.get("time")

        start_datetime = datetime.strptime(f"{date} {time}","%Y-%m-%d %H:%M")


        booking = request.env['calendar.event'].sudo().search([
            ('partner_ids','in',emp_obj.user_id.partner_id.id),
            ('start','=',start_datetime),
        ], limit=1)

        return {
            "available": not bool(booking)
        }
    

    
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
                "image": get_image_url_doc(initiator, 'hr.employee'),
                "profession": initiator.study_field if initiator.study_field else "Auric Advisor",
                "city": initiator.private_city if initiator.private_city else "Jaipur",
                "state": initiator.private_state_id.name if initiator.private_state_id.name else "Rajasthan",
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


    @http.route('/api/create-razorpay-order', type='json', auth='user', csrf=False)
    def create_order(self, **kwargs):

        data = json.loads(request.httprequest.data)

        amount = int(float(data.get("amount")) * 100)

        key_id = "RAZORPAY_KEY"
        key_secret = "RAZORPAY_SECRET"

        url = "https://api.razorpay.com/v1/orders"

        payload = {
            "amount": amount,
            "currency": "INR",
            "payment_capture": 1
        }

        auth = base64.b64encode(
            f"{key_id}:{key_secret}".encode()
        ).decode()

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Basic {auth}"
        }

        response = requests.post(
            url,
            headers=headers,
            data=json.dumps(payload)
        )

        result = response.json()

        return {
            "success": 200,
            "order_id": result.get("id"),
            "amount": amount,
            "key": key_id
        }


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