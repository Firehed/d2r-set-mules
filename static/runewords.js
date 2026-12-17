// Runewords page: filter rows by text, and sort each table by name or level.
// The tables are already in the page, sorted by level.

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];

const q = $("#q"), status = $("#status");
const sections = $$(".slot");
const total = new Set($$("tbody tr").map(r => r.dataset.name)).size;

$(".filter").hidden = false;

function filter() {
  const words = q.value.toLowerCase().replace(/[’']/g, "'").split(/\s+/).filter(Boolean);
  const names = new Set();
  for (const section of sections) {
    let shown = 0;
    for (const row of $$("tbody tr", section)) {
      const hit = words.every(w => row.dataset.search.includes(w));
      row.hidden = !hit;
      if (hit) { shown++; names.add(row.dataset.name); }
    }
    section.hidden = shown === 0;
    $(".count", section).textContent = words.length ? `${shown}` : `${$$("tbody tr", section).length}`;
  }
  status.textContent = words.length
    ? (names.size ? `${names.size} of ${total} runewords` : "No matches.")
    : `${total} runewords`;
}

// Sorting applies to every table so they stay consistent.
const compare = {
  name: (a, b) => a.dataset.name.localeCompare(b.dataset.name),
  level: (a, b) => a.dataset.level - b.dataset.level || compare.name(a, b),
};
let sort = { key: "level", dir: 1 };

function applySort() {
  for (const section of sections) {
    const body = $("tbody", section);
    body.append(...$$("tr", body).sort((a, b) => sort.dir * compare[sort.key](a, b)));
    for (const th of $$("th[data-sort]", section)) {
      if (th.dataset.sort === sort.key) th.setAttribute("aria-sort", sort.dir > 0 ? "ascending" : "descending");
      else th.removeAttribute("aria-sort");
    }
  }
}

for (const th of $$("th[data-sort]")) {
  th.innerHTML = `<button type="button">${th.textContent}</button>`;
  th.firstChild.addEventListener("click", () => {
    const key = th.dataset.sort;
    sort = { key, dir: sort.key === key ? -sort.dir : 1 };
    applySort();
  });
}

q.addEventListener("input", filter);
document.addEventListener("keydown", e => { if (e.key === "Escape" && q.value) { q.value = ""; filter(); } });
filter();
