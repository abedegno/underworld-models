// The front page: a grid of every model, with Creatures and Items tabs and a search over names.
// Nothing 3D is loaded here; each tile is a still picture and a link to the model's page.
(async function () {
  const grid = document.getElementById("grid");
  const search = document.getElementById("search");
  const count = document.getElementById("count");
  const tabs = [...document.querySelectorAll(".tabs button")];
  const models = await (await fetch("data/models.json")).json();
  let uw2;
  async function loadUW2() {
    const response = await fetch("data/uw2.json");
    if (!response.ok) throw new Error(response.status);
    models.push(...await response.json());
  }
  const params = new URLSearchParams(location.search);   // kind=item, q=search
  let kind = tabs.find(t => t.dataset.kind === params.get("kind"))?.dataset.kind || "creature";
  let version = params.get("version") === "1" ? "1" : "2";
  const versions = document.querySelectorAll("[data-version]");
  const packOnly = document.getElementById("packOnly");
  packOnly.checked = params.get("pack") === "1";
  search.value = params.get("q") || "";

  async function show() {
    document.getElementById("packFilter").hidden = kind !== "item";
    document.getElementById("versions").hidden = kind !== "creature";
    versions.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.version === version)));
    const q = search.value.trim().toLowerCase();
    tabs.forEach(t => t.setAttribute("aria-selected", String(t.dataset.kind === kind)));
    if (kind === "uw2") {
      count.textContent = "Loading UW2 models…";
      grid.replaceChildren();
      try {
        await (uw2 ??= loadUW2());
      } catch {
        uw2 = null;
        if (kind === "uw2") count.textContent = "Could not load UW2. Select the tab to retry.";
        return;
      }
      if (kind !== "uw2") return;
    }
    const list = models.filter(m => m.kind === kind)
      .map(m => version === "1" && m.version === 2 ? m.v1 : m)
      .filter(m => m && (kind !== "item" || !packOnly.checked || m.pack) && (!q || m.name.toLowerCase().includes(q) || m.id.toLowerCase().includes(q) ||
        m.colourings?.some(c => c.name.toLowerCase().includes(q))));
    if (kind === "creature" && version === "1") list.sort((a,b) => a.name.localeCompare(b.name));
    grid.replaceChildren(...list.map(tile));
    count.textContent = `${list.length} ${kind === "item" || kind === "uw2item" ? "items" : "creatures"}${q ? " found" : ""}`;
  }

  function tile(m) {
    const li = document.createElement("li");
    const a = document.createElement("a");
    a.href = `model.html?id=${encodeURIComponent(m.key)}` + (kind === "creature" && version === "1" ? "&version=1" : "");
    const img = document.createElement("img");
    img.src = m.thumb;
    img.alt = "";
    img.loading = "lazy";
    img.width = 160;
    img.height = 160;
    const name = document.createElement("span");
    name.className = "name";
    name.textContent = m.name;
    a.append(img, name);
    if (m.variant_of || m.pack === "uw1") {
      const badge = document.createElement("span");
      badge.className = "badge";
      badge.textContent = m.pack ? "New pack" : "variant";
      a.append(badge);
    }
    li.append(a);
    return li;
  }

  function navigate() {
    history.replaceState(null, "", kind === "creature" ? (version === "1" ? "?version=1" : "./") : `?kind=${kind}` + (kind === "item" && packOnly.checked ? "&pack=1" : ""));
    show();
  }
  versions.forEach(b => b.addEventListener("click", () => {
    version = b.dataset.version;
    navigate();
  }));
  packOnly.addEventListener("change", navigate);
  tabs.forEach(t => t.addEventListener("click", () => {
    kind = t.dataset.kind;
    navigate();
  }));
  search.addEventListener("input", show);
  show();
})();
