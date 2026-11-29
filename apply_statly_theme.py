"""
Applies the Statly (10amstudio) Indigo-Slate SaaS Design System and all signature UI elements
across every site in the I-Engine & Hilbert-Gröbner repository, while preserving full Light
& Dark mode switching (shared localStorage 'iengine_theme', defaulting to Light mode on first visit)
and 100% of existing interactive functionality and DOM IDs.

Targets:
  1. index.html (+ synced copy to public/index.html)
  2. public/full-quant.html
  3. build_snowui_dashboard.py (+ executes to regenerate math_lab/static/index.html & public/math-lab/index.html)
  4. public/math-lab/full-lab.html
  5. eq_visualizer/static/index.html
"""

import os
import re

STATLY_SHARED_CSS = r'''  <style id="statly-design-system">
    /* =====================================================================
       STATLY (10AMSTUDIO) INDIGO-SLATE DESIGN SYSTEM (LIGHT & DARK MODES)
       ===================================================================== */
    :root {
      --st-canvas: #0D0F17;
      --st-sidebar: #131622;
      --st-header: rgba(19, 22, 34, 0.88);
      --st-card: #171B26;
      --st-card-hover: #1D2231;
      --st-highlight: #1A1F2E;
      --st-well: #11141E;
      --st-well-elevated: #1E2434;
      --st-border: rgba(255, 255, 255, 0.08);
      --st-border-strong: rgba(255, 255, 255, 0.16);
      --st-text: #F9FAFB;
      --st-text-secondary: #D1D5DB;
      --st-text-muted: #9CA3AF;
      --st-text-subtle: #6B7280;
      --st-indigo: #6366F1;
      --st-indigo-hover: #818CF8;
      --st-indigo-soft: rgba(99, 102, 241, 0.14);
      --st-indigo-border: rgba(99, 102, 241, 0.34);
      --st-indigo-ink: #C7D2FE;
      --st-bar-soft: rgba(99, 102, 241, 0.14);
      --st-bar-peak-border: rgba(129, 140, 248, 0.55);
      --st-pill-up-bg: rgba(99, 102, 241, 0.14);
      --st-pill-up-border: rgba(129, 140, 248, 0.45);
      --st-pill-up-text: #C7D2FE;
      --st-pill-dn-bg: rgba(239, 68, 68, 0.14);
      --st-pill-dn-border: rgba(248, 113, 113, 0.45);
      --st-pill-dn-text: #FCA5A5;
      --st-active-bar: #6366F1;
      --st-active-bg: rgba(99, 102, 241, 0.12);
      --st-shadow-card: 0 8px 24px -16px rgba(0, 0, 0, 0.72), 0 1px 0 rgba(255, 255, 255, 0.03) inset;
      --st-shadow-btn: 0 2px 10px rgba(99, 102, 241, 0.36);
    }

    body.light-mode {
      --st-canvas: #F5F6FA;
      --st-sidebar: #F8F9FC;
      --st-header: rgba(255, 255, 255, 0.90);
      --st-card: #FFFFFF;
      --st-card-hover: #FCFCFD;
      --st-highlight: #FFFFFF;
      --st-well: #F8F9FC;
      --st-well-elevated: #F1F3F9;
      --st-border: #EAECF0;
      --st-border-strong: #D0D5DD;
      --st-text: #101828;
      --st-text-secondary: #344054;
      --st-text-muted: #667085;
      --st-text-subtle: #98A2B3;
      --st-indigo: #4F46E5;
      --st-indigo-hover: #4338CA;
      --st-indigo-soft: #F4F3FF;
      --st-indigo-border: #E0E7FF;
      --st-indigo-ink: #4338CA;
      --st-bar-soft: rgba(99, 102, 241, 0.10);
      --st-bar-peak-border: rgba(79, 70, 229, 0.48);
      --st-pill-up-bg: #F4F3FF;
      --st-pill-up-border: #C7D2FE;
      --st-pill-up-text: #4F46E5;
      --st-pill-dn-bg: #FEF2F2;
      --st-pill-dn-border: #FECACA;
      --st-pill-dn-text: #DC2626;
      --st-active-bar: #101828;
      --st-active-bg: #FFFFFF;
      --st-shadow-card: 0 1px 3px rgba(16, 24, 40, 0.04), 0 1px 2px rgba(16, 24, 40, 0.02);
      --st-shadow-btn: 0 2px 8px rgba(79, 70, 229, 0.24);
    }

    /* Global Canvas & Typography */
    body {
      background: var(--st-canvas) !important;
      color: var(--st-text) !important;
      font-family: "Plus Jakarta Sans", "Inter", ui-sans-serif, system-ui, -apple-system, sans-serif;
    }

    /* Sidebar & Header Chrome */
    aside#app-sidebar,
    aside#left-sidebar {
      background-color: var(--st-sidebar) !important;
      border-right: 1px solid var(--st-border) !important;
    }
    header, header.glass-header {
      background-color: var(--st-header) !important;
      border-bottom: 1px solid var(--st-border) !important;
      backdrop-filter: blur(14px) !important;
      -webkit-backdrop-filter: blur(14px) !important;
    }
    main, .flex-1.bg-\[\#141414\] {
      background-color: var(--st-canvas) !important;
    }

    /* Unified 16px Crisp Cards */
    .snow-card,
    .bento-card,
    .acc-card {
      background: var(--st-card) !important;
      border: 1px solid var(--st-border) !important;
      border-radius: 16px !important;
      box-shadow: var(--st-shadow-card) !important;
      transition: border-color 0.18s ease, box-shadow 0.18s ease, background-color 0.18s ease;
    }
    .snow-card:hover,
    .bento-card:hover,
    .acc-card:hover {
      border-color: var(--st-border-strong) !important;
    }

    /* Highlight KPI Cards with Subtle Lavender Top Wash + Adaptive Dark Contrast */
    .snow-card-highlight,
    .bento-light-card {
      position: relative;
      overflow: hidden;
      background: linear-gradient(180deg, rgba(99, 102, 241, 0.12) 0%, var(--st-highlight) 58%) !important;
      border: 1px solid rgba(99, 102, 241, 0.28) !important;
      border-radius: 16px !important;
      color: var(--st-text) !important;
      box-shadow: var(--st-shadow-card) !important;
    }
    body.light-mode .snow-card-highlight,
    body.light-mode .bento-light-card {
      background: linear-gradient(180deg, rgba(244, 243, 255, 0.55) 0%, #FFFFFF 55%) !important;
      border: 1px solid var(--st-border) !important;
      color: #101828 !important;
    }
    .snow-card-highlight *,
    .bento-light-card * {
      color: inherit;
    }
    /* Fix dark-mode readability for utility classes inside highlight cards */
    body:not(.light-mode) .snow-card-highlight .text-slate-950,
    body:not(.light-mode) .snow-card-highlight .text-slate-900,
    body:not(.light-mode) .snow-card-highlight .text-slate-800,
    body:not(.light-mode) .bento-light-card .text-slate-950,
    body:not(.light-mode) .bento-light-card .text-slate-900,
    body:not(.light-mode) .bento-light-card .text-slate-800 {
      color: #F9FAFB !important;
    }
    body:not(.light-mode) .snow-card-highlight .text-slate-700,
    body:not(.light-mode) .snow-card-highlight .text-zinc-700,
    body:not(.light-mode) .snow-card-highlight .text-zinc-600,
    body:not(.light-mode) .snow-card-highlight .text-slate-500,
    body:not(.light-mode) .bento-light-card .text-slate-700,
    body:not(.light-mode) .bento-light-card .text-slate-500 {
      color: #CBD5E1 !important;
    }
    body:not(.light-mode) .snow-card-highlight .bg-black\/5,
    body:not(.light-mode) .bento-light-card .bg-black\/5 {
      background-color: rgba(255, 255, 255, 0.08) !important;
      color: #E0E7FF !important;
    }
    body:not(.light-mode) .snow-card-highlight .katex,
    body:not(.light-mode) .bento-light-card .katex {
      color: #F9FAFB !important;
    }
    body.light-mode .snow-card-highlight .text-slate-950,
    body.light-mode .bento-light-card .text-slate-950 {
      color: #101828 !important;
    }
    body.light-mode .snow-card-highlight .text-slate-900,
    body.light-mode .snow-card-highlight .text-slate-800,
    body.light-mode .snow-card-highlight .text-slate-700,
    body.light-mode .bento-light-card .text-slate-900,
    body.light-mode .bento-light-card .text-slate-700 {
      color: #344054 !important;
    }
    body.light-mode .snow-card-highlight .text-zinc-600,
    body.light-mode .snow-card-highlight .text-slate-500,
    body.light-mode .bento-light-card .text-slate-500 {
      color: #667085 !important;
    }
    body.light-mode .snow-card-highlight .katex,
    body.light-mode .bento-light-card .katex {
      color: #101828 !important;
    }

    /* Statly Signature Rising Translucent Bar Silhouette (Bottom-Right of KPI Cards) */
    .statly-kpi-bars {
      position: absolute;
      right: 14px;
      bottom: 0;
      display: flex;
      align-items: flex-end;
      gap: 5px;
      height: 76px;
      pointer-events: none;
      z-index: 0;
    }
    .statly-kpi-bars span {
      display: block;
      width: 14px;
      border-radius: 5px 5px 0 0;
      background: linear-gradient(180deg, var(--st-bar-soft) 0%, transparent 100%);
    }
    .statly-kpi-bars span:nth-child(1) { height: 24px; opacity: 0.55; }
    .statly-kpi-bars span:nth-child(2) { height: 42px; opacity: 0.72; }
    .statly-kpi-bars span:nth-child(3) { height: 56px; opacity: 0.85; }
    .statly-kpi-bars span:nth-child(4) {
      height: 70px;
      border: 1.5px solid var(--st-bar-peak-border);
      border-bottom: none;
      background: linear-gradient(180deg, var(--st-indigo-soft) 0%, transparent 100%);
    }
    .statly-kpi-bars span:nth-child(5) { height: 48px; opacity: 0.7; }
    .snow-card-highlight > *:not(.statly-kpi-bars),
    .bento-light-card > *:not(.statly-kpi-bars) {
      position: relative;
      z-index: 1;
    }

    /* Statly Tag Chips & Outlined Trend Badges */
    .statly-tag {
      display: inline-flex;
      align-items: center;
      gap: 0.25rem;
      padding: 0.15rem 0.5rem;
      border-radius: 6px;
      font-size: 10.5px;
      font-weight: 600;
      background: var(--st-well);
      border: 1px solid var(--st-border);
      color: var(--st-text-secondary);
    }
    .statly-trend-up {
      display: inline-flex;
      align-items: center;
      gap: 0.25rem;
      padding: 0.18rem 0.55rem;
      border-radius: 7px;
      font-size: 11px;
      font-weight: 700;
      background: var(--st-pill-up-bg);
      border: 1px solid var(--st-pill-up-border);
      color: var(--st-pill-up-text) !important;
    }
    .statly-trend-down {
      display: inline-flex;
      align-items: center;
      gap: 0.25rem;
      padding: 0.18rem 0.55rem;
      border-radius: 7px;
      font-size: 11px;
      font-weight: 700;
      background: var(--st-pill-dn-bg);
      border: 1px solid var(--st-pill-dn-border);
      color: var(--st-pill-dn-text) !important;
    }

    /* Statly Sidebar Profile + Embedded Search Card */
    .statly-profile-card {
      background: var(--st-card);
      border: 1px solid var(--st-border);
      border-radius: 14px;
      padding: 10px;
      box-shadow: var(--st-shadow-card);
      display: flex;
      flex-direction: column;
      gap: 9px;
    }
    .statly-avatar {
      width: 34px;
      height: 34px;
      border-radius: 10px;
      background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
      color: #FFFFFF !important;
      font-weight: 800;
      font-size: 13px;
      display: grid;
      place-items: center;
      flex-shrink: 0;
      box-shadow: 0 2px 8px rgba(79, 70, 229, 0.28);
    }
    .statly-sidebar-search {
      display: flex;
      align-items: center;
      gap: 6px;
      background: var(--st-well);
      border: 1px solid var(--st-border);
      border-radius: 9px;
      padding: 5px 8px;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }
    .statly-sidebar-search:focus-within {
      border-color: var(--st-indigo);
      box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.14);
    }
    .statly-sidebar-search input {
      background: transparent !important;
      border: none !important;
      outline: none !important;
      box-shadow: none !important;
      color: var(--st-text) !important;
      font-size: 12px;
      width: 100%;
      padding: 0 !important;
    }
    .statly-sidebar-search input::placeholder {
      color: var(--st-text-subtle);
    }
    .statly-kbd {
      font-family: "JetBrains Mono", ui-monospace, monospace;
      font-size: 10px;
      font-weight: 700;
      padding: 1px 6px;
      border-radius: 5px;
      background: var(--st-card);
      border: 1px solid var(--st-border);
      color: var(--st-text-muted);
      line-height: 1.4;
      flex-shrink: 0;
    }

    /* Active Sidebar Left-Rail Indicator */
    .sidebar-pill,
    .snow-nav-item {
      position: relative;
      border-radius: 10px !important;
      color: var(--st-text-muted) !important;
      transition: background-color 0.15s ease, color 0.15s ease !important;
    }
    .sidebar-pill:hover,
    .snow-nav-item:hover {
      background: var(--st-well-elevated) !important;
      color: var(--st-text) !important;
    }
    .sidebar-pill.active,
    .snow-nav-item.active {
      background: var(--st-active-bg) !important;
      color: var(--st-text) !important;
      font-weight: 600 !important;
      box-shadow: 0 1px 2px rgba(16, 24, 40, 0.05);
    }
    .sidebar-pill.active::before,
    .snow-nav-item.active::before {
      content: "";
      position: absolute;
      left: 0;
      top: 50%;
      transform: translateY(-50%);
      width: 3.5px;
      height: 18px;
      border-radius: 99px;
      background: var(--st-active-bar) !important;
    }

    /* Statly Hero Report Card ("December Report" motif with radial dot halo) */
    .statly-hero-card {
      position: relative;
      overflow: hidden;
      background: var(--st-card);
      border: 1px solid var(--st-border);
      border-radius: 16px;
      box-shadow: var(--st-shadow-card);
      padding: 1.25rem;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 0.9rem;
    }
    .statly-dot-halo {
      position: relative;
      width: 100%;
      height: 54px;
      display: flex;
      align-items: center;
      gap: 0.75rem;
    }
    .statly-dot-halo::before {
      content: "";
      position: absolute;
      left: -14px;
      top: -16px;
      width: 170px;
      height: 92px;
      background-image: radial-gradient(var(--st-indigo-border) 1.35px, transparent 1.35px);
      background-size: 11px 11px;
      mask-image: radial-gradient(circle at 38px 40px, rgba(0,0,0,0.95) 10%, transparent 72%);
      -webkit-mask-image: radial-gradient(circle at 38px 40px, rgba(0,0,0,0.95) 10%, transparent 72%);
      pointer-events: none;
    }
    .statly-icon-orb {
      position: relative;
      z-index: 1;
      width: 42px;
      height: 42px;
      border-radius: 9999px;
      background: var(--st-card);
      border: 1px solid var(--st-indigo-border);
      box-shadow: 0 4px 14px -4px rgba(79, 70, 229, 0.25);
      display: grid;
      place-items: center;
      color: var(--st-indigo);
      flex-shrink: 0;
    }

    /* Primary & Secondary Statly Action Buttons */
    .statly-btn-primary,
    body.light-mode #btn-fc-run,
    body.light-mode #btn-sim-run,
    body.light-mode #btn-strat-run,
    body:not(.light-mode) #btn-fc-run,
    body:not(.light-mode) #btn-sim-run,
    body:not(.light-mode) #btn-strat-run,
    body.light-mode button.bg-white.text-black,
    body.light-mode button.bg-blue-600 {
      background: var(--st-indigo) !important;
      color: #FFFFFF !important;
      border: 1px solid transparent !important;
      box-shadow: var(--st-shadow-btn) !important;
      transition: background-color 0.15s ease, transform 0.12s ease, box-shadow 0.15s ease;
    }
    .statly-btn-primary:hover,
    body.light-mode #btn-fc-run:hover,
    body.light-mode #btn-sim-run:hover,
    body.light-mode #btn-strat-run:hover,
    body:not(.light-mode) #btn-fc-run:hover,
    body:not(.light-mode) #btn-sim-run:hover,
    body:not(.light-mode) #btn-strat-run:hover,
    body.light-mode button.bg-white.text-black:hover,
    body.light-mode button.bg-blue-600:hover {
      background: var(--st-indigo-hover) !important;
      color: #FFFFFF !important;
      transform: translateY(-0.5px);
    }
    .statly-btn-primary *,
    #btn-fc-run *,
    #btn-sim-run *,
    #btn-strat-run *,
    body.light-mode button.bg-white.text-black * {
      color: #FFFFFF !important;
    }

    .statly-btn-secondary {
      background: var(--st-indigo-soft) !important;
      color: var(--st-text) !important;
      border: 1px solid var(--st-indigo-border) !important;
      font-weight: 600;
      transition: background-color 0.15s ease, border-color 0.15s ease;
    }
    .statly-btn-secondary:hover {
      background: var(--st-well-elevated) !important;
      border-color: var(--st-indigo) !important;
    }

    /* Export Buttons & Primary Badges */
    #btn-strat-export-csv {
      background: var(--st-indigo) !important;
      color: #FFFFFF !important;
      border-color: transparent !important;
      box-shadow: var(--st-shadow-btn) !important;
    }
    #btn-strat-export-csv:hover {
      background: var(--st-indigo-hover) !important;
      color: #FFFFFF !important;
    }

    /* Tables: Crisp SaaS Inventory Aesthetic */
    table thead {
      background: var(--st-well) !important;
      border-bottom: 1px solid var(--st-border) !important;
    }
    table thead th {
      color: var(--st-text-subtle) !important;
      font-size: 10.5px;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      font-weight: 700;
    }
    table tbody tr {
      border-color: var(--st-border) !important;
      transition: background-color 0.12s ease;
    }
    table tbody tr:hover {
      background-color: var(--st-indigo-soft) !important;
    }
    input[type="checkbox"] {
      accent-color: var(--st-indigo);
      border-radius: 5px;
    }

    /* Sliders & Inputs */
    input[type="range"]::-webkit-slider-thumb {
      background: var(--st-indigo) !important;
      border: 2px solid #FFFFFF !important;
      box-shadow: 0 1px 4px rgba(79, 70, 229, 0.45) !important;
    }
    input[type="range"]::-moz-range-thumb {
      background: var(--st-indigo) !important;
      border: 2px solid #FFFFFF !important;
    }
    select:focus, input[type="text"]:focus, input[type="number"]:focus, textarea:focus {
      border-color: var(--st-indigo) !important;
      box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.16) !important;
    }

    /* Theme Toggle Pill Consistency */
    #theme-toggle-btn,
    #ml-theme-toggle,
    #eq-theme-toggle {
      background: var(--st-card) !important;
      border: 1px solid var(--st-border) !important;
      color: var(--st-text-secondary) !important;
    }
    #theme-toggle-btn:hover,
    #ml-theme-toggle:hover,
    #eq-theme-toggle:hover {
      background: var(--st-indigo-soft) !important;
      border-color: var(--st-indigo-border) !important;
      color: var(--st-indigo-ink) !important;
    }

    /* Equation Visualizer Dark Mode Support */
    body.eq-viz-body:not(.light-mode) .panel-header,
    body.eq-viz-body:not(.light-mode) .bg-slate-50\/70,
    body.eq-viz-body:not(.light-mode) .bg-white\/60,
    body.eq-viz-body:not(.light-mode) .bg-white\/80,
    body.eq-viz-body:not(.light-mode) .bg-slate-50\/80 {
      background-color: var(--st-well) !important;
      border-color: var(--st-border) !important;
    }
    body.eq-viz-body:not(.light-mode) .text-slate-900,
    body.eq-viz-body:not(.light-mode) .text-slate-800,
    body.eq-viz-body:not(.light-mode) .math-formula,
    body.eq-viz-body:not(.light-mode) .math-formula-lg,
    body.eq-viz-body:not(.light-mode) .katex {
      color: #F9FAFB !important;
    }
    body.eq-viz-body:not(.light-mode) .text-slate-700,
    body.eq-viz-body:not(.light-mode) .text-slate-600 {
      color: #D1D5DB !important;
    }
    body.eq-viz-body:not(.light-mode) .text-slate-500,
    body.eq-viz-body:not(.light-mode) .text-slate-400 {
      color: #9CA3AF !important;
    }
    body.eq-viz-body:not(.light-mode) .ui-input,
    body.eq-viz-body:not(.light-mode) select,
    body.eq-viz-body:not(.light-mode) input,
    body.eq-viz-body:not(.light-mode) textarea {
      background-color: var(--st-well) !important;
      border-color: var(--st-border) !important;
      color: #F9FAFB !important;
    }
    body.eq-viz-body:not(.light-mode) .panel-toggle-btn {
      background: var(--st-well-elevated) !important;
      border-color: var(--st-border) !important;
      color: #D1D5DB !important;
    }
    body.eq-viz-body:not(.light-mode) .panel-overview-btn {
      background: var(--st-indigo-soft) !important;
      border-color: var(--st-indigo-border) !important;
      color: #C7D2FE !important;
    }
    body.eq-viz-body:not(.light-mode) .step-overview-box {
      background: linear-gradient(90deg, rgba(99, 102, 241, 0.14) 0%, rgba(17, 20, 30, 0.92) 100%) !important;
      border-color: var(--st-indigo-border) !important;
    }
    body.eq-viz-body:not(.light-mode) .border-slate-200,
    body.eq-viz-body:not(.light-mode) .border-slate-200\/80,
    body.eq-viz-body:not(.light-mode) .border-slate-200\/70 {
      border-color: var(--st-border) !important;
    }
  </style>'''


