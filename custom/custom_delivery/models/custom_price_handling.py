from odoo import models, _
import requests
from urllib.parse import quote_plus
import math 


import re
from odoo.exceptions import UserError


class DeliveryCarrier(models.Model):
    _inherit = 'delivery.carrier'


    def rate_shipment(self, order):
        ''' Compute the price of the order shipment

        :param order: record of sale.order
        :returns: a dict with structure
          ::

            {'success': boolean,
             'price': a float,
             'error_message': a string containing an error message,
             'warning_message': a string containing a warning message}
        :rtype: dict
        '''
        # TODO maybe the currency code?
        self.ensure_one()
        if hasattr(self, '%s_rate_shipment' % self.delivery_type):
            res = getattr(self, '%s_rate_shipment' % self.delivery_type)(order)
            # apply fiscal position
            company = self.company_id or order.company_id or self.env.company
            res['price'] = self.product_id._get_tax_included_unit_price(
                company,
                company.currency_id,
                order.date_order,
                'sale',
                fiscal_position=order.fiscal_position_id,
                product_price_unit=res['price'],
                product_currency=company.currency_id
            )
            # apply margin on computed price
            res['price'] = self._apply_margins(res['price'], order)
            # save the real price in case a free_over rule overide it to 0
            res['carrier_price'] = res['price']
            # free when order is large enough
            amount_without_delivery = order._compute_amount_total_without_delivery()
            if (
                res['success']
                and self.free_over
                and self.delivery_type != 'base_on_rule'
                and self._compute_currency(order, amount_without_delivery, 'pricelist_to_company') >= self.amount
            ):
                res['warning_message'] = _('The shipping is free since the order amount exceeds %.2f.', self.amount)
                res['price'] = 0.0

            res['price'] = self.calculate_delivery_price(order)
            return res
        else:
            return {
                'success': False,
                'price': 0.0,
                'error_message': _('Error: this delivery method is not available.'),
                'warning_message': False,
            }


    def calculate_delivery_price(self, order):
        try:
            if not self.allow_cash_on_delivery:
                return 0.0

            zip_code = order.partner_shipping_id.zip
            is_jaipur = zip_code.startswith(("302", "303"))

            if is_jaipur:

                print(f"Order amount: {order.amount_total}")
                if order.amount_total > 1450:
                    return 0.0

                origin_lat = 26.8905409
                origin_long = 75.7941201

                '''origin_location_obj = request.env['res.partner'].sudo().search([
                    ('category_id.name', 'ilike', 'Origin')
                ], limit=1)

                if origin_location_obj and origin_location_obj.partner_latitude and origin_location_obj.partner_longitude:
                    origin_lat = origin_location_obj.partner_latitude
                    origin_long = origin_location_obj.partner_longitude
                else:
                    origin_lat = 26.8905409
                    origin_long = 75.7941201'''

                destination_lat, destination_long = self.get_destination_lat_long(order)
                delivery_charge =  self.calculate_intercity_price(origin_lat,origin_long,destination_lat,destination_long)
                    
                return delivery_charge
            return self.calculate_intracity_price(order)
        except Exception as e:
            print(f"Error: {e}")
            return 0.0


    '''def get_destination_lat_long(self, order):
        partner = order.partner_shipping_id

        if not partner:
            raise ValueError("No delivery address selected on order")

        # Build address safely from partner fields
        address_parts = filter(None, [
            partner.street,
            partner.street2,
            partner.city,
            partner.state_id.name if partner.state_id else None,
            partner.zip,
            partner.country_id.name if partner.country_id else None,
        ])

        address = ", ".join(address_parts)

        print(f"Address: {address}")

        url = (
            "https://nominatim.openstreetmap.org/search"
            f"?q={quote_plus(address)}&format=json&limit=1"
        )

        resp = requests.get(
            url,
            headers={"User-Agent": "Odoo"},
            timeout=10
        ).json()

        if not resp:
            raise ValueError("Unable to geocode delivery address")

        lat = float(resp[0]["lat"])
        lon = float(resp[0]["lon"])

        return lat, lon'''


    def get_destination_lat_long(self, order):
        partner = order.partner_shipping_id
        if not partner:
            raise UserError("Delivery address not selected")

        # -------------------------------------------------
        # 1️⃣ Use cached coordinates if already available
        # -------------------------------------------------
        if partner.partner_latitude and partner.partner_longitude:
            return partner.partner_latitude, partner.partner_longitude

        # -------------------------------------------------
        # 2️⃣ Try Odoo built-in geolocation (BEST OPTION)
        # -------------------------------------------------
        try:
            partner.geo_localize()
        except Exception:
            pass

        if partner.partner_latitude and partner.partner_longitude:
            return partner.partner_latitude, partner.partner_longitude

        # -------------------------------------------------
        # 3️⃣ Manual geocode with aggressive cleanup
        # -------------------------------------------------
        def clean(value):
            if not value:
                return None
            # Remove Plus Codes
            value = re.sub(r'\b[A-Z0-9]{4}\+[A-Z0-9]{2,}\b', '', value)
            # Remove POI-like long strings
            if len(value.split()) > 8:
                return None
            return value.strip()

        address_parts = [
            clean(partner.street),
            clean(partner.street2),
            partner.zip,  # PIN code = highest priority in India
            partner.city,
            partner.state_id.name if partner.state_id else None,
            partner.country_id.name if partner.country_id else None,
        ]

        address = ", ".join(filter(None, address_parts))

        if not address:
            return self._fallback_city_lat_long(partner)

        url = (
            "https://nominatim.openstreetmap.org/search"
            f"?q={quote_plus(address)}"
            "&format=json"
            "&limit=1"
            "&countrycodes=in"
        )

        try:
            resp = requests.get(
                url,
                headers={"User-Agent": "Odoo-Delivery-Geo"},
                timeout=10
            ).json()
        except Exception:
            resp = []

        if resp:
            lat = float(resp[0]["lat"])
            lon = float(resp[0]["lon"])

            # Cache it for future checkouts
            partner.write({
                "partner_latitude": lat,
                "partner_longitude": lon,
            })

            return lat, lon

        # -------------------------------------------------
        # 4️⃣ City-level fallback (last reliable option)
        # -------------------------------------------------
        return self._fallback_city_lat_long(partner)


    def _fallback_city_lat_long(self, partner):
        if not partner.city or not partner.state_id:
            raise UserError(
                "Unable to calculate delivery distance. Please complete your address."
            )

        query = f"{partner.city}, {partner.state_id.name}, India"

        url = (
            "https://nominatim.openstreetmap.org/search"
            f"?q={quote_plus(query)}"
            "&format=json"
            "&limit=1"
            "&countrycodes=in"
        )

        resp = requests.get(
            url,
            headers={"User-Agent": "Odoo-Delivery-Geo"},
            timeout=10
        ).json()

        if not resp:
            raise UserError(
                "Delivery location could not be determined. Please refine your address."
            )

        return float(resp[0]["lat"]), float(resp[0]["lon"])


    def calculate_intercity_price(self,origin_lat,origin_long,destination_lat,destination_long):
        km_distance = self.haversine_distance(origin_lat,origin_long,destination_lat,destination_long)
        print(F"KM: {km_distance}")
        return 10 * (km_distance + 2.0)


    def calculate_intracity_price(self, order):
        total_kg = 0
        flour_lines = order.order_line.filtered(lambda l: 'Flour' in l.product_id.name)

        for line in flour_lines:
            variant_labels = ", ".join(
                line.product_id.product_template_attribute_value_ids.mapped('name')
            )

            print(
                "Product:", line.product_id.product_tmpl_id.name,
                "| Variant:", variant_labels,
                "| Qty:", line.product_uom_qty
            )

            if variant_labels == "1 Kg":
                total_kg = total_kg + (1 * line.product_uom_qty)
            elif variant_labels == "5 Kg":
                total_kg = total_kg + (5 * line.product_uom_qty)

        print(F"Total KG: {total_kg}")
        return 70 * total_kg


    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculate the great-circle distance between two points
        on the Earth specified in decimal degrees.
        Returns distance in kilometers.
        """
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))

        r = 6371
        return c * r


        


