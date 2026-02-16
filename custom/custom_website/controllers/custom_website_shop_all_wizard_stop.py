from odoo import http
from odoo.http import request


class DisableConfigurator(http.Controller):

    @http.route(
        '/website_sale/should_show_product_configurator',
        type='jsonrpc',
        auth='public',
        website=True
    )
    def disable_configurator(self, **kwargs):
        # 👉 always false return karo
        return False