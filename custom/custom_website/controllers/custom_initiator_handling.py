import json
import base64
from odoo import http
from odoo.http import request
from .utils import get_image_url_doc, get_auric_initiator_data, get_inititator_working_hours


class InitiatorController(http.Controller):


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



        event_objs = request.env['calendar.event'].sudo().search(
            [
                ("user_id", '=', user_obj.id)
            ]
        )

        total_amount = 0

        for event in event_objs:
            if event.user_id.id == user_obj.id:
                total_amount = total_amount + event.appointment_type_id.consult_charge


        ref_partner_objs = request.env['res.partner'].sudo().search(
            [
                ("user_id", '=', user_obj.id)
            ]
        )

        

        return http.Response(
            json.dumps({
                "status": 200,
                "total_bookings": len(event_objs),
                "total_payouts": total_amount,
                "total_referrals": len(ref_partner_objs),
                "active": applicant_obj.active,
                "employee_id": applicant_obj.employee_id.id

            }),
            content_type="application/json",
            status=200
        )


    @http.route('/initiator/bookings', type='http', auth='user', website=True)
    def redirect_to_initiator_bookings(self):
        return request.render('custom_website.my_initiator_meetings_template')


    @http.route('/get-my-initiator-meetings', type='http', auth='user', website=True)
    def get_initiator_meetings(self):
        
        user_obj = request.env.user
        partner_obj = user_obj.partner_id

        event_objs = request.env['calendar.event'].sudo().search(
            [
                ('user_id', '=', user_obj.id)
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


    

    @http.route('/initiator/referrals', type='http', auth='user', website=True)
    def redirect_to_initiator_referrals(self):
        return request.render('custom_website.auric_initiator_referrals_template')

    @http.route('/api/initiator/get-referrals', type='http', auth='user', csrf=False)
    def get_initiator_referrals(self):

        user = request.env.user

        ref_partner_objs = request.env['res.partner'].sudo().search(
            [
                ("user_id", '=', user.id)
            ]
        )

        final_referrals = []

        for ref in ref_partner_objs:

            ref_obj = {
                "name": ref.name,
                "mobile": ref.phone,
                "email": ref.email,
                "join_date": str(ref.create_date),
            }

            final_referrals.append(ref_obj)


        return http.Response(
            json.dumps({
                "status": 200,
                "final_referrals": final_referrals,
                "total_referrals": len(ref_partner_objs)
            }),
            content_type="application/json",
            status=200
        )
    


    # Checking whethere the current user is applied for initiator or not.
    @http.route('/redirect-to-initiator', type='http', auth='user', csrf=False)
    def redirect_to_initiator_page(self):
        user_obj = request.env.user
        print(F"User obj : {user_obj}")

        applicant_obj = request.env['hr.applicant'].sudo().search(
            [
                ("partner_id",'=',user_obj.partner_id.id),
            ]
        )

        if applicant_obj:
            return request.redirect("/initiator-dashboard")


        return request.redirect("/auric-initiator")


    @http.route('/auric-initiator', type='http', auth='user', website=True)
    def auric_initiators_apply_page(self, **kwargs):
        return request.render('custom_website.auric_initiator_apply_template')


    @http.route('/initiator-dashboard', type='http', auth='user', website=True)
    def auric_initiators_dashboard_page(self, **kwargs):
        return request.render('custom_website.auric_initiator_dashboard_page_template')


    @http.route('/initiator-profile', type='http', auth='user', website=True)
    def auric_initiators_profile_page(self, **kwargs):
        return request.render('custom_website.auric_initiator_profile_template')


    @http.route('/api/get-initiator-profile-info', type='http', auth='user', csrf=False)
    def get_initiator_profile_data(self):

        user_obj = request.env.user
        partner_obj = user_obj.partner_id

        employee_obj = request.env['hr.employee'].sudo().search(
            [("user_id", '=', user_obj.id)],
            limit=1
        )

        if not employee_obj:
            return request.redirect("/my")

        employee_data = get_auric_initiator_data(employee_obj)
        employee_data['working_hours'] = get_inititator_working_hours(employee_obj)

        print(f"Final Initiator data: {employee_data}")

        return http.Response(
            json.dumps({
                "status": 200,
                "employee": employee_data,
            }),
            content_type="application/json",
            status=200
        )


    @http.route('/api/update-initiator-profile', type='jsonrpc', auth='user', methods=['POST'], csrf=False)
    def update_initiator_profile(self, **params):

        print("Received params:", params)

        employee_obj = request.env['hr.employee'].sudo().browse(params.get("id"))

        if not employee_obj:
            return {
                "status": 404,
                "message": "User not found."
            }

        state_obj = request.env['res.country.state'].sudo().search(
            [
                ("name", '=', params.get("state"))
            ]
        )

        employee_obj.write(
            {
                "work_email": params.get("work_email"),
                "work_phone": params.get("work_phone"),
                "private_city": params.get("city"),
                "private_state_id": state_obj.id,
            }
        )

        resume_line_obj = request.env['hr.resume.line'].sudo().search(
            [
                ("employee_id",'=', employee_obj.id)
            ],
            limit=1
        )

        if resume_line_obj:
            resume_line_obj.write(
                {
                    "description": params.get("description")
                }
            )

        name = f"#{employee_obj.id} - {employee_obj.name}"

        calendar_obj = request.env['resource.calendar'].sudo().search(
            [
                ("name",'=', name)
            ], limit=1
        )

        if not calendar_obj:
            calendar_obj = request.env['resource.calendar'].sudo().create(
            {
                "name": name,
                "schedule_type": "fully_fixed",
                "company_id": employee_obj.company_id.id,
            }
        )


        if calendar_obj:
            schedules = request.env['resource.calendar.attendance'].sudo().search(
                [
                    ("calendar_id", '=', calendar_obj.id)
                ]
            )

            if schedules:
                for sch in schedules:
                    sch.unlink()

            day_map = {
                "Monday": "0",
                "Tuesday": "1",
                "Wednesday": "2",
                "Thursday": "3",
                "Friday": "4",
                "Saturday": "5",
                "Sunday": "6",
            }


            for sch in params.get("schedule"):

                if not sch.get("start") or not sch.get("end"):
                    continue

                def _time_to_float(time_str):
                    if not time_str:
                        return 0.0
                    hours, minutes = map(int, time_str.split(":"))
                    return hours + (minutes / 60.0)


                request.env['resource.calendar.attendance'].sudo().create(
                    {
                        "calendar_id": calendar_obj.id,
                        "sequence": 10,
                        "name": sch.get("day"),
                        "dayofweek": day_map.get(sch.get("day")),
                        "day_period": "full_day",
                        "hour_from": _time_to_float(sch.get("start")),
                        "hour_to": _time_to_float(sch.get("end")),
                    }
                )

            employee_obj.resource_calendar_id = calendar_obj.id
            


        return {"status": 200}


    @http.route('/get-user', type='http', auth='public', csrf=False)
    def get_current_user(self):
        user_obj = request.env.user

        if user_obj._is_public():
            return http.Response(
                json.dumps({"status": 401, "error": "Unauthorized"}),
                content_type="application/json",
                status=401
            )

        return http.Response(
            json.dumps({
                "status": 200,
                "name": user_obj.partner_id.name,
                "email": user_obj.partner_id.email,
                "phone": user_obj.partner_id.phone
            }),
            content_type="application/json",
            status=200
        )


        

    