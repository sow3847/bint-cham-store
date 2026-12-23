document.addEventListener("DOMContentLoaded", function () {
  var form = document.querySelector(".filter-form");
  if (!form) return;
  form.addEventListener("submit", function (event) {
    var minimum = form.querySelector('[name="min_price"]');
    var maximum = form.querySelector('[name="max_price"]');
    if (minimum.value && maximum.value && Number(minimum.value) > Number(maximum.value)) {
      event.preventDefault();
      maximum.setCustomValidity("يجب أن يكون الحد الأعلى مساوياً للحد الأدنى أو أكبر منه.");
      maximum.reportValidity();
      maximum.addEventListener("input", function clearPriceError() {
        maximum.setCustomValidity("");
        maximum.removeEventListener("input", clearPriceError);
      });
    }
  });
});
