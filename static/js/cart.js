document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("[data-auto-submit]").forEach(function (input) {
    input.addEventListener("change", function () {
      input.form.requestSubmit();
    });
  });
});
