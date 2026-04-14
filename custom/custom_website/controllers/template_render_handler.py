from odoo import http
from odoo.http import request

class TemplateRenderHandler(http.Controller):

    @http.route("/", type="http", auth="public", csrf=False, website=True)
    def render_home_template(self):
        return request.render("custom_website.website_homepage")

    @http.route("/quick-buy", type="http", auth="public", csrf=False, website=True)
    def render_quick_buy_template(self):
        return request.render("custom_website.website_quick_buy")


    @http.route("/our-story", type="http", auth="public", csrf=False, website=True)
    def render_our_story_template(self):
        return request.render("custom_website.website_our_story")
    
    
    @http.route("/connect-us", type="http", auth="public", csrf=False, website=True)
    def render_connect_us_template(self):
        return request.render("custom_website.website_connect_us")
    
    @http.route("/auric-circle", type="http", auth="public", csrf=False, website=True)
    def render_auric_circle_template(self):
        return request.render("custom_website.website_auric_circle")

    @http.route("/my/invoices?filterby=invoices", type="http", auth="public", csrf=False, website=True)
    def render_auric_circle_template(self):
        return request.render("portal_my_invoices_custom")    

        