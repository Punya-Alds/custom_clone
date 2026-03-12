from odoo import http
from odoo.http import request
import json
import requests
from .utils import get_secrets_from_system_parameters


class WhatsAppWebhook(http.Controller):

    @http.route('/raise-service-ticket', type='json', auth='public', methods=['POST'], csrf=False)
    def whatsapp_webhook(self):
        
        payload = json.loads(request.httprequest.data.decode('utf-8'))
        print(f"Payload: {payload}")
        
        customer_number = payload['customer']
        issue = payload['text']
        
        if customer_number.startswith('+91'):
            customer_number = customer_number[3:]
        
        
        partner_obj = request.env['res.partner'].sudo().search([
            ('phone', '=', customer_number)
        ], limit=1)
        
        if not partner_obj:
            self.send_message_to_customer(customer_number,"You are not a registered user. Please sign up first.")
            return            
            
        project_obj = request.env['project.project'].sudo().search(
            [
                ("partner_id", '=', partner_obj.id)
            ], limit=1
        )
        
        if not project_obj:
            project_obj = request.env['project.project'].sudo().create({
                "name": f"{partner_obj.name} support",
                "partner_id": partner_obj.id
            })
            
        ticket_obj = request.env['project.task'].sudo().create({
            "name": issue,
            "project_id": project_obj.id,
            "partner_id": partner_obj.id
        })
            
            
        self.send_message_to_customer(
            customer_number=customer_number,
            message="We have updated about your issue to support team. We will get back to you soon.")
        

        return json.dumps({
            "status": "success",
            "message": "Ticket created"
        })
        
    def send_message_to_customer(self, customer_number, message):
        secrets = get_secrets_from_system_parameters(["my_number", "wappie_api_key"])

        payload = {
            "from": f"+91{secrets.get('my_number')}",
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
    
    
    @http.route('/get-my-order', type='json', auth='public', methods=['POST'], csrf=False)
    def get_my_order(self):
            payload = json.loads(request.httprequest.data.decode('utf-8'))
            print(f"Payload: {payload}")

            customer_number = payload.get('customer')
            text = payload.get('text')
            if customer_number.startswith('+91'):
                customer_number = customer_number[3:]

            partner_obj = request.env['res.partner'].sudo().search([
                ('phone', '=', customer_number)
            ], limit=1)

            print(f"Partner obj: {partner_obj}")

            if not partner_obj:
                self.send_message_to_customer(customer_number, "You are not a registered user. Please sign up first.")
                return 

            # Search last 5 orders for this partner
            orders = request.env['sale.order'].sudo().search([
                ('partner_id', '=', partner_obj.id)
            ], order='create_date desc', limit=5)

            if not orders:
                self.send_message_to_customer(customer_number,"You have no orders yet.")
                return {
                    "status": "success",
                    "message": "No orders found"
                }

            
            message_lines = ["Your Recent Orders:"]
            is_any_order = False

            for order in orders:

                if order.state in ['sale','cancel']:
                    is_any_order = True
                    # Delivery address for this order
                    address = f"{order.partner_shipping_id.street}, {order.partner_shipping_id.city}"
                    print(f"Address: {address}")

                    total_products = sum(line.product_uom_qty for line in order.order_line)
                    delivery_status = order.state

                    # Create full message for this order
                    order_message = (
                        f"Order ID: {order.name}\n"
                        f"Status: {delivery_status}\n"
                        f"Total Products: {int(total_products)}\n"
                        f"Total Amount: ₹{order.amount_total}\n"
                        f"Date: {order.date_order}\n"
                        f"Address: {address}\n"
                    )

                    # Append the full message as a single string
                    message_lines.append(order_message)

            # Combine all orders into final message
            final_message = "\n".join(message_lines)
                   

            self.send_message_to_customer(customer_number, final_message if is_any_order else "You have no orders yet.")

            return {
                "status": "success",
                "message": "Order details sent"
                }