(() => {
  "use strict";

  const initialStateEl = document.getElementById("initial-state");
  let appState = initialStateEl ? JSON.parse(initialStateEl.textContent || "{}") : {};

  const uiState = {
    activeView: "dashboard",
    selectedRef: null,
    ledgerFilter: "all",
    filters: {
      query: "",
      type: "all",
      status: "all",
      sort: "discrepancy_desc",
    },
    busy: false,
  };

  const CATEGORY_COLORS = {
    matched: "var(--brand-emerald)",
    missing: "var(--missing-fg)",
    short: "var(--short-fg)",
    excess: "var(--excess-fg)",
  };

  const CATEGORY_BADGE_CLASS = {
    matched: "badge-matched",
    missing: "badge-missing",
    short: "badge-short",
    excess: "badge-excess",
  };

  const STATUS_BADGE_CLASS = {
    open: "badge-open",
    investigating: "badge-investigating",
    resolved: "badge-resolved",
  };

  const CATEGORY_LABELS = {
    matched: "Matched",
    missing: "Missing",
    short: "Short Settlement",
    excess: "Excess Settlement",
  };

  const STATUS_LABELS = {
    open: "Open",
    investigating: "Investigating",
    resolved: "Resolved",
  };

  function esc(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatTimestamp(iso) {
    if (!iso) return "—";
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return String(iso);
    return date.toLocaleString(undefined, {
      year: "numeric",
      month: "short",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function showToast(message, isError = false) {
    const region = document.getElementById("toast-region");
    if (!region) return;
    const toast = document.createElement("div");
    toast.className = `toast${isError ? " is-error" : ""}`;
    toast.textContent = message;
    region.appendChild(toast);
    window.setTimeout(() => {
      toast.remove();
    }, 3400);
  }

  async function postJson(url, body) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.error || `Request failed (${res.status})`);
    }
    return data;
  }

  /* Theme Management */
  function initTheme() {
    const saved = window.localStorage.getItem("ledgermatch_theme");
    const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    const theme = saved || (prefersDark ? "dark" : "light");
    applyTheme(theme);

    const toggle = document.getElementById("theme-toggle");
    if (toggle) {
      toggle.addEventListener("click", () => {
        const current = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
        const next = current === "dark" ? "light" : "dark";
        applyTheme(next);
        window.localStorage.setItem("ledgermatch_theme", next);
      });
    }
  }

  function applyTheme(theme) {
    const isDark = theme === "dark";
    document.documentElement.setAttribute("data-theme", isDark ? "dark" : "light");
    const toggle = document.getElementById("theme-toggle");
    const label = document.getElementById("theme-toggle-label");
    if (toggle) toggle.setAttribute("aria-pressed", String(isDark));
    if (label) label.textContent = isDark ? "Light Mode" : "Dark Mode";
  }

  /* View Navigation */
  function switchView(viewName) {
    uiState.activeView = viewName;
    document.querySelectorAll(".nav-tab").forEach((tab) => {
      tab.classList.toggle("is-active", tab.dataset.view === viewName);
    });
    document.querySelectorAll(".view-panel").forEach((panel) => {
      const match = panel.id === `view-${viewName}`;
      panel.classList.toggle("is-active", match);
      panel.hidden = !match;
    });
  }

  function navigateToExceptions({ type = "all", status = "all", query = "" } = {}) {
    uiState.filters.type = type;
    uiState.filters.status = status;
    uiState.filters.query = query;
    syncFilterControls();
    switchView("exceptions");
    renderExceptionsView();
  }

  function navigateToWorkbenchLedger(filter = "all") {
    uiState.ledgerFilter = filter;
    document.querySelectorAll("[data-ledger-filter]").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.ledgerFilter === filter);
    });
    switchView("workbench");
    renderWorkbenchTables();
  }

  /* Filtering & Sorting (mirrors reconciliation.filter_exceptions) */
  function getFilteredExceptions() {
    const list = Array.isArray(appState.exceptions) ? [...appState.exceptions] : [];
    const q = uiState.filters.query.trim().toLowerCase();
    const typeFilter = uiState.filters.type;
    const statusFilter = uiState.filters.status;
    const sortBy = uiState.filters.sort;

    const filtered = list.filter((item) => {
      if (typeFilter !== "all" && item.category !== typeFilter) return false;
      if (statusFilter !== "all" && item.status !== statusFilter) return false;
      if (q) {
        const candidates = [item.ref, ...(item.raw_refs || [])].map((v) => String(v).toLowerCase());
        if (!candidates.some((c) => c.includes(q))) return false;
      }
      return true;
    });

    filtered.sort((a, b) => {
      if (sortBy === "discrepancy_asc") {
        return a.discrepancy - b.discrepancy || a.ref.localeCompare(b.ref);
      }
      if (sortBy === "updated_desc") {
        const ua = a.updated_at || "";
        const ub = b.updated_at || "";
        if (ua !== ub) return ub.localeCompare(ua);
        return b.discrepancy - a.discrepancy;
      }
      if (sortBy === "updated_asc") {
        const aMissing = !a.updated_at;
        const bMissing = !b.updated_at;
        if (aMissing !== bMissing) return aMissing ? 1 : -1;
        const ua = a.updated_at || "";
        const ub = b.updated_at || "";
        if (ua !== ub) return ua.localeCompare(ub);
        return a.ref.localeCompare(b.ref);
      }
      if (sortBy === "ref_asc") {
        return a.ref.localeCompare(b.ref);
      }
      return b.discrepancy - a.discrepancy || a.ref.localeCompare(b.ref);
    });

    return filtered;
  }

  function syncFilterControls() {
    const searchEl = document.getElementById("exc-search");
    const typeEl = document.getElementById("exc-filter-type");
    const statusEl = document.getElementById("exc-filter-status");
    const sortEl = document.getElementById("exc-sort");
    if (searchEl) searchEl.value = uiState.filters.query;
    if (typeEl) typeEl.value = uiState.filters.type;
    if (statusEl) statusEl.value = uiState.filters.status;
    if (sortEl) sortEl.value = uiState.filters.sort;
  }

  /* Render Everything */
  function renderAll() {
    renderHeaderMeta();
    renderDashboard();
    renderExceptionsView();
    renderWorkbenchInputs();
    renderWorkbenchTables();
    if (uiState.selectedRef) {
      const found = (appState.exceptions || []).find((e) => e.ref === uiState.selectedRef);
      if (found) {
        renderDrawerContent(found);
      } else {
        closeDrawer();
      }
    }
  }

  function renderHeaderMeta() {
    const overview = appState.analytics?.overview || {};
    const unresolved = overview.unresolved_exceptions ?? 0;
    const badge = document.getElementById("nav-unresolved-badge");
    if (badge) badge.textContent = String(unresolved);

    const pill = document.getElementById("active-preset-pill");
    if (pill) {
      const presetId = appState.workspace?.preset_id;
      const preset = (appState.presets || []).find((p) => p.id === presetId);
      pill.textContent = preset ? preset.name : "Custom Batch";
    }
  }

  /* VIEW 1: Dashboard */
  function renderDashboard() {
    const analytics = appState.analytics || {};
    const kpis = analytics.kpis || {};
    const overview = analytics.overview || {};
    const breakdown = analytics.breakdown || [];
    const insights = analytics.insights || [];
    const attention = analytics.attention_items || [];

    // 1. KPI Cards
    const kpiGrid = document.getElementById("kpi-grid");
    if (kpiGrid) {
      kpiGrid.innerHTML = `
        <button type="button" class="kpi-card" data-kpi-action="ledger-all">
          <div class="kpi-top"><span class="kpi-label">Total Transactions</span></div>
          <div class="kpi-value">${esc(kpis.total_transactions ?? 0)}</div>
          <div class="kpi-foot">
            <span>Expected ${esc(kpis.total_expected_formatted || "₹0.00")}</span>
            <span class="kpi-link-pill">View ledger →</span>
          </div>
        </button>

        <button type="button" class="kpi-card" data-kpi-action="ledger-matched">
          <div class="kpi-top"><span class="kpi-label">Matched Transactions</span></div>
          <div class="kpi-value is-success">${esc(kpis.matched_transactions ?? 0)}</div>
          <div class="kpi-foot">
            <span>Settled without variance</span>
            <span class="kpi-link-pill">Inspect matched →</span>
          </div>
        </button>

        <button type="button" class="kpi-card" data-kpi-action="exc-open">
          <div class="kpi-top">
            <span class="kpi-label">Unmatched / Exceptions</span>
            <span class="badge badge-open">${esc(overview.open_exceptions ?? 0)} Open</span>
          </div>
          <div class="kpi-value ${(kpis.exception_transactions || 0) > 0 ? "is-danger" : "is-success"}">${esc(kpis.exception_transactions ?? 0)}</div>
          <div class="kpi-foot">
            <span>${esc(overview.unresolved_exceptions ?? 0)} unresolved · ${esc(overview.resolved_exceptions ?? 0)} resolved</span>
            <span class="kpi-link-pill">Open exceptions →</span>
          </div>
        </button>

        <div class="kpi-card">
          <div class="kpi-top"><span class="kpi-label">Reconciliation Success Rate</span></div>
          <div class="kpi-value is-success">${esc((kpis.success_rate ?? 0).toFixed(1))}%</div>
          <div class="kpi-foot">
            <span>${esc(kpis.matched_transactions ?? 0)} of ${esc(kpis.total_transactions ?? 0)} payments matched</span>
            <span>Exception rate ${esc((kpis.exception_rate ?? 0).toFixed(1))}%</span>
          </div>
        </div>

        <button type="button" class="kpi-card" data-kpi-action="exc-short">
          <div class="kpi-top"><span class="kpi-label">Total Shortfall</span></div>
          <div class="kpi-value ${(kpis.total_shortfall || 0) > 0 ? "is-warn" : ""}">${esc(kpis.total_shortfall_formatted || "₹0.00")}</div>
          <div class="kpi-foot">
            <span>${esc(overview.short_count ?? 0)} short settlement(s)</span>
            <span class="kpi-link-pill">Filter short →</span>
          </div>
        </button>

        <button type="button" class="kpi-card" data-kpi-action="exc-excess">
          <div class="kpi-top"><span class="kpi-label">Total Excess</span></div>
          <div class="kpi-value ${(kpis.total_excess || 0) > 0 ? "is-excess" : ""}">${esc(kpis.total_excess_formatted || "₹0.00")}</div>
          <div class="kpi-foot">
            <span>${esc(overview.excess_count ?? 0)} excess settlement(s)</span>
            <span class="kpi-link-pill">Filter excess →</span>
          </div>
        </button>
      `;

      kpiGrid.querySelectorAll("[data-kpi-action]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const action = btn.dataset.kpiAction;
          if (action === "ledger-all") navigateToWorkbenchLedger("all");
          else if (action === "ledger-matched") navigateToWorkbenchLedger("matched");
          else if (action === "exc-open") navigateToExceptions({ status: "open" });
          else if (action === "exc-short") navigateToExceptions({ type: "short" });
          else if (action === "exc-excess") navigateToExceptions({ type: "excess" });
        });
      });
    }

    // 2. Exception Breakdown Donut Chart
    const totalLabel = document.getElementById("breakdown-total-label");
    if (totalLabel) totalLabel.textContent = `${kpis.total_transactions ?? 0} records`;

    const breakdownEl = document.getElementById("breakdown-container");
    if (breakdownEl) {
      const total = kpis.total_transactions || 0;
      const radius = 64;
      const circumference = 2 * Math.PI * radius;
      let offset = 0;

      const slices = total > 0
        ? breakdown
            .filter((item) => item.count > 0)
            .map((item) => {
              const segLen = (item.count / total) * circumference;
              const slice = `<circle class="donut-slice" cx="90" cy="90" r="${radius}" fill="transparent"
                stroke="${CATEGORY_COLORS[item.key]}" stroke-width="24"
                stroke-dasharray="${segLen.toFixed(2)} ${circumference.toFixed(2)}"
                stroke-dashoffset="${(-offset).toFixed(2)}"
                data-category="${esc(item.key)}">
                <title>${esc(item.label)}: ${esc(item.count)} (${esc(item.percentage)}%)</title>
              </circle>`;
              offset += segLen;
              return slice;
            })
            .join("")
        : `<circle cx="90" cy="90" r="${radius}" fill="transparent" stroke="var(--border-color)" stroke-width="24" />`;

      const legendHtml = breakdown
        .map(
          (item) => `
          <button type="button" class="legend-item" data-category="${esc(item.key)}">
            <span class="legend-left">
              <span class="legend-dot" style="background:${CATEGORY_COLORS[item.key]}"></span>
              <span class="legend-label">${esc(item.label)}</span>
            </span>
            <span class="legend-right">
              <span class="legend-count">${esc(item.count)}</span>
              <span class="legend-pct">${esc(item.percentage.toFixed(1))}%</span>
            </span>
          </button>
        `
        )
        .join("");

      breakdownEl.innerHTML = `
        <div class="donut-wrap">
          <svg class="donut-svg" viewBox="0 0 180 180" role="img" aria-label="Reconciliation category breakdown">
            ${slices}
          </svg>
          <div class="donut-center">
            <strong>${esc((kpis.success_rate ?? 0).toFixed(1))}%</strong>
            <span>Matched</span>
          </div>
        </div>
        <div class="breakdown-legend">${legendHtml}</div>
      `;

      breakdownEl.querySelectorAll("[data-category]").forEach((el) => {
        el.addEventListener("click", () => {
          const cat = el.dataset.category;
          if (cat === "matched") navigateToWorkbenchLedger("matched");
          else navigateToExceptions({ type: cat });
        });
      });
    }

    // 3. Expected vs Settled Comparison
    const netBadge = document.getElementById("net-variance-badge");
    if (netBadge) netBadge.textContent = `Net Variance: ${kpis.net_variance_formatted || "₹0.00"}`;

    const compEl = document.getElementById("comparison-container");
    if (compEl) {
      const exp = Math.max(0, kpis.total_expected || 0);
      const set = Math.max(0, kpis.total_settled || 0);
      const miss = Math.max(0, kpis.total_missing_amount || 0);
      const shrt = Math.max(0, kpis.total_shortfall || 0);
      const exc = Math.max(0, kpis.total_excess || 0);
      const scaleMax = Math.max(exp, set, miss, shrt, exc, 1);
      const widthPct = (val) => `${Math.min(100, Math.round((val / scaleMax) * 100))}%`;

      compEl.innerHTML = `
        <div class="comparison-bars">
          <div class="bar-row">
            <div class="bar-meta"><span>Total Expected Amount</span><strong>${esc(kpis.total_expected_formatted || "₹0.00")}</strong></div>
            <div class="bar-track"><div class="bar-fill expected" style="width:${widthPct(exp)}"></div></div>
          </div>
          <div class="bar-row">
            <div class="bar-meta"><span>Total Settled Amount</span><strong>${esc(kpis.total_settled_formatted || "₹0.00")}</strong></div>
            <div class="bar-track"><div class="bar-fill settled" style="width:${widthPct(set)}"></div></div>
          </div>
          <div class="bar-row">
            <div class="bar-meta"><span>Missing (Unsettled Exposure)</span><strong>${esc(kpis.total_missing_amount_formatted || "₹0.00")}</strong></div>
            <div class="bar-track"><div class="bar-fill missing" style="width:${widthPct(miss)}"></div></div>
          </div>
          <div class="bar-row">
            <div class="bar-meta"><span>Short Settlement Gap</span><strong>${esc(kpis.total_shortfall_formatted || "₹0.00")}</strong></div>
            <div class="bar-track"><div class="bar-fill short" style="width:${widthPct(shrt)}"></div></div>
          </div>
          <div class="bar-row">
            <div class="bar-meta"><span>Excess Settlement Overpayment</span><strong>${esc(kpis.total_excess_formatted || "₹0.00")}</strong></div>
            <div class="bar-track"><div class="bar-fill excess" style="width:${widthPct(exc)}"></div></div>
          </div>
        </div>
        <div class="variance-bridge">
          <div class="bridge-cell"><span>Total Exposure</span><strong>${esc(kpis.total_discrepancy_exposure_formatted || "₹0.00")}</strong></div>
          <div class="bridge-cell"><span>Missing Records</span><strong>${esc(overview.missing_count ?? 0)} (${esc(kpis.total_missing_amount_formatted || "₹0.00")})</strong></div>
          <div class="bridge-cell"><span>Net (Settled − Expected)</span><strong>${esc(kpis.net_variance_formatted || "₹0.00")}</strong></div>
        </div>
        <p class="explanation-note">Accounting identity: Settled − Expected = Excess − (Missing + Shortfall). Missing payments contribute ₹0 to Total Settled.</p>
      `;
    }

    // 4. Reconciliation Performance
    const perfEl = document.getElementById("performance-container");
    if (perfEl) {
      const total = kpis.total_transactions || 0;
      const matched = kpis.matched_transactions || 0;
      const resolved = overview.resolved_exceptions || 0;
      const unresolved = overview.unresolved_exceptions || 0;
      const wMatched = total ? (matched / total) * 100 : 0;
      const wResolved = total ? (resolved / total) * 100 : 0;
      const wUnresolved = total ? (unresolved / total) * 100 : 0;

      perfEl.innerHTML = `
        <div class="perf-grid">
          <div class="perf-stat"><span>Records Processed</span><strong>${esc(total)}</strong></div>
          <div class="perf-stat"><span>Successfully Matched</span><strong>${esc(matched)}</strong></div>
          <div class="perf-stat"><span>Unresolved Exceptions</span><strong>${esc(unresolved)}</strong></div>
          <div class="perf-stat"><span>Resolved Exceptions</span><strong>${esc(resolved)}</strong></div>
          <div class="perf-stat"><span>Success Rate</span><strong>${esc((kpis.success_rate ?? 0).toFixed(1))}%</strong></div>
          <div class="perf-stat"><span>Exception Rate</span><strong>${esc((kpis.exception_rate ?? 0).toFixed(1))}%</strong></div>
        </div>
        <div class="stacked-bar" aria-label="Matched vs Resolved vs Unresolved proportion">
          <div class="stacked-seg-matched" style="width:${wMatched.toFixed(2)}%" title="Matched: ${matched}"></div>
          <div class="stacked-seg-resolved" style="width:${wResolved.toFixed(2)}%" title="Resolved Exceptions: ${resolved}"></div>
          <div class="stacked-seg-unresolved" style="width:${wUnresolved.toFixed(2)}%" title="Unresolved Exceptions: ${unresolved}"></div>
        </div>
        <div class="stacked-legend">
          <span><i class="legend-dot" style="background:var(--brand-emerald)"></i> Matched (${esc(matched)})</span>
          <span><i class="legend-dot" style="background:var(--resolved-fg)"></i> Resolved Exceptions (${esc(resolved)})</span>
          <span><i class="legend-dot" style="background:var(--open-fg)"></i> Unresolved Exceptions (${esc(unresolved)})</span>
        </div>
        <p class="explanation-note">Resolving an investigation tracks operational closure without changing the underlying reconciliation classification.</p>
      `;
    }

    // 5. Reconciliation Insights
    const insightsEl = document.getElementById("insights-container");
    if (insightsEl) {
      insightsEl.innerHTML = insights
        .map((ins) => {
          let actionBtn = "";
          if (ins.ref) {
            actionBtn = `<button type="button" class="btn btn-secondary btn-sm" data-insight-ref="${esc(ins.ref)}">Inspect</button>`;
          } else if (ins.filter_category) {
            actionBtn = `<button type="button" class="btn btn-secondary btn-sm" data-insight-cat="${esc(ins.filter_category)}">Filter</button>`;
          } else if (ins.filter_status) {
            actionBtn = `<button type="button" class="btn btn-secondary btn-sm" data-insight-status="${esc(ins.filter_status)}">View</button>`;
          }
          return `
            <div class="insight-item tone-${esc(ins.tone || "neutral")}">
              <div>
                <p class="insight-title">${esc(ins.title)}</p>
                <p class="insight-message">${esc(ins.message)}</p>
              </div>
              ${actionBtn}
            </div>
          `;
        })
        .join("");

      insightsEl.querySelectorAll("[data-insight-ref]").forEach((btn) => {
        btn.addEventListener("click", () => openDrawer(btn.dataset.insightRef));
      });
      insightsEl.querySelectorAll("[data-insight-cat]").forEach((btn) => {
        btn.addEventListener("click", () => navigateToExceptions({ type: btn.dataset.insightCat }));
      });
      insightsEl.querySelectorAll("[data-insight-status]").forEach((btn) => {
        btn.addEventListener("click", () => navigateToExceptions({ status: btn.dataset.insightStatus }));
      });
    }

    // 6. Attention / Priority Queue
    const attentionEl = document.getElementById("attention-container");
    if (attentionEl) {
      if (!attention.length) {
        attentionEl.innerHTML = `
          <div class="empty-state">
            <h4>No exceptions require attention</h4>
            <p>All transactions in the active batch reconciled cleanly.</p>
          </div>
        `;
      } else {
        attentionEl.innerHTML = `
          <div class="table-scroll">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Priority</th>
                  <th>Reference ID</th>
                  <th>Category</th>
                  <th>Status</th>
                  <th class="num">Discrepancy</th>
                  <th>Observation</th>
                  <th>Last Updated</th>
                  <th class="actions-col">Action</th>
                </tr>
              </thead>
              <tbody>
                ${attention
                  .map((item) => {
                    const priBadge =
                      item.priority === "High"
                        ? "badge-missing"
                        : item.priority === "Medium"
                        ? "badge-open"
                        : "badge-resolved";
                    return `
                      <tr>
                        <td><span class="badge ${priBadge}">${esc(item.priority)}</span></td>
                        <td class="ref-cell"><span class="ref-code" title="${esc(item.ref)}">${esc(item.ref)}</span></td>
                        <td><span class="badge ${CATEGORY_BADGE_CLASS[item.category]}">${esc(item.category_label)}</span></td>
                        <td><span class="badge ${STATUS_BADGE_CLASS[item.status]}">${esc(item.status_label)}</span></td>
                        <td class="num diff-highlight is-${esc(item.category)}">${esc(item.discrepancy_formatted)}</td>
                        <td>${esc(item.reason)}</td>
                        <td>${esc(formatTimestamp(item.updated_at))}</td>
                        <td class="actions-col">
                          <button type="button" class="btn btn-secondary btn-sm" data-open-ref="${esc(item.ref)}">Investigate</button>
                        </td>
                      </tr>
                    `;
                  })
                  .join("")}
              </tbody>
            </table>
          </div>
        `;
        attentionEl.querySelectorAll("[data-open-ref]").forEach((btn) => {
          btn.addEventListener("click", () => openDrawer(btn.dataset.openRef));
        });
      }
    }
  }

  /* VIEW 2: Exception Investigation Center */
  function renderExceptionsView() {
    const overview = appState.analytics?.overview || {};
    const stripEl = document.getElementById("exception-overview-strip");

    if (stripEl) {
      const chips = [
        { key: "all", label: "Total Exceptions", count: overview.total_exceptions ?? 0, active: uiState.filters.type === "all" && uiState.filters.status === "all" },
        { key: "status:open", label: "Open", count: overview.open_exceptions ?? 0, active: uiState.filters.status === "open" },
        { key: "status:investigating", label: "Investigating", count: overview.investigating_exceptions ?? 0, active: uiState.filters.status === "investigating" },
        { key: "status:resolved", label: "Resolved", count: overview.resolved_exceptions ?? 0, active: uiState.filters.status === "resolved" },
        { key: "type:missing", label: "Missing", count: overview.missing_count ?? 0, active: uiState.filters.type === "missing" },
        { key: "type:short", label: "Short", count: overview.short_count ?? 0, active: uiState.filters.type === "short" },
        { key: "type:excess", label: "Excess", count: overview.excess_count ?? 0, active: uiState.filters.type === "excess" },
      ];
      stripEl.innerHTML = chips
        .map(
          (c) => `
          <button type="button" class="overview-chip${c.active ? " is-selected" : ""}" data-chip-filter="${esc(c.key)}">
            <span>${esc(c.label)}</span>
            <strong>${esc(c.count)}</strong>
          </button>
        `
        )
        .join("");

      stripEl.querySelectorAll("[data-chip-filter]").forEach((chip) => {
        chip.addEventListener("click", () => {
          const val = chip.dataset.chipFilter;
          if (val === "all") {
            navigateToExceptions({ type: "all", status: "all", query: uiState.filters.query });
          } else if (val.startsWith("status:")) {
            const st = val.split(":")[1];
            navigateToExceptions({ type: "all", status: st, query: uiState.filters.query });
          } else if (val.startsWith("type:")) {
            const tp = val.split(":")[1];
            navigateToExceptions({ type: tp, status: "all", query: uiState.filters.query });
          }
        });
      });
    }

    const totalExceptions = (appState.exceptions || []).length;
    const filtered = getFilteredExceptions();
    const countEl = document.getElementById("exc-results-count");
    if (countEl) {
      countEl.textContent = `Showing ${filtered.length} of ${totalExceptions} exception(s)`;
    }

    const clearBtn = document.getElementById("exc-clear-filters");
    if (clearBtn) {
      const hasFilters =
        uiState.filters.query.trim() !== "" ||
        uiState.filters.type !== "all" ||
        uiState.filters.status !== "all";
      clearBtn.disabled = !hasFilters;
    }

    const tbody = document.getElementById("exceptions-tbody");
    const emptyEl = document.getElementById("exceptions-empty-state");
    const tableEl = document.getElementById("exceptions-table");

    if (!tbody || !emptyEl || !tableEl) return;

    if (filtered.length === 0) {
      tbody.innerHTML = "";
      tableEl.hidden = true;
      emptyEl.hidden = false;
      if (totalExceptions === 0) {
        emptyEl.innerHTML = `
          <h4>No exceptions in the active reconciliation batch</h4>
          <p>All payments matched their expected amounts. Load another batch or adjust inputs in the Workbench.</p>
          <button type="button" class="btn btn-secondary" id="empty-go-workbench">Open Workbench</button>
        `;
        document.getElementById("empty-go-workbench")?.addEventListener("click", () => switchView("workbench"));
      } else {
        emptyEl.innerHTML = `
          <h4>No exceptions match your current filters</h4>
          <p>Try clearing your search term or resetting the exception type and status filters.</p>
          <button type="button" class="btn btn-secondary" id="empty-clear-filters">Clear All Filters</button>
        `;
        document.getElementById("empty-clear-filters")?.addEventListener("click", clearExceptionFilters);
      }
      return;
    }

    tableEl.hidden = false;
    emptyEl.hidden = true;

    tbody.innerHTML = filtered
      .map((item) => {
        const variants = (item.raw_refs || []).filter((r) => r !== item.ref);
        const variantsHtml = variants.length
          ? `<span class="ref-variants" title="${esc(variants.join(", "))}">Input: ${esc(variants.join(", "))}</span>`
          : "";
        const noteTag = item.note_count > 0 ? ` · ${item.note_count} note(s)` : "";
        return `
          <tr>
            <td class="ref-cell">
              <span class="ref-code" title="${esc(item.ref)}">${esc(item.ref)}</span>
              ${variantsHtml}
            </td>
            <td><span class="badge ${CATEGORY_BADGE_CLASS[item.category]}">${esc(item.category_label)}</span></td>
            <td class="num">${esc(item.expected_formatted)}</td>
            <td class="num">${esc(item.settled_formatted)}</td>
            <td class="num diff-highlight is-${esc(item.category)}">${esc(item.discrepancy_formatted)}</td>
            <td>
              <select class="table-status-select" aria-label="Investigation status for ${esc(item.ref)}" data-inline-status="${esc(item.ref)}">
                <option value="open"${item.status === "open" ? " selected" : ""}>Open</option>
                <option value="investigating"${item.status === "investigating" ? " selected" : ""}>Investigating</option>
                <option value="resolved"${item.status === "resolved" ? " selected" : ""}>Resolved</option>
              </select>
            </td>
            <td>
              <span>${esc(formatTimestamp(item.updated_at))}</span>
              <span class="ref-variants">${esc(item.status_label)}${esc(noteTag)}</span>
            </td>
            <td class="actions-col">
              <button type="button" class="btn btn-secondary btn-sm" data-investigate-ref="${esc(item.ref)}">View Details</button>
            </td>
          </tr>
        `;
      })
      .join("");

    tbody.querySelectorAll("[data-investigate-ref]").forEach((btn) => {
      btn.addEventListener("click", () => openDrawer(btn.dataset.investigateRef));
    });

    tbody.querySelectorAll("[data-inline-status]").forEach((sel) => {
      sel.addEventListener("change", () => updateExceptionStatus(sel.dataset.inlineStatus, sel.value));
    });
  }

  function clearExceptionFilters() {
    uiState.filters.query = "";
    uiState.filters.type = "all";
    uiState.filters.status = "all";
    syncFilterControls();
    renderExceptionsView();
  }

  /* VIEW 3: Workbench & Ledger */
  function renderWorkbenchInputs() {
    const presetSelect = document.getElementById("preset-select");
    const presetDesc = document.getElementById("preset-description");
    const presets = appState.presets || [];
    const activePresetId = appState.workspace?.preset_id;

    if (presetSelect) {
      presetSelect.innerHTML = presets
        .map(
          (p) => `<option value="${esc(p.id)}"${p.id === activePresetId ? " selected" : ""}>${esc(p.name)}</option>`
        )
        .join("");
      const selected = presets.find((p) => p.id === presetSelect.value) || presets[0];
      if (presetDesc && selected) presetDesc.textContent = selected.description;
    }

    const eventsEl = document.getElementById("events");
    const settledEl = document.getElementById("settled");
    const refundsEl = document.getElementById("refunds");
    if (eventsEl) eventsEl.value = appState.workspace?.events ?? "";
    if (settledEl) settledEl.value = appState.workspace?.settled ?? "";
    if (refundsEl) refundsEl.value = appState.workspace?.refunds ?? "";
  }

  function renderWorkbenchTables() {
    const payments = appState.payments || [];
    const filteredPayments = payments.filter((p) => {
      if (uiState.ledgerFilter === "matched") return p.category === "matched";
      if (uiState.ledgerFilter === "exceptions") return p.is_exception;
      return true;
    });

    const ledgerBody = document.getElementById("ledger-tbody");
    if (ledgerBody) {
      if (!filteredPayments.length) {
        ledgerBody.innerHTML = `<tr><td colspan="6" class="empty-state">No payment records match the selected view.</td></tr>`;
      } else {
        ledgerBody.innerHTML = filteredPayments
          .map((p) => {
            const actionHtml = p.is_exception
              ? `<button type="button" class="btn btn-secondary btn-sm" data-ledger-open="${esc(p.ref)}">Investigate</button>`
              : `<span class="ref-variants">Agreed</span>`;
            const dupHint =
              p.duplicates_removed > 0
                ? `<span class="ref-variants">${esc(p.duplicates_removed)} duplicate event(s) deduplicated</span>`
                : "";
            return `
              <tr>
                <td class="ref-cell">
                  <span class="ref-code" title="${esc(p.ref)}">${esc(p.ref)}</span>
                  ${dupHint}
                </td>
                <td class="num">${esc(p.expected_formatted)}</td>
                <td class="num">${esc(p.settled_formatted)}</td>
                <td class="num">${esc(p.signed_variance_formatted)}</td>
                <td><span class="badge ${CATEGORY_BADGE_CLASS[p.category]}">${esc(p.category_label)}</span></td>
                <td class="actions-col">${actionHtml}</td>
              </tr>
            `;
          })
          .join("");

        ledgerBody.querySelectorAll("[data-ledger-open]").forEach((btn) => {
          btn.addEventListener("click", () => openDrawer(btn.dataset.ledgerOpen));
        });
      }
    }

    const refunds = appState.refund_reviews || [];
    const refundsBody = document.getElementById("refunds-tbody");
    if (refundsBody) {
      if (!refunds.length) {
        refundsBody.innerHTML = `<tr><td colspan="4" class="empty-state">No refund review rows in the active batch.</td></tr>`;
      } else {
        refundsBody.innerHTML = refunds
          .map((r) => {
            const stateClass =
              r.state === "invalid"
                ? "badge-missing"
                : r.state === "partial"
                ? "badge-open"
                : r.state === "refunded"
                ? "badge-resolved"
                : "badge-matched";
            return `
              <tr>
                <td><span class="ref-code">${esc(r.ref)}</span></td>
                <td class="num">${esc(r.capture_formatted)}</td>
                <td class="num">${esc(r.refund_formatted)}</td>
                <td><span class="badge ${stateClass}">${esc(r.state)}</span></td>
              </tr>
            `;
          })
          .join("");
      }
    }
  }

  /* Exception Detail Slide-Over Drawer */
  function openDrawer(ref) {
    const item = (appState.exceptions || []).find((e) => e.ref === ref);
    if (!item) return;
    uiState.selectedRef = ref;
    renderDrawerContent(item);

    const backdrop = document.getElementById("drawer-backdrop");
    const drawer = document.getElementById("exception-drawer");
    if (backdrop) backdrop.hidden = false;
    if (drawer) drawer.hidden = false;
    document.getElementById("drawer-close-btn")?.focus();
  }

  function closeDrawer() {
    uiState.selectedRef = null;
    const backdrop = document.getElementById("drawer-backdrop");
    const drawer = document.getElementById("exception-drawer");
    if (backdrop) backdrop.hidden = true;
    if (drawer) drawer.hidden = true;
    const noteErr = document.getElementById("drawer-note-error");
    if (noteErr) noteErr.hidden = true;
  }

  function renderDrawerContent(item) {
    document.getElementById("drawer-ref-title").textContent = item.ref;

    const catBadge = document.getElementById("drawer-category-badge");
    catBadge.className = `badge ${CATEGORY_BADGE_CLASS[item.category]}`;
    catBadge.textContent = item.category_label;

    const statusBadge = document.getElementById("drawer-status-badge");
    statusBadge.className = `badge ${STATUS_BADGE_CLASS[item.status]}`;
    statusBadge.textContent = item.status_label;

    const diffLabel =
      item.category === "missing"
        ? "Outstanding Amount"
        : item.category === "short"
        ? "Shortfall Amount"
        : "Excess Amount";

    document.getElementById("drawer-metrics").innerHTML = `
      <div class="drawer-metric-box">
        <span>Expected Amount</span>
        <strong>${esc(item.expected_formatted)}</strong>
      </div>
      <div class="drawer-metric-box">
        <span>Settled Amount</span>
        <strong>${esc(item.settled_formatted)}</strong>
      </div>
      <div class="drawer-metric-box">
        <span>${esc(diffLabel)}</span>
        <strong class="diff-highlight is-${esc(item.category)}">${esc(item.discrepancy_formatted)}</strong>
      </div>
    `;

    document.querySelectorAll("#drawer-status-controls .status-choice").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.status === item.status);
    });

    document.getElementById("drawer-timestamps").textContent =
      `Opened: ${formatTimestamp(item.created_at)} · Last Updated: ${formatTimestamp(item.updated_at)}`;

    // Evidence strictly from existing source data
    const eventsHtml = item.events?.length
      ? `<ul class="evidence-list">${item.events
          .map(
            (ev) => `
          <li>
            <span><code>${esc(ev.event_id)}</code> (${esc(ev.raw_ref)})${ev.duplicate ? ' · <span class="badge badge-open">Duplicate ignored</span>' : ""}</span>
            <strong>${esc(ev.amount_formatted)}</strong>
          </li>
        `
          )
          .join("")}</ul>`
      : `<p class="section-hint">No payment notification events recorded for this reference.</p>`;

    const linesHtml = item.settlement_lines?.length
      ? `<ul class="evidence-list">${item.settlement_lines
          .map(
            (ln) => `
          <li>
            <span><code>${esc(ln.line_id)}</code> (${esc(ln.raw_ref)})</span>
            <strong>${esc(ln.amount_formatted)}</strong>
          </li>
        `
          )
          .join("")}</ul>`
      : `<p class="section-hint">No settlement lines found for normalized reference <code>${esc(item.ref)}</code>.</p>`;

    const refundHtml = item.refund_info
      ? `<p class="section-hint">Captured: <strong>${esc(item.refund_info.capture_formatted)}</strong> · Cumulative Refund: <strong>${esc(item.refund_info.refund_formatted)}</strong> · State: <code>${esc(item.refund_info.state)}</code></p>`
      : `<p class="section-hint">No refund review record associated with this reference.</p>`;

    document.getElementById("drawer-evidence").innerHTML = `
      <div class="evidence-block">
        <h4>Payment Notifications (${esc(item.unique_event_count)} unique / ${esc(item.event_count)} received)</h4>
        ${eventsHtml}
      </div>
      <div class="evidence-block">
        <h4>Settlement Lines (${esc(item.settlement_lines?.length || 0)})</h4>
        ${linesHtml}
      </div>
      <div class="evidence-block">
        <h4>Refund Review</h4>
        ${refundHtml}
      </div>
    `;

    // Notes list
    const notesList = document.getElementById("drawer-notes-list");
    if (!item.notes || item.notes.length === 0) {
      notesList.innerHTML = `<li class="section-hint">No investigation notes recorded yet.</li>`;
    } else {
      notesList.innerHTML = item.notes
        .map(
          (n) => `
        <li class="note-card">
          <p>${esc(n.note)}</p>
          <time datetime="${esc(n.created_at)}">${esc(formatTimestamp(n.created_at))}</time>
        </li>
      `
        )
        .join("");
    }

    // History timeline
    const historyList = document.getElementById("drawer-history-list");
    if (!item.history || item.history.length === 0) {
      historyList.innerHTML = `<li class="section-hint">No investigation events logged yet.</li>`;
    } else {
      historyList.innerHTML = item.history
        .map(
          (h) => `
        <li class="history-item">
          <p>${esc(h.detail)}</p>
          <time datetime="${esc(h.created_at)}">${esc(formatTimestamp(h.created_at))}</time>
        </li>
      `
        )
        .join("");
    }
  }

  /* Mutations */
  async function updateExceptionStatus(ref, newStatus) {
    if (uiState.busy) return;
    uiState.busy = true;
    try {
      const updated = await postJson("/api/exceptions/status", { ref, status: newStatus });
      appState = updated;
      renderAll();
      showToast(`${ref} marked as ${STATUS_LABELS[newStatus] || newStatus}`);
    } catch (err) {
      showToast(err.message, true);
      renderAll();
    } finally {
      uiState.busy = false;
    }
  }

  async function submitInvestigationNote(event) {
    event.preventDefault();
    if (!uiState.selectedRef || uiState.busy) return;

    const input = document.getElementById("drawer-note-input");
    const errBox = document.getElementById("drawer-note-error");
    const btn = document.getElementById("drawer-add-note-btn");
    const text = (input?.value || "").trim();

    if (!text) {
      if (errBox) {
        errBox.textContent = "Please enter an investigation note before saving.";
        errBox.hidden = false;
      }
      input?.focus();
      return;
    }

    if (errBox) errBox.hidden = true;
    uiState.busy = true;
    if (btn) btn.disabled = true;

    try {
      const updated = await postJson("/api/exceptions/notes", {
        ref: uiState.selectedRef,
        note: text,
      });
      appState = updated;
      if (input) input.value = "";
      updateNoteCounter();
      renderAll();
      showToast("Investigation note saved");
    } catch (err) {
      if (errBox) {
        errBox.textContent = err.message;
        errBox.hidden = false;
      }
      showToast(err.message, true);
    } finally {
      uiState.busy = false;
      if (btn) btn.disabled = false;
    }
  }

  function updateNoteCounter() {
    const input = document.getElementById("drawer-note-input");
    const counter = document.getElementById("drawer-note-counter");
    if (input && counter) {
      counter.textContent = `${input.value.length} / 1000`;
    }
  }

  async function submitReconcileForm(event) {
    event.preventDefault();
    if (uiState.busy) return;
    const errBox = document.getElementById("workbench-error");
    const btn = document.getElementById("run-reconcile-btn");
    if (errBox) errBox.hidden = true;

    const payload = {
      preset_id: "custom",
      events: document.getElementById("events")?.value || "",
      settled: document.getElementById("settled")?.value || "",
      refunds: document.getElementById("refunds")?.value || "",
    };

    uiState.busy = true;
    if (btn) btn.disabled = true;
    try {
      const updated = await postJson("/api/reconcile", payload);
      appState = updated;
      renderAll();
      showToast("Reconciliation completed and saved");
    } catch (err) {
      if (errBox) {
        errBox.textContent = err.message;
        errBox.hidden = false;
      }
      showToast(err.message, true);
    } finally {
      uiState.busy = false;
      if (btn) btn.disabled = false;
    }
  }

  async function loadSelectedPreset() {
    if (uiState.busy) return;
    const select = document.getElementById("preset-select");
    const errBox = document.getElementById("workbench-error");
    if (errBox) errBox.hidden = true;
    if (!select) return;

    uiState.busy = true;
    try {
      const updated = await postJson("/api/workspace/preset", { preset_id: select.value });
      appState = updated;
      renderAll();
      showToast("Sample dataset loaded");
    } catch (err) {
      showToast(err.message, true);
    } finally {
      uiState.busy = false;
    }
  }

  /* Event Wiring */
  function bindEvents() {
    document.querySelectorAll(".nav-tab").forEach((tab) => {
      tab.addEventListener("click", () => switchView(tab.dataset.view));
    });

    document.getElementById("dash-edit-data-btn")?.addEventListener("click", () => switchView("workbench"));
    document.getElementById("dash-open-exceptions-btn")?.addEventListener("click", () => navigateToExceptions());
    document.getElementById("view-all-exceptions-link")?.addEventListener("click", () => navigateToExceptions());
    document.getElementById("exc-go-workbench-btn")?.addEventListener("click", () => switchView("workbench"));

    document.getElementById("exc-search")?.addEventListener("input", (e) => {
      uiState.filters.query = e.target.value;
      renderExceptionsView();
    });
    document.getElementById("exc-filter-type")?.addEventListener("change", (e) => {
      uiState.filters.type = e.target.value;
      renderExceptionsView();
    });
    document.getElementById("exc-filter-status")?.addEventListener("change", (e) => {
      uiState.filters.status = e.target.value;
      renderExceptionsView();
    });
    document.getElementById("exc-sort")?.addEventListener("change", (e) => {
      uiState.filters.sort = e.target.value;
      renderExceptionsView();
    });
    document.getElementById("exc-clear-filters")?.addEventListener("click", clearExceptionFilters);

    document.querySelectorAll("[data-ledger-filter]").forEach((btn) => {
      btn.addEventListener("click", () => navigateToWorkbenchLedger(btn.dataset.ledgerFilter));
    });

    document.getElementById("preset-select")?.addEventListener("change", (e) => {
      const desc = document.getElementById("preset-description");
      const found = (appState.presets || []).find((p) => p.id === e.target.value);
      if (desc && found) desc.textContent = found.description;
    });
    document.getElementById("load-preset-btn")?.addEventListener("click", loadSelectedPreset);
    document.getElementById("reconcile-form")?.addEventListener("submit", submitReconcileForm);
    document.getElementById("revert-inputs-btn")?.addEventListener("click", () => {
      renderWorkbenchInputs();
      const errBox = document.getElementById("workbench-error");
      if (errBox) errBox.hidden = true;
      showToast("Reverted unsaved CSV edits");
    });

    document.getElementById("drawer-close-btn")?.addEventListener("click", closeDrawer);
    document.getElementById("drawer-backdrop")?.addEventListener("click", closeDrawer);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && uiState.selectedRef) closeDrawer();
    });

    document.querySelectorAll("#drawer-status-controls .status-choice").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (uiState.selectedRef) updateExceptionStatus(uiState.selectedRef, btn.dataset.status);
      });
    });

    document.getElementById("drawer-note-form")?.addEventListener("submit", submitInvestigationNote);
    document.getElementById("drawer-note-input")?.addEventListener("input", updateNoteCounter);
    document.querySelectorAll("[data-template]").forEach((chip) => {
      chip.addEventListener("click", () => {
        const input = document.getElementById("drawer-note-input");
        if (input) {
          input.value = chip.dataset.template;
          updateNoteCounter();
          input.focus();
        }
      });
    });
  }

  initTheme();
  bindEvents();
  renderAll();
})();
