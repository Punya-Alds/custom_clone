import json
import logging
from odoo import http
from odoo.http import request
import re
import unicodedata

_logger = logging.getLogger(__name__)

class CustomProductApi(http.Controller):

    @http.route('/api/categories', type='http', auth='public', csrf=False)
    def get_categories(self):
        try:
            parent = request.env['product.category'].sudo().search(
                [('name', '=', 'Auric Category')],
                limit=1
            )

            categories = request.env['product.category'].sudo().search([
                ('parent_id', '=', parent.id)
            ],order='name desc')
            data = [
                {"id": c.id, "name": c.name}
                for c in categories
            ]

            return http.Response(
                json.dumps({"categories": data}),
                content_type='application/json',
                status=200
            )

        except Exception as e:
            _logger.exception("Error fetching categories")
            return http.Response(
                json.dumps({
                    "message": "Internal server error",
                    "categories": []
                }),
                content_type='application/json',
                status=500
            )


    @http.route('/api/concerns', type='http', auth='public', csrf=False)
    def get_concerns(self):
        try:
            concerns = request.env['product.tag'].sudo().search([])

            data = [
                {"id": c.id, "name": c.name}
                for c in concerns
            ]

            return http.Response(
                json.dumps({"concerns": data}),
                content_type='application/json',
                status=200
            )

        except Exception as e:
            _logger.exception("Error fetching concerns")
            return http.Response(
                json.dumps({
                    "message": "Internal server error",
                    "concerns": []
                }),
                content_type='application/json',
                status=500
            )


    @http.route('/api/products-by-id', type='http', auth='public', csrf=False)
    def get_product_by_category(self, **kwargs):
        try:
            _logger.info(f"Params: {kwargs}")

            category_id = kwargs.get("category_id")
            concern_id = kwargs.get("concern_id")
                

            domain = None
            if category_id:
                domain = [
                    ('categ_id', '=', int(category_id))
                ]
            elif concern_id:
                template_tag_relation_objs = request.env.cr.execute("""
                        SELECT product_template_id
                        FROM product_tag_product_template_rel
                        WHERE product_tag_id = %s
                    """, (int(concern_id),))
                template_ids = [row[0] for row in request.env.cr.fetchall()]
                domain = [
                    ('id', 'in', template_ids)
                ]

            else:
                return http.Response(
                    json.dumps({
                        "message": "Internal server error: category_id or concern_id not found",
                        "categories": []
                    }),
                    content_type='application/json',
                    status=500
                )

            product_template = request.env['product.template'].sudo().search(domain)

            products = []

            if product_template:
                for template in product_template:

                    ratings_obj = request.env['rating.rating'].sudo().search(
                        [
                            ("res_model",'=','product.template'),
                            ("res_id",'=',template.id)
                        ]
                    )

                    rating = 0

                    if ratings_obj:
                        for rate in ratings_obj:
                            rating = rating + rate.rating
                        rating = rating / len(ratings_obj)


                    product_product_objs = request.env['product.product'].sudo().search(
                        [
                            ("product_tmpl_id",'=',template.id)
                        ]
                    )
                    partner = request.env.user.partner_id

                    variants = []

                    if product_product_objs:
                        for product in product_product_objs:

                            base_price = template.list_price
                            price_extra = 0.0

                            variant = {
                                "product_id": product.id
                            }

                            if product.combination_indices:
                                var = request.env['product.template.attribute.value'].sudo().browse(int(product.combination_indices))
                                price_extra = var.price_extra
                                base_price += price_extra

                                taxes_res = product.taxes_id.compute_all(
                                    base_price,
                                    currency=product.currency_id,
                                    quantity=1,
                                    product=product,
                                    partner=partner
                                )

                                variant.update({
                                    "id": var.id,
                                    "name": var.name,
                                    "price": var.price_extra,
                                    "base_price": var.price_extra + template.list_price,
                                    "price_excl_tax": taxes_res['total_excluded'],
                                    "final_price": taxes_res['total_included'],
                                    "tax_amount": taxes_res['total_included'] - taxes_res['total_excluded'],
                                    "per_gm_price": round(taxes_res['total_included'] / ((int(str(var.name).split(" ")[0])) * 1000),2),
                                    "on_hand": product.qty_available
                                })

                            variants.append(variant)

                    variants = sorted(
                        variants,
                        key=lambda v: self.extract_number(v.get("name"))
                    )

                    products.append({
                        "id": template.id,
                        "title": template.name,
                        "price": template.list_price,
                        "short_description": template.description_sale,
                        "image": template.image_1920 and f"/web/image/product.template/{template.id}/image_1920" or "",
                        "variants":variants,
                        "rating": rating,
                        "rating_count": len(ratings_obj),
                        # "slug": f"{slugify(template.name)}-{template.id}",
                        # "url": f"/shop/product/{slugify(template.name)}-{template.id}",
                        "slug_value": self.odoo_slug(template.name, template.id)
                    })


            _logger.info(f"Products: {products}")



            return http.Response(
                json.dumps({"products": products}),
                content_type='application/json',
                status=200
            )

        except Exception as e:
            _logger.exception("Error fetching product by category")
            return http.Response(
                json.dumps({
                    "message": f"Internal server error: {e}",
                    "products": []
                }),
                content_type='application/json',
                status=500
            )


    @http.route('/api/all-products', type='http', auth='public', csrf=False)
    def get_all_product(self, **kwargs):
        try:
            

            product_template = request.env['product.template'].sudo().search(
                [
                    ('categ_id','!=',False),
                    ('type','=','consu')
                ]
            )

            products = []

            if product_template:
                for template in product_template:

                    ratings_obj = request.env['rating.rating'].sudo().search(
                        [
                            ("res_model",'=','product.template'),
                            ("res_id",'=',template.id)
                        ]
                    )

                    rating = 0

                    if ratings_obj:
                        for rate in ratings_obj:
                            rating = rating + rate.rating
                        rating = rating / len(ratings_obj)


                    product_product_objs = request.env['product.product'].sudo().search(
                        [
                            ("product_tmpl_id",'=',template.id)
                        ]
                    )
                    partner = request.env.user.partner_id

                    variants = []

                    if product_product_objs:
                        for product in product_product_objs:

                            base_price = template.list_price
                            price_extra = 0.0

                            variant = {
                                "product_id": product.id
                            }

                            if product.combination_indices:
                                var = request.env['product.template.attribute.value'].sudo().browse(int(product.combination_indices))
                                price_extra = var.price_extra
                                base_price += price_extra

                                taxes_res = product.taxes_id.compute_all(
                                    base_price,
                                    currency=product.currency_id,
                                    quantity=1,
                                    product=product,
                                    partner=partner
                                )

                                variant.update({
                                    "id": var.id,
                                    "name": var.name,
                                    "price": var.price_extra,
                                    "base_price": var.price_extra + template.list_price,
                                    "price_excl_tax": taxes_res['total_excluded'],
                                    "final_price": taxes_res['total_included'],
                                    "tax_amount": taxes_res['total_included'] - taxes_res['total_excluded'],
                                    "per_gm_price": round(taxes_res['total_included'] / ((int(str(var.name).split(" ")[0])) * 1000),2),
                                    "on_hand": product.qty_available
                                })

                            variants.append(variant)

                    variants = sorted(
                        variants,
                        key=lambda v: self.extract_number(v.get("name"))
                    )

                    products.append({
                        "id": template.id,
                        "title": template.name,
                        "price": template.list_price,
                        "short_description": template.description_sale,
                        "image": template.image_1920 and f"/web/image/product.template/{template.id}/image_1920" or "",
                        "variants":variants,
                        "rating": rating,
                        "rating_count": len(ratings_obj),
                        # "slug": f"{slugify(template.name)}-{template.id}",
                        # "url": f"/shop/product/{slugify(template.name)}-{template.id}",
                        "slug_value": self.odoo_slug(template.name, template.id)
                    })


            _logger.info(f"Products: {products}")



            return http.Response(
                json.dumps({"products": products}),
                content_type='application/json',
                status=200
            )

        except Exception as e:
            _logger.exception("Error fetching product by category")
            return http.Response(
                json.dumps({
                    "message": f"Internal server error: {e}",
                    "products": []
                }),
                content_type='application/json',
                status=500
            )


    def extract_number(self, name):
        import re
        """
        Extract numeric value from strings like:
        '1 Kg', '500 g', '1.5 Kg'
        """
        if not name:
            return float('inf')
        match = re.search(r'[\d.]+', name)
        return float(match.group()) if match else float('inf')



    def odoo_slug(self, name: str, record_id: int) -> str:
        """
        Generate an Odoo-style slug: <slugified-name>-<id>
        Example: "Organic Wheat Flour", 42 -> organic-wheat-flour-42
        """

        if not name:
            return str(record_id)

        # Normalize unicode (remove accents)
        name = unicodedata.normalize("NFKD", name)
        name = name.encode("ascii", "ignore").decode("ascii")

        # Lowercase
        name = name.lower()

        # Replace non-alphanumeric with hyphen
        name = re.sub(r"[^a-z0-9]+", "-", name)

        # Remove leading/trailing hyphens
        name = name.strip("-")

        return f"{name}-{record_id}"



    @http.route('/api/product-by-id', type='http', auth='public', csrf=False)
    def get_product_by_id(self, **kwargs):
        try:
            _logger.info(f"Params: {kwargs}")

            product_template_id = kwargs.get("id")                

            if not product_template_id:
                return http.Response(
                    json.dumps({
                        "message": "Internal server error: category_id or concern_id not found",
                        "categories": []
                    }),
                    content_type='application/json',
                    status=500
                )

            product_template = request.env['product.template'].sudo().browse(int(product_template_id))

            products = []

            if product_template:
                for template in product_template:

                    ratings_obj = request.env['rating.rating'].sudo().search(
                        [
                            ("res_model",'=','product.template'),
                            ("res_id",'=',template.id)
                        ]
                    )

                    rating = 0

                    if ratings_obj:
                        for rate in ratings_obj:
                            rating = rating + rate.rating
                        rating = rating / len(ratings_obj)


                    product_product_objs = request.env['product.product'].sudo().search(
                        [
                            ("product_tmpl_id",'=',template.id)
                        ]
                    )
                    

                    variants = []

                    if product_product_objs:
                        for product in product_product_objs:

                            variant = {
                                "product_id": product.id
                            }

                            if product.combination_indices:
                                var = request.env['product.template.attribute.value'].sudo().browse(int(product.combination_indices))

                                variant.update({
                                    "id": var.id,
                                    "name": var.name,
                                    "price": var.price_extra,
                                    "final_price": var.price_extra + template.list_price,  
                                })

                            variants.append(variant)


                    products.append({
                        "id": template.id,
                        "title": template.name,
                        "price": template.list_price,
                        "description": template.description_sale,
                        "image": template.image_1920 and f"/web/image/product.template/{template.id}/image_1920" or "",
                        "variants":variants,
                        "rating": rating,
                        "rating_count": len(ratings_obj),
                        # "slug": f"{slugify(template.name)}-{template.id}",
                        # "url": f"/shop/product/{slugify(template.name)}-{template.id}",
                        "slug_value": self.odoo_slug(template.name, template.id)
                    })


            _logger.info(f"Products: {products}")



            return http.Response(
                json.dumps({"products": products}),
                content_type='application/json',
                status=200
            )

        except Exception as e:
            _logger.exception("Error fetching product by category")
            return http.Response(
                json.dumps({
                    "message": f"Internal server error: {e}",
                    "products": []
                }),
                content_type='application/json',
                status=500
            )



    @http.route('/my_mobile/variants/<int:template_id>', type='jsonrpc', auth='public', methods=['POST'])
    def get_variants(self, template_id):
        # Fetch the template
        template = request.env['product.template'].sudo().browse(template_id)
        if not template.exists():
            return {'error': 'Product template not found'}

        variants = []
        for variant in template.product_variant_ids:
            # Build attribute dictionary for this variant
            attr_dict = {}
            for attr_value in variant.product_template_attribute_value_ids:
                attr_name = attr_value.attribute_id.name
                attr_dict[attr_name] = attr_value.name

            variants.append({
                'id': variant.id,
                'name': variant.name,        # Variant name
                'price': variant.lst_price,  # Variant price
                'attributes': attr_dict      # Attribute dictionary
            })

        return {'variants': variants}
    
    
    @http.route('/get_product_meter_images/<int:product_id>', type='http', auth='public', csrf=False)
    def get_product_meter_images(self, product_id):

        product = request.env['product.template'].sudo().browse(product_id)

        if not product.exists():
            return request.make_response(
                json.dumps({"status": "error", "message": "Product not found"}),
                headers=[('Content-Type', 'application/json')]
            )

        def get_url(field_name):
            if getattr(product, field_name):
                return f"/web/image/product.template/{product.id}/{field_name}"
            return None

        data = {
            "protein_meter_image": get_url("protein_meter_image"),
            "gi_impact_meter_image": get_url("gi_impact_meter_image"),
            "gut_health_meter_image": get_url("gut_health_meter_image"),
            "fibre_meter_image": get_url("fibre_meter_image"),
        }

        return request.make_response(
            json.dumps({
                "status": "success",
                "data": data
            }),
            headers=[('Content-Type', 'application/json')]
        )