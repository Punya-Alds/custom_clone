from odoo.http import request
from odoo.tools import _, html2plaintext
import requests
import json
import base64
from odoo.exceptions import UserError

def get_image_url_doc(doc, model):
    print(f'Name: {doc.name}')
    request.env.cr.execute(f"SELECT * FROM ir_attachment WHERE res_id = {doc.id} AND res_model = '{model}' AND name = 'image_1920'")
    attachments = request.env.cr.fetchall()
    print(f"Attachments: {attachments}")

    attachment = request.env['ir.attachment'].sudo().browse(attachments[0][0])

    print(f"Attachment11111: {attachment}")


    if not attachment or attachment.mimetype == "image/svg+xml":
        return "custom_website/static/src/img/user.png"
    
    if not attachment.access_token:
        attachment.generate_access_token()
        
    url = f"web/content/{attachment.id}?access_token={attachment.access_token}&download=false&mimetype={attachment.mimetype}"
                    
    return url



def get_auric_initiator_data(employee_obj):

    employee_data = {
            "id": employee_obj.id,
            "partner_id": employee_obj.user_id.partner_id.id if employee_obj.user_id and employee_obj.user_id.partner_id else 0,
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


def send_message_on_mail(email, subject, body):
    try: 
        
        mail = request.env['mail.mail'].sudo().create({
            'subject': subject,
            'body_html': body,
            'email_to': email,
            'email_from': 'care@auricmills.com'
        })
        
        if mail:
            mail.send()
        else:
            raise UserError(_(f"Message send failed on email: {e}"))
    except Exception as e:
        raise UserError(_(f"Message send failed on email: {e}"))



def send_message_to_customer(customer_number, message):
    secrets = get_secrets_from_system_parameters(["my_number", "wappie_api_key"])

    payload = {
        "from": f"{secrets.get('my_number')}",
        "to": customer_number,
        "type": "text",
        "text": {"body":message}
        
    }

    headers = {
        "Content-Type": "application/json",
        "X-API-Key": secrets.get("wappie_api_key")
    }
    
    print(f"Headers: {headers}")

    response = requests.post("https://api.wappie.in/v2/whatsapp/messages/sendDirectly", headers=headers, data=json.dumps(payload))
    
    print(f"Response: {response}")
    try:
        response_data = response.json()
        print(f"Response Data: {response_data}")
    except ValueError:
        response_data = {"error": "Invalid response from API", "status_code": response.status_code}
        
    print(f"Response Data111: {response_data}")

    return response_data



def send_whatsapp_message_to_customer_with_attachment(customer_number, message, attachment):
    
    secrets = get_secrets_from_system_parameters(["my_number", "wappie_api_key"])

    payload = {
        "from": secrets.get("my_number"),
        "to": customer_number,
        "type": "media",
        "media": {
            "caption": message,
            "filename": "invoice.pdf",
            "document": base64.b64encode(attachment).decode("utf-8")
        }
    }

    headers = {
        "Content-Type": "application/json",
        "X-API-Key": secrets.get("wappie_api_key")
    }

    response = requests.post(
        "https://api.wappie.in/v2/whatsapp/messages/sendDirectly",
        headers=headers,
        data=json.dumps(payload)
    )

    print("Response:", response.status_code, response.text)
    return response.json()