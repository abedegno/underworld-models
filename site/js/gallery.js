// The front page: a grid of every model, with Creatures and Items tabs and a search over names.
// Nothing 3D is loaded here; each tile is a still picture and a link to the model's page.
(async function () {
  const grid = document.getElementById("grid");
  const search = document.getElementById("search");
  const count = document.getElementById("count");
  const tabs = [...document.querySelectorAll(".tabs button")];
  const models = await (await fetch("data/models.json")).json();
  const availability = document.getElementById("availability");
  const missing = await (await fetch("data/missing.json")).json();
  models.push(...missing);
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
  if (["missing", "ready"].includes(params.get("status"))) availability.value = params.get("status");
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
      .map(m => version === "1" && m.version === 2 ?
        (m.v1 || { ...m, missing: true, legacy: true }) : m)
      .filter(m => availability.value === "all" || Boolean(m.missing) === (availability.value === "missing"))
      .filter(m => m && (kind !== "item" || !packOnly.checked || m.pack) && (!q || m.name.toLowerCase().includes(q) || m.id.toLowerCase().includes(q) ||
        m.colourings?.some(c => c.name.toLowerCase().includes(q))));
    if (kind === "creature" && version === "1") list.sort((a,b) => a.name.localeCompare(b.name));
    grid.replaceChildren(...list.map(tile));
    const absent = list.filter(m => m.missing).length;
    count.textContent = `${list.length} ${kind === "item" || kind === "uw2item" ? "items" : "creatures"}${q ? " found" : ""} · ${list.length - absent} available · ${absent} missing`;
  }

  function tile(m) {
    const li = document.createElement("li");
    if (m.missing) {
      li.className = "placeholder";
      const label = document.createElement("span");
      label.className = "name";
      label.textContent = m.name;
      const status = document.createElement("small");
      status.textContent = m.id + (m.legacy ? " · No V1 model" : " · No 3D model");
      if (m.frame) {
        const canvas = document.createElement("canvas");
        canvas.width = canvas.height = 160;
        const image = new Image();
        image.onload = () => {
          const ctx = canvas.getContext("2d");
          ctx.imageSmoothingEnabled = false;
          ctx.drawImage(image, ...m.frame, Math.floor((160-m.frame[2])/2),
            Math.floor((160-m.frame[3])/2), m.frame[2], m.frame[3]);
        };
        image.src = m.thumb;
        status.textContent = m.id + (m.source ? " · Preview pending" : " · Godot effect");
        li.append(canvas);
        if (m.source) {
          const link = document.createElement("a");
          link.href = m.source;
          link.textContent = "Model files ↗";
          li.append(label, status, link);
          return li;
        }
      } else if (m.legacy) {
        const link = document.createElement("a");
        link.href = "model.html?id=" + encodeURIComponent(m.key);
        link.textContent = "View V2 →";
        li.append(link);
      } else {
        const img = document.createElement("img");
        img.src = m.thumb;
        img.alt = "DOS sprite";
        img.loading = "lazy";
        li.append(img);
      }
      li.append(label, status);
      return li;
    }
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
    const url = new URL(location.href);
    url.search = "";
    if (kind !== "creature") url.searchParams.set("kind", kind);
    if (kind === "creature" && version === "1") url.searchParams.set("version", version);
    if (kind === "item" && packOnly.checked) url.searchParams.set("pack", "1");
    if (availability.value !== "all") url.searchParams.set("status", availability.value);
    if (search.value) url.searchParams.set("q", search.value);
    history.replaceState(null, "", url);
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
  availability.addEventListener("change", navigate);
  search.addEventListener("input", navigate);
  show();
})();
