from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.addons.custom_website.controllers.utils import send_whatsapp_message_to_customer_with_attachment

class CustomAccountMove(models.Model):
    _inherit = 'account.move'
    
    # def send_invoice_via_whatsapp(self):
    #     self.ensure_one()

    #     wizard = self.env['account.move.send']
        
    #     print(f"Wizard: {wizard}")

    #     report = wizard._get_default_pdf_report_id(self)
        
    #     print(f"Report: {report}")

    #     report_action = report.report_action(self, config=False)
        
    #     print(f"Report Action: {report_action}")

    #     action = self._get_action_with_base_document_layout_configurator(report_action)
        
    #     print(f"Action: {action}")

    #     return action
    
    def send_invoice_via_whatsapp(self):
        self.ensure_one()
        print("\n================= SEND INVOICE VIA WHATSAPP =================")

        wizard = self.env['account.move.send']
        print(f"[DEBUG] Wizard Object: {wizard}")

        report = wizard._get_default_pdf_report_id(self)
        print(f"[DEBUG] Default PDF Report: {report}")

        if not report:
            print("[ERROR] No report found!")
            raise UserError("No default PDF report found.")

        print("[DEBUG] Rendering PDF correctly...")
        pdf_content, out_format = report._render_qweb_pdf(res_ids=[self.id])
        print(f"[DEBUG] PDF Rendered. Bytes: {len(pdf_content)} | Format: {out_format}")

        customer = self.partner_id
        print(f"[DEBUG] Customer: {customer.name}, Mobile: {customer.mobile}")

        if not customer.mobile:
            print("[ERROR] Customer has no mobile number!")
            raise UserError("Customer does not have a mobile number.")

        message = f"Here is your invoice #{self.name}"

        print(f"[DEBUG] Sending WhatsApp message to {customer.mobile}...")

        response = send_whatsapp_message_to_customer_with_attachment(
            customer.mobile,
            message,
            pdf_content
        )

        print(f"[DEBUG] WhatsApp Response: {response}")
        print("================= DONE SENDING WHATSAPP =================\n")

        return True