SIDEBAR_FILTER_JS = r'''
  // Statly Sidebar Instant Filter & '/' or 'F' Shortcut
  window.filterSidebarNav = function(query) {
    const q = (query || "").trim().toLowerCase();
    const items = document.querySelectorAll("aside .sidebar-pill, aside .snow-nav-item");
    items.forEach(el => {
      const txt = (el.textContent || "").toLowerCase();
      if (!q || txt.includes(q)) {
        el.style.display = "";
      } else {
        el.style.display = "none";
      }
    });
  };
  document.addEventListener("keydown", (e) => {
    const tag = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : "";
    const isTyping = tag === "input" || tag === "textarea" || tag === "select" || (e.target && e.target.isContentEditable);
    if (isTyping) return;
    if ((e.key === "/" || e.key.toLowerCase() === "f") && !e.ctrlKey && !e.metaKey && !e.altKey) {
      const inp = document.getElementById("statly-nav-search");
      if (inp) {
        e.preventDefault();
        inp.focus();
        inp.select();
      }
    }
  });
'''


def inject_statly_css(text: str) -> str:
    # Remove any prior statly-design-system block so script is idempotent
    text = re.sub(r'\s*<style id="statly-design-system">[\s\S]*?</style>', '', text)
    # Inject right before </head>
    if "</head>" in text:
        text = text.replace("</head>", STATLY_SHARED_CSS + "\n</head>", 1)
    else:
        raise RuntimeError("Missing </head>")
    return text


