import json
import base64
from odoo import http
from odoo.http import request


class ApplyController(http.Controller):

    @http.route('/apply-btn', type='http', auth='public', csrf=False, methods=['POST'])
    def apply_btn(self, **kw):
        try:
            print(F"Kwwww: {kw}")
            email = kw.get("email")
            mobile = kw.get("mobile")

            # -----------------------
            # 1️⃣ Basic Validation
            # -----------------------
            if not email and not mobile:
                return self._response(
                    400,
                    "Email or Mobile is required."
                )

            # -----------------------
            # 2️⃣ Check Duplicate Applicant
            # -----------------------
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

            # -----------------------
            # 3️⃣ Fetch Required Records
            # -----------------------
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
                "state": kw.get("state"),
                "experience": kw.get("experience"),
                "department_id": department_obj.id
            }

            applicant = request.env['hr.applicant'].sudo().create(payload)

            partner_obj = request.env['res.partner'].sudo().browse(request.env.user.partner_id.id)

            if partner_obj:
                partner_obj.write({
                    "name": kw.get("partner_name"),
                    "email": email,
                    "phone": mobile
                })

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
