from odoo import http
from odoo.http import request
import base64
import json

class ApplicantAPI(http.Controller):

    @http.route('/apply-btn', type='http', auth='public', csrf=False, methods=['POST'])
    def apply_btn(self , **kw):
        try:

            job = request.env['hr.job'].sudo().search([('name', '=', 'Auric Initiator')], limit=1)

            files = request.httprequest.files
            
            stage = request.env['hr.recruitment.stage'].sudo().search(
                [
                    ("name",'=','New')
                ], limit=1
            )
            payload = {
                "partner_name": kw.get("partner_name"),
                "email_from": kw.get("email"),
                "partner_phone": kw.get("mobile"),
                "x_studio_address_1": kw.get("address"),
                "x_studio_fee": kw.get("fee"),
                "x_studio_degree_2": self.to_base64(files.get("degree")),
                "x_avatar_image": self.to_base64(files.get("photography")),
                "applicant_notes": kw.get("short_description"),
                "job_id": job.id if job else None,
                "stage_id": stage.id
            }

            applicant = request.env['hr.applicant'].sudo().create(payload)

            return http.Response(
                json.dumps({"status": 200, "applicant": applicant.id}),
                content_type="application/json",
                status=200
            )

        except Exception as e:
            return http.Response(
                json.dumps({"status": 500, "error": str(e)}),
                content_type="application/json",
                status=500
            )


    def to_base64(self, file):
        if not file:
            return False
        return base64.b64encode(file.read())
