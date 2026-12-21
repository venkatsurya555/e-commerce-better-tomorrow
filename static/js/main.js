/* ============================================================================
   POMELO — Main Interactions, Toasts, Navigation, Search & Wishlist
   ========================================================================== */

window.POMELO = window.POMELO || {};

(function () {
  "use strict";

  function getCookie(name) {
    const cookieString = document.cookie || "";
    const cookies = cookieString.split(";");
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.startsWith(name + "=")) {
        return decodeURIComponent(cookie.substring(name.length + 1));
      }
    }
    return "";
  }

  POMELO.getCSRFToken = function () {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return (meta && meta.content) || getCookie("csrftoken");
  };

  /* Toast Notification Manager */
  POMELO.toast = function (message, type = "success") {
    let container = document.getElementById("toast-container");
    if (!container) {
      container = document.createElement("div");
      container.id = "toast-container";
      container.className = "toast-container";
      container.setAttribute("aria-live", "polite");
      document.body.appendChild(container);
    }
    const toast = document.createElement("div");
    toast.className = `toast toast--${type}`;
    const iconName = type === "error" ? "alert-circle" : type === "info" ? "sparkles" : "check-circle-2";
    toast.innerHTML = `<i data-lucide="${iconName}" width="18" height="18"></i><span>${escapeHtml(message)}</span>`;
    container.appendChild(toast);
    if (window.lucide) lucide.createIcons({ nodes: [toast] });

    setTimeout(() => {
      toast.style.opacity = "0";
      toast.style.transform = "translateY(12px)";
      toast.style.transition = "opacity 0.25s ease, transform 0.25s ease";
      setTimeout(() => toast.remove(), 260);
    }, 3400);
  };

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
  }
  POMELO.escapeHtml = escapeHtml;

  /* Wishlist (localStorage for instant client-side delight) */
  const WISHLIST_KEY = "pomelo_wishlist_ids";
  function readWishlist() {
    try {
      const raw = JSON.parse(localStorage.getItem(WISHLIST_KEY) || "[]");
      return Array.isArray(raw) ? raw.map(String) : [];
    } catch {
      return [];
    }
  }
  function saveWishlist(list) {
    try {
      localStorage.setItem(WISHLIST_KEY, JSON.stringify(list));
    } catch {
      /* ignore storage errors */
    }
  }
  function syncWishlistUI() {
    const list = readWishlist();
    document.querySelectorAll("[data-wishlist-btn]").forEach((btn) => {
      const id = String(btn.dataset.wishlistBtn);
      const active = list.includes(id);
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
    document.querySelectorAll("[data-wishlist-count]").forEach((badge) => {
      badge.textContent = list.length;
      badge.style.display = list.length > 0 ? "inline-flex" : "none";
    });
  }

  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-wishlist-btn]");
    if (!btn) return;
    e.preventDefault();
    const id = String(btn.dataset.wishlistBtn);
    const list = readWishlist();
    const idx = list.indexOf(id);
    if (idx === -1) {
      list.push(id);
      POMELO.toast("Saved to your favorites.", "info");
    } else {
      list.splice(idx, 1);
      POMELO.toast("Removed from favorites.", "info");
    }
    saveWishlist(list);
    syncWishlistUI();
  });

  /* Sticky Header Elevation */
  const header = document.querySelector(".site-header");
  if (header) {
    const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 18);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* Mobile Nav Drawer */
  const mobileToggle = document.querySelector("[data-mobile-menu-open]");
  const mobileDrawer = document.getElementById("mobile-drawer");
  const mobileOverlay = document.getElementById("mobile-drawer-overlay");
  function setMobileMenu(open) {
    if (!mobileDrawer || !mobileOverlay) return;
    mobileDrawer.classList.toggle("is-open", open);
    mobileOverlay.classList.toggle("is-open", open);
    document.body.style.overflow = open ? "hidden" : "";
  }
  if (mobileToggle) mobileToggle.addEventListener("click", () => setMobileMenu(true));
  if (mobileOverlay) mobileOverlay.addEventListener("click", () => setMobileMenu(false));
  document.querySelectorAll("[data-mobile-menu-close]").forEach((el) =>
    el.addEventListener("click", () => setMobileMenu(false))
  );

  /* Search Modal */
  const searchModal = document.getElementById("search-modal");
  function setSearchModal(open) {
    if (!searchModal) return;
    searchModal.classList.toggle("is-open", open);
    document.body.style.overflow = open ? "hidden" : "";
    if (open) {
      const input = searchModal.querySelector('input[type="search"]');
      if (input) setTimeout(() => input.focus(), 120);
    }
  }
  document.querySelectorAll("[data-search-open]").forEach((el) =>
    el.addEventListener("click", () => setSearchModal(true))
  );
  document.querySelectorAll("[data-search-close]").forEach((el) =>
    el.addEventListener("click", () => setSearchModal(false))
  );
  if (searchModal) {
    searchModal.addEventListener("click", (e) => {
      if (e.target === searchModal) setSearchModal(false);
    });
  }

  /* Escape key closes overlays */
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      setMobileMenu(false);
      setSearchModal(false);
      if (POMELO.closeCartDrawer) POMELO.closeCartDrawer();
    }
  });

  /* Product Detail Thumbnail Gallery */
  document.querySelectorAll("[data-gallery-thumb]").forEach((thumb) => {
    thumb.addEventListener("click", () => {
      const mainImg = document.getElementById("detail-main-img");
      if (!mainImg) return;
      document.querySelectorAll("[data-gallery-thumb]").forEach((t) => t.classList.remove("is-active"));
      thumb.classList.add("is-active");
      mainImg.style.opacity = "0.5";
      mainImg.style.transform = "scale(0.98)";
      setTimeout(() => {
        mainImg.src = thumb.dataset.galleryThumb;
        mainImg.style.opacity = "1";
        mainImg.style.transform = "scale(1)";
      }, 140);
    });
  });

  /* Newsletter Mock AJAX Submit */
  const newsletterForm = document.getElementById("newsletter-form");
  if (newsletterForm) {
    newsletterForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const input = newsletterForm.querySelector('input[name="email"]');
      const btn = newsletterForm.querySelector('button[type="submit"]');
      const email = (input && input.value.trim()) || "";
      if (!email) {
        POMELO.toast("Please enter your email address.", "error");
        return;
      }
      if (btn) btn.disabled = true;
      try {
        const res = await fetch(newsletterForm.action, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": POMELO.getCSRFToken(),
            "X-Requested-With": "XMLHttpRequest",
          },
          body: JSON.stringify({ email }),
        });
        const data = await res.json();
        if (data.ok) {
          POMELO.toast(data.message, "success");
          newsletterForm.reset();
        } else {
          POMELO.toast(data.message || "Could not subscribe.", "error");
        }
      } catch {
        POMELO.toast("Something went wrong. Please try again.", "error");
      } finally {
        if (btn) btn.disabled = false;
      }
    });
  }

  /* Initialize icons & wishlist state */
  document.addEventListener("DOMContentLoaded", () => {
    if (window.lucide) lucide.createIcons();
    syncWishlistUI();
  });
})();
