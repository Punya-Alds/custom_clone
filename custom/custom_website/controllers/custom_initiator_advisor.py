import json
import base64
from odoo import http
from odoo.http import request
from .utils import get_image_url_doc, get_auric_initiator_data, get_inititator_working_hours, get_secrets_from_system_parameters
from datetime import datetime, timedelta
import razorpay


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
        employee_data["profile_image"] = f"{request.httprequest.host_url}{employee_data['profile_image']}"
        employee_data['working_hours'] = get_inititator_working_hours(employee_obj)
        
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
        current_user_emp_obj = request.env['hr.employee'].sudo().search(
            [
                ("user_id",'=',user_obj.id)
            ],
            limit=1
        )

        final_data = {
            "user_name": user_obj.partner_id.name,
            "user_email": user_obj.partner_id.email,
            "user_phone": user_obj.partner_id.phone,
            "user_emp_id": current_user_emp_obj.id,
            "customer_user_id": user_obj.id,
            "wage": employee_obj.wage,
            "advisor_name": employee_obj.name,
            "advisor_emp_id": employee_obj.id,
            "working_hours": json.dumps(get_inititator_working_hours(employee_obj))
        }

        print(f"Final data: {final_data}")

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


    @http.route('/api/create-razorpay-order', type='jsonrpc', auth='user', methods=['POST'], csrf=False)
    def create_razorpay_order(self, **kwargs):
        amount = kwargs.get("amount")
        
        secrets = get_secrets_from_system_parameters(["razorpay_key_id", "razorpay_key_secret"])
        print(f"Secret: {secrets}")
        # client = razorpay.Client(auth=("rzp_test_SNtblbW7klZc73", "mbDL1DOdFHVUZtnQQ0xO1Y2T"))
        client = razorpay.Client(auth=(secrets["razorpay_key_id"], secrets["razorpay_key_secret"]))

        order = client.order.create({
            "amount": int(amount) * 100,
            "currency": "INR",
            "payment_capture": 1
        })

        return {
            "status": 200,
            "order_id": order["id"],
            "amount": order["amount"]
        }


    @http.route('/api/create-appointment', type='jsonrpc', auth='user', methods=['POST'], csrf=False)
    def create_appointment(self, **kwargs):

        print(f"Kwargs: {kwargs}")

        payment_id = kwargs.get("payment_id")
        order_id = kwargs.get("order_id")
        signature = kwargs.get("signature")
        
        secrets = get_secrets_from_system_parameters(["razorpay_key_id", "razorpay_key_secret"])
        
        print(f"Secret: {secrets}")

        if payment_id:
            
            
            # client = razorpay.Client(auth=("rzp_test_SNtblbW7klZc73", "mbDL1DOdFHVUZtnQQ0xO1Y2T"))
            client = razorpay.Client(auth=(secrets["razorpay_key_id"], secrets["razorpay_key_secret"]))

            params = {
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            }

            try:
                client.utility.verify_payment_signature(params)
            except:
                return {"status": 400, "message": "Payment verification failed"}

        user = request.env.user

        advisor_emp_obj = request.env['hr.employee'].sudo().browse(int(kwargs.get("advisor_user_id")))
        advisor_user_obj = request.env['res.users'].sudo().browse(advisor_emp_obj.user_id.id)

        payload = {
            "name": f"Advice for {user.partner_id.name}",
            "schedule_based_on": "users",
            "customer": user.partner_id.id,
            "event_videocall_source": "discuss",
            "appointment_duration": 00.50,
            "staff_user_ids": [(6, 0, [advisor_user_obj.id])],
            "consult_charge": kwargs.get("fee")
        }

        print(f"Payloda: {payload}")

        appointment_obj = request.env['appointment.type'].sudo().create(payload)

        print(f"Appointment obj: {appointment_obj}")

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

        print(f"start_datetime: {start_datetime}")
        print(f"stop_datetime: {stop_datetime}")


        calendar_payload = {
            "user_id": advisor_user_obj.id,
            "name": f"Booking - {new_name_for_appointment}",
            "location": "Online Meeting",
            "start": start_datetime,
            "stop": stop_datetime,
            "allday": False,
            "active": True,
            "appointment_type_id": appointment_obj.id,
            "partner_ids": [(6, 0, [
                user.partner_id.id,
                advisor_user_obj.partner_id.id
            ])],
            "show_as": 'free'
        }

        calendar_obj = request.env['calendar.event'].sudo().create(calendar_payload)
        print(f"Calendar obj: {calendar_obj}")

        return {
            "status": 200,
            "appointment": appointment_obj.id
        }
        


    @http.route('/my-expert-meetings', type='http', auth='user', website=True)
    def render_expert_meetings(self):
        
        return request.render('custom_website.my_meetings_template')


    @http.route('/get-my-expert-meetings', type='http', auth='user', website=True)
    def get_expert_meetings(self):
        
        user_obj = request.env.user
        partner_obj = user_obj.partner_id

        event_objs = request.env['calendar.event'].sudo().search(
            [
                ('partner_ids', 'in', partner_obj.id)
            ]
        )

        final_event = []

        for event in event_objs:

            partner_names = [p.name for p in event.partner_ids]

            final_event.append(
                {
                    "name": event.name,
                    "start": event.start.isoformat() if event.start else None,
                    "stop": event.stop.isoformat() if event.stop else None,
                    "type": event.location,
                    "duration": event.duration,
                    "show_as": event.show_as,
                    # "description": event.description,
                    "meeting_link": event.videocall_location,
                    "status": event.appointment_status,
                    "partners": partner_names
                }
            )

        print(f"Final Events: {final_event}")


        return http.Response(
                json.dumps(
                    {
                        "success": 200,
                        "events": final_event
                    }
                ),
                content_type='application/json',
                status=200
            )



