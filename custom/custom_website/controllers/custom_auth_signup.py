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
from odoo.tools import consteq
from odoo.tools import misc
import hashlib
import hmac
import time
import requests

_lt = LazyTranslate(__name__)
_logger = logging.getLogger(__name__)

LOGIN_SUCCESSFUL_PARAMS.add('account_created')

class CustomAuthHandler(Home):

    SECRET = 'sdfghjytrdcvbnhjthrgfd1QWERTYJHNBVFCDRTYU8I987654321234567890OIJNDFR'


    @http.route('/web/signup', type='http', auth='public', website=True, sitemap=False, captcha='signup', list_as_website_content=_lt("Sign Up"))
    def web_auth_signup(self, *args, **kw):
        qcontext = self.get_auth_signup_qcontext()
        print(F"Qcontext: {qcontext}")
        print(F"kw: {kw}")

        if not qcontext.get('token') and not qcontext.get('signup_enabled'):
            raise werkzeug.exceptions.NotFound()

        if 'error' not in qcontext and request.httprequest.method == 'POST':
            country_obj = request.env['res.country'].sudo().browse(int(kw['country_id']))
            if not country_obj:
                raise UserError(_(f"Invalid Country"))

            kw['mobile'] = f"+{country_obj.phone_code}{kw['mobile']}"
            print(f"KWWWW: {kw}")
            self.validate_mobile_in_partner(kw['mobile'])
            otp = self.send_otp_on_mail_phone(kw.get("mobile"), kw.get('login'))
            request.session['signup_otp_data'] = {
                'login': kw.get('login'),
                'mobile': kw.get('mobile'),
                'otp': otp,
                'qcontext': qcontext,
                'args': args,
                'kw': kw,
                'type': 'register'

            }
            return request.render('custom_website.otp_verify_template', kw)

        response = request.render('auth_signup.signup', qcontext)
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['Content-Security-Policy'] = "frame-ancestors 'self'"
        return response


    def _prepare_signup_values(self, qcontext):
        print(f"Qcontext**********: {qcontext}")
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


    def check_and_assign_referral(self, referral_code, customer_user_obj):
        print("In check_and_assign_referral")

        print(f"Referral code: {referral_code}")

        if not referral_code:
            print(f"Referral code not found")
            return

        user_obj = self.validate_and_get_user(referral_code)

        if user_obj:

            customer_user_obj.partner_id.user_id = user_obj.id

            # create a subscription order and make it auric member.
            self.make_subscription_and_mark_it_auric_member(customer_user_obj)



    def validate_and_get_user(self, referral_code):
        # checking referral code for initiator in employee obj
        ini_obj = request.env['hr.employee'].sudo().search(
            [
                ("barcode",'=',referral_code)
            ], limit=1
        )

        if ini_obj and ini_obj.user_id:
            user_obj = request.env['res.users'].sudo().browse(int(ini_obj.user_id.id))
            return user_obj

        return None


    def make_subscription_and_mark_it_auric_member(self, customer_user_obj):

        # create a subscription order for this

        level_obj = request.env['res.partner.grade'].sudo().search(
            [
                ("name",'=','Gold')
            ], limit=1
        )

        if level_obj:
            customer_user_obj.partner_id.grade_id = level_obj.id

    @http.route('/web/otp/verify', type='http', auth='public', website=True, sitemap=False, captcha='signup', list_as_website_content=_lt("OTP Verification"))
    def web_otp_verify(self, *args, **kw):
        signup_data = request.session.get('signup_otp_data')
        print(f"Sign up data: {signup_data}")
        otp_verification_result = self.verify_otp_hash(kw.get('otp'), self.SECRET, signup_data['otp']['hash'], signup_data['otp']['expiry'])
        if not otp_verification_result:
            raise UserError(_("Invalid OTP!"))


        if signup_data['type'] == 'login':
            
            user_obj = request.env['res.users'].sudo().browse(signup_data.get("id"))

            if not user_obj:
                return request.render(
                    "custom_website.otp_verify_template",
                    {'error': "User not found."}
                )

            request.session.pop('signup_otp_data', None)
            request.session.uid = user_obj.id
            request.session.session_token = user_obj._compute_session_token(request.session.sid)

            return request.redirect('/my/home')

        elif signup_data['type'] == 'register':
            qcontext = signup_data['qcontext']
            args = signup_data['args']
            kw = signup_data['kw']
            if 'error' not in qcontext:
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
                    user_sudo.partner_id.phone = signup_data.get('mobile')

                    credential = {
                        'login': qcontext['login'],
                        'password': qcontext['password'],
                        'type': 'password',
                    }

                    self.generate_coupon_for_special_member(signup_data.get('mobile'))
                    # self.check_and_assign_referral(signup_data.get("kw").get("referral_code"), user_sudo)

                    request.session.authenticate(
                        request.env,
                        credential
                    )

                    request.session.pop('signup_otp_data', None)

                    return request.redirect('/web')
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
            
    @http.route('/web/otp/resend', type='http', auth='public', website=True, sitemap=False, captcha='signup', list_as_website_content=_lt("OTP Resend"))
    def web_otp_resend(self, *args, **kw):
        signup_data = request.session.get('signup_otp_data')
        print(f"Sign up data in kw: {signup_data}")
        print(f"KWWW in resend: {kw}")
        otp_hash = self.send_otp_on_mail_phone(signup_data.get("mobile"), signup_data.get('login'))
        request.session.pop('signup_otp_data', None)
        request.session['signup_otp_data'] = {
                'login': signup_data.get('login'),
                'mobile': signup_data.get('mobile'),
                'id': signup_data.get('id'),
                'otp': otp_hash,
                'qcontext': signup_data.get('qcontext'),
                'args': signup_data.get('args'),
                'kw': signup_data.get('kw'),
                'type': signup_data.get('type')
            }
        return request.render(
            'custom_website.otp_verify_template',
            {'resend': True}
        )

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
            print(f"OTP: {otp}")
            self.send_otp_on_phone(mobile,otp)
            self.send_otp_on_mail(email, otp)
            otp_hash = self.generate_otp_hash(otp, self.SECRET, expires_in=300)
            return otp_hash
        except Exception as e:
            raise UserError(_(f"Otp send failed: {e}"))


    def send_otp_on_mail(self, email, otp):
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

            mail = request.env['mail.mail'].sudo().create({
                'subject': subject,
                'body_html': body,
                'email_to': email,
                'email_from': 'care@auricmills.com'
            })
            
            if mail:
                mail.send()
            else:
                raise UserError(_(f"Otp send failed on email: {e}"))
        except Exception as e:
            raise UserError(_(f"Otp send failed on email: {e}"))


    def send_otp_on_phone(self, mobile, otp):
        try:
            keys = {
                "2factor_api_key": None, 
                "2factor_otp_verification_template": None
            }
            
            for key, value in keys.items():
                key_obj = request.env['ir.config_parameter'].sudo().search(
                    [
                        ("key",'=', key),
                    ]
                )

                if key_obj:
                    keys[key] = key_obj.value
                else:
                    raise UserError(_(f"Keys not found to send otp"))
                
            
            url = f"https://2factor.in/API/V1/{keys['2factor_api_key']}/SMS/{mobile}/{otp}/{keys['2factor_otp_verification_template']}"
            response = requests.get(url)
        except Exception as e:
            raise UserError(_(f"Otp send failed to mobile: {e}"))


    def generate_otp_hash(self, otp, secret, expires_in=300):
        otp = str(otp)
        expiry = int(time.time()) + expires_in

        message = f"{otp}:{expiry}:{secret}".encode()
        key = misc.DEFAULT_SERVER_DATETIME_FORMAT.encode()

        digest = hmac.new(key, message, hashlib.sha256).hexdigest()
        return {
            'hash': digest,
            'expiry': expiry,
        }

    def verify_otp_hash(self, otp, secret, otp_hash, expiry):
        if int(time.time()) > int(expiry):
            return False

        otp = str(otp)
        message = f"{otp}:{expiry}:{secret}".encode()
        key = misc.DEFAULT_SERVER_DATETIME_FORMAT.encode()

        expected_hash = hmac.new(key, message, hashlib.sha256).hexdigest()
        return consteq(expected_hash, otp_hash)



    def generate_coupon_for_special_member(self,mobile):
        print(f"I am generating coupon for mobile: {mobile}")

        member_obj = request.env['coupon.handler'].sudo().search(
            [
                ("phone",'=',mobile)
            ]
            ,limit=1
        )

        print(f"Member obj: {member_obj}")

        if not member_obj:
            print("No object found, returning")
            return

        partner_obj = request.env['res.partner'].sudo().search(
            [
                ("phone",'=',mobile)
            ]
            ,limit=1
        )

        print(f"Partner obj: {partner_obj}")

        if not partner_obj:
            print("No Partner found, returning")
            return


        # generating coupon

        coupon = self.generate_coupon(partner_obj)

        print(f"Coupon id: {coupon}")

        if not coupon:
            return

        member_obj.write(
            {
                "partner_id": partner_obj.id,
                "coupon_id": coupon.code
            }
        )


    def generate_coupon(self, partner_obj):

        program = request.env['loyalty.program'].sudo().search(
            [('name', '=', 'GOLD999')],
            limit=1
        )

        if not program:
            print("Program not found")
            return False

        # coupon = request.env['loyalty.card'].sudo().create({
        #     'program_id': program.id,
        #     'partner_id': partner_obj.id,
        # })
        coupon = request.env['loyalty.card'].sudo().create({
            'program_id': program.id,
            'partner_id': partner_obj.id,
            "points": 1.0,
        })

        return coupon

        
    @http.route('/api/countries', type='http', auth='public', methods=['GET'], csrf=False)
    def get_countries(self):
        countries = request.env['res.country'].sudo().search([])

        result = []
        for c in countries:
            if c.phone_code:
                result.append({
                    'id': c.id,
                    'name': c.name,
                    'code': f"+{c.phone_code}"
                })

        return http.Response(
            json.dumps({
                "status": 200,
                "result": result
            }),
            content_type='application/json',
            status=200
        )