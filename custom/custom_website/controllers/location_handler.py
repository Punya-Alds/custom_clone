from odoo import http
import logging
from odoo.http import request

_logger = logging.getLogger(__name__)

class LocationApi(http.Controller):

    @http.route('/api/get-locations', type='http', auth='public', methods=['GET'], csrf=False)
    def get_locations(self, **kwargs):
        
        _logger.info(f"Params: {kwargs}")

        pincode = kwargs.get("pincode")

        category_objs = request.env['res.partner.category'].sudo().search(
            [
                ("name",'in',['Operational','Under Development','Under Planning'])
            ]
        )

        if not pincode:
            # return all locations
            location_objs = request.env['res.partner'].sudo().search([
                ('category_id', 'in', category_objs.ids)
            ])
            print(f"Location objs: {location_objs}")
        else:
            category_objs = request.env['res.partner.category'].sudo().search(
                [
                    ("name",'in',['Operational'])
                ]
            )
            location_objs = request.env['res.partner'].sudo().search([
                ('category_id', 'in', category_objs.ids)
            ])

        # Prepare response
        result = []
        for location in location_objs:
            result.append({
                "id": location.id,
                "name": location.name,
                "email": location.email,
                "phone": location.phone,
                "street": location.street or "",
                "street2": location.street2 or "",
                "city": location.city or "",
                "pincode": location.zip or "",
                "state": location.state_id.name if location.state_id else "",
                "country": location.country_id.name if location.country_id else "",
                "tags": location.category_id.mapped('name'),
                "lat": location.partner_latitude,
                "long": location.partner_longitude
            })

        return request.make_json_response({
            "status": True,
            "data": result
        })