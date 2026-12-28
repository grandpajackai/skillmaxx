(() => {
  const dataEl = document.getElementById("trend-data");
  if (!dataEl) return;
  let data;
  try { data = JSON.parse(dataEl.textContent); } catch { return; }
  const dates = data.dates || [];
  const charts = [...document.querySelectorAll(".trend-chart")];

  function showTip(fig, i, clientX, clientY) {
    const tip = fig.querySelector(".trend-tip");
    const svg = fig.querySelector("svg");
    const hover = svg && svg.querySelector(".trend-hover");
    if (!tip || !svg || i < 0 || i >= dates.length) return;
    const kind = fig.dataset.chart;
    const lines = [`<b>${dates[i]}</b>`];
    if (kind === "overall") lines.push(`Overall ${data.overall[i]}%`);
    else {
      for (const key of Object.keys(data.agents || {})) {
        const btn = document.querySelector(`.trend-tog[data-series="${key}"]`);
        if (btn && btn.getAttribute("aria-pressed") === "false") continue;
        lines.push(`${data.names[key]} ${data.agents[key][i]}%`);
      }
    }
    tip.innerHTML = lines.join("<br>");
    tip.hidden = false;
    const box = fig.getBoundingClientRect();
    const left = Math.min(Math.max(8, clientX - box.left + 12), box.width - 180);
    const top = Math.min(Math.max(8, clientY - box.top - 12), box.height - 80);
    tip.style.left = left + "px";
    tip.style.top = top + "px";
    if (hover) {
      const n = dates.length;
      const L = 48, R = 18, W = 920;
      const x = L + (W - L - R) * (n === 1 ? 0.5 : i / (n - 1));
      hover.setAttribute("x1", x.toFixed(1));
      hover.setAttribute("x2", x.toFixed(1));
      hover.setAttribute("visibility", "visible");
    }
  }

  function hideTip(fig) {
    const tip = fig.querySelector(".trend-tip");
    const hover = fig.querySelector(".trend-hover");
    if (tip) tip.hidden = true;
    if (hover) hover.setAttribute("visibility", "hidden");
  }

  function indexFromEvent(svg, evt) {
    const pt = svg.createSVGPoint();
    pt.x = evt.clientX; pt.y = evt.clientY;
    const ctm = svg.getScreenCTM();
    if (!ctm) return 0;
    const p = pt.matrixTransform(ctm.inverse());
    const n = dates.length;
    const L = 48, R = 18, W = 920;
    const t = (p.x - L) / (W - L - R);
    return Math.max(0, Math.min(n - 1, Math.round(t * (n - 1))));
  }

  charts.forEach(fig => {
    const svg = fig.querySelector("svg");
    if (!svg) return;
    svg.setAttribute("tabindex", "0");
    svg.addEventListener("pointermove", e => showTip(fig, indexFromEvent(svg, e), e.clientX, e.clientY));
    svg.addEventListener("pointerleave", () => hideTip(fig));
    svg.addEventListener("focus", () => {
      const box = svg.getBoundingClientRect();
      showTip(fig, dates.length - 1, box.right - 24, box.top + 40);
    });
    svg.addEventListener("blur", () => hideTip(fig));
    svg.addEventListener("keydown", e => {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault();
      const cur = +(svg.dataset.idx || dates.length - 1);
      const next = Math.max(0, Math.min(dates.length - 1, cur + (e.key === "ArrowRight" ? 1 : -1)));
      svg.dataset.idx = String(next);
      const box = svg.getBoundingClientRect();
      showTip(fig, next, box.left + box.width * (next / Math.max(dates.length - 1, 1)), box.top + 48);
    });
  });

  document.querySelectorAll(".trend-tog").forEach(btn => {
    btn.addEventListener("click", () => {
      const on = btn.getAttribute("aria-pressed") !== "true";
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      const key = btn.dataset.series;
      document.querySelectorAll(`[data-chart="agents"] [data-series="${key}"]`).forEach(el => {
        el.style.display = on ? "" : "none";
      });
    });
  });
})();
