import json
import logging
from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)

class InitialsHandler(http.Controller):

    @http.route('/web/is-user', type='http', auth='public', csrf=False)
    def is_user_logged_in(self):
        try:
            user = request.env.user
            is_logged_in = not user._is_public()

            _logger.info(
                "User check | uid=%s | login=%s | logged_in=%s",
                user.id,
                user.login,
                is_logged_in
            )

            return http.Response(
                json.dumps({
                    "status": 200,
                    "user": is_logged_in
                }),
                content_type='application/json',
                status=200
            )

        except Exception as e:
            _logger.exception("Error checking user login")
            return http.Response(
                json.dumps({
                    "status": 500,
                    "user": None
                }),
                content_type='application/json',
                status=500
            )

    @http.route('/fetch-initials', type='http', auth='user', csrf=False)
    def fetch_initials(self):
        try:
            current_user = request.env.user
            _logger.info(f"Current User: {current_user.partner_id.name}")

            # fetch quotation sale order
            quotation_sale_order_obj = request.env['sale.order'].sudo().search(
                [
                    ("partner_id",'=',current_user.partner_id.id),
                    ("state",'=','draft'),
                    ("website_id",'!=',None)
                ]
            )

            _logger.info(f"Current Order: {quotation_sale_order_obj}")


            quotation_lines = []

            if quotation_sale_order_obj:
                # fetch quotation line
                quotation_sale_order_obj_lines = request.env['sale.order.line'].sudo().search(
                    [
                        ("order_id",'=',quotation_sale_order_obj.id)
                    ]
                )

                _logger.info(f"Order lines: {quotation_sale_order_obj_lines}")

                if quotation_sale_order_obj_lines:
                    for line in quotation_sale_order_obj_lines:
                        quotation_lines.append(
                            {
                                "line_id": line.id,
                                "order_id": line.order_id.id,
                                "product_id": line.product_id.id
                            }
                        )


            # final response
            final_response = {
                "order": quotation_sale_order_obj.id,
                "lines": quotation_lines
            }

            _logger.info(f"Final Response: {final_response}")

            return http.Response(
                json.dumps(final_response),
                content_type='application/json',
                status=200
            )

        except Exception as e:
            _logger.exception(f"Error fetching initials: {e}")
            return http.Response(
                json.dumps({
                    "message": f"Error fetching initials: {e}",
                    "order": None,
                    "lines": None
                }),
                content_type='application/json',
                status=400
            )

