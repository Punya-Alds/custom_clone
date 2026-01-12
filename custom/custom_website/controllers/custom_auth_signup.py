import logging
import werkzeug
from werkzeug.urls import url_encode

from odoo import http, tools, _
from odoo.addons.auth_signup.models.res_users import SignupError
from odoo.addons.web.controllers.home import ensure_db, Home, SIGN_UP_REQUEST_PARAMS, LOGIN_SUCCESSFUL_PARAMS
from odoo.addons.web.models.res_users import SKIP_CAPTCHA_LOGIN
from odoo.addons.base_setup.controllers.main import BaseSetup
from odoo.exceptions import UserError
from odoo.tools.translate import LazyTranslate
from odoo.http import request
from markupsafe import Markup
import json

_lt = LazyTranslate(__name__)
_logger = logging.getLogger(__name__)

LOGIN_SUCCESSFUL_PARAMS.add('account_created')

class CustomAuthHandler(Home):
    '''

    @http.route('/web/signup', type='http', auth='public', website=True, sitemap=False, captcha='signup', list_as_website_content=_lt("Sign Up"))
    def web_auth_signup(self, *args, **kw):
        qcontext = self.get_auth_signup_qcontext()

        if not qcontext.get('token') and not qcontext.get('signup_enabled'):
            raise werkzeug.exceptions.NotFound()

        if 'error' not in qcontext and request.httprequest.method == 'POST':
            try:
                self.do_signup(qcontext)

                # Set user to public if they were not signed in by do_signup
                # (mfa enabled)
                if request.session.uid is None:
                    public_user = request.env.ref('base.public_user')
                    request.update_env(user=public_user)

                # Send an account creation confirmation email
                User = request.env['res.users']
                user_sudo = User.sudo().search(
                    User._get_login_domain(qcontext.get('login')), order=User._get_login_order(), limit=1
                )
                template = request.env.ref('auth_signup.mail_template_user_signup_account_created', raise_if_not_found=False)
                if user_sudo and template:
                    template.sudo().send_mail(user_sudo.id, force_send=True)
                request.update_context(skip_captcha_login=SKIP_CAPTCHA_LOGIN)
                return self.web_login(*args, **kw)
            except UserError as e:
                qcontext['error'] = e.args[0]
            except (SignupError, AssertionError) as e:
                User = request.env['res.users']
                if User.sudo().with_context(active_test=False).\
                        search_count(User._get_login_domain(qcontext.get('login')), limit=1):
                    qcontext["error"] = _("Another user is already registered using this email address.")
                else:
                    _logger.warning("%s", e)
                    qcontext['error'] = _("Could not create a new account.") + Markup('<br/>') + str(e)

        elif 'signup_email' in qcontext:
            user = request.env['res.users'].sudo().search([('email', '=', qcontext.get('signup_email')), ('state', '!=', 'new')], limit=1)
            if user:
                return request.redirect('/web/login?%s' % url_encode({'login': user.login, 'redirect': '/web'}))

        response = request.render('auth_signup.signup', qcontext)
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['Content-Security-Policy'] = "frame-ancestors 'self'"
        return response


    def _prepare_signup_values(self, qcontext):
        values = { key: qcontext.get(key) for key in ('login', 'name', 'password') }
        if not values:
            raise UserError(_("The form was not properly filled in."))
        if values.get('password') != qcontext.get('confirm_password'):
            raise UserError(_("Passwords do not match; please retype them."))
        supported_lang_codes = [code for code, _ in request.env['res.lang'].get_installed()]
        lang = request.env.context.get('lang', '')
        if lang in supported_lang_codes:
            values['lang'] = lang
        return values

    def do_signup(self, qcontext, do_login=True):
        """ Shared helper that creates a res.partner out of a token """
        values = self._prepare_signup_values(qcontext)
        self._signup_with_values(qcontext.get('token'), values, do_login)
        request.env.cr.commit()

    def _signup_with_values(self, token, values, do_login):
        login, password = request.env['res.users'].sudo().signup(values, token)
        credential = {'login': login, 'password': password, 'type': 'password'}
        if do_login:
            request.session.authenticate(request.env, credential)

    '''


    @http.route('/web/signup', type='http', auth='public', website=True,
                sitemap=False, captcha='signup',
                list_as_website_content=_lt("Sign Up"))
    def web_auth_signup(self, *args, **kw):
        _logger.info("🔵 Signup request received. Method=%s Params=%s",
                    request.httprequest.method, kw)

        qcontext = self.get_auth_signup_qcontext()
        _logger.debug("🟡 Signup qcontext initialized: %s", qcontext)

        if not qcontext.get('token') and not qcontext.get('signup_enabled'):
            _logger.warning("🔴 Signup not allowed: no token & signup disabled")
            raise werkzeug.exceptions.NotFound()

        if 'error' not in qcontext and request.httprequest.method == 'POST':
            try:
                _logger.info("🟢 Processing signup for login=%s",
                            qcontext.get('login'))

                self.do_signup(qcontext)

                _logger.info("✅ Signup successful for login=%s",
                            qcontext.get('login'))

                if request.session.uid is None:
                    public_user = request.env.ref('base.public_user')
                    request.update_env(user=public_user)
                    _logger.debug("ℹ️ User reset to public after signup")

                User = request.env['res.users']
                user_sudo = User.sudo().search(
                    User._get_login_domain(qcontext.get('login')),
                    order=User._get_login_order(),
                    limit=1
                )

                if user_sudo:
                    _logger.info(
                        "👤 User record found: id=%s login=%s partner_id=%s",
                        user_sudo.id,
                        user_sudo.login,
                        user_sudo.partner_id.id if user_sudo.partner_id else None
                    )

                template = request.env.ref(
                    'auth_signup.mail_template_user_signup_account_created',
                    raise_if_not_found=False
                )
                if user_sudo and template:
                    template.sudo().send_mail(user_sudo.id, force_send=True)
                    _logger.info("📧 Signup confirmation email sent to user_id=%s",
                                user_sudo.id)

                request.update_context(skip_captcha_login=SKIP_CAPTCHA_LOGIN)
                return self.web_login(*args, **kw)

            except UserError as e:
                _logger.error("❌ Signup UserError: %s", e)
                qcontext['error'] = e.args[0]

            except (SignupError, AssertionError) as e:
                _logger.exception("❌ Signup internal error")
                User = request.env['res.users']
                if User.sudo().with_context(active_test=False).search_count(
                    User._get_login_domain(qcontext.get('login')), limit=1
                ):
                    qcontext["error"] = _(
                        "Another user is already registered using this email address."
                    )
                else:
                    qcontext['error'] = _("Could not create a new account.") + Markup('<br/>') + str(e)

        elif 'signup_email' in qcontext:
            user = request.env['res.users'].sudo().search(
                [('email', '=', qcontext.get('signup_email')),
                ('state', '!=', 'new')],
                limit=1
            )
            if user:
                _logger.info("🔁 Existing user found, redirecting to login: %s",
                            user.login)
                return request.redirect(
                    '/web/login?%s' % url_encode({
                        'login': user.login,
                        'redirect': '/web'
                    })
                )

        response = request.render('auth_signup.signup', qcontext)
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['Content-Security-Policy'] = "frame-ancestors 'self'"
        return response


    def _prepare_signup_values(self, qcontext):
        _logger.debug("🟡 Preparing signup values")

        values = {key: qcontext.get(key) for key in ('login', 'name', 'password')}
        _logger.debug("🟡 Raw signup values: %s", values)

        if not values:
            _logger.error("❌ Signup form empty")
            raise UserError(_("The form was not properly filled in."))

        if values.get('password') != qcontext.get('confirm_password'):
            _logger.warning("❌ Password mismatch for login=%s",
                            values.get('login'))
            raise UserError(_("Passwords do not match; please retype them."))

        supported_lang_codes = [
            code for code, _ in request.env['res.lang'].get_installed()
        ]
        lang = request.env.context.get('lang', '')
        if lang in supported_lang_codes:
            values['lang'] = lang

        _logger.info("✅ Signup values prepared for login=%s",
                    values.get('login'))
        return values


    def do_signup(self, qcontext, do_login=True):
        _logger.info("🟢 Starting do_signup for login=%s",
                    qcontext.get('login'))

        values = self._prepare_signup_values(qcontext)

        self._signup_with_values(qcontext.get('token'), values, do_login)

        request.env.cr.commit()
        _logger.info("💾 Database committed after signup")


    def _signup_with_values(self, token, values, do_login):
        _logger.info("🟢 Creating user via signup() for login=%s",
                    values.get('login'))

        login, password = request.env['res.users'].sudo().signup(values, token)

        _logger.info("✅ res.users created: login=%s", login)

        user = request.env['res.users'].sudo().search(
            [('login', '=', login)],
            limit=1
        )

        if user:
            _logger.info(
                "👤 User confirmed: user_id=%s partner_id=%s",
                user.id,
                user.partner_id.id if user.partner_id else None
            )

            program_obj = request.env['loyalty.program'].sudo().search([("name",'=','NEW50OFF')], limit=1)

            if program_obj:

                coupon = request.env['loyalty.card'].sudo().create(
                    {
                        "points": 1.0,
                        "program_id": program_obj.id,
                        "partner_id": user.partner_id.id
                    }
                )

            # 🎯 THIS IS THE SAFEST PLACE TO CREATE CRM LEAD
            # request.env['crm.lead'].sudo().create({...})

        if do_login:
            credential = {'login': login, 'password': password, 'type': 'password'}
            request.session.authenticate(request.env, credential)
            _logger.info("🔐 User authenticated after signup: %s", login)




