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

_lt = LazyTranslate(__name__)
_logger = logging.getLogger(__name__)

LOGIN_SUCCESSFUL_PARAMS.add('account_created')

class CustomAuthHandler(Home):


    @http.route('/web/signup', type='http', auth='public', website=True, sitemap=False, captcha='signup', list_as_website_content=_lt("Sign Up"))
    def web_auth_signup(self, *args, **kw):
        print(f"Sign up called")
        print(f"Args: {args}")
        print(f"kw: {kw}")
        qcontext = self.get_auth_signup_qcontext()
        qcontext['mobile'] = kw.get("mobile")
        print(f"Context: {qcontext}")

        if not qcontext.get('token') and not qcontext.get('signup_enabled'):
            raise werkzeug.exceptions.NotFound()

        if 'error' not in qcontext and request.httprequest.method == 'POST':
            try:
                print(f"Initiating Sign up process")
                self.do_signup(qcontext)
                print(f"Sign up process done")
                return request.render('custom_website.otp_verify_template', qcontext)

                # Set user to public if they were not signed in by do_signup
                # (mfa enabled)
                print(f"1111111111111111")
                '''if request.session.uid is None:
                    print(f"222222222222222222")
                    public_user = request.env.ref('base.public_user')
                    request.update_env(user=public_user)

                # Send an account creation confirmation email
                print(f"3333333333333333")
                User = request.env['res.users']
                user_sudo = User.sudo().search(
                    User._get_login_domain(qcontext.get('login')), order=User._get_login_order(), limit=1
                )
                print(f"4444444444444444444444: {user_sudo}")
                template = request.env.ref('auth_signup.mail_template_user_signup_account_created', raise_if_not_found=False)
                print(f"5555555555555555")
                if user_sudo and template:
                    print(f"6666666666666666666")
                    template.sudo().send_mail(user_sudo.id, force_send=True)
                request.update_context(skip_captcha_login=SKIP_CAPTCHA_LOGIN)
                print(f"777777777777777777777")
                return self.web_login(*args, **kw)'''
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
            print(f"Going in elif")
            user = request.env['res.users'].sudo().search([('email', '=', qcontext.get('signup_email')), ('state', '!=', 'new')], limit=1)
            print(f"User: {user}")
            if user:
                print(f"88888888888888888888888")
                return request.redirect('/web/login?%s' % url_encode({'login': user.login, 'redirect': '/web'}))

        response = request.render('auth_signup.signup', qcontext)
        print(f"Final Response: {response}")
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['Content-Security-Policy'] = "frame-ancestors 'self'"
        return response


    def _prepare_signup_values(self, qcontext):
        values = { key: qcontext.get(key) for key in ('login', 'name', 'password', 'mobile') }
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
        print(f"Calling do_signup ")
        """ Shared helper that creates a res.partner out of a token """
        values = self._prepare_signup_values(qcontext)
        print(f"Values: {values}")
        print(f"Sign up with values calling")
        self._signup_with_values(qcontext.get('token'), values, do_login)
        print(f"Sign up with values callled")
        # request.env.cr.commit()

    def _signup_with_values(self, token, values, do_login):
        print(f"Calling _signup_with_values ")
        self.validate_mobile_in_partner(values.get('mobile'))
        # login, password = request.env['res.users'].sudo().signup(values, token)
        # print(f"Login : {login}")
        # print(f"Password : {password}")
        # credential = {'login': login, 'password': password, 'type': 'password'}
        # if do_login:
        #     request.session.authenticate(request.env, credential)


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


    
