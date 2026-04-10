import json
import base64
from odoo import http
from odoo.http import request
from .utils import get_image_url_doc, get_auric_initiator_data, get_inititator_working_hours

import io
import re


from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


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
            

        agreement_download_url = None
        if applicant_obj.agreement:
            agreement_download_url = f"/web/content/hr.applicant/{applicant_obj.id}/agreement?download=true"
        

        return http.Response(
            json.dumps({
                "status": 200,
                "total_bookings": len(event_objs),
                "total_payouts": total_amount,
                "total_referrals": len(ref_partner_objs),
                "active": applicant_obj.active,
                "stage": applicant_obj.stage_id.name,
                "stage_id": applicant_obj.stage_id.id,
                "agreement": agreement_download_url,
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

        employee_obj = request.env['hr.employee'].sudo().search(
            [
                ("user_id",'=',user_obj.id),
                ("department_id.name",'=',"Auric Initiator"),
            ], limit=1
        )

        if employee_obj:
            return request.redirect("/initiator-dashboard")

        applicant_obj = request.env['hr.applicant'].sudo().search(
            [
                ("partner_id",'=',user_obj.partner_id.id),
            ]
        )

        if applicant_obj:
            return request.redirect("/initiator-dashboard")


        return request.redirect("/become-initiator")


    @http.route('/become-initiator', type='http', auth='user', website=True)
    def become_initiator_perks_render_template(self, **kwargs):
        return request.render('custom_website.become_initiator_desc_template')


    @http.route('/auric-initiator', type='http', auth='user', website=True)
    def auric_initiators_apply_page(self, **kwargs):
        return request.render('custom_website.auric_initiator_apply_template')


    @http.route('/initiator-dashboard', type='http', auth='user', website=True)
    def auric_initiators_dashboard_page(self, **kwargs):
        return request.render('custom_website.auric_initiator_dashboard_page_template')


    @http.route('/initiator-profile', type='http', auth='user', website=True)
    def auric_initiators_profile_page(self, **kwargs):
        return request.render('custom_website.auric_initiator_profile_template')


    @http.route('/api/get-initiator-profile-info', type='http', auth='user', csrf=False, methods=['GET'])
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

        return request.make_json_response({
            "status": 200,
            "employee": employee_data
        })
        
        
    @http.route('/api/employee/print_badge/<int:emp_id>', type='http', auth='user')
    def api_print_badge(self, emp_id):

        emp = request.env['hr.employee'].sudo().browse(emp_id)
        if not emp.exists():
            return request.make_json_response({"error": "Employee not found"})

        report = request.env['ir.actions.report'].sudo().search([
            ('report_name', '=', 'hr.print_employee_badge')
        ], limit=1)

        if not report:
            return request.make_json_response({"error": "Report Action Not Found"})

        # *** Correct old-style Odoo call ***
        pdf_content, _ = report._render_qweb_pdf(
            'hr.print_employee_badge',   # XML-ID
            res_ids=[emp_id],
            data=None
        )

        headers = [
            ('Content-Type', 'application/pdf'),
            ('Content-Length', len(pdf_content))
        ]
        return request.make_response(pdf_content, headers=headers)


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


    # @http.route('/api/submit-initiator-agreement', type='json', auth='user', methods=['POST'], csrf=False)
    # def submit_initiator_signature(self, **kw):
    #     print("I am in submit call")
    #     print(f"KWWW: {kw}")
    #     agreement_text = '''
    #     Please read the agreement carefully before submitting.

    #     By signing below, you confirm that:
    #     1. The information submitted by you is accurate.
    #     2. You agree to comply with the initiator program terms and conditions.
    #     3. You understand that approval may be revoked if any submitted information is found incorrect or misleading.
    #     4. Your digital signature below will be treated as your acceptance of this agreement.
    #     '''

    #     {
    #         "status": 200,
    #         "message": "Agreement submitted successfully"
    #     }

    @http.route('/api/submit-initiator-agreement', type='http', auth='user', methods=['POST'], csrf=False)
    def submit_initiator_signature(self, **kw):
        try:
            raw_data = request.httprequest.data
            payload = json.loads(raw_data.decode('utf-8')) if raw_data else {}

            signature_data = payload.get("signature")
            agreement_text = payload.get("agreement_text")

            if not signature_data:
                return request.make_response(
                    json.dumps({
                        "status": 400,
                        "message": "Signature is required"
                    }),
                    headers=[('Content-Type', 'application/json')],
                    status=400
                )

            if not agreement_text:
                agreement_text = """
                    Please read the agreement carefully before submitting.

                    By signing below, you confirm that:
                    1. The information submitted by you is accurate.
                    2. You agree to comply with the initiator program terms and conditions.
                    3. You understand that approval may be revoked if any submitted information is found incorrect or misleading.
                    4. Your digital signature below will be treated as your acceptance of this agreement.
                """.strip()

            user = request.env.user
            applicant = request.env['hr.applicant'].sudo().search(
                [('partner_id', '=', user.partner_id.id)],
                limit=1
            )

            if not applicant:
                return request.make_response(
                    json.dumps({
                        "status": 404,
                        "message": "Applicant not found"
                    }),
                    headers=[('Content-Type', 'application/json')],
                    status=404
                )

            signature_bytes = self._decode_base64_image(signature_data)
            if not signature_bytes:
                return request.make_response(
                    json.dumps({
                        "status": 400,
                        "message": "Invalid signature image"
                    }),
                    headers=[('Content-Type', 'application/json')],
                    status=400
                )

            pdf_buffer = self._generate_agreement_pdf(
                agreement_text=agreement_text,
                signature_bytes=signature_bytes,
                user_name=user.name or "Initiator"
            )

            pdf_content = pdf_buffer.getvalue()
            pdf_filename = f"initiator_agreement_{user.id}.pdf"
            pdf_base64 = base64.b64encode(pdf_content)

            attachment = request.env['ir.attachment'].sudo().create({
                'name': pdf_filename,
                'type': 'binary',
                'datas': base64.b64encode(pdf_content),
                'mimetype': 'application/pdf',
                'res_model': 'hr.applicant',
                'res_id': applicant.id,
            })

            vals = {
                'agreement': pdf_base64,
            }

            applicant.sudo().write(vals)

            # optional: save raw agreement/signature info on applicant if fields exist
            vals = {}
            if 'x_agreement_text' in applicant._fields:
                vals['x_agreement_text'] = agreement_text
            if 'x_agreement_signed' in applicant._fields:
                vals['x_agreement_signed'] = True
            if 'x_agreement_attachment_id' in applicant._fields:
                vals['x_agreement_attachment_id'] = attachment.id
            if vals:
                applicant.write(vals)

            headers = [
                ('Content-Type', 'application/pdf'),
                ('Content-Length', str(len(pdf_content))),
                ('Content-Disposition', f'attachment; filename="{pdf_filename}"'),
            ]
            return request.make_response(pdf_content, headers=headers)

        except Exception as e:
            return request.make_response(
                json.dumps({
                    "status": 500,
                    "message": f"Failed to generate agreement PDF: {str(e)}"
                }),
                headers=[('Content-Type', 'application/json')],
                status=500
            )

    def _decode_base64_image(self, signature_data):
        try:
            # handles: data:image/png;base64,xxxxx
            if ',' in signature_data:
                signature_data = signature_data.split(',', 1)[1]
            return base64.b64decode(signature_data)
        except Exception:
            return False

    def _generate_agreement_pdf(self, agreement_text, signature_bytes, user_name):
        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)

        page_width, page_height = A4
        left_margin = 20 * mm
        right_margin = 20 * mm
        top_margin = 20 * mm
        bottom_margin = 20 * mm

        usable_width = page_width - left_margin - right_margin
        y = page_height - top_margin

        # Title
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(left_margin, y, "Initiator Agreement")
        y -= 12 * mm

        # User name
        pdf.setFont("Helvetica", 10)
        pdf.drawString(left_margin, y, f"Initiator: {user_name}")
        y -= 8 * mm

        # Agreement text
        pdf.setFont("Helvetica", 11)
        wrapped_lines = self._wrap_text(
            agreement_text.strip(),
            pdf,
            usable_width
        )

        line_height = 6 * mm

        for line in wrapped_lines:
            if y <= bottom_margin + 50 * mm:
                pdf.showPage()
                y = page_height - top_margin
                pdf.setFont("Helvetica", 11)
            pdf.drawString(left_margin, y, line)
            y -= line_height

        y -= 8 * mm

        # Signature label
        if y <= bottom_margin + 35 * mm:
            pdf.showPage()
            y = page_height - top_margin

        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(left_margin, y, "Digital Signature:")
        y -= 8 * mm

        # Signature image
        image_stream = io.BytesIO(signature_bytes)
        image = ImageReader(image_stream)

        sig_width = 70 * mm
        sig_height = 25 * mm

        pdf.drawImage(
            image,
            left_margin,
            y - sig_height,
            width=sig_width,
            height=sig_height,
            preserveAspectRatio=True,
            mask='auto'
        )

        y -= sig_height + 8 * mm

        pdf.setFont("Helvetica", 10)
        pdf.drawString(left_margin, y, f"Signed by: {user_name}")

        pdf.save()
        buffer.seek(0)
        return buffer

    def _wrap_text(self, text, pdf, max_width):
        lines = []
        paragraphs = text.splitlines()

        for para in paragraphs:
            para = para.strip()
            if not para:
                lines.append("")
                continue

            words = re.split(r'\s+', para)
            current_line = ""

            for word in words:
                test_line = word if not current_line else current_line + " " + word
                if pdf.stringWidth(test_line, "Helvetica", 11) <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word

            if current_line:
                lines.append(current_line)

        return lines



    @http.route('/api/add-initiator-bank', type='jsonrpc', auth='user', methods=['POST'], csrf=False)
    def add_initiator_bank(self, **params):
        """ Create Bank Account for Initiator """

        # try:
        payload = json.loads(request.httprequest.data.decode('utf-8'))['params'] if request.httprequest.data else {}
        print(f"Payload: {payload}")
            
            
        user = request.env.user
        partner = user.partner_id
        
        
        bank_obj = request.env["res.bank"].sudo().search(
            [
                ("name","=", payload["bank_name"]),
                ("bic","=", payload["ifsc"]),
            ], limit=1
        )
        
        
        if not bank_obj:
            print(f"Adding new bank")
            bank_obj = request.env["res.bank"].sudo().create({
                "name": payload["bank_name"],
                "bic": payload["ifsc"]
            })
            print(f"New bank created: {bank_obj.id}")
            
        existing_bank = request.env["res.partner.bank"].sudo().search(
            [  
                ("acc_number","=", payload["account_no"]),
                ("partner_id","=", partner.id)
            ]
        )
        
        if existing_bank:
            return {
                "status": 400,
                "message": "Bank account with this number already exists."
            }
        bank_record = request.env["res.partner.bank"].sudo().create({
            "employee_id": payload["employee_id"],
            "acc_holder_name": payload["account_holder"],
            "acc_number": payload["account_no"],
            "bank_id": bank_obj.id,
            "partner_id": partner.id,
        })
        
        request.env['hr.employee'].sudo().browse(payload["employee_id"]).write({
            "bank_account_ids": [(4, bank_record.id)]
        })

        return {
            "status": 200,
            "message": "Bank account added successfully",
            "bank_id": bank_record.id
        }

        # except Exception as e:
        #     return {
        #         "status": 500,
        #         "message": "Server Error, please try again later.",
        #         "error": str(e)
        #     }
        
        
    @http.route("/api/get-initiator-banks", type="http", auth="user", methods=["GET"], csrf=False)
    def get_initiator_banks(self):
        user = request.env.user
        partner = user.partner_id
        
        bank_accounts = request.env["res.partner.bank"].sudo().search(
            [
                ("partner_id","=", partner.id)
            ]
        )
        
        final_banks = []
        
        for bank in bank_accounts:
            final_banks.append(
                {
                    "id": bank.id,
                    "account_holder": bank.acc_holder_name,
                    "account_number": bank.acc_number,
                    "bank_name": bank.bank_id.name,
                    "ifsc": bank.bank_id.bic,
                }
            )
            
        return http.Response(
            json.dumps({
                "status": 200,
                "banks": final_banks
            }),
            content_type="application/json",
            status=200
        )
        
        
    @http.route("/api/delete-initiator-bank", type="http", auth="user", methods=["POST"], csrf=False)
    def delete_initiator_bank(self):
        print(request.httprequest.data)
        payload = json.loads(request.httprequest.data or "{}")
        bank_id = payload['params'].get("bank_id")
        
        print(f"Request to delete bank with ID: {bank_id}")

        if not bank_id:
            return http.Response(
                json.dumps({"status": 400, "message": "Bank ID missing"}),
                content_type="application/json",
                status=400
            )

        # Fetch the bank record
        bank = request.env["res.partner.bank"].sudo().search([("id", "=", bank_id)], limit=1)

        if not bank:
            return http.Response(
                json.dumps({"status": 404, "message": "Bank account not found"}),
                content_type="application/json",
                status=404
            )

        # Ensure the bank belongs to this user
        if bank.partner_id.id != request.env.user.partner_id.id:
            return http.Response(
                json.dumps({"status": 403, "message": "Unauthorized"}),
                content_type="application/json",
                status=403
            )

        # Delete
        bank.sudo().unlink()

        return http.Response(
            json.dumps({"status": 200, "message": "Bank account deleted"}),
            content_type="application/json",
            status=200
        )

        # except Exception as e:
        #     return http.Response(
        #         json.dumps({"status": 500, "message": str(e)}),
        #         content_type="application/json",
        #         status=500
        #     )