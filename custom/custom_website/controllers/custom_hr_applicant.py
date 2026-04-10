import json
import base64
from odoo import http
from odoo.http import request
from .utils import send_message_to_customer, send_message_on_mail
from odoo.addons.custom_website.data.become_auric_initiator_mail_template import subject, body


class ApplyController(http.Controller):
    
    @http.route('/get-countries', type='http', auth='public', csrf=False, methods=['GET'])
    def get_countries(self):
        countries_obj = request.env['res.country'].sudo().search([])
        
        countries = []
        
        for country in countries_obj:
            data = {
                "id": country.id,
                "name": country.name,
                "code": country.code,
                "phone_code": country.phone_code
            }
            
            countries.append(data)
            
        return http.Response(
            json.dumps({
                "status": 200,
                "countries": countries
            }),
            content_type="application/json",
            status=200
        )
        

    @http.route('/apply-btn', type='http', auth='public', csrf=False, methods=['POST'])
    def apply_btn(self, **kw):
        try:
            print(F"Kwwww: {kw}")
            email = kw.get("email")
            mobile = f"{kw.get('prefix')}{kw.get('mobile')}"

            if not email and not mobile:
                return self._response(
                    400,
                    "Email or Mobile is required."
                )

            domain = [
                ('active', '=', True),
                '|',
                ('email_from', '=', email),
                ('partner_phone', '=', mobile)
            ]

            exists = request.env['hr.applicant'].sudo().search_count(domain)

            if exists:
                return self._response(
                    400,
                    "Applicant already exists with this email or mobile."
                )

            job = request.env['hr.job'].sudo().search(
                [('name', '=', 'Auric Initiator')],
                limit=1
            )

            if not job:
                return self._response(500, "Job position not configured.")

            stage = request.env['hr.recruitment.stage'].sudo().search(
                [('name', '=', 'New')],
                limit=1
            )

            if not stage:
                return self._response(500, "Recruitment stage not configured.")


            files = request.httprequest.files

            degree_file = self._to_base64(files.get("degree"))
            photo_file = self._to_base64(files.get("photography"))

            department_obj = request.env['hr.department'].sudo().search(
                [
                    ("name",'=','Auric Initiator')
                ], limit=1
            )

            payload = {
                "partner_name": kw.get("partner_name"),
                "email_from": email,
                "partner_phone": mobile,
                'partner_id': request.env.user.partner_id.id,
                "address": kw.get("address"),
                "fee": kw.get("fee"),
                "degree": degree_file,
                "x_avatar_image": photo_file,
                "applicant_notes": kw.get("short_description"),
                "job_id": job.id,
                "stage_id": stage.id,
                "profession": kw.get("profession"),
                "applicant_user_id": request.env.user.id,
                "city": kw.get("city"),
                "country": kw.get("country"),
                "state": kw.get("state"),
                "experience": kw.get("experience"),
                "department_id": department_obj.id
            }

            applicant = request.env['hr.applicant'].sudo().create(payload)

            # partner_obj = request.env['res.partner'].sudo().browse(request.env.user.partner_id.id)

            # if partner_obj:
            #     partner_obj.write({
            #         "name": kw.get("partner_name"),
            #         "email": email,
            #         "phone": mobile
            #     })
            
            
            # send_message_on_mail(
            #     email=email,
            #     subject=subject,
            #     body=body
            # )
            
            # send_message_to_customer(
            #     customer_number=mobile,
            #     message=f'''
            #     Hi {kw.get("partner_name")},
            #         Your application for the Auric Initiator Program has been received. Our team is now verifying your details.

            #         Once approved, you will receive:
            #         • Free Auric flour sample
            #         • Your referral code + QR
            #         • E-Guide & E-Agreement
            #         • Social media templates

            #         As an approved Initiator, you earn:
            #         • Lifetime commission on your client’s future orders
            #         • Client gets free Auric Gold Membership (₹500 value)
            #         • Eligibility for expert empanelment & referrals
            #         • ₹1 per like for tagged posts
            #         • ₹200 cashback for every initiator you add
            #         • Monthly incentives (5%–15%)

            #         We’ll update you once verification is complete.
            #         For support: care@auricmills.com

            #         — Auric Mills
            #     '''
                
            # )
            
            

            return http.Response(
                json.dumps({
                    "status": 200,
                    "message": "Application submitted successfully.",
                    "applicant_id": applicant.id
                }),
                content_type="application/json",
                status=200
            )

        except Exception as e:
            return self._response(500, str(e))

    # -----------------------------------
    # Utility Response Function
    # -----------------------------------
    def _response(self, status_code, message):
        return http.Response(
            json.dumps({
                "status": status_code,
                "error": message
            }),
            content_type="application/json",
            status=status_code
        )

    # -----------------------------------
    # Safe Base64 Converter
    # -----------------------------------
    def _to_base64(self, file):
        if not file:
            return False
        file.seek(0)
        return base64.b64encode(file.read()).decode('utf-8')