#  CUSTOM#################################################################################
    def validate_mobile_in_partner(self, mobile):
        try:
            partner = request.env['res.partner'].sudo().search(
                [('phone', '=', mobile)],
                limit=1
            )
            if partner:
                raise UserError(_("Mobile or Email already exists."))
        except Exception as e:
            raise UserError(_(f"Error in validate_mobile_in_partner: {e}"))


    def send_otp_on_mail_phone(self, mobile, email):
        try:
            import random

            otp = random.randint(111111,999999)
            self.send_otp_on_mail(email, otp)
            self.set_otp_cookie(response, otp)
        except Exception as e:
            raise UserError(_(f"Otp send failed: {e}"))


    def send_otp_on_mail(email, otp):
        try:
            
            subject = 'Your Auric Mills Verification Code'
            body = f"""
                <div style="font-family: Arial, Helvetica, sans-serif; background-color: #f6f6f6; padding: 20px;">
                    <table width="100%" cellpadding="0" cellspacing="0" style="max-width: 520px; margin: 0 auto; background-color: #ffffff; border-radius: 6px;">
                        <tr>
                            <td style="padding: 24px; text-align: center;">
                                <h2 style="margin: 0 0 12px; color: #2c2c2c;">
                                    Verify Your Email
                                </h2>
                                <p style="margin: 0 0 20px; color: #555; font-size: 14px;">
                                    Use the verification code below to complete your Auric Mills registration.
                                </p>

                                <div style="font-size: 28px; font-weight: bold; letter-spacing: 4px; color: #111; padding: 12px 0;">
                                    {otp}
                                </div>

                                <p style="margin: 20px 0 0; color: #777; font-size: 13px;">
                                    This code is valid for a limited time. Do not share it with anyone.
                                </p>

                                <p style="margin: 16px 0 0; color: #999; font-size: 12px;">
                                    If you did not request this, please ignore this email.
                                </p>
                            </td>
                        </tr>
                    </table>

                    <p style="text-align: center; margin-top: 16px; font-size: 12px; color: #aaa;">
                        © Auric Mills
                    </p>
                </div>
                """

            mail = request.env['mail.mail'].create({
                'subject': subject,
                'body_html': body,
                'email_to': email,
            })
            
            if mail:
                mail.send()
            else:
                raise UserError(_(f"Otp send failed on email: {e}"))
        except Exception as e:
            raise UserError(_(f"Otp send failed on email: {e}"))

    
