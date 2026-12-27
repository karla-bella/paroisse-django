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
