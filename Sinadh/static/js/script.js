document.addEventListener("DOMContentLoaded", function () {
  const deleteModal = document.getElementById("deleteModal");
  if (deleteModal) {
    deleteModal.addEventListener("show.bs.modal", function (event) {
      const trigger = event.relatedTarget;
      const form = deleteModal.querySelector("[data-delete-form]");
      const name = deleteModal.querySelector("[data-delete-name]");
      if (trigger && form) form.action = trigger.getAttribute("data-delete-url");
      if (trigger && name) name.textContent = trigger.getAttribute("data-item-name");
    });
  }

  document.querySelectorAll("form[novalidate]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();
      }
      form.classList.add("was-validated");
    });
  });

  document.querySelectorAll(".application-form").forEach(function (form) {
    const resetButton = form.querySelector('button[type="reset"]');
    if (resetButton) {
      resetButton.addEventListener("click", function () {
        window.setTimeout(function () {
          form.querySelectorAll(".is-invalid").forEach(function (field) {
            field.classList.remove("is-invalid");
          });
        }, 0);
      });
    }
  });
});
