document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("form[data-auto-filter] select").forEach(function (select) {
    select.addEventListener("change", function () {
      select.form.requestSubmit();
    });
  });
});
