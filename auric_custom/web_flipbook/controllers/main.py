from odoo import http, modules
from odoo.http import request
import os

class FlipbookController(http.Controller):

    # @http.route('/auric-granth', type='http', auth='public', website=True)
    # def auric_granth_flipbook(self, **kwargs):
    #     # ✅ Get absolute path of the module correctly
    #     module_path = modules.get_module_path('web_flipbook')
    #     img_folder = os.path.join(module_path, 'static', 'src', 'img')

    #     # ✅ Collect all image files
    #     images = sorted(
    #         [img for img in os.listdir(img_folder) if img.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
    #     )

    #     # ✅ Generate image tags dynamically
    #     img_tags = "\n".join([
    #         f'<img src="/web_flipbook/static/src/img/{img}" alt="{img}"/>' for img in images
    #     ])

    #     html_content = f"""
    #     <html>
    #     <head>
    #         <title>Auric Granth Flipbook</title>
    #         <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    #         <script src="/web_flipbook/static/src/js/turn.min.js"></script>
    #         <style>
    #             body {{
    #                 background: #f2f2f2;
    #                 display: flex;
    #                 flex-direction: column;
    #                 align-items: center;
    #                 justify-content: center;
    #                 height: 100vh;
    #                 margin: 0;
    #                 font-family: Arial, sans-serif;
    #             }}
    #             #flipbook {{
    #                 width: 800px;
    #                 height: 500px;
    #                 box-shadow: 0 0 15px rgba(0,0,0,0.3);
    #                 margin-bottom: 20px;
    #             }}
    #             #flipbook img {{
    #                 width: 100%;
    #                 height: 100%;
    #                 object-fit: cover;
    #             }}
    #             .controls {{
    #                 display: flex;
    #                 gap: 20px;
    #             }}
    #             button {{
    #                 background-color: #006699;
    #                 color: white;
    #                 border: none;
    #                 padding: 10px 20px;
    #                 border-radius: 6px;
    #                 font-size: 16px;
    #                 cursor: pointer;
    #                 transition: background 0.3s;
    #             }}
    #             button:hover {{
    #                 background-color: #004d66;
    #             }}
    #         </style>
    #     </head>
    #     <body>
    #         <h1>Auric Granth Flipbook</h1>
    #         <div id="flipbook">
    #             {img_tags}
    #         </div>
    #         <div class="controls">
    #             <button id="prevPage">Previous</button>
    #             <button id="nextPage">Next</button>
    #         </div>

    #         <script>
    #             $(document).ready(function() {{
    #                 var flipbook = $("#flipbook");

    #                 flipbook.turn({{
    #                     width: 800,
    #                     height: 500,
    #                     autoCenter: true,
    #                     gradients: true,
    #                     duration: 1000
    #                 }});

    #                 $("#nextPage").click(function() {{
    #                     flipbook.turn("next");
    #                 }});

    #                 $("#prevPage").click(function() {{
    #                     flipbook.turn("previous");
    #                 }});
    #             }});
    #         </script>
    #     </body>
    #     </html>
    #     """

    #     return request.make_response(html_content, headers=[('Content-Type', 'text/html')])


    # @http.route('/auric-granth', type='http', auth='public', website=True)
    # def auric_granth_flipbook(self, **kwargs):
    #     # ✅ Get absolute path of the module correctly
    #     module_path = modules.get_module_path('web_flipbook')
    #     img_folder = os.path.join(module_path, 'static', 'src', 'img')

    #     # ✅ Collect all image files
    #     images = sorted(
    #         [img for img in os.listdir(img_folder) if img.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
    #     )

    #     # ✅ Generate image tags dynamically
    #     img_tags = "\n".join([
    #         f'<img src="/web_flipbook/static/src/img/{img}" alt="{img}"/>' for img in images
    #     ])

    #     html_content = f"""
    #     <html>
    #     <head>
    #         <title>Auric Granth Flipbook</title>
    #         <meta name="viewport" content="width=device-width, initial-scale=1.0">
    #         <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    #         <script src="/web_flipbook/static/src/js/turn.min.js"></script>
    #         <style>
    #             body {{
    #                 background: #f2f2f2;
    #                 display: flex;
    #                 flex-direction: column;
    #                 align-items: center;
    #                 justify-content: flex-start;
    #                 min-height: 100vh;
    #                 margin: 0;
    #                 font-family: Arial, sans-serif;
    #                 padding: 20px;
    #                 box-sizing: border-box;
    #             }}

    #             h1 {{
    #                 margin-bottom: 20px;
    #                 color: #004d66;
    #                 text-align: center;
    #                 font-size: 2em;
    #             }}

    #             .flipbook-container {{
    #                 position: relative;
    #                 width: 90vw;
    #                 max-width: 1750px;
    #                 aspect-ratio: 1750 / 1241;
    #                 background: white;
    #                 box-shadow: 0 0 15px rgba(0,0,0,0.3);
    #                 border-radius: 8px;
    #                 overflow: hidden;
    #             }}

    #             #flipbook {{
    #                 width: 100%;
    #                 height: 100%;
    #                 padding: 15px;
    #             }}

    #             #flipbook img {{
    #                 width: 100%;
    #                 height: 100%;
    #                 object-fit: cover;
    #                 box-sizing: border-box;
    #             }}

    #             .controls {{
    #                 display: flex;
    #                 justify-content: space-between;
    #                 align-items: center;
    #                 width: 90vw;
    #                 max-width: 1750px;
    #                 margin-top: 20px;
    #             }}

    #             button {{
    #                 background-color: #006699;
    #                 color: white;
    #                 border: none;
    #                 padding: 12px 24px;
    #                 border-radius: 6px;
    #                 font-size: 16px;
    #                 cursor: pointer;
    #                 transition: background 0.3s;
    #             }}

    #             button:hover {{
    #                 background-color: #004d66;
    #             }}

    #             @media (max-width: 1024px) {{
    #                 h1 {{
    #                     font-size: 1.6em;
    #                 }}
    #                 button {{
    #                     font-size: 15px;
    #                     padding: 10px 18px;
    #                 }}
    #             }}

    #             @media (max-width: 768px) {{
    #                 .controls {{
    #                     flex-direction: column;
    #                     gap: 10px;
    #                     align-items: center;
    #                 }}
    #                 button {{
    #                     width: 80%;
    #                 }}
    #             }}

    #             @media (max-width: 480px) {{
    #                 h1 {{
    #                     font-size: 1.4em;
    #                 }}
    #             }}
    #         </style>
    #     </head>

    #     <body>
    #         <h1>Auric Granth Flipbook</h1>

    #         <div class="flipbook-container">
    #             <div id="flipbook">
    #                 {img_tags}
    #             </div>
    #         </div>

    #         <div class="controls">
    #             <button id="prevPage">⟵ Previous</button>
    #             <button id="nextPage">Next ⟶</button>
    #         </div>

    #         <script>
    #             function resizeFlipbook() {{
    #                 var container = $(".flipbook-container");
    #                 var width = container.width();
    #                 var height = width * (1241 / 1750);
    #                 $("#flipbook").turn("size", width, height);
    #             }}

    #             $(document).ready(function() {{
    #                 var flipbook = $("#flipbook");

    #                 var width = $(".flipbook-container").width();
    #                 var height = width * (1241 / 1750);

    #                 flipbook.turn({{
    #                     width: width,
    #                     height: height,
    #                     autoCenter: true,
    #                     gradients: true,
    #                     duration: 1000
    #                 }});

    #                 $("#nextPage").click(function() {{
    #                     flipbook.turn("next");
    #                 }});

    #                 $("#prevPage").click(function() {{
    #                     flipbook.turn("previous");
    #                 }});

    #                 $(window).on("resize", resizeFlipbook);
    #             }});
    #         </script>
    #     </body>
    #     </html>
    #     """


    #     return request.make_response(html_content, headers=[('Content-Type', 'text/html')])


    @http.route('/auric-granth', type='http', auth='public', website=True)
    def auric_granth_flipbook(self, **kwargs):
        import os
        from odoo import modules
        from odoo.http import request

        module_path = modules.get_module_path('web_flipbook')
        img_folder = os.path.join(module_path, 'static', 'src', 'img')

        images = sorted(
            [img for img in os.listdir(img_folder) if img.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
        )

        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0" />
            <title>Auric Granth Flipbook</title>
            <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/page-flip@2.0.7/dist/css/page-flip.css" />
            <style>
                body {{
                    background: linear-gradient(135deg, #eaeaea, #f8f8f8);
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: flex-start;
                    margin: 0;
                    padding: 20px;
                    font-family: 'Poppins', sans-serif;
                }}
                h1 {{
                    color: #004d66;
                    text-align: center;
                    margin-bottom: 20px;
                    font-size: clamp(20px, 3vw, 32px);
                }}
                .flipbook-wrapper {{
                    position: relative;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    width: 100%;
                    max-width: 1800px;
                }}
                #demoBookExample {{
                    width: 100%;
                    max-width: 1748px;
                    aspect-ratio: 1748 / 1241;
                    background: white;
                    box-shadow: 0 0 25px rgba(0,0,0,0.25);
                    border-radius: 12px;
                    overflow: hidden;
                    position: relative;
                }}
                .page {{
                    width: 100%;
                    height: 100%;
                }}
                .page img {{
                    width: 100%;
                    height: 100%;
                    object-fit: cover;
                    display: block;
                }}
                .btn-prev, .btn-next {{
                    position: absolute;
                    top: 50%;
                    transform: translateY(-50%);
                    background-color: rgba(0, 77, 102, 0.8);
                    color: #fff;
                    border: none;
                    padding: 16px 24px;
                    border-radius: 8px;
                    font-size: 18px;
                    cursor: pointer;
                    z-index: 1000;
                    transition: background 0.3s, transform 0.2s;
                }}
                .btn-prev:hover, .btn-next:hover {{
                    background-color: rgba(0, 77, 102, 1);
                    transform: translateY(-50%) scale(1.05);
                }}
                .btn-prev {{ left: 10px; }}
                .btn-next {{ right: 10px; }}
                .page-info {{
                    margin-top: 25px;
                    font-size: 15px;
                    color: #333;
                    text-align: center;
                }}
                .spiral {{
                    position: absolute;
                    top: 0;
                    left: 50%;
                    transform: translateX(-50%);
                    width: 6px;
                    height: 100%;
                    background: repeating-linear-gradient(
                        to bottom,
                        #666,
                        #666 10px,
                        #999 10px,
                        #999 20px
                    );
                    border-radius: 3px;
                    z-index: 500;
                    box-shadow: 0 0 3px rgba(0,0,0,0.2);
                }}
                @media (max-width: 1024px) {{
                    #demoBookExample {{
                        max-width: 100%;
                        aspect-ratio: 874 / 1241;
                    }}
                    .btn-prev, .btn-next {{
                        padding: 10px 16px;
                        font-size: 14px;
                    }}
                    .spiral {{
                        width: 4px;
                    }}
                }}
                @media (max-width: 600px) {{
                    h1 {{
                        font-size: 20px;
                    }}
                    .btn-prev, .btn-next {{
                        padding: 8px 14px;
                        font-size: 12px;
                    }}
                    .spiral {{
                        width: 3px;
                    }}
                }}
            </style>
        </head>
        <body>
            <h1>Auric Granth Flipbook</h1>
            <div class="flipbook-wrapper">
                <button class="btn-prev">⟵</button>
                <div id="demoBookExample">
                    <div class="spiral"></div>
                    {''.join([f'<div class="page"><img src="/web_flipbook/static/src/img/{img}" alt="{img}"/></div>' for img in images])}
                </div>
                <button class="btn-next">⟶</button>
            </div>
            <div class="page-info">
                Page <span class="page-current">1</span> / <span class="page-total">0</span>
                (<span class="page-orientation"></span>)
            </div>
            <script type="module">
                import {{ PageFlip }} from "https://cdn.jsdelivr.net/npm/page-flip@2.0.7/dist/js/page-flip.module.min.js";
                document.addEventListener('DOMContentLoaded', () => {{
                    const bookElement = document.getElementById("demoBookExample");
                    const pageFlip = new PageFlip(bookElement, {{
                        width: 874,
                        height: 1241,
                        size: "stretch",
                        minWidth: 874,
                        maxWidth: 1748,
                        minHeight: 620,
                        maxHeight: 1350,
                        maxShadowOpacity: 0.5,
                        showCover: true,
                        mobileScrollSupport: true,
                        usePortrait: false,
                        autoSize: true
                    }});
                    const pages = document.querySelectorAll(".page");
                    pageFlip.loadFromHTML(pages);
                    document.querySelector(".page-total").innerText = pageFlip.getPageCount();
                    document.querySelector(".page-orientation").innerText = pageFlip.getOrientation();
                    document.querySelector(".btn-prev").addEventListener("click", () => pageFlip.flipPrev());
                    document.querySelector(".btn-next").addEventListener("click", () => pageFlip.flipNext());
                    pageFlip.on("flip", (e) => {{
                        document.querySelector(".page-current").innerText = e.data + 1;
                    }});
                    pageFlip.on("changeOrientation", (e) => {{
                        document.querySelector(".page-orientation").innerText = e.data;
                    }});
                }});
            </script>
        </body>
        </html>
        """

        return request.make_response(html_content, headers=[('Content-Type', 'text/html')])


