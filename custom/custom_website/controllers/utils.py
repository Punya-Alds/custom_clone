from odoo.http import request
from odoo.tools import html2plaintext

def get_image_url_doc(doc, model):
    request.env.cr.execute(f"SELECT * FROM ir_attachment WHERE res_id = {doc.id} AND res_model = '{model}'")
    attachments = request.env.cr.fetchall()

    attachment = request.env['ir.attachment'].sudo().browse(attachments[0][0])


    if not attachment:
        return "/custom_website/static/src/img/user.png"
    
    if not attachment.access_token:
        attachment.generate_access_token()
        
    url = f"/web/content/{attachment.id}?access_token={attachment.access_token}&download=false&mimetype={attachment.mimetype}"
                    
    return url


def get_auric_initiator_data(employee_obj):

    employee_data = {
            "id": employee_obj.id,
            "partner_id": employee_obj.user_id.partner_id.id,
            # "user_id": employee_obj.user_id.id,
            "name": employee_obj.name or "",
            "work_email": employee_obj.work_email or "",
            "work_phone": employee_obj.work_phone or "",
            "profession": employee_obj.study_field or "",
            "experience": employee_obj.experience or "0",
            "wage": int(employee_obj.wage) or 0,
            "state": employee_obj.private_state_id.name or "",
            "city": employee_obj.private_city or "",
            "profile_image": get_image_url_doc(employee_obj, 'hr.employee'),
            "referral_code": employee_obj.barcode
        }

    resume_line_obj = request.env['hr.resume.line'].sudo().search(
            [("employee_id", '=', employee_obj.id)],
            limit=1
        )


    if resume_line_obj:
            profession_obj = {
                "name": resume_line_obj.name or "",
                "description": html2plaintext(resume_line_obj.description or ""),
                "date_start": resume_line_obj.date_start.isoformat() if resume_line_obj.date_start else "",
            }
            employee_data['profession_info'] = profession_obj


    return employee_data

def get_inititator_working_hours(employee_obj):

    if not employee_obj.resource_calendar_id:
        return []

    hours_objs = request.env['resource.calendar.attendance'].sudo().search(
        [
            ("calendar_id",'=', employee_obj.resource_calendar_id.id)
        ]
    )

    if not hours_objs:
        return []

    hours = []

    for hour in hours_objs:
        hours.append(
            {
                "day": hour.name,
                "start": hour.hour_from,
                "end": hour.hour_to
            }
        )


    return hours



def get_secrets_from_system_parameters(keys_list):

    print(F"Keys List: {keys_list}")

    keys = {}

    for key in keys_list:
        keys[key] = None

    print(f"Keys: {keys}")
            
    for key, value in keys.items():
        key_obj = request.env['ir.config_parameter'].sudo().search(
            [
                ("key",'=', key),
            ],
            limit=1
        )

        if key_obj:
            keys[key] = key_obj.value


    return keys