// Leveling page: the level picker, and tapping or dragging across the chart
// to pick a level. The route and chart are already in the page; the numbers
// for each level come from #level-data, worked out by the build.

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];

const D = JSON.parse($("#level-data").textContent);
const TOP = D.levels.length;  // highest level that still gains experience
const input = $("#clvl"), heat = $("#heat");
const cells = $$(".c", heat);

const fmt = n => n >= 10000 ? `${Math.round(n / 1000)}k` : n >= 1000 ? `${(n / 1000).toFixed(1)}k` : `${Math.round(n)}`;
const col = level => level + 2;

$(".ask").hidden = false;
heat.classList.add("live");
heat.insertAdjacentHTML("beforeend", '<div class="sel" hidden></div><div class="badge" hidden></div>');
const sel = $(".sel", heat), badge = $(".badge", heat);

function readout(level, act) {
  const L = D.levels[level - 1];
  if (act === null) act = L.act;
  $("#readout").innerHTML = `<strong>Level ${level}</strong> · ${D.names[act]} · keeps <strong>${D.kept[level - 1][act]}%</strong> · ` +
    `${fmt(D.perKill[level - 1][act])} exp per kill${L.act === act ? " · on the route" : ""}`;
}

function update() {
  const level = Math.round(Number(input.value));
  const valid = input.value !== "" && level >= 1 && level <= TOP;
  for (const tr of $$("#route tr")) tr.classList.toggle("here", valid && +tr.dataset.from <= level && level <= +tr.dataset.to);
  sel.hidden = badge.hidden = !valid;
  for (const t of $$(".tick.top", heat)) t.style.visibility = valid && Math.abs(+t.dataset.level - level) < 5 ? "hidden" : "";
  for (const id of ["go", "why", "push", "readout"]) $("#" + id).textContent = "";
  if (!valid) {
    if (level === D.cap) {
      $("#go").textContent = "Level cap";
      $("#why").textContent = `${D.cap} is as high as it goes; there's no more experience to gain.`;
    }
    return;
  }

  const L = D.levels[level - 1], act = L.act;
  // Rows 2 to -2 are the acts, between the two tick rows.
  sel.style.gridArea = `2/${col(level)}/-2/${col(level) + 1}`;
  badge.style.gridArea = `1/${col(level)}/2/${col(level) + 1}`;
  badge.textContent = level;
  if (!dragging) readout(level, null);

  const kept = D.kept[level - 1][act];
  const perKill = D.perKill[level - 1][act] * L.penalty / 100;
  $("#go").textContent = D.names[act];
  $("#why").innerHTML = `You keep <strong>${kept}%</strong>, about <strong>${fmt(perKill)}</strong> exp per kill` +
    (L.penalty < 100 ? ` after the level ${D.penaltyFrom}+ penalty (${L.penalty}%)` : "") + ". " +
    (L.next ? `Move on to ${D.names[L.next.act]} at level ${L.next.from}.` : "There's nowhere better to go.");
  $("#push").innerHTML = L.push ? `Pushing it: <strong>${D.names[L.push.act]}</strong> keeps ` +
    `${D.kept[level - 1][L.push.act]}% but pays <strong>${L.push.gain}×</strong> as much per kill, if you can clear it.` : "";
}

function setLevel(level) { input.value = level; update(); }
function step(d) {
  const cur = Math.round(Number(input.value)) || (d > 0 ? 0 : D.cap + 1);
  setLevel(Math.min(D.cap, Math.max(1, cur + d)));
}

// Chart: map a pointer to a level and act using the cells' positions.
// Tap or drag to pick a level; with a mouse, hovering shows the readout.
function hit(e) {
  const first = cells[0].getBoundingClientRect(), last = cells[TOP - 1].getBoundingClientRect();
  const w = (last.right - first.left) / TOP;
  const level = Math.min(TOP, Math.max(1, Math.floor((e.clientX - first.left) / w) + 1));
  let act = null;
  for (let a = 0; a < D.names.length; a++) {
    const r = cells[a * TOP].getBoundingClientRect();
    if (e.clientY >= r.top - 1 && e.clientY <= r.bottom + 1) act = a;
  }
  return { level, act };
}
let dragging = false;
heat.addEventListener("pointerdown", e => {
  dragging = true;
  heat.setPointerCapture(e.pointerId);
  const { level, act } = hit(e);
  setLevel(level);
  readout(level, act);
});
heat.addEventListener("pointermove", e => {
  const { level, act } = hit(e);
  if (dragging) setLevel(level);
  if (dragging || e.pointerType === "mouse") readout(level, act);
});
for (const type of ["pointerup", "pointercancel"]) heat.addEventListener(type, () => { dragging = false; });
heat.addEventListener("pointerleave", e => {
  if (e.pointerType !== "mouse") return;
  const level = Math.round(Number(input.value));
  if (level >= 1 && level <= TOP) readout(level, null); else $("#readout").textContent = "";
});

input.addEventListener("input", update);
$("#dec").addEventListener("click", () => step(-1));
$("#inc").addEventListener("click", () => step(1));
update();
