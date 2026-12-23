document.addEventListener("DOMContentLoaded", function () {
  var editor = document.querySelector("[data-photo-editor]");
  if (!editor) return;

  var count = editor.querySelector("[data-photo-count]");
  var mainInput = editor.querySelector("[data-photo-main]");
  var galleryInput = editor.querySelector("[data-photo-extra]");
  var mainPreview = editor.querySelector(".photo-slot-main .photo-slot-preview");
  var extraSlots = editor.querySelectorAll("[data-photo-slot]");
  var help = editor.querySelector("[data-photo-help]");
  var removeToggle = document.querySelector('input[name="remove_gallery"]');

  function updateRemoveToggle(mainSelected, extrasSelected) {
    if (!removeToggle) return;
    if (mainSelected || extrasSelected) {
      removeToggle.checked = false;
      removeToggle.disabled = true;
      removeToggle.closest("label").title = "لا يلزم تحديد هذا الخيار عند اختيار صور جديدة.";
    } else {
      removeToggle.disabled = false;
      removeToggle.closest("label").title = "";
    }
  }

  function showPreview(container, file) {
    var image = document.createElement("img");
    image.alt = "معاينة الصورة المحددة";
    image.src = URL.createObjectURL(file);
    container.replaceChildren(image);
  }

  function updateCount() {
    var total = (mainInput.files.length || (mainPreview.querySelector("img") ? 1 : 0));
    var selectedExtras = galleryInput.files.length;
    total += selectedExtras || editor.querySelectorAll(".photo-slot-extra img").length;
    count.textContent = total + " / 3";
    count.classList.toggle("is-complete", total === 3);
  }

  mainInput.addEventListener("change", function () {
    var file = mainInput.files[0];
    if (file) showPreview(mainPreview, file);
    updateRemoveToggle(Boolean(file), galleryInput.files.length > 0);
    updateCount();
  });

  galleryInput.addEventListener("change", function () {
    if (galleryInput.files.length > 2) {
      galleryInput.setCustomValidity("يمكنك اختيار صورتين إضافيتين كحد أقصى.");
      galleryInput.reportValidity();
      galleryInput.value = "";
      updateCount();
      return;
    }
    galleryInput.setCustomValidity("");
    extraSlots.forEach(function (slot, index) {
      var file = galleryInput.files[index];
      var preview = slot.querySelector(".photo-slot-preview");
      var label = slot.querySelector("small");
      if (file) {
        showPreview(preview, file);
        label.textContent = file.name;
      } else if (index >= galleryInput.files.length) {
        preview.innerHTML = '<i class="fa-solid fa-plus"></i>';
        label.textContent = "صورة إضافية";
      }
    });
    if (galleryInput.files.length) {
      help.textContent = "سيتم استبدال الصور الإضافية الحالية بالصور التي اخترتِها.";
    } else {
      help.textContent = "أضيفي صورة حقيقية وواضحة للمنتج؛ ستظهر الصور الإضافية في معرض التفاصيل.";
    }
    updateRemoveToggle(mainInput.files.length > 0, galleryInput.files.length > 0);
    updateCount();
  });
});
