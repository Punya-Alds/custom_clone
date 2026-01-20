odoo.define("your_module.pickup_validation", function (require) {
  "use strict";

  const publicWidget = require("web.public.widget");
  const ajax = require("web.ajax");

  publicWidget.registry.PickupValidation = publicWidget.Widget.extend({
    selector: "#shop_checkout",

    events: {
      'click a[href="/shop/payment"]': "_onProceedPayment",
    },

    _onProceedPayment: function (ev) {
      const selectedDelivery = document.querySelector(
        'input[name="o_delivery_radio"]:checked',
      );

      if (!selectedDelivery) return;

      if (selectedDelivery.dataset.deliveryType !== "in_store") return;

      const pickupDate = document.querySelector('input[name="pickup_date"]');
      const pickupTime = document.querySelector('select[name="pickup_time"]');

      if (!pickupDate.value || !pickupTime.value) {
        ev.preventDefault();
        alert("Please select pickup date and time slot.");
        return;
      }

      // STOP navigation
      ev.preventDefault();

      // SAVE TO CART
      ajax
        .jsonRpc("/shop/set_pickup_details", "call", {
          pickup_date: pickupDate.value,
          pickup_time: pickupTime.value,
        })
        .then(function () {
          // AFTER saving → navigate
          window.location.href = "/shop/payment";
        });
    },
  });
});
