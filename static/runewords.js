// Runewords page: sort each table by name or level (filter.js does the
// filtering). The tables are already in the page, sorted by level.

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];

const sections = $$(".slot");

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

