odoo.define("custom_website.fake_price_variant", function (require) {
  "use strict";

  const publicWidget = require("web.public.widget");
  const VariantMixin = require("website_sale.VariantMixin");

  publicWidget.registry.VariantPriceFix = publicWidget.Widget.extend(
    VariantMixin,
    {
      selector: ".js_product",

      start: function () {
        this._super.apply(this, arguments);
      },

      /**
       * Triggered every time variant changes
       */
      _onChangeCombination: function (ev, combination) {
        this._super.apply(this, arguments);

        // Extract values from combination
        const fakeDiscount = combination.combination.fake_discount_percentage;
        const fakeOriginal = combination.combination.fake_original_price;

        // Update fake discount %
        if (fakeDiscount !== undefined) {
          const discountEl = this.$el.find("#fake_discount_percentage");
          discountEl.text(`-${parseInt(fakeDiscount)}%`);
        }

        // Update fake original price
        if (fakeOriginal !== undefined) {
          const originalEl = this.$el.find("#fake_original_price");
          originalEl.text(fakeOriginal);
        }
      },
    },
  );
});
