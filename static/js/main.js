document.addEventListener("DOMContentLoaded", function () {
  var toggle = document.querySelector(".menu-toggle");
  var navigation = document.querySelector(".main-nav");
  if (toggle && navigation) {
    toggle.addEventListener("click", function () {
      var isOpen = navigation.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(isOpen));
      toggle.innerHTML = isOpen
        ? '<i class="fa-solid fa-xmark"></i>'
        : '<i class="fa-solid fa-bars"></i>';
    });
    navigation.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        navigation.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.innerHTML = '<i class="fa-solid fa-bars"></i>';
      }
    });
  }

  document.querySelectorAll(".flash-close").forEach(function (button) {
    button.addEventListener("click", function () {
      button.closest(".flash").remove();
    });
  });

  document.querySelectorAll("[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });

  document.querySelectorAll("[data-quantity-step]").forEach(function (button) {
    button.addEventListener("click", function () {
      var input = button.closest(".quantity-control").querySelector("input");
      var next = Number(input.value) + Number(button.dataset.quantityStep);
      var minimum = Number(input.min || 1);
      var maximum = Number(input.max || 999);
      input.value = String(Math.min(maximum, Math.max(minimum, next)));
      input.dispatchEvent(new Event("change", { bubbles: true }));
    });
  });

  // Dynamically keep the product detail WhatsApp order message updated with quantity & total
  var waOrderBtn = document.getElementById("whatsapp-order-btn");
  var qtyInput = document.getElementById("quantity");
  if (waOrderBtn && qtyInput) {
    function syncWhatsAppLink() {
      var qty = Math.max(1, parseInt(qtyInput.value, 10) || 1);
      var unitPrice = parseFloat(waOrderBtn.dataset.waPrice) || 0;
      var total = unitPrice * qty;
      var fmt = function (n) {
        return Math.round(n).toLocaleString("en-US");
      };
      var lines = [
        waOrderBtn.dataset.waIntro,
        "• " + waOrderBtn.dataset.waLblName + ": " + waOrderBtn.dataset.waName,
      ];
      if (waOrderBtn.dataset.waCategory) {
        lines.push("• " + waOrderBtn.dataset.waLblCat + ": " + waOrderBtn.dataset.waCategory);
      }
      lines.push(
        "• " + waOrderBtn.dataset.waLblPrice + ": " + fmt(unitPrice) + " MRU",
        "• " + waOrderBtn.dataset.waLblQty + ": " + qty,
        "• " + waOrderBtn.dataset.waLblTotal + ": " + fmt(total) + " MRU",
        "• " + waOrderBtn.dataset.waLblLink + ": " + (waOrderBtn.dataset.waUrl || window.location.href)
      );
      waOrderBtn.href = "https://wa.me/" + waOrderBtn.dataset.waPhone + "?text=" + encodeURIComponent(lines.join("\n"));
    }
    qtyInput.addEventListener("change", syncWhatsAppLink);
    qtyInput.addEventListener("input", syncWhatsAppLink);
  }

  document.querySelectorAll(".gallery-thumb").forEach(function (button) {
    button.addEventListener("click", function () {
      var image = document.getElementById("main-product-image");
      if (image) image.src = button.dataset.image;
    });
  });

  var tiltTargets = document.querySelectorAll(".product-card, .detail-main-image");
  var motionAllowed = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  if (motionAllowed && finePointer) {
    tiltTargets.forEach(function (target) {
      target.addEventListener("pointermove", function (event) {
        var bounds = target.getBoundingClientRect();
        var horizontal = (event.clientX - bounds.left) / bounds.width;
        var vertical = (event.clientY - bounds.top) / bounds.height;
        target.style.setProperty("--tilt-x", ((0.5 - vertical) * 7).toFixed(2) + "deg");
        target.style.setProperty("--tilt-y", ((horizontal - 0.5) * 8).toFixed(2) + "deg");
      });
      target.addEventListener("pointerleave", function () {
        target.style.setProperty("--tilt-x", "0deg");
        target.style.setProperty("--tilt-y", "0deg");
      });
    });
  }

  var revealTargets = document.querySelectorAll(".product-card, .category-card, .contact-card");
  if (motionAllowed && typeof window.gsap === "undefined" && "IntersectionObserver" in window) {
    var revealObserver = new IntersectionObserver(function (entries, observer) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    revealTargets.forEach(function (target) {
      target.classList.add("will-reveal");
      revealObserver.observe(target);
    });
  }
});
