(() => {
  const normalize = (value) => (value || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLocaleLowerCase("fr");

  function activateFilter({ inputId, categoryId, itemSelector, emptyId }) {
    const input = document.getElementById(inputId);
    const category = document.getElementById(categoryId);
    const empty = document.getElementById(emptyId);
    const items = [...document.querySelectorAll(itemSelector)];
    if (!items.length || (!input && !category)) return;

    const update = () => {
      const query = normalize(input?.value.trim());
      const selectedCategory = category?.value || "";
      let visible = 0;
      items.forEach((item) => {
        const matchesText = normalize(item.dataset.filterSearch).includes(query);
        const matchesCategory = !selectedCategory || item.dataset.filterCategory === selectedCategory;
        const show = matchesText && matchesCategory;
        item.hidden = !show;
        if (show) visible += 1;
      });
      if (empty) empty.hidden = visible !== 0;
    };

    input?.addEventListener("input", update);
    category?.addEventListener("change", update);
  }

  activateFilter({
    inputId: "announcement-filter-input",
    categoryId: "announcement-category-filter",
    itemSelector: "#announcement-list [data-filter-item]",
    emptyId: "announcement-filter-empty",
  });
  activateFilter({
    inputId: "section-filter-input",
    categoryId: "section-category-filter",
    itemSelector: "#section-list [data-filter-item]",
    emptyId: "section-filter-empty",
  });

  const galleryForm = document.getElementById("gallery-upload-form");
  if (galleryForm) {
    const fileInput = galleryForm.querySelector('input[type="file"]');
    const captionInput = galleryForm.querySelector('[name="caption"]');
    const publishInput = galleryForm.querySelector('[name="is_published"]');
    const status = document.getElementById("gallery-upload-status");
    const progress = document.getElementById("gallery-upload-progress");

    const preparePhoto = async (file) => {
      if (!window.createImageBitmap || !["image/jpeg", "image/png", "image/webp"].includes(file.type)) return file;
      let bitmap;
      try { bitmap = await createImageBitmap(file); } catch { return file; }
      const maxSide = 2200;
      const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
      const canvas = document.createElement("canvas");
      canvas.width = Math.round(bitmap.width * scale);
      canvas.height = Math.round(bitmap.height * scale);
      canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
      bitmap.close?.();
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/webp", 0.82));
      if (!blob || blob.size >= file.size) return file;
      return new File([blob], `${file.name.replace(/\.[^.]+$/, "")}.webp`, { type: "image/webp", lastModified: Date.now() });
    };

    galleryForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const files = [...(fileInput?.files || [])];
      if (!files.length) return;
      const submit = galleryForm.querySelector('button[type="submit"]');
      submit.disabled = true;
      progress.hidden = false;
      progress.value = 0;
      let completed = 0;
      let failures = 0;
      const uploadErrors = [];
      for (const [index, original] of files.entries()) {
        status.textContent = `Préparation de la photo ${index + 1} sur ${files.length}…`;
        try {
          const image = await preparePhoto(original);
          const data = new FormData();
          data.append("image", image, image.name);
          data.append("caption", captionInput.value.trim());
          if (publishInput.checked) data.append("is_published", "on");
          data.append("csrfmiddlewaretoken", galleryForm.dataset.csrf);
          const response = await fetch(galleryForm.dataset.uploadUrl, { method: "POST", body: data, credentials: "same-origin" });
          const result = await response.json();
          if (!response.ok || !result.ok) throw new Error(result.error || "Échec du téléversement.");
        } catch (error) {
          failures += 1;
          uploadErrors.push(`${original.name} : ${error.message}`);
        }
        completed += 1;
        progress.value = Math.round((completed / files.length) * 100);
      }
      submit.disabled = false;
      status.textContent = failures ? `${files.length - failures} photo(s) ajoutée(s), ${failures} échec(s). ${uploadErrors.join(" · ")}` : `${files.length} photo(s) ajoutée(s) à la galerie.`;
      if (!failures) window.setTimeout(() => window.location.reload(), 1100);
    });
  }

  document.querySelectorAll('input[type="password"]').forEach((input) => {
    const wrapper = document.createElement("div");
    wrapper.className = "password-control";
    input.parentNode.insertBefore(wrapper, input);
    wrapper.appendChild(input);

    const toggle = document.createElement("button");
    toggle.className = "password-toggle";
    toggle.type = "button";
    toggle.textContent = "Afficher";
    toggle.setAttribute("aria-label", "Afficher le mot de passe");
    toggle.setAttribute("aria-pressed", "false");
    wrapper.appendChild(toggle);

    toggle.addEventListener("click", () => {
      const showPassword = input.type === "password";
      input.type = showPassword ? "text" : "password";
      toggle.textContent = showPassword ? "Masquer" : "Afficher";
      toggle.setAttribute("aria-label", showPassword ? "Masquer le mot de passe" : "Afficher le mot de passe");
      toggle.setAttribute("aria-pressed", String(showPassword));
    });
  });
})();
