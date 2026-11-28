(function () {
  "use strict";

  // Mobile navigation toggle
  const navToggle = document.querySelector(".nav-toggle");
  const primaryNav = document.getElementById("primary-nav");
  if (navToggle && primaryNav) {
    navToggle.addEventListener("click", () => {
      const expanded = navToggle.getAttribute("aria-expanded") === "true";
      navToggle.setAttribute("aria-expanded", String(!expanded));
      primaryNav.classList.toggle("open", !expanded);
    });
  }

  const ALLOWED_TRANSITIONS = {
    open: ["investigating"],
    investigating: ["resolved", "open"],
    resolved: ["open"],
  };

  function el(tag, attrs, text) {
    const node = document.createElement(tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (k === "className") {
          node.className = v;
        } else if (v !== null && v !== undefined) {
          node.setAttribute(k, String(v));
        }
      }
    }
    if (text !== undefined && text !== null) {
      node.textContent = String(text);
    }
    return node;
  }

  function svgEl(tag, attrs) {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        node.setAttribute(k, String(v));
      }
    }
    return node;
  }

  function badgeIcon(kind) {
    const svg = svgEl("svg", { viewBox: "0 0 16 16", "aria-hidden": "true" });
    if (kind === "matched") {
      svg.appendChild(svgEl("circle", { cx: 8, cy: 8, r: 6.5, fill: "none", stroke: "currentColor", "stroke-width": 1.6 }));
      svg.appendChild(svgEl("path", { d: "M5 8.2l2 2 4-4.2", fill: "none", stroke: "currentColor", "stroke-width": 1.7, "stroke-linecap": "round" }));
    } else if (kind === "missing") {
      svg.appendChild(svgEl("circle", { cx: 8, cy: 8, r: 6, fill: "currentColor" }));
    } else if (kind === "short") {
      svg.appendChild(svgEl("path", { d: "M8 12.5L2.5 4h11z", fill: "currentColor" }));
    } else if (kind === "excess") {
      svg.appendChild(svgEl("path", { d: "M8 3.5L13.5 12h-11z", fill: "currentColor" }));
    } else if (kind === "open") {
      svg.appendChild(svgEl("circle", { cx: 8, cy: 8, r: 5.5, fill: "none", stroke: "currentColor", "stroke-width": 2 }));
    } else if (kind === "investigating") {
      svg.appendChild(svgEl("rect", { x: 3, y: 3, width: 10, height: 10, rx: 2, fill: "none", stroke: "currentColor", "stroke-width": 1.8 }));
      svg.appendChild(svgEl("circle", { cx: 8, cy: 8, r: 2.2, fill: "currentColor" }));
    } else {
      svg.appendChild(svgEl("path", { d: "M3 8.5l3.2 3.2L13 5", fill: "none", stroke: "currentColor", "stroke-width": 2, "stroke-linecap": "round" }));
    }
    return svg;
  }

  function makeBadge(kind, label) {
    const span = el("span", { className: `badge badge-${kind}` });
    span.appendChild(badgeIcon(kind));
    span.appendChild(document.createTextNode(label || kind));
    return span;
  }

  function formatLocalTime(isoStr) {
    if (!isoStr) return "n/a";
    const dt = new Date(isoStr);
    if (Number.isNaN(dt.getTime())) return isoStr;
    return new Intl.DateTimeFormat(undefined, {
      year: "numeric",
      month: "short",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    }).format(dt);
  }

  function showRecoveryBanner(warning) {
    const banner = document.getElementById("recovery-banner");
    if (!banner) return;
    if (warning) {
      banner.textContent = warning;
      banner.classList.remove("hidden");
    } else {
      banner.classList.add("hidden");
    }
  }

  async function apiJson(url, options) {
    const resp = await fetch(url, options);
    const data = await resp.json();
    if (!resp.ok) {
      throw new Error(data.error || `Request failed (${resp.status})`);
    }
    return data;
  }

  // =========================================================================
  // Exception Investigation Center
  // =========================================================================
  function initExceptionsPage() {
    const overviewStrip = document.getElementById("overview-strip");
    const qInput = document.getElementById("filter-q");
    const typeSelect = document.getElementById("filter-type");
    const statusSelect = document.getElementById("filter-status");
    const sortSelect = document.getElementById("filter-sort");
    const clearBtn = document.getElementById("clear-filters");
    const emptyClearBtn = document.getElementById("empty-clear-btn");
    const tbody = document.getElementById("exceptions-tbody");
    const tableContainer = document.getElementById("table-container");
    const emptyState = document.getElementById("empty-state");
    const queueSummary = document.getElementById("queue-summary");

    // Detail panel elements
    const backdrop = document.getElementById("panel-backdrop");
    const panel = document.getElementById("detail-panel");
    const closePanelBtn = document.getElementById("close-panel-btn");
    const detailTitle = document.getElementById("detail-title");
    const detailSubtitle = document.getElementById("detail-subtitle");
    const detailBadges = document.getElementById("detail-badges");
    const detailMetrics = document.getElementById("detail-metrics");
    const reclassifiedBanner = document.getElementById("reclassified-banner");
    const panelFeedback = document.getElementById("panel-feedback");
    const detailStatus = document.getElementById("detail-status");
    const statusHint = document.getElementById("status-hint");
    const saveStatusBtn = document.getElementById("save-status-btn");
    const noteForm = document.getElementById("note-form");
    const detailNote = document.getElementById("detail-note");
    const noteCounter = document.getElementById("note-counter");
    const saveNoteBtn = document.getElementById("save-note-btn");
    const historyOrderBtn = document.getElementById("history-order-btn");
    const historyList = document.getElementById("history-list");
    const historyEmpty = document.getElementById("history-empty");

    let activeRef = null;
    let lastTriggerBtn = null;
    let activeHistory = [];
    let newestFirst = false;
    let debounceTimer = null;

    function readStateFromUrl() {
      const p = new URLSearchParams(window.location.search);
      return {
        q: p.get("q") || "",
        type: p.get("type") || "all",
        status: p.get("status") || "all",
        sort: p.get("sort") || "difference",
        dir: p.get("dir") || "desc",
        include_matched: p.get("include_matched") || "",
        ref: p.get("ref") || "",
      };
    }

    function applyStateToInputs(st) {
      qInput.value = st.q;
      typeSelect.value = st.type;
      statusSelect.value = st.status;
      const sortVal = `${st.sort}:${st.dir}`;
      if ([...sortSelect.options].some((o) => o.value === sortVal)) {
        sortSelect.value = sortVal;
      } else {
        sortSelect.value = "difference:desc";
      }
    }

    function currentFilterState() {
      const [sort, dir] = sortSelect.value.split(":");
      const typeVal = typeSelect.value;
      return {
        q: qInput.value.trim(),
        type: typeVal,
        status: statusSelect.value,
        sort: sort || "difference",
        dir: dir || "desc",
        include_matched: typeVal === "matched" || readStateFromUrl().include_matched === "1" ? "1" : "",
      };
    }

    function pushUrlState(st, replace) {
      const p = new URLSearchParams();
      if (st.q) p.set("q", st.q);
      if (st.type && st.type !== "all") p.set("type", st.type);
      if (st.status && st.status !== "all") p.set("status", st.status);
      if (st.sort !== "difference" || st.dir !== "desc") {
        p.set("sort", st.sort);
        p.set("dir", st.dir);
      }
      if (st.include_matched === "1" || st.type === "matched") {
        p.set("include_matched", "1");
      }
      if (activeRef) {
        p.set("ref", activeRef);
      }
      const qs = p.toString();
      const target = qs ? `/exceptions?${qs}` : "/exceptions";
      if (replace) {
        window.history.replaceState(null, "", target);
      } else {
        window.history.pushState(null, "", target);
      }
    }

    function renderOverview(overview, st) {
      overviewStrip.textContent = "";
      const tiles = [
        { key: "total", label: "Total Exceptions", val: overview.total_exceptions, type: "all", status: "all", pressed: st.type === "all" && st.status === "all" },
        { key: "open", label: "Open", val: overview.open, type: "all", status: "open", pressed: st.status === "open" },
        { key: "investigating", label: "Investigating", val: overview.investigating, type: "all", status: "investigating", pressed: st.status === "investigating" },
        { key: "resolved", label: "Resolved", val: overview.resolved, type: "all", status: "resolved", pressed: st.status === "resolved" },
        { key: "missing", label: "Missing", val: overview.missing, type: "missing", status: "all", pressed: st.type === "missing" },
        { key: "short", label: "Short", val: overview.short, type: "short", status: "all", pressed: st.type === "short" },
        { key: "excess", label: "Excess", val: overview.excess, type: "excess", status: "all", pressed: st.type === "excess" },
      ];
      for (const t of tiles) {
        const btn = el("button", {
          type: "button",
          className: "tile-btn",
          "aria-pressed": String(Boolean(t.pressed)),
        });
        btn.appendChild(el("span", { className: "tile-label" }, t.label));
        btn.appendChild(el("span", { className: "tile-value" }, t.val));
        btn.addEventListener("click", () => {
          typeSelect.value = t.type;
          statusSelect.value = t.status;
          const next = currentFilterState();
          if (t.type !== "matched") next.include_matched = "";
          pushUrlState(next, false);
          loadQueue(next);
        });
        overviewStrip.appendChild(btn);
      }
    }

    function renderTable(items, totalRecords) {
      tbody.textContent = "";
      if (items.length === 0) {
        tableContainer.classList.add("hidden");
        emptyState.classList.remove("hidden");
        queueSummary.textContent = `0 matching items (${totalRecords} distinct references reconciled)`;
        return;
      }
      tableContainer.classList.remove("hidden");
      emptyState.classList.add("hidden");
      queueSummary.textContent = `Showing ${items.length} of ${totalRecords} distinct references`;

      const frag = document.createDocumentFragment();
      for (const item of items) {
        const tr = el("tr");

        const refTd = el("td", {
          className: "ref-cell",
          title: item.display_ref === item.ref ? item.display_ref : `${item.display_ref} (${item.ref})`,
        }, item.display_ref);
        tr.appendChild(refTd);

        const typeTd = el("td");
        typeTd.appendChild(makeBadge(item.category, item.category));
        tr.appendChild(typeTd);

        tr.appendChild(el("td", { className: "num" }, item.expected_formatted));
        tr.appendChild(el("td", { className: "num" }, item.settled_formatted));
        tr.appendChild(el("td", { className: "num" }, item.difference_formatted));

        const statusTd = el("td");
        statusTd.appendChild(makeBadge(item.status, item.status));
        tr.appendChild(statusTd);

        tr.appendChild(
          el("td", {
            className: "muted-cell",
            title: item.last_updated || "No investigation activity",
          }, formatLocalTime(item.last_updated))
        );

        const actionTd = el("td");
        const inspectBtn = el("button", { type: "button", className: "btn btn-secondary" }, "Inspect");
        inspectBtn.addEventListener("click", () => openDetail(item.ref, inspectBtn));
        actionTd.appendChild(inspectBtn);
        tr.appendChild(actionTd);

        frag.appendChild(tr);
      }
      tbody.appendChild(frag);
    }

    async function loadQueue(st) {
      const p = new URLSearchParams();
      if (st.q) p.set("q", st.q);
      if (st.type) p.set("type", st.type);
      if (st.status) p.set("status", st.status);
      if (st.sort) p.set("sort", st.sort);
      if (st.dir) p.set("dir", st.dir);
      if (st.include_matched === "1" || st.type === "matched") p.set("include_matched", "1");

      try {
        const data = await apiJson(`/api/exceptions?${p.toString()}`);
        showRecoveryBanner(data.warning);
        renderOverview(data.overview, st);
        renderTable(data.items, data.total_records);
      } catch (err) {
        queueSummary.textContent = err.message;
      }
    }

    function setFeedback(kind, message) {
      if (!message) {
        panelFeedback.className = "feedback-msg hidden";
        panelFeedback.textContent = "";
        return;
      }
      panelFeedback.className = `feedback-msg ${kind}`;
      panelFeedback.textContent = message;
    }

    function renderHistoryList() {
      historyList.textContent = "";
      if (!activeHistory.length) {
        historyEmpty.classList.remove("hidden");
        return;
      }
      historyEmpty.classList.add("hidden");
      const items = newestFirst ? [...activeHistory].reverse() : activeHistory;
      for (const ev of items) {
        const li = el("li", { className: "history-item" });
        const meta = el("div", { className: "history-meta" });
        meta.appendChild(el("strong", null, ev.type === "status_change" ? "Status change" : "Note"));
        meta.appendChild(el("span", { title: ev.ts }, formatLocalTime(ev.ts)));
        li.appendChild(meta);

        const bodyText = ev.type === "status_change" ? `${ev.from} → ${ev.to}` : ev.text;
        li.appendChild(el("div", { className: "history-text" }, bodyText));
        historyList.appendChild(li);
      }
    }

    function renderDetail(payload) {
      const rec = payload.record;
      const detail = payload.detail;
      activeRef = detail.ref;
      activeHistory = detail.history || [];

      detailTitle.textContent = rec ? rec.display_ref : detail.ref;
      detailSubtitle.textContent = rec && rec.display_ref !== detail.ref ? `Normalized key: ${detail.ref}` : `Normalized key: ${detail.ref}`;

      detailBadges.textContent = "";
      if (rec) {
        detailBadges.appendChild(makeBadge(rec.category, rec.category));
      }
      detailBadges.appendChild(makeBadge(detail.status, detail.status));

      reclassifiedBanner.classList.toggle("hidden", !payload.is_reclassified);

      detailMetrics.textContent = "";
      const metrics = rec
        ? [
            ["Expected", rec.expected_formatted],
            ["Settled", rec.settled_formatted],
            ["Difference", rec.difference_formatted],
            ["Settlement rows", String(rec.row_count)],
          ]
        : [["Status", detail.status], ["Notes", String(detail.note_count)]];
      for (const [label, val] of metrics) {
        const box = el("div", { className: "metric-box" });
        box.appendChild(el("div", { className: "metric-label" }, label));
        box.appendChild(el("div", { className: "metric-val" }, val));
        detailMetrics.appendChild(box);
      }

      const currentStatus = detail.status;
      const allowedNext = ALLOWED_TRANSITIONS[currentStatus] || [];
      for (const opt of detailStatus.options) {
        const isCurrent = opt.value === currentStatus;
        const isAllowed = allowedNext.includes(opt.value);
        opt.disabled = !isCurrent && !isAllowed;
        if (isCurrent) {
          opt.textContent = `${opt.value} (current)`;
        } else if (isAllowed) {
          opt.textContent = opt.value;
        } else {
          opt.textContent = `${opt.value} (unavailable)`;
        }
      }
      detailStatus.value = allowedNext[0] || currentStatus;
      statusHint.textContent = `Current: ${currentStatus}. Allowed next: ${allowedNext.join(", ")}.`;

      renderHistoryList();
    }

    async function openDetail(ref, triggerBtn) {
      lastTriggerBtn = triggerBtn || document.activeElement;
      setFeedback("", "");
      backdrop.classList.remove("hidden");
      panel.classList.remove("hidden");
      requestAnimationFrame(() => {
        backdrop.classList.add("open");
        panel.classList.add("open");
      });
      closePanelBtn.focus();

      try {
        const data = await apiJson(`/api/exceptions/${encodeURIComponent(ref)}`);
        renderDetail(data);
        pushUrlState(currentFilterState(), true);
      } catch (err) {
        setFeedback("error", err.message);
      }
    }

    function closePanel() {
      activeRef = null;
      backdrop.classList.remove("open");
      panel.classList.remove("open");
      setTimeout(() => {
        if (!activeRef) {
          backdrop.classList.add("hidden");
          panel.classList.add("hidden");
        }
      }, 170);
      pushUrlState(currentFilterState(), true);
      if (lastTriggerBtn && typeof lastTriggerBtn.focus === "function") {
        lastTriggerBtn.focus();
      }
    }

    // Focus trap + global Escape close while dialog is open
    panel.setAttribute("tabindex", "-1");
    document.addEventListener("keydown", (e) => {
      if (panel.classList.contains("hidden")) return;
      if (e.key === "Escape") {
        e.preventDefault();
        closePanel();
        return;
      }
      if (e.key !== "Tab") return;
      const focusable = [...panel.querySelectorAll('button:not(:disabled), select:not(:disabled), textarea:not(:disabled), input:not(:disabled), [tabindex="0"]')];
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    });

    closePanelBtn.addEventListener("click", closePanel);
    backdrop.addEventListener("click", closePanel);

    saveStatusBtn.addEventListener("click", async () => {
      if (!activeRef) return;
      const nextStatus = detailStatus.value;
      saveStatusBtn.disabled = true;
      setFeedback("", "");
      try {
        const res = await apiJson(`/api/exceptions/${encodeURIComponent(activeRef)}/status`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ status: nextStatus }),
        });
        renderDetail(res);
        setFeedback("success", `Status updated to ${res.detail.status}.`);
        await loadQueue(currentFilterState());
      } catch (err) {
        setFeedback("error", err.message);
      } finally {
        saveStatusBtn.disabled = false;
      }
    });

    detailNote.addEventListener("input", () => {
      noteCounter.textContent = `${detailNote.value.length} / 1,000`;
    });

    noteForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!activeRef) return;
      saveNoteBtn.disabled = true;
      setFeedback("", "");
      try {
        const res = await apiJson(`/api/exceptions/${encodeURIComponent(activeRef)}/notes`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: detailNote.value }),
        });
        detailNote.value = "";
        noteCounter.textContent = "0 / 1,000";
        renderDetail(res);
        setFeedback("success", "Note appended to investigation history.");
        await loadQueue(currentFilterState());
      } catch (err) {
        setFeedback("error", err.message);
      } finally {
        saveNoteBtn.disabled = false;
      }
    });

    historyOrderBtn.addEventListener("click", () => {
      newestFirst = !newestFirst;
      historyOrderBtn.textContent = newestFirst ? "Order: Newest first" : "Order: Oldest first";
      renderHistoryList();
    });

    function onFilterChange() {
      const st = currentFilterState();
      pushUrlState(st, false);
      loadQueue(st);
    }

    qInput.addEventListener("input", () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(onFilterChange, 150);
    });
    typeSelect.addEventListener("change", onFilterChange);
    statusSelect.addEventListener("change", onFilterChange);
    sortSelect.addEventListener("change", onFilterChange);

    function resetFilters() {
      qInput.value = "";
      typeSelect.value = "all";
      statusSelect.value = "all";
      sortSelect.value = "difference:desc";
      const st = currentFilterState();
      st.include_matched = "";
      pushUrlState(st, false);
      loadQueue(st);
    }

    clearBtn.addEventListener("click", resetFilters);
    emptyClearBtn.addEventListener("click", resetFilters);

    window.addEventListener("popstate", () => {
      const st = readStateFromUrl();
      applyStateToInputs(st);
      loadQueue(st);
      if (st.ref) {
        openDetail(st.ref, null);
      } else if (activeRef) {
        closePanel();
      }
    });

    const initial = readStateFromUrl();
    applyStateToInputs(initial);
    loadQueue(initial);
    if (initial.ref) {
      openDetail(initial.ref, null);
    }
  }

  // =========================================================================
  // Reconciliation Insights Dashboard
  // =========================================================================
  function initInsightsPage() {
    const kpiGrid = document.getElementById("kpi-grid");
    const donutSvg = document.getElementById("donut-chart");
    const donutLegend = document.getElementById("donut-legend");
    const evsBars = document.getElementById("evs-bars");
    const evsExplanation = document.getElementById("evs-explanation");
    const netVarianceLabel = document.getElementById("net-variance-label");
    const perfGrid = document.getElementById("performance-grid");
    const insightsList = document.getElementById("insights-list");
    const attentionTbody = document.getElementById("attention-tbody");
    const attentionEmpty = document.getElementById("attention-empty");
    const recentList = document.getElementById("recent-activity-list");
    const recentEmpty = document.getElementById("recent-activity-empty");

    const CATEGORY_COLORS = {
      matched: "#0b6e4f",
      missing: "#b91c1c",
      short: "#c2410c",
      excess: "#9d174d",
    };

    function renderKpis(kpis) {
      kpiGrid.textContent = "";
      const cards = [
        { label: "Total Records", val: kpis.total_records, sub: "Distinct normalized refs", href: "/exceptions?type=all&include_matched=1" },
        { label: "Matched", val: kpis.matched, sub: "Settled exactly", href: "/exceptions?type=matched&include_matched=1" },
        { label: "Exceptions", val: kpis.total_exceptions, sub: `${kpis.unresolved} unresolved · ${kpis.resolved} resolved`, href: "/exceptions" },
        { label: "Success Rate", val: `${kpis.success_rate.toFixed(1)}%`, sub: `${kpis.exception_rate.toFixed(1)}% exception rate`, href: "/exceptions?type=matched&include_matched=1" },
        { label: "Total Shortfall", val: kpis.total_shortfall_formatted, sub: "Short settlements", href: "/exceptions?type=short" },
        { label: "Total Excess", val: kpis.total_excess_formatted, sub: "Over-settled variance", href: "/exceptions?type=excess" },
      ];
      for (const c of cards) {
        const a = el("a", { className: "kpi-card", href: c.href });
        a.appendChild(el("span", { className: "kpi-label" }, c.label));
        a.appendChild(el("span", { className: "kpi-value" }, c.val));
        a.appendChild(el("span", { className: "kpi-sub" }, c.sub));
        kpiGrid.appendChild(a);
      }
    }

    function renderDonut(breakdown, total) {
      donutSvg.textContent = "";
      donutLegend.textContent = "";

      const cx = 110;
      const cy = 110;
      const r = 78;
      const circ = 2 * Math.PI * r;

      if (total === 0) {
        donutSvg.appendChild(svgEl("circle", { cx, cy, r, fill: "none", stroke: "#dce3df", "stroke-width": 26 }));
        const t = svgEl("text", { x: cx, y: cy + 5, "text-anchor": "middle", fill: "#4c5b55", "font-size": 14, "font-weight": 700 });
        t.textContent = "No data";
        donutSvg.appendChild(t);
      } else {
        let offset = 0;
        for (const row of breakdown) {
          if (row.count === 0) continue;
          const frac = row.count / total;
          const segLen = frac * circ;
          const href = row.category === "matched"
            ? "/exceptions?type=matched&include_matched=1"
            : `/exceptions?type=${encodeURIComponent(row.category)}`;

          const link = svgEl("a", { href, "aria-label": `${row.label}: ${row.count} (${row.percent.toFixed(1)}%)` });
          const circle = svgEl("circle", {
            cx,
            cy,
            r,
            fill: "none",
            stroke: CATEGORY_COLORS[row.category],
            "stroke-width": 26,
            "stroke-dasharray": `${segLen} ${circ}`,
            "stroke-dashoffset": -offset,
            transform: `rotate(-90 ${cx} ${cy})`,
            class: "donut-segment",
          });
          const title = svgEl("title");
          title.textContent = `${row.label}: ${row.count} (${row.percent.toFixed(1)}%)`;
          circle.appendChild(title);
          link.appendChild(circle);
          donutSvg.appendChild(link);
          offset += segLen;
        }

        const centerCount = svgEl("text", { x: cx, y: cy - 2, "text-anchor": "middle", fill: "#18221e", "font-size": 24, "font-weight": 700, style: "pointer-events: none;" });
        centerCount.textContent = String(total);
        const centerLabel = svgEl("text", { x: cx, y: cy + 18, "text-anchor": "middle", fill: "#4c5b55", "font-size": 12, "font-weight": 600, style: "pointer-events: none;" });
        centerLabel.textContent = "records";
        donutSvg.appendChild(centerCount);
        donutSvg.appendChild(centerLabel);
      }

      for (const row of breakdown) {
        const href = row.category === "matched"
          ? "/exceptions?type=matched&include_matched=1"
          : `/exceptions?type=${encodeURIComponent(row.category)}`;
        const li = el("li");
        const a = el("a", { className: "legend-item", href });
        a.appendChild(makeBadge(row.category, row.label));
        a.appendChild(el("span", { className: "num" }, `${row.count} (${row.percent.toFixed(1)}%)`));
        li.appendChild(a);
        donutLegend.appendChild(li);
      }
    }

    function renderExpectedVsSettled(evs) {
      evsBars.textContent = "";
      netVarianceLabel.textContent = `Net variance (rows with settlement): ${evs.net_variance_formatted}`;
      const maxVal = Math.max(evs.expected, evs.settled, evs.shortfall, evs.excess, evs.unsettled_missing_expected, 1);

      const rows = [
        ["Total Expected (all records)", evs.expected, evs.expected_formatted, "#0f3d2e"],
        ["Total Settled (records with rows)", evs.settled, evs.settled_formatted, "#0b6e4f"],
        ["Unsettled Expected (missing rows)", evs.unsettled_missing_expected, evs.unsettled_missing_expected_formatted, "#b91c1c"],
        ["Total Shortfall (short records)", evs.shortfall, evs.shortfall_formatted, "#c2410c"],
        ["Total Excess (excess records)", evs.excess, evs.excess_formatted, "#9d174d"],
      ];

      for (const [label, raw, formatted, color] of rows) {
        const wrap = el("div");
        const head = el("div", { className: "bar-row-head" });
        head.appendChild(el("span", null, label));
        head.appendChild(el("span", null, formatted));
        wrap.appendChild(head);

        const track = el("div", { className: "bar-track" });
        const pct = Math.max(0, Math.min(100, (raw / maxVal) * 100));
        const fill = el("div", { className: "bar-fill", style: `width: ${pct.toFixed(1)}%; background: ${color};` });
        track.appendChild(fill);
        wrap.appendChild(track);
        evsBars.appendChild(wrap);
      }

      evsExplanation.textContent =
        `Total settled (${evs.settled_formatted}) sums only records with settlement rows; missing records (${evs.unsettled_missing_expected_formatted}) contribute nothing to settled totals and are tracked separately.`;
    }

    function renderPerformance(perf) {
      perfGrid.textContent = "";
      const items = [
        ["Processed", perf.processed, "Distinct normalized references"],
        ["Matched", perf.matched, "Exact settlement match"],
        ["Unresolved", perf.unresolved, "Open + investigating exceptions"],
        ["Resolved", perf.resolved, "Investigated (still exceptions)"],
        ["Success Rate", `${perf.success_rate.toFixed(1)}%`, "Matched / Total × 100"],
        ["Exception Rate", `${perf.exception_rate.toFixed(1)}%`, "Exceptions / Total × 100"],
      ];
      for (const [label, val, desc] of items) {
        const box = el("div", { className: "perf-item" });
        box.appendChild(el("span", null, label));
        box.appendChild(el("strong", null, val));
        box.appendChild(el("small", null, desc));
        perfGrid.appendChild(box);
      }
    }

    function renderInsights(insights) {
      insightsList.textContent = "";
      for (const item of insights) {
        const card = el("div", { className: `insight-card ${item.severity}` });
        card.appendChild(el("h3", null, item.title));
        const p = el("p", null, item.message);
        card.appendChild(p);
        if (item.ref) {
          const link = el("a", {
            href: `/exceptions?ref=${encodeURIComponent(item.ref)}`,
            style: "display:inline-block;margin-top:6px;font-size:13px;font-weight:600;",
          }, `Inspect ${item.ref} →`);
          card.appendChild(link);
        }
        insightsList.appendChild(card);
      }
    }

    function renderNeedsAttention(items) {
      attentionTbody.textContent = "";
      if (!items.length) {
        attentionEmpty.classList.remove("hidden");
        return;
      }
      attentionEmpty.classList.add("hidden");
      for (const item of items) {
        const tr = el("tr");
        const refTd = el("td", { className: "ref-cell" });
        const link = el("a", { href: `/exceptions?ref=${encodeURIComponent(item.ref)}` }, item.display_ref);
        refTd.appendChild(link);
        tr.appendChild(refTd);

        tr.appendChild(el("td", null, item.priority));

        const typeTd = el("td");
        typeTd.appendChild(makeBadge(item.category, item.category));
        tr.appendChild(typeTd);

        const stTd = el("td");
        stTd.appendChild(makeBadge(item.status, item.status));
        tr.appendChild(stTd);

        tr.appendChild(el("td", { className: "num" }, item.difference_formatted));
        attentionTbody.appendChild(tr);
      }
    }

    function renderRecentActivity(events) {
      recentList.textContent = "";
      if (!events.length) {
        recentEmpty.classList.remove("hidden");
        return;
      }
      recentEmpty.classList.add("hidden");
      for (const ev of events) {
        const li = el("li", { className: "history-item" });
        const meta = el("div", { className: "history-meta" });
        const left = el("span");
        const link = el("a", { href: `/exceptions?ref=${encodeURIComponent(ev.ref)}`, style: "font-weight:700;" }, ev.ref);
        left.appendChild(link);
        left.appendChild(document.createTextNode(ev.type === "status_change" ? " · Status change" : " · Note"));
        meta.appendChild(left);
        meta.appendChild(el("span", { title: ev.ts }, formatLocalTime(ev.ts)));
        li.appendChild(meta);

        const text = ev.type === "status_change" ? `${ev.from} → ${ev.to}` : ev.text;
        li.appendChild(el("div", { className: "history-text" }, text));
        recentList.appendChild(li);
      }
    }

    apiJson("/api/analytics")
      .then((data) => {
        showRecoveryBanner(data.warning);
        renderKpis(data.kpis);
        renderDonut(data.breakdown, data.kpis.total_records);
        renderExpectedVsSettled(data.expected_vs_settled);
        renderPerformance(data.performance);
        renderInsights(data.insights);
        renderNeedsAttention(data.needs_attention);
        renderRecentActivity(data.recent_activity);
      })
      .catch((err) => {
        showRecoveryBanner(err.message);
      });
  }

  const page = document.body.dataset.page;
  if (page === "exceptions") {
    initExceptionsPage();
  } else if (page === "insights") {
    initInsightsPage();
  }
})();
