from odoo import http
import logging
from odoo.http import request

_logger = logging.getLogger(__name__)

class LocationApi(http.Controller):

    @http.route('/api/get-locations', type='http', auth='public', methods=['GET'], csrf=False)
    def get_locations(self, **kwargs):
        
        _logger.info(f"Params: {kwargs}")

        pincode = kwargs.get("pincode")

        if not pincode:
            # return all locations
            location_objs = request.env['res.partner'].sudo().search([
                ('category_id.name', 'ilike', 'Branch')
            ])
        else:
            location_objs = None

        # Prepare response
        result = []
        for location in location_objs:
            result.append({
                "id": partner.id,
                "name": partner.name,
                "email": partner.email,
                "phone": partner.phone,
                "street": partner.street or "",
                "street2": partner.street2 or "",
                "city": partner.city or "",
                "pincode": partner.zip or "",
                "state": partner.state_id.name if partner.state_id else "",
                "country": partner.country_id.name if partner.country_id else "",
                "tags": partner.category_id.mapped('name')
            })

        return request.make_json_response({
            "status": True,
            "pincode": pincode,
            "count": len(result),
            "data": result
        })