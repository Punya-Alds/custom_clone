from odoo import http
import json
from odoo.http import request
import logging

_logger = logging.getLogger(__name__)

class MembershipController(http.Controller):

    @http.route('/api/membership-products', type='http', auth='public', website=True, csrf=False)
    def get_memberships(self):
        try:
            product_objs = request.env['product.template'].sudo().search([
                ('recurring_invoice', '=', True),
                # ('website_published', '=', True),
            ])

            print(f"Products: {product_objs}")

            products =  [{
                'id': p.id,
                'name': p.name,
                'price': p.list_price,
                'description': p.description_sale,
                'variant_id': p.product_variant_id.id,
            } for p in product_objs]

            print(f"Final product: {products}")

            return http.Response(
                json.dumps({"products": products}),
                content_type='application/json',
                status=200
            )
        except Exception as e:
            _logger.exception("Error fetching membership products")
            return http.Response(
                json.dumps({
                    "message": "Internal server error",
                    "products": []
                }),
                content_type='application/json',
                status=500
            )