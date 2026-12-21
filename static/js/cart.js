/* ============================================================================
   POMELO — Interactive Shopping Cart Drawer & AJAX Cart Operations
   ========================================================================== */

(function () {
  "use strict";

  const drawer = document.getElementById("cart-drawer");
  const overlay = document.getElementById("cart-drawer-overlay");
  const drawerBody = document.getElementById("cart-drawer-body");
  const drawerFooter = document.getElementById("cart-drawer-footer");

  function openCartDrawer() {
    if (!drawer || !overlay) return;
    drawer.classList.add("is-open");
    overlay.classList.add("is-open");
    document.body.style.overflow = "hidden";
    fetchCartSummary();
  }

  function closeCartDrawer() {
    if (!drawer || !overlay) return;
    drawer.classList.remove("is-open");
    overlay.classList.remove("is-open");
    document.body.style.overflow = "";
  }

  POMELO.openCartDrawer = openCartDrawer;
  POMELO.closeCartDrawer = closeCartDrawer;

  document.querySelectorAll("[data-cart-open]").forEach((el) =>
    el.addEventListener("click", (e) => {
      e.preventDefault();
      openCartDrawer();
    })
  );
  document.querySelectorAll("[data-cart-close]").forEach((el) =>
    el.addEventListener("click", closeCartDrawer)
  );
  if (overlay) overlay.addEventListener("click", closeCartDrawer);

  function updateHeaderBadges(count) {
    document.querySelectorAll("[data-cart-count]").forEach((badge) => {
      badge.textContent = count;
      badge.classList.remove("is-bump");
      void badge.offsetWidth;
      badge.classList.add("is-bump");
    });
  }

  function renderDrawer(cart) {
    if (!drawerBody || !drawerFooter) return;
    updateHeaderBadges(cart.item_count);

    if (!cart.items || cart.items.length === 0) {
      drawerBody.innerHTML = `
        <div class="empty-state" style="margin:auto 0;padding:2.5rem 1rem;border-style:dashed;">
          <div class="empty-state-icon"><i data-lucide="shopping-bag" width="26" height="26"></i></div>
          <h3 style="font-size:1.3rem;">Your bag is empty</h3>
          <p style="font-size:0.9rem;">Add sculptural lighting, ceramics, or textiles to brighten your space.</p>
          <a href="/products/" class="btn btn-primary btn-sm">Explore Objects</a>
        </div>`;
      drawerFooter.style.display = "none";
      if (window.lucide) lucide.createIcons({ nodes: [drawerBody] });
      return;
    }

    const remaining = parseFloat(cart.remaining_for_free);
    const shippingMsg =
      remaining <= 0
        ? `<strong>Unlocked!</strong> You have free studio delivery.`
        : `Add <strong>$${cart.remaining_for_free}</strong> more for free delivery.`;

    const itemsHtml = cart.items
      .map(
        (item) => `
      <div class="drawer-item" data-drawer-item="${item.product_id}">
        <a href="${item.url}"><img src="${item.image_url}" alt="${POMELO.escapeHtml(item.name)}" /></a>
        <div>
          <a href="${item.url}" class="drawer-item-title">${POMELO.escapeHtml(item.name)}</a>
          <div style="font-size:0.82rem;color:var(--color-ink-muted);">$${item.unit_price} each</div>
          <div class="drawer-item-controls">
            <div class="qty-stepper qty-stepper--sm">
              <button type="button" data-drawer-qty="${item.product_id}" data-qty="${item.quantity - 1}" aria-label="Decrease quantity">−</button>
              <input type="text" value="${item.quantity}" readonly aria-label="Quantity" />
              <button type="button" data-drawer-qty="${item.product_id}" data-qty="${item.quantity + 1}" aria-label="Increase quantity">+</button>
            </div>
            <strong class="tabular-nums" style="font-family:var(--font-display);">$${item.line_total}</strong>
          </div>
          <button type="button" class="remove-btn" data-drawer-remove="${item.product_id}" style="margin-top:0.3rem;padding-left:0;">
            <i data-lucide="trash-2" width="13" height="13"></i> Remove
          </button>
        </div>
      </div>`
      )
      .join("");

    drawerBody.innerHTML = `
      <div class="shipping-progress" style="margin-bottom:0.4rem;">
        <p>${shippingMsg}</p>
        <div class="progress-track"><div class="progress-fill" style="width:${cart.free_shipping_progress}%"></div></div>
      </div>
      ${itemsHtml}`;

    drawerFooter.style.display = "flex";
    drawerFooter.innerHTML = `
      <div class="summary-row" style="padding:0.2rem 0;">
        <span>Subtotal</span>
        <strong class="tabular-nums">$${cart.subtotal}</strong>
      </div>
      <div class="summary-row" style="padding:0.15rem 0;font-size:0.86rem;color:var(--color-ink-muted);">
        <span>Delivery</span>
        <span>${parseFloat(cart.delivery_fee) === 0 ? "FREE" : "$" + cart.delivery_fee}</span>
      </div>
      <div class="summary-row summary-row--total" style="margin-top:0.25rem;padding-top:0.65rem;">
        <span>Total</span>
        <span class="tabular-nums">$${cart.total}</span>
      </div>
      <a href="/orders/checkout/" class="btn btn-primary btn-block">Proceed to Checkout <i data-lucide="arrow-right"></i></a>
      <a href="/cart/" class="btn btn-ghost btn-sm btn-block">View Full Bag</a>`;

    if (window.lucide) lucide.createIcons({ nodes: [drawerBody, drawerFooter] });
  }

  async function fetchCartSummary() {
    try {
      const res = await fetch("/cart/summary/", {
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      const data = await res.json();
      if (data.ok && data.cart) renderDrawer(data.cart);
    } catch {
      /* fail silently */
    }
  }

  async function postCartAction(url, body = {}) {
    const res = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": POMELO.getCSRFToken(),
        "X-Requested-With": "XMLHttpRequest",
      },
      body: JSON.stringify(body),
    });
    return { status: res.status, data: await res.json() };
  }

  /* Add-to-Cart Handler (Product Cards & Detail Page) */
  document.addEventListener("submit", async (e) => {
    const form = e.target.closest("[data-add-to-cart-form]");
    if (!form) return;
    e.preventDefault();

    const submitBtn = form.querySelector('button[type="submit"]');
    const qtyInput = form.querySelector('input[name="quantity"]');
    const quantity = qtyInput ? parseInt(qtyInput.value, 10) || 1 : 1;

    if (submitBtn) submitBtn.disabled = true;
    try {
      const { data } = await postCartAction(form.action, { quantity });
      if (data.ok) {
        renderDrawer(data.cart);
        POMELO.toast(data.message || "Added to bag!", "success");
        openCartDrawer();
      } else {
        POMELO.toast(data.message || "Could not add item.", "error");
      }
    } catch {
      POMELO.toast("Network error while updating bag.", "error");
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  });

  /* Drawer Quantity & Remove Delegation */
  document.addEventListener("click", async (e) => {
    const qtyBtn = e.target.closest("[data-drawer-qty]");
    if (qtyBtn) {
      const pid = qtyBtn.dataset.drawerQty;
      const qty = parseInt(qtyBtn.dataset.qty, 10);
      const { data } = await postCartAction(`/cart/update/${pid}/`, { quantity: qty });
      if (data.cart) renderDrawer(data.cart);
      if (!data.ok) POMELO.toast(data.message || "Stock limit reached.", "error");
      return;
    }

    const remBtn = e.target.closest("[data-drawer-remove]");
    if (remBtn) {
      const pid = remBtn.dataset.drawerRemove;
      const { data } = await postCartAction(`/cart/remove/${pid}/`);
      if (data.cart) renderDrawer(data.cart);
      POMELO.toast("Item removed from bag.", "info");
    }
  });

  /* Detail Page & Cart Page Quantity Stepper Buttons */
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-stepper-btn]");
    if (!btn) return;
    const wrap = btn.closest(".qty-stepper");
    const input = wrap && wrap.querySelector('input[type="number"], input[type="text"]');
    if (!input) return;

    const delta = parseInt(btn.dataset.stepperBtn, 10);
    const min = parseInt(input.min, 10) || 1;
    const max = parseInt(input.max, 10) || 20;
    const next = Math.max(min, Math.min(max, (parseInt(input.value, 10) || 1) + delta));
    input.value = next;

    if (btn.dataset.autoSubmit === "true") {
      const form = btn.closest("form");
      if (form) form.submit();
    }
  });
})();
