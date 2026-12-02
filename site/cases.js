const list = document.querySelector("#case-list");
const cards = [...list.querySelectorAll("details.case")];
const form = document.querySelector("#filters");
const count = document.querySelector("#result-count");
const empty = document.querySelector("#empty");
const scope = form.elements.scope;
const query = form.elements.query;
const order = form.elements.order;
const stage = form.elements.stage;
const canonical = new Map(cards.map((card, position) => [card.id, position]));

function apply() {
  const needle = query.value.trim().toLowerCase();
  const sorted = [...cards].sort((a, b) => {
    if (order.value === "citations")
      return (
        Number(b.dataset.cited) - Number(a.dataset.cited) ||
        canonical.get(a.id) - canonical.get(b.id)
      );
    if (order.value === "year")
      return (
        Number(b.dataset.year) - Number(a.dataset.year) ||
        canonical.get(a.id) - canonical.get(b.id)
      );
    return canonical.get(a.id) - canonical.get(b.id);
  });
  let visible = 0;
  for (const card of sorted) {
    const ds = card.dataset;
    const inScope =
      scope.value === "all" ||
      (scope.value === "supported" &&
        ds.status === "Supported probable loss") ||
      (scope.value === "contradicted" &&
        ds.status === "Boundary contradicted") ||
      (scope.value === "any" ? ds.any === "1" : ds.first === scope.value);
    const show =
      inScope &&
      (!needle || ds.search.includes(needle)) &&
      (!stage.value || ds.stage === stage.value);
    card.hidden = !show;
    if (show) visible++;
  }
  const fragment = document.createDocumentFragment();
  sorted.forEach((card) => fragment.appendChild(card));
  list.appendChild(fragment);
  count.textContent =
    visible === 1 ? "1 article" : visible.toLocaleString() + " articles";
  empty.hidden = visible > 0;
}

function reset() {
  form.reset();
  if (location.hash)
    history.replaceState(null, "", location.pathname + location.search);
  apply();
  query.focus();
}

function openLinkedCase() {
  const id = location.hash.slice(1);
  const card = document.getElementById(id);
  if (!card || !card.classList.contains("case")) return;
  form.reset();
  if (card.dataset.status !== "Supported probable loss") scope.value = "all";
  apply();
  card.open = true;
  requestAnimationFrame(() => card.scrollIntoView({ block: "start" }));
}

form.addEventListener("submit", (event) => event.preventDefault());
form.addEventListener("input", apply);
document
  .querySelectorAll("[data-reset]")
  .forEach((button) => button.addEventListener("click", reset));
window.addEventListener("hashchange", openLinkedCase);
apply();
openLinkedCase();
