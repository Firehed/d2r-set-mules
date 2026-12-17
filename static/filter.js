// Text filter for pages made of grouped tables. Every word typed has to
// start a word in a row's data-search ("ist" finds Ist, not Resist); groups
// left empty are hidden. Rows that share a data-name (a runeword listed under
// two slots) count once.
//
// Markup: a hidden .filter box holding an input and a .status, with
// data-noun for the status line, and sections marked data-group, each with
// a .count and table rows carrying data-name and data-search.

(() => {
  const box = document.querySelector(".filter");
  const input = box.querySelector("input"), status = box.querySelector(".status");
  const noun = box.dataset.noun;
  const groups = [...document.querySelectorAll("[data-group]")];
  const rowsOf = g => [...g.querySelectorAll("tbody tr")];
  const total = new Set(groups.flatMap(rowsOf).map(r => r.dataset.name)).size;

  function filter() {
    const words = input.value.toLowerCase().replace(/’/g, "'").split(/\s+/).filter(Boolean)
      .map(w => new RegExp("(^|[^a-z0-9'])" + w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")));
    const names = new Set();
    for (const group of groups) {
      const rows = rowsOf(group);
      let shown = 0;
      for (const row of rows) {
        const hit = words.every(w => w.test(row.dataset.search));
        row.hidden = !hit;
        if (hit) { shown++; names.add(row.dataset.name); }
      }
      group.hidden = shown === 0;
      group.querySelector(".count").textContent = words.length ? shown : rows.length;
    }
    status.textContent = !words.length ? `${total} ${noun}`
      : names.size ? `${names.size} of ${total} ${noun}` : "No matches.";
  }

  box.hidden = false;
  input.addEventListener("input", filter);
  document.addEventListener("keydown", e => { if (e.key === "Escape" && input.value) { input.value = ""; filter(); } });
  filter();
})();
