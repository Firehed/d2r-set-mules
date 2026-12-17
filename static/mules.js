// Mule pages: search, highlight by set/type, and pick an item to see where it
// goes. Everything here enhances markup the build already wrote.

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];

const mulesEl = $("#mules"), q = $("#q"), status = $("#status"), clearBtn = $("#clear");
const search = $(".search");
const muleLabel = mulesEl.dataset.muleLabel;
const norm = s => s.toLowerCase().replace(/[’']/g, "");
const esc = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// Item details come from the table rows.
const ITEMS = $$("#rows tr").map(row => ({
  row,
  name: row.dataset.name,
  search: row.dataset.search,
  detail: row.dataset.detail,
  where: row.lastElementChild.textContent,
  mule: row.dataset.mule,
}));
const keyOf = new Map($$(".item").map(e => [e.dataset.name, e.dataset.key]));
let keyFilter = null;

search.hidden = false;
for (const el of $$(".item, .chip")) { el.setAttribute("role", "button"); el.tabIndex = 0; }

function show(hits, label) {
  const names = new Set(hits.map(i => i.name));
  mulesEl.classList.add("dim");
  for (const e of $$(".item")) e.classList.toggle("match", names.has(e.dataset.name));
  for (const e of $$(".mule")) e.classList.toggle("nohit", !$(".item.match", e));
  for (const i of ITEMS) i.row.hidden = !names.has(i.name);
  if (hits.length === 1) {
    const i = hits[0];
    status.innerHTML = `<strong>${esc(i.name)}</strong> — ${esc(i.detail)} — ${esc(i.where)}`;
  } else if (hits.length) {
    const mules = [...new Set(hits.filter(i => i.mule).map(i => i.mule))];
    status.innerHTML = `<strong>${hits.length}</strong> ${esc(label || "items")}` +
      (mules.length ? ` on ${esc(muleLabel)}${mules.length > 1 ? "s" : ""} ${mules.join(", ")}` : "");
  } else {
    status.textContent = "Nothing matches that. Try part of the name, the base item, or a type like ring or bow.";
  }
}

function update() {
  for (const e of $$(".item.picked")) e.classList.remove("picked");
  for (const c of $$(".chip")) c.setAttribute("aria-pressed", String(c.dataset.key === keyFilter));
  clearBtn.hidden = !keyFilter && !q.value.trim();
  if (keyFilter) return show(ITEMS.filter(i => keyOf.get(i.name) === keyFilter), keyFilter);
  const t = norm(q.value.trim());
  if (t) return show(ITEMS.filter(i => i.search.includes(t)));
  mulesEl.classList.remove("dim");
  for (const e of $$(".mule.nohit")) e.classList.remove("nohit");
  for (const e of $$(".item.match")) e.classList.remove("match");
  for (const i of ITEMS) i.row.hidden = false;
  status.textContent = "Tap an item for its details, or a colored chip to highlight everything of that kind.";
}

function clearAll() { keyFilter = null; q.value = ""; update(); }

// Jumps to a mule land below the sticky search bar, whose height changes as the status wraps.
new ResizeObserver(() => document.documentElement.style.setProperty("--search-h", `${search.offsetHeight}px`)).observe(search);

// Filtering hides whole mule cards, which moves everything below the search bar.
// Keep the thing that was tapped under the finger instead of letting it jump away.
function keepInPlace(el, fn) {
  const before = el.getBoundingClientRect().top;
  fn();
  if (el.isConnected && el.offsetParent) window.scrollBy(0, el.getBoundingClientRect().top - before);
}
// The on-screen keyboard stays up on iPad when a non-input is tapped; put it away.
function dropKeyboard() { if (document.activeElement === q) q.blur(); }

function pick(name, scroll, el) {
  keyFilter = null; q.value = name; update();
  el = el || $(`.item[data-name="${CSS.escape(name)}"]`);
  if (!el) return;
  el.classList.add("picked");
  if (scroll) el.closest(".mule").scrollIntoView({ block: "start" });
}

// Tapping the picked item or the active chip again turns it off.
function activate(el) {
  dropKeyboard();
  if (el.classList.contains("item")) {
    keepInPlace(el, () => el.classList.contains("picked") ? clearAll() : pick(el.dataset.name, false, el));
  } else {
    keepInPlace(el, () => keyFilter === el.dataset.key ? clearAll() : (keyFilter = el.dataset.key, q.value = "", update()));
  }
}

q.addEventListener("input", () => { keyFilter = null; update(); });
clearBtn.addEventListener("click", () => { clearAll(); q.focus(); });
document.addEventListener("keydown", e => { if (e.key === "Escape" && (keyFilter || q.value)) clearAll(); });
mulesEl.addEventListener("click", e => {
  const el = e.target.closest(".item, .chip");
  if (el) activate(el);
});
mulesEl.addEventListener("keydown", e => {
  const el = e.target.closest(".item, .chip");
  if (el && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); activate(el); }
});
// The index links jump to a mule; clear any filter so that mule is showing.
$(".index").addEventListener("click", e => { if (e.target.closest("a") && (keyFilter || q.value)) clearAll(); });
// A table row (or its location link) picks the item and jumps to its mule.
$("#rows").addEventListener("click", e => {
  const row = e.target.closest("tr");
  if (!row || !row.dataset.mule) return;
  e.preventDefault();
  dropKeyboard();
  pick(row.dataset.name, true);
});
for (const i of ITEMS) if (i.mule) i.row.style.cursor = "pointer";
update();
