/** @odoo-module **/

import { jsonrpc } from "@web/core/network/rpc";

document.addEventListener("click", async (ev) => {
  const btn = ev.target.closest("#confirm_pickup_btn");
  if (!btn) return;

  const dateInput = document.querySelector("input[name='pickup_date']");
  const timeSelect = document.querySelector("select[name='pickup_time']");

  if (!dateInput.value || !timeSelect.value) {
    alert("Please select pickup date and time.");
    return;
  }

  try {
    await jsonrpc("/shop/pickup/confirm", {
      pickup_date: dateInput.value,
      pickup_time: timeSelect.value,
    });
  } catch (err) {
    console.error(err);
  }
});
