from odoo import http
from odoo.addons.website_sale.controllers.main import WebsiteSale
from odoo.http import request, route
from odoo.tools.translate import LazyTranslate, _
_lt = LazyTranslate(__name__)

class CustomShopPayment(WebsiteSale):

    @route('/shop/payment', type='http', auth='public', website=True, sitemap=False, list_as_website_content=_lt("Shop Payment"))
    def shop_payment(self, **post):
        """ Payment step. This page proposes several payment means based on available
        payment.provider. State at this point :

         - a draft sales order with lines; otherwise, clean context / session and
           back to the shop
         - no transaction in context / session, or only a draft one, if the customer
           did go to a payment.provider website but closed the tab without
           paying / canceling
        """
        print(F"Post: {post}")
        order_sudo = request.cart

        if redirection := self._check_cart_and_addresses(order_sudo):
            return redirection

        order_sudo._recompute_cart()
        render_values = self._get_shop_payment_values(order_sudo, **post)
        render_values['only_services'] = order_sudo and order_sudo.only_services

        if render_values['errors']:
            render_values.pop('payment_methods_sudo', '')
            render_values.pop('tokens_sudo', '')

        render_values.update(request.website._get_checkout_step_values())

        return request.render("website_sale.payment", render_values)


    def _check_pickup_details(self, order):
        if order.carrier_id.delivery_type == 'in_store':
            if not order.pickup_date or not order.pickup_time:
                raise ValidationError(
                    "Pickup date and time slot are required for Self Collect."
                )
            if order.pickup_date <= date.today():
                raise ValidationError(
                    "Pickup date must be from tomorrow onwards."
                )

            print(f"")




class PickupController(http.Controller):

    @http.route('/shop/set_pickup_details', type='json', auth='public', website=True)
    def set_pickup_details(self, pickup_date, pickup_time):
        order = request.website.sale_get_order()
        if order:
            order.write({
                'pickup_date': pickup_date,
                'pickup_time': pickup_time,
            })
        return True