def apply_kpi_bars(html: str, card_markers: list[str]) -> str:
    """Adds .statly-kpi-bars decorative rising bar silhouette inside target KPI cards if not already present."""
    bars_markup = '<div class="statly-kpi-bars" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>'
    for marker in card_markers:
        first_line = marker.split("\n", 1)[0]
        alt_marker = first_line + "\n                " + bars_markup
        if alt_marker in html:
            continue
        if marker not in html:
            raise RuntimeError(f"KPI card marker not found: {marker}")
        idx = html.find(marker)
        window = html[idx:idx + 900]
        if "statly-kpi-bars" in window:
            continue
        gt_idx = html.find(">", idx)
        html = html[:gt_idx + 1] + "\n                " + bars_markup + html[gt_idx + 1:]
    return html


def upgrade_iengine_site(path: str, is_full_quant: bool = False):
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()

    # 1. Inject Statly CSS before </head>
    s = inject_statly_css(s)

    # 2. Replace Brand & Profile sidebar header with Statly Profile + Search Card
    old_brand = '''      <!-- Brand & Profile (Institutional I-Engine) -->
      <div class="flex items-center gap-3 px-2 py-1">
        <div class="h-7 w-7 rounded-full bg-[#1C1C1E] border border-white/20 flex items-center justify-center text-white text-xs font-semibold shadow-sm">
          <svg class="h-4 w-4 text-white" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8zm-1-13h2v6h-2zm0 8h2v2h-2z"/></svg>
        </div>
        <div class="flex items-center gap-2">
          <span class="text-[13px] font-semibold text-white tracking-tight">I-Engine</span>
          <span class="text-[10px] font-medium text-zinc-500 px-1.5 py-0.5 rounded bg-white/5 border border-white/5 font-mono">v2.1</span>
        </div>
      </div>'''

    new_brand = '''      <!-- Brand & Profile (Statly Indigo-Slate Card with Embedded Search) -->
      <div class="statly-profile-card">
        <div class="flex items-center gap-2.5">
          <div class="statly-avatar">I</div>
          <div class="min-w-0 flex-1 leading-tight">
            <div class="flex items-center justify-between gap-1.5">
              <span class="text-[13px] font-bold text-white tracking-tight truncate">I-Engine</span>
              <span class="statly-tag text-[9.5px] font-mono">v2.2</span>
            </div>
            <div class="text-[11px] font-medium text-zinc-400 truncate">Macro Geometry Studio</div>
          </div>
        </div>
        <div class="statly-sidebar-search">
          <svg class="h-3.5 w-3.5 text-zinc-400 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <input id="statly-nav-search" type="text" placeholder="Search" oninput="window.filterSidebarNav && window.filterSidebarNav(this.value)" aria-label="Search navigation" />
          <span class="statly-kbd">F</span>
        </div>
      </div>'''

    if 'id="statly-nav-search"' not in s:
        assert old_brand in s, f"old_brand not found in {path}"
        s = s.replace(old_brand, new_brand, 1)

    # 3. Inject Statly Hero Report Card + Bento KPI Silhouette at top of #view-forecast
    hero_anchor = '        <div id="view-forecast" class="space-y-6">\n\n          <!-- Header:'
    hero_markup = r'''        <div id="view-forecast" class="space-y-6">

          <!-- Statly Hero Report Banner ("December Report" Motif) -->
          <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
            <div class="lg:col-span-5 statly-hero-card">
              <div class="space-y-2">
                <div class="statly-dot-halo">
                  <div class="statly-icon-orb">
                    <svg class="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg>
                  </div>
                  <div class="relative z-10">
                    <div class="flex items-center gap-1.5">
                      <span class="statly-tag"># Macro Equilibrium</span>
                      <span class="statly-tag"># Gröbner + MaxEnt</span>
                    </div>
                  </div>
                </div>
                <h2 class="text-lg font-extrabold tracking-tight text-white">Live Macro Report</h2>
                <p class="text-xs text-zinc-400 leading-relaxed">
                  Retrieve continuous energy-GDP transmission telemetry and analyze regime shifts across markets.
                </p>
              </div>
              <div class="flex flex-wrap items-center gap-2.5 pt-1">
                <button type="button" onclick="window.runForecast && window.runForecast()" class="statly-btn-primary rounded-xl px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer">
                  <span>Analyze This</span>
                  <svg class="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>
                </button>
                <button type="button" onclick="window.toggleAlgoGuide && window.toggleAlgoGuide()" class="statly-btn-secondary rounded-xl px-4 py-2 text-xs font-semibold cursor-pointer">
                  Model Guide
                </button>
              </div>
            </div>
            <div class="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div class="snow-card-highlight p-5 flex flex-col justify-between">
                <div class="statly-kpi-bars" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
                <div class="flex items-center justify-between">
                  <span class="text-xs font-semibold text-zinc-600">Regime Framework</span>
                  <span class="text-xs tracking-widest text-zinc-400">•••</span>
                </div>
                <div class="my-2">
                  <div class="text-2xl font-extrabold tracking-tight text-slate-950">\(H + \text{VJI}\) Dual Radar</div>
                  <div class="flex flex-wrap gap-1.5 mt-2">
                    <span class="statly-tag"># Gröbner Basis</span>
                    <span class="statly-tag"># Morlet Wavelet</span>
                  </div>
                </div>
                <div>
                  <span class="statly-trend-up">↗ Zero-Lag Causal Signal</span>
                </div>
              </div>
              <div class="snow-card-highlight p-5 flex flex-col justify-between">
                <div class="statly-kpi-bars" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
                <div class="flex items-center justify-between">
                  <span class="text-xs font-semibold text-zinc-600">Cross-Site Navigation</span>
                  <span class="text-xs tracking-widest text-zinc-400">•••</span>
                </div>
                <div class="my-2">
                  <div class="text-2xl font-extrabold tracking-tight text-slate-950">3 Workstations</div>
                  <div class="flex flex-wrap gap-1.5 mt-2">
                    <a href="/math-lab" class="statly-tag hover:border-indigo-400 transition"># Hilbert-Gröbner Lab ↗</a>
                    <a href="/full-quant.html" class="statly-tag hover:border-indigo-400 transition"># Quant Snapshot ↗</a>
                  </div>
                </div>
                <div class="flex items-center gap-2">
                  <button type="button" onclick="window.setTab && window.setTab('strategy')" class="statly-trend-up cursor-pointer">↗ Strategy Alpha Engine</button>
                </div>
              </div>
            </div>
          </div>

          <!-- Header:'''

    if "Live Macro Report" not in s:
        assert hero_anchor in s, f"hero_anchor not found in {path}"
        s = s.replace(hero_anchor, hero_markup, 1)

    # 4. Add Statly KPI Bar Silhouettes to the 2 highlight KPI cards inside #view-forecast
    s = apply_kpi_bars(s, [
        '<div class="snow-card-highlight p-5 flex flex-col justify-between rounded-[20px] shadow-sm">\n                <div>\n                  <div class="text-[13px]',
        '<div class="snow-card-highlight p-5 flex flex-col justify-between rounded-[20px] shadow-sm">\n                <div>\n                  <div class="text-[13px] font-semibold text-slate-800 tracking-tight">Business Adaptation'
        if not is_full_quant else
        '<div class="snow-card-highlight p-5 flex flex-col justify-between rounded-[20px] shadow-sm">\n                <div>\n                  <div class="text-[13px] font-medium text-zinc-700 tracking-tight">MaxEnt Elasticity'
    ])

    # 5. Update syncPlotPalette to Statly Indigo-Slate palette (both Light and Dark)
    old_sync = '''    if (isLight) {
      C.iceBlue = "#0284C7";
      C.iceFill = "#0EA5E9";
      C.barActual = "#CBD5E1";
      C.barProj = "#0284C7";
      C.mint = "#059669";
      C.rose = "#E11D48";
      C.amber = "#D97706";
      C.white = "#0F172A";
      C.whiteSoft = "rgba(15, 23, 42, 0.06)";
      C.blueSoft = "rgba(2, 132, 199, 0.12)";
      C.roseSoft = "rgba(225, 29, 72, 0.12)";
      C.grid = "rgba(15, 23, 42, 0.07)";
      C.axis = "rgba(15, 23, 42, 0.16)";
      C.text = "#475569";
      C.textHi = "#0F172A";
      C.hoverBg = "#FFFFFF";
      C.hoverBorder = "rgba(15, 23, 42, 0.14)";
      C.hoverText = "#0F172A";
      C.sceneBg = "#EEF2F6";
      C.sceneGrid = "rgba(15, 23, 42, 0.09)";
      C.surfaceScale = [
        [0.0, "#0C4A6E"], [0.3, "#0284C7"], [0.6, "#38BDF8"],
        [0.85, "#BAE6FD"], [1.0, "#F0F9FF"]
      ];
    } else {
      C.iceBlue = "#A8C5DA";
      C.iceFill = "#A8C5DA";
      C.barActual = "#334155";
      C.barProj = "#A8C5DA";
      C.mint = "#A1E3CB";
      C.rose = "#FF6B6B";
      C.amber = "#F59E0B";
      C.white = "#FFFFFF";
      C.whiteSoft = "rgba(255, 255, 255, 0.06)";
      C.blueSoft = "rgba(168, 197, 218, 0.12)";
      C.roseSoft = "rgba(255, 107, 107, 0.12)";
      C.grid = "rgba(255, 255, 255, 0.06)";
      C.axis = "rgba(255, 255, 255, 0.10)";
      C.text = "#8E8E93";
      C.textHi = "#FFFFFF";
      C.hoverBg = "#1C1C1E";
      C.hoverBorder = "rgba(255, 255, 255, 0.14)";
      C.hoverText = "#F5F5F7";
      C.sceneBg = "#161618";
      C.sceneGrid = "rgba(255, 255, 255, 0.08)";
      C.surfaceScale = [
        [0.0, "#0F172A"], [0.25, "#1E293B"], [0.5, "#0284C7"],
        [0.78, "#7DD3FC"], [1.0, "#EBF5FA"]
      ];
    }'''

    new_sync = '''    if (isLight) {
      C.iceBlue = "#4F46E5";
      C.iceFill = "#6366F1";
      C.barActual = "#E2E8F0";
      C.barProj = "#4F46E5";
      C.mint = "#059669";
      C.rose = "#DC2626";
      C.amber = "#D97706";
      C.white = "#101828";
      C.whiteSoft = "rgba(16, 24, 40, 0.06)";
      C.blueSoft = "rgba(79, 70, 229, 0.12)";
      C.roseSoft = "rgba(220, 38, 38, 0.10)";
      C.grid = "rgba(16, 24, 40, 0.06)";
      C.axis = "rgba(16, 24, 40, 0.14)";
      C.text = "#667085";
      C.textHi = "#101828";
      C.hoverBg = "#FFFFFF";
      C.hoverBorder = "#EAECF0";
      C.hoverText = "#101828";
      C.sceneBg = "#F5F6FA";
      C.sceneGrid = "rgba(16, 24, 40, 0.08)";
      C.surfaceScale = [
        [0.0, "#312E81"], [0.3, "#4F46E5"], [0.6, "#818CF8"],
        [0.85, "#C7D2FE"], [1.0, "#EEF2FF"]
      ];
    } else {
      C.iceBlue = "#818CF8";
      C.iceFill = "#6366F1";
      C.barActual = "#2A3142";
      C.barProj = "#6366F1";
      C.mint = "#34D399";
      C.rose = "#F87171";
      C.amber = "#FBBF24";
      C.white = "#F9FAFB";
      C.whiteSoft = "rgba(255, 255, 255, 0.06)";
      C.blueSoft = "rgba(99, 102, 241, 0.16)";
      C.roseSoft = "rgba(248, 113, 113, 0.14)";
      C.grid = "rgba(255, 255, 255, 0.06)";
      C.axis = "rgba(255, 255, 255, 0.12)";
      C.text = "#9CA3AF";
      C.textHi = "#F9FAFB";
      C.hoverBg = "#171B26";
      C.hoverBorder = "rgba(99, 102, 241, 0.30)";
      C.hoverText = "#F9FAFB";
      C.sceneBg = "#131622";
      C.sceneGrid = "rgba(255, 255, 255, 0.08)";
      C.surfaceScale = [
        [0.0, "#0F172A"], [0.25, "#312E81"], [0.5, "#4F46E5"],
        [0.78, "#818CF8"], [1.0, "#E0E7FF"]
      ];
    }'''

    if old_sync in s:
        s = s.replace(old_sync, new_sync, 1)
    else:
        assert new_sync in s, f"old_sync/new_sync not found in {path}"

    # 6. Update initTheme so Light Mode (Statly screenshot aesthetic) is default unless 'dark' was explicitly chosen
    old_init_theme = '''  (function initTheme() {
    try {
      const saved = localStorage.getItem("iengine_theme");
      if (saved === "light") {
        document.body.classList.add("light-mode");
        window.addEventListener("DOMContentLoaded", () => {
          updateThemeButtonUI(true);
          syncPlotPalette(true);
        });
      }
    } catch (e) {}
  })();'''

    new_init_theme = '''  (function initTheme() {
    try {
      const saved = localStorage.getItem("iengine_theme");
      const isLight = saved !== "dark";
      if (isLight) {
        document.body.classList.add("light-mode");
      } else {
        document.body.classList.remove("light-mode");
      }
      window.addEventListener("DOMContentLoaded", () => {
        updateThemeButtonUI(isLight);
        syncPlotPalette(isLight);
      });
    } catch (e) {}
  })();'''

    if old_init_theme in s:
        s = s.replace(old_init_theme, new_init_theme, 1)
    else:
        assert new_init_theme in s, f"old_init_theme/new_init_theme not found in {path}"

    # Also ensure the post-C palette init handles dark mode too
    old_post_c = '''  if (document.body.classList.contains("light-mode")) {
    syncPlotPalette(true);
  }'''
    new_post_c = '''  syncPlotPalette(document.body.classList.contains("light-mode"));'''
    if old_post_c in s:
        s = s.replace(old_post_c, new_post_c, 1)
    else:
        assert new_post_c in s, f"old_post_c/new_post_c not found in {path}"

    # 7. Inject Sidebar Filter JS
    if "window.filterSidebarNav" not in s:
        s = s.replace(new_init_theme, new_init_theme + "\n" + SIDEBAR_FILTER_JS, 1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print(f"Upgraded {path} cleanly ({len(s)} bytes)")


def upgrade_mathlab_template(path: str, is_py_generator: bool = False):
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()

    # 1. Inject Statly CSS before </head>
    s = inject_statly_css(s)

    # 2. Replace Brand Profile in #left-sidebar with Statly Profile + Search Card
    old_ml_brand = '''      <!-- Brand Profile: I-Engine / Hilbert-Gröbner -->
      <div class="flex items-center gap-3 px-2 py-1">
        <div class="h-8 w-8 rounded-full bg-white text-black font-extrabold grid place-items-center text-sm shadow-sm">
          Ω
        </div>
        <div class="leading-tight">
          <div class="text-xs font-extrabold text-white tracking-wide">I-Engine</div>
          <div class="text-[11px] font-medium text-snow-textSubtle">Hilbert-Gröbner Lab</div>
        </div>
      </div>'''

    new_ml_brand = '''      <!-- Brand Profile: Statly Indigo-Slate Profile + Search -->
      <div class="statly-profile-card">
        <div class="flex items-center gap-2.5">
          <div class="statly-avatar">Ω</div>
          <div class="min-w-0 flex-1 leading-tight">
            <div class="flex items-center justify-between gap-1.5">
              <span class="text-[13px] font-bold text-white tracking-tight truncate">I-Engine</span>
              <span class="statly-tag text-[9.5px] font-mono">Math</span>
            </div>
            <div class="text-[11px] font-medium text-snow-textSubtle truncate">Hilbert-Gröbner Lab</div>
          </div>
        </div>
        <div class="statly-sidebar-search">
          <svg class="h-3.5 w-3.5 text-snow-textMuted shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <input id="statly-nav-search" type="text" placeholder="Search" oninput="window.filterSidebarNav && window.filterSidebarNav(this.value)" aria-label="Search navigation" />
          <span class="statly-kbd">F</span>
        </div>
      </div>'''

    if 'id="statly-nav-search"' not in s:
        assert old_ml_brand in s, f"old_ml_brand not found in {path}"
        s = s.replace(old_ml_brand, new_ml_brand, 1)

    # 3. Inject Hero Report Banner at top of #pane-autograph
    ml_hero_anchor = '      <div id="pane-autograph" class="workstation-pane space-y-6">\n        \n        <!-- Page Title inside dashboard: Autograph Workspace -->'
    ml_hero_markup = '''      <div id="pane-autograph" class="workstation-pane space-y-6">

        <!-- Statly Hero Report Banner ("December Report" Motif) -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
          <div class="lg:col-span-5 statly-hero-card">
            <div class="space-y-2">
              <div class="statly-dot-halo">
                <div class="statly-icon-orb">
                  <svg class="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg>
                </div>
                <div class="relative z-10 flex flex-wrap items-center gap-1.5">
                  <span class="statly-tag"># Buchberger</span>
                  <span class="statly-tag"># L² Hilbert</span>
                </div>
              </div>
              <h2 class="text-lg font-extrabold tracking-tight text-white">Algebraic &amp; Hilbert Report</h2>
              <p class="text-xs text-snow-textMuted leading-relaxed">
                Analyze polynomial ideals, cylindrical algebraic decompositions, and orthonormal Hilbert projections in real time.
              </p>
            </div>
            <div class="flex flex-wrap items-center gap-2.5 pt-1">
              <button type="button" onclick="typeof runAutoGraphNow==='function' && runAutoGraphNow()" class="statly-btn-primary rounded-xl px-4 py-2 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer">
                <span>Analyze This</span>
                <svg class="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>
              </button>
              <button type="button" onclick="typeof switchWorkstation==='function' && switchWorkstation('academy')" class="statly-btn-secondary rounded-xl px-4 py-2 text-xs font-semibold cursor-pointer">
                Gröbner Academy
              </button>
            </div>
          </div>
          <div class="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div class="bento-light-card p-5 flex flex-col justify-between">
              <div class="statly-kpi-bars" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
              <div class="flex items-center justify-between">
                <span class="text-xs font-semibold text-slate-700">Symbolic Curriculum</span>
                <span class="text-xs tracking-widest text-slate-500">•••</span>
              </div>
              <div class="my-2">
                <div class="text-2xl font-extrabold tracking-tight text-slate-950">26 Modules + Treatise</div>
                <div class="flex flex-wrap gap-1.5 mt-2">
                  <span class="statly-tag"># Algebra</span>
                  <span class="statly-tag"># Functional Analysis</span>
                </div>
              </div>
              <div>
                <button type="button" onclick="typeof switchWorkstation==='function' && switchWorkstation('academy')" class="statly-trend-up cursor-pointer">↗ Explore Curriculum</button>
              </div>
            </div>
            <div class="bento-light-card p-5 flex flex-col justify-between">
              <div class="statly-kpi-bars" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
              <div class="flex items-center justify-between">
                <span class="text-xs font-semibold text-slate-700">Spectral &amp; Variety Bridge</span>
                <span class="text-xs tracking-widest text-slate-500">•••</span>
              </div>
              <div class="my-2">
                <div class="text-2xl font-extrabold tracking-tight text-slate-950">6 Workstations</div>
                <div class="flex flex-wrap gap-1.5 mt-2">
                  <span class="statly-tag"># Stickelberger</span>
                  <span class="statly-tag"># Schrödinger</span>
                </div>
              </div>
              <div class="flex flex-wrap gap-2">
                <button type="button" onclick="typeof switchWorkstation==='function' && switchWorkstation('hilbert')" class="statly-trend-up cursor-pointer">↗ Hilbert Space</button>
                <a href="/" class="statly-trend-up">↗ Macro App</a>
              </div>
            </div>
          </div>
        </div>

        <!-- Page Title inside dashboard: Autograph Workspace -->'''

    if "Algebraic &amp; Hilbert Report" not in s:
        assert ml_hero_anchor in s, f"ml_hero_anchor not found in {path}"
        s = s.replace(ml_hero_anchor, ml_hero_markup, 1)

    # 4. Add rising bars silhouette to both top bento-light-card KPI cards in #pane-autograph
    s = apply_kpi_bars(s, [
        '<!-- Metric 1: Affine Dimension (LIGHT CARD in screenshot) -->\n            <div class="bento-light-card p-5 flex flex-col justify-between h-36">',
        '<!-- Metric 4: Real Zero Locus (LIGHT CARD in screenshot) -->\n            <div class="bento-light-card p-5 flex flex-col justify-between h-36">'
    ])

    # 5. Update getMlPlotTheme() to Statly Indigo-Slate palette
    old_ml_theme = '''        accentLine: isLight ? "#0284C7" : "#A8C5DA",
        accentSoft: isLight ? "rgba(2, 132, 199, 0.14)" : "rgba(168, 197, 218, 0.16)",
        barActual: isLight ? "#CBD5E1" : "#334155",
        barProj: isLight ? "#0284C7" : "#A8C5DA",
        mintLine: isLight ? "#059669" : "#34D399",
        mintSoft: isLight ? "rgba(5, 150, 105, 0.14)" : "rgba(52, 211, 153, 0.16)",
        roseLine: isLight ? "#E11D48" : "#FF6B6B",
        roseSoft: isLight ? "rgba(225, 29, 72, 0.12)" : "rgba(255, 107, 107, 0.12)",
        dotFill: isLight ? "#0284C7" : "#EBF5FA",
        dotBorder: isLight ? "#FFFFFF" : "#A8C5DA",
        sceneBg: isLight ? "#EEF2F6" : "#161618",'''

    new_ml_theme = '''        accentLine: isLight ? "#4F46E5" : "#818CF8",
        accentSoft: isLight ? "rgba(79, 70, 229, 0.14)" : "rgba(99, 102, 241, 0.18)",
        barActual: isLight ? "#E2E8F0" : "#2A3142",
        barProj: isLight ? "#4F46E5" : "#6366F1",
        mintLine: isLight ? "#059669" : "#34D399",
        mintSoft: isLight ? "rgba(5, 150, 105, 0.14)" : "rgba(52, 211, 153, 0.16)",
        roseLine: isLight ? "#DC2626" : "#F87171",
        roseSoft: isLight ? "rgba(220, 38, 38, 0.12)" : "rgba(248, 113, 113, 0.14)",
        dotFill: isLight ? "#4F46E5" : "#818CF8",
        dotBorder: isLight ? "#FFFFFF" : "#C7D2FE",
        sceneBg: isLight ? "#F5F6FA" : "#131622",'''

    if old_ml_theme in s:
        s = s.replace(old_ml_theme, new_ml_theme, 1)
    else:
        assert new_ml_theme in s, f"old_ml_theme/new_ml_theme not found in {path}"

    # 6. Update initMlTheme() to default Light Mode unless 'dark' explicitly saved, + inject sidebar filter JS
    old_init_ml = '''    (function initMlTheme() {
      try {
        const saved = localStorage.getItem("iengine_theme");
        if (saved === "light") {
          document.body.classList.add("light-mode");
          window.addEventListener("DOMContentLoaded", () => updateMlThemeUI(true));
        }
      } catch (e) {}
    })();'''

    new_init_ml = '''    (function initMlTheme() {
      try {
        const saved = localStorage.getItem("iengine_theme");
        const isLight = saved !== "dark";
        if (isLight) {
          document.body.classList.add("light-mode");
        } else {
          document.body.classList.remove("light-mode");
        }
        window.addEventListener("DOMContentLoaded", () => updateMlThemeUI(isLight));
      } catch (e) {}
    })();'''

    if old_init_ml in s:
        s = s.replace(old_init_ml, new_init_ml, 1)
    else:
        assert new_init_ml in s, f"old_init_ml/new_init_ml not found in {path}"

    if "window.filterSidebarNav" not in s:
        s = s.replace(new_init_ml, new_init_ml + "\n" + SIDEBAR_FILTER_JS, 1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print(f"Upgraded {path} cleanly ({len(s)} bytes)")


def upgrade_eq_visualizer(path: str):
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()

    # 1. Inject Statly CSS
    s = inject_statly_css(s)

    # 2. Mark body with eq-viz-body for cohesive dark mode support while preserving min-h-screen flex flex-col
    if "eq-viz-body" not in s:
        s = s.replace('<body class="min-h-screen flex flex-col">', '<body class="eq-viz-body min-h-screen flex flex-col light-mode">', 1)

    # 3. Add Light/Dark Theme toggle button + Back to Main / Math Lab links in header
    old_eq_hdr_end = '''        <button
          type="button"
          onclick="window.askMeaning('lex')"
          title="Open Interactive Meaning Inspector"
          class="h-7 w-7 rounded-md border border-slate-200 bg-white/90 hover:bg-slate-100 grid place-items-center text-slate-600 font-bold text-xs transition"
        >?</button>'''

    new_eq_hdr_end = '''        <button
          type="button"
          id="eq-theme-toggle"
          onclick="window.toggleTheme()"
          class="panel-toggle-btn inline-flex items-center gap-1.5"
          title="Switch between Light and Dark Mode"
        >
          <svg id="eq-theme-icon" class="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>
          <span id="eq-theme-label">Dark Mode</span>
        </button>

        <button
          type="button"
          onclick="window.askMeaning('lex')"
          title="Open Interactive Meaning Inspector"
          class="panel-toggle-btn h-7 w-7 !px-0 grid place-items-center font-bold text-xs"
        >?</button>'''

    if 'id="eq-theme-toggle"' not in s:
        assert old_eq_hdr_end in s, "old_eq_hdr_end not found in eq_visualizer"
        s = s.replace(old_eq_hdr_end, new_eq_hdr_end, 1)

    # 4. Add compact Statly Hero Banner right inside <main> below #error-banner
    eq_banner_anchor = '''    <!-- Error Banner -->
    <div id="error-banner" class="hidden rounded-lg bg-red-50 border border-red-300 px-4 py-2 text-xs text-red-800 flex items-center justify-between gap-3">
      <div><b class="uppercase mr-1.5">Error:</b> <span id="error-banner-text"></span></div>
      <button onclick="document.getElementById('error-banner').classList.add('hidden')" class="text-red-600 hover:text-red-900 font-bold">✕</button>
    </div>'''

    eq_hero = eq_banner_anchor + '''

    <!-- Statly Symbolic Variety Hero Report Strip -->
    <section class="grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch">
      <div class="lg:col-span-6 statly-hero-card !p-4">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div class="flex items-center gap-3">
            <div class="statly-icon-orb !w-10 !h-10">
              <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M3 3v18h18"/><path d="m7 16 4-4 4 4 5-6"/></svg>
            </div>
            <div>
              <div class="flex items-center gap-1.5 mb-0.5">
                <h2 class="text-sm font-extrabold tracking-tight">Symbolic Variety Report</h2>
                <span class="statly-tag"># Exact ℚ-Lex</span>
              </div>
              <p class="text-[11px] text-slate-500">Real-time Gröbner elimination, Jacobian audit, and synchronized WebGL + GeoGebra 3D rendering.</p>
            </div>
          </div>
          <div class="flex items-center gap-2">
            <button type="button" onclick="window.runFullAnalysis && window.runFullAnalysis()" class="statly-btn-primary rounded-lg px-3.5 py-1.5 text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer">
              <span>Analyze This</span>
              <svg class="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>
            </button>
            <button type="button" onclick="window.toggleAuditDrawer && window.toggleAuditDrawer()" class="statly-btn-secondary rounded-lg px-3 py-1.5 text-xs font-semibold cursor-pointer">
              Audit Drawer
            </button>
          </div>
        </div>
      </div>
      <div class="lg:col-span-6 grid grid-cols-2 gap-3.5">
        <div class="snow-card-highlight p-3.5 flex flex-col justify-between">
          <div class="statly-kpi-bars" style="height:54px;" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
          <span class="text-[11px] font-semibold text-slate-500">Reduction Pipeline</span>
          <div class="text-sm font-extrabold mt-0.5">Buchberger + S-Poly</div>
          <span class="statly-trend-up mt-1.5 w-fit">↗ Zero Approximation</span>
        </div>
        <div class="snow-card-highlight p-3.5 flex flex-col justify-between">
          <div class="statly-kpi-bars" style="height:54px;" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
          <span class="text-[11px] font-semibold text-slate-500">Navigation Shortcuts</span>
          <div class="flex flex-wrap gap-1.5 mt-1">
            <a href="/" class="statly-tag hover:border-indigo-400 transition"># Macro App ↗</a>
            <a href="/math-lab" class="statly-tag hover:border-indigo-400 transition"># Math Lab ↗</a>
          </div>
          <span class="statly-trend-up mt-1.5 w-fit">↗ Theme Synced</span>
        </div>
      </div>
    </section>'''

    if "Symbolic Variety Report" not in s:
        assert eq_banner_anchor in s, "eq_banner_anchor not found in eq_visualizer"
        s = s.replace(eq_banner_anchor, eq_hero, 1)

    # 5. Make Plotly renderer theme-aware (Light & Dark)
    old_eq_plotly = '''      const textCol = "#334155";
      const gridCol = "#e2e8f0";
      const palette = ["#2563eb", "#10b981", "#ec4899", "#f59e0b"];'''

    new_eq_plotly = '''      const isLight = document.body.classList.contains("light-mode");
      const paperCol = isLight ? "#ffffff" : "#171B26";
      const sceneCol = isLight ? "#F5F6FA" : "#131622";
      const textCol = isLight ? "#344054" : "#D1D5DB";
      const gridCol = isLight ? "#EAECF0" : "rgba(255,255,255,0.08)";
      const zeroCol = isLight ? "#98A2B3" : "rgba(255,255,255,0.18)";
      const palette = isLight ? ["#4F46E5", "#10B981", "#EC4899", "#F59E0B"] : ["#818CF8", "#34D399", "#F472B6", "#FBBF24"];'''

    if old_eq_plotly in s:
        s = s.replace(old_eq_plotly, new_eq_plotly, 1)
    else:
        assert new_eq_plotly in s, "old_eq_plotly/new_eq_plotly not found in eq_visualizer"

    s = s.replace(
        'paper_bgcolor: "#ffffff", plot_bgcolor: "#ffffff",\n          margin: { l: 48, r: 20, t: 28, b: 44 },\n          xaxis: { title: plt.x_var, color: textCol, gridcolor: gridCol, zerolinecolor: "#94a3b8" },\n          yaxis: { title: "f(" + plt.x_var + ")", color: textCol, gridcolor: gridCol, zerolinecolor: "#94a3b8" },',
        'paper_bgcolor: paperCol, plot_bgcolor: paperCol,\n          margin: { l: 48, r: 20, t: 28, b: 44 },\n          xaxis: { title: plt.x_var, color: textCol, gridcolor: gridCol, zerolinecolor: zeroCol },\n          yaxis: { title: "f(" + plt.x_var + ")", color: textCol, gridcolor: gridCol, zerolinecolor: zeroCol },',
        1
    )
    s = s.replace(
        'paper_bgcolor: "#ffffff", plot_bgcolor: "#ffffff",\n          margin: { l: 50, r: 20, t: 28, b: 46 },',
        'paper_bgcolor: paperCol, plot_bgcolor: paperCol,\n          margin: { l: 50, r: 20, t: 28, b: 46 },',
        1
    )
    s = s.replace(
        'paper_bgcolor: "#ffffff",\n        margin: { l: 0, r: 0, t: 22, b: 0 },\n        scene: {\n          bgcolor: "#f8fafc",',
        'paper_bgcolor: paperCol,\n        margin: { l: 0, r: 0, t: 22, b: 0 },\n        scene: {\n          bgcolor: sceneCol,',
        1
    )

    # 6. Inject window.toggleTheme + initEqTheme cleanly before DOMContentLoaded
    eq_theme_js = r'''
    function updateEqThemeUI(isLight) {
      const icon = document.getElementById("eq-theme-icon");
      const label = document.getElementById("eq-theme-label");
      if (icon) {
        icon.innerHTML = isLight
          ? '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>'
          : '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>';
      }
      if (label) label.textContent = isLight ? "Dark Mode" : "Light Mode";
    }

    window.toggleTheme = function() {
      const isLight = document.body.classList.toggle("light-mode");
      try { localStorage.setItem("iengine_theme", isLight ? "light" : "dark"); } catch (e) {}
      updateEqThemeUI(isLight);
      if (state.lastAnalysis && state.lastAnalysis.visualization && state.lastAnalysis.visualization.plotly) {
        try { renderPlotlyViewport(state.lastAnalysis.visualization.plotly); } catch (e) {}
      }
    };

    (function initEqTheme() {
      try {
        const saved = localStorage.getItem("iengine_theme");
        const isLight = saved !== "dark";
        document.body.classList.toggle("light-mode", isLight);
        window.addEventListener("DOMContentLoaded", () => updateEqThemeUI(isLight));
      } catch (e) {}
    })();
'''

    if "function initEqTheme" not in s:
        dom_anchor = '    window.addEventListener("DOMContentLoaded", async () => {'
        assert dom_anchor in s, "dom_anchor not found in eq_visualizer"
        s = s.replace(dom_anchor, eq_theme_js + "\n" + dom_anchor, 1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print(f"Upgraded {path} cleanly ({len(s)} bytes)")


def main():
    upgrade_iengine_site("index.html", is_full_quant=False)
    with open("index.html", "r", encoding="utf-8") as f:
        idx_content = f.read()
    with open(os.path.join("public", "index.html"), "w", encoding="utf-8") as f:
        f.write(idx_content)
    print(f"Synced public/index.html cleanly ({len(idx_content)} bytes)")

    upgrade_iengine_site(os.path.join("public", "full-quant.html"), is_full_quant=True)
    upgrade_mathlab_template("build_snowui_dashboard.py", is_py_generator=True)
    upgrade_mathlab_template(os.path.join("public", "math-lab", "full-lab.html"), is_py_generator=False)
    upgrade_eq_visualizer(os.path.join("eq_visualizer", "static", "index.html"))


if __name__ == "__main__":
    main()
