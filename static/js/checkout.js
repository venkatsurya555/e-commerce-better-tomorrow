/* ============================================================================
   POMELO — Checkout Form Micro-Interactions & Instant Feedback
   ========================================================================== */

(function () {
  "use strict";

  const paymentLabels = document.querySelectorAll("[data-payment-card]");
  paymentLabels.forEach((card) => {
    const input = card.querySelector('input[type="radio"]');
    if (!input) return;
    input.addEventListener("change", () => {
      paymentLabels.forEach((c) => c.classList.remove("is-selected"));
      if (input.checked) card.classList.add("is-selected");
    });
  });

  const checkoutForm = document.getElementById("checkout-form");
  if (checkoutForm) {
    checkoutForm.addEventListener("submit", () => {
      const submitBtn = checkoutForm.querySelector('button[type="submit"]');
      if (submitBtn) {
        submitBtn.dataset.originalText = submitBtn.innerHTML;
        submitBtn.disabled = true;
        submitBtn.innerHTML = "Placing your order...";
      }
    });
  }
})();
