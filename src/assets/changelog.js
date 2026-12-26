(() => {
  const root = document.querySelector(".changelog");
  if (!root) return;
  const tabs = [...root.querySelectorAll("[data-window-tab]")];
  const agents = [...root.querySelectorAll("[data-agent-filter]")];
  const search = root.querySelector("#cl-search");
  const windows = [...root.querySelectorAll("[data-window-panel]")];
  const kpis = {
    recoveries: root.querySelector("[data-kpi=recoveries]"),
    regressions: root.querySelector("[data-kpi=regressions]"),
    added: root.querySelector("[data-kpi=added]"),
    delta: root.querySelector("[data-kpi=delta]"),
    caption: root.querySelector("[data-kpi-caption]")
  };
  let windowKey = "24h";
  let agentKey = "all";

  function fmtDelta(n) {
    if (n == null || n === "") return "—";
    const v = Number(n);
    if (!Number.isFinite(v)) return "—";
    return (v > 0 ? "+" : "") + v + " pp";
  }

  function applyKpis() {
    const src = root.querySelector(`[data-kpi-source="${windowKey}"]`);
    if (!src) return;
    if (kpis.recoveries) kpis.recoveries.textContent = src.dataset.recoveries;
    if (kpis.regressions) kpis.regressions.textContent = src.dataset.regressions;
    if (kpis.added) kpis.added.textContent = src.dataset.added;
    if (kpis.delta) kpis.delta.textContent = fmtDelta(src.dataset.delta);
    if (kpis.caption) kpis.caption.textContent = src.dataset.caption;
  }

  function rowVisible(el) {
    let agentOk = agentKey === "all";
    if (!agentOk && el.dataset.agent) agentOk = el.dataset.agent === agentKey;
    else if (!agentOk && el.dataset.agents) agentOk = el.dataset.agents.split(",").filter(Boolean).includes(agentKey);
    else if (!agentOk) agentOk = true;
    const q = (search && search.value || "").trim().toLowerCase();
    const hay = (el.dataset.q || el.textContent || "").toLowerCase();
    return agentOk && (!q || hay.includes(q));
  }

  function applyFilters() {
    windows.forEach(panel => {
      const on = panel.dataset.windowPanel === windowKey;
      panel.hidden = !on;
      if (!on) return;
      panel.querySelectorAll("[data-cl-row]").forEach(row => {
        row.hidden = !rowVisible(row);
      });
      panel.querySelectorAll("[data-cl-section]").forEach(section => {
        const rows = [...section.querySelectorAll("[data-cl-row]")];
        const visible = rows.filter(r => !r.hidden).length;
        const empty = section.querySelector("[data-cl-empty]");
        const none = section.querySelector("[data-cl-none]");
        const filtered = section.querySelector("[data-cl-filtered]");
        if (empty) empty.hidden = rows.length !== 0;
        if (none) none.hidden = !(rows.length && visible === 0);
        if (filtered) filtered.hidden = visible === 0;
        const count = section.querySelector("[data-cl-count]");
        if (count) count.textContent = String(visible);
        const table = section.querySelector(".trend-scroll");
        if (table) table.hidden = rows.length > 0 && visible === 0;
      });
    });
  }

  tabs.forEach(btn => btn.addEventListener("click", () => {
    windowKey = btn.dataset.windowTab;
    tabs.forEach(t => t.setAttribute("aria-selected", t === btn ? "true" : "false"));
    applyKpis();
    applyFilters();
  }));
  agents.forEach(btn => btn.addEventListener("click", () => {
    agentKey = btn.dataset.agentFilter;
    agents.forEach(t => t.setAttribute("aria-pressed", t === btn ? "true" : "false"));
    applyFilters();
  }));
  if (search) search.addEventListener("input", applyFilters);
  applyKpis();
  applyFilters();
})();
