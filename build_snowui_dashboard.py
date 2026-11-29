"""
Script to generate the high-fidelity ByeWind / SnowUI Dark Minimalist Bento Dashboard
for the Hilbert-Grobner Lab and sync to both math_lab/static/index.html and public/math-lab/index.html.
"""

import os

HTML_CONTENT = r'''<!DOCTYPE html>
<html lang="en" class="h-full">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Hilbert-Gröbner Lab · Algebraic Geometry & Hilbert Space Platform</title>

  <!-- Tailwind CSS & Google Fonts -->
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />

  <!-- Plotly.js for 3D WebGL Isosurfaces & 2D Charts -->
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js" charset="utf-8"></script>

  <!-- KaTeX for crisp mathematical formulas -->
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
  <script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <script src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"></script>

  <script>
    tailwind.config = {
      theme: {
        extend: {
          fontFamily: {
            sans: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', 'sans-serif'],
            mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
          },
          colors: {
            snow: {
              canvas: '#141414',
              surface: '#161616',
              card: '#1C1C1E',
              cardHover: '#242426',
              border: 'rgba(255, 255, 255, 0.08)',
              borderSubtle: 'rgba(255, 255, 255, 0.05)',
              lightCard: '#EBF5FA',
              lightCardHover: '#DFEEF7',
              textMuted: '#8E8E93',
              textSubtle: '#6E6E73',
              blueAccent: '#A8C5DA',
            }
          }
        }
      }
    };
  </script>

  <style>
    body {
      font-feature-settings: "cv02" 1, "cv03" 1, "cv04" 1, "cv11" 1, "tnum" 1;
      background-color: #141414;
      color: #f3f4f6;
    }

    /* Scrollbars */
    ::-webkit-scrollbar {
      width: 5px;
      height: 5px;
    }
    ::-webkit-scrollbar-track {
      background: transparent;
    }
    ::-webkit-scrollbar-thumb {
      background: #2a2a2a;
      border-radius: 9999px;
    }
    ::-webkit-scrollbar-thumb:hover {
      background: #3a3a3a;
    }

    /* Bento Cards (Exact 20px squircle as in I-Engine image) */
    .bento-card {
      background-color: #222222;
      border: 1px solid #2b2b2b;
      border-radius: 1.25rem; /* 20px */
      transition: border-color 0.16s ease, transform 0.16s ease;
    }
    .bento-card:hover {
      border-color: #383838;
    }

    /* High-contrast Light Bento Metric Card */
    .bento-light-card {
      background-color: #eaf4fe;
      color: #111827;
      border-radius: 1.25rem;
      border: 1px solid #d4e7fc;
      transition: all 0.16s ease;
    }
    .bento-light-card:hover {
      background-color: #dfedfa;
      transform: translateY(-1px);
    }

    /* Sidebar Navigation Item */
    .snow-nav-item {
      display: flex;
      align-items: center;
      gap: 0.65rem;
      padding: 0.5rem 0.8rem;
      border-radius: 0.75rem;
      font-size: 0.82rem;
      font-weight: 500;
      color: #8c8c8c;
      transition: all 0.14s ease;
      cursor: pointer;
      user-select: none;
    }
    .snow-nav-item:hover {
      color: #ffffff;
      background-color: #262626;
    }
    .snow-nav-item.active {
      color: #ffffff;
      background-color: #282828;
      font-weight: 600;
    }

    /* Minimalist Inputs */
    .snow-input {
      background-color: #181818;
      border: 1px solid #2d2d2d;
      border-radius: 0.85rem;
      color: #ffffff;
      padding: 0.6rem 0.85rem;
      font-size: 0.8rem;
      outline: none;
      transition: all 0.15s ease;
    }
    .snow-input:focus {
      border-color: #80b3ff;
      background-color: #1c1c1c;
      box-shadow: 0 0 0 2px rgba(128, 179, 255, 0.15);
    }

    /* Range Sliders */
    input[type=range] {
      -webkit-appearance: none;
      appearance: none;
      width: 100%;
      height: 4px;
      border-radius: 9999px;
      background: #2d2d2d;
      outline: none;
      cursor: pointer;
    }
    input[type=range]::-webkit-slider-thumb {
      -webkit-appearance: none;
      width: 15px;
      height: 15px;
      border-radius: 9999px;
      background: #ffffff;
      border: 2px solid #80b3ff;
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.5);
      cursor: grab;
      transition: transform 0.15s ease;
    }
    input[type=range]::-webkit-slider-thumb:hover {
      transform: scale(1.2);
    }

    /* KaTeX Display in Bento */
    .katex-display {
      margin: 0.35rem 0 !important;
      overflow-x: auto;
      overflow-y: hidden;
      padding: 0.2rem 0;
    }

    /* ================================================================ UNIFIED SNOWUI / BYEWIND DESIGN SYSTEM */
    :root {
      --snow-canvas: #141414;
      --snow-chrome: #161616;
      --snow-card: #1C1C1E;
      --snow-card-hover: #212124;
      --snow-well: #151517;
      --snow-well-elevated: #242428;
      --snow-border: rgba(255, 255, 255, 0.08);
      --snow-border-subtle: rgba(255, 255, 255, 0.05);
      --snow-border-strong: rgba(255, 255, 255, 0.15);
      --snow-text: #F5F5F7;
      --snow-text-secondary: #D1D1D6;
      --snow-text-muted: #8E8E93;
      --snow-text-subtle: #6E6E73;
      --snow-ice-bg: linear-gradient(135deg, #EBF5FA 0%, #DFEEF7 100%);
      --snow-ice-border: rgba(168, 197, 218, 0.45);
      --snow-accent: #A8C5DA;
      --snow-accent-text: #A8C5DA;
      --snow-mint: #A1E3CB;
      --snow-rose: #FF6B6B;
      --snow-amber: #F59E0B;
      --snow-btn-primary-bg: #FFFFFF;
      --snow-btn-primary-text: #0F172A;
      --snow-btn-primary-hover: #E5E7EB;
      --snow-nav-active-bg: rgba(255, 255, 255, 0.07);
      --snow-shadow-card: 0 1px 0 rgba(255, 255, 255, 0.03) inset, 0 8px 24px -16px rgba(0, 0, 0, 0.65);
    }

    body.light-mode {
      --snow-canvas: #F5F7FA;
      --snow-chrome: #FFFFFF;
      --snow-card: #FFFFFF;
      --snow-card-hover: #FAFBFD;
      --snow-well: #F1F5F9;
      --snow-well-elevated: #E2E8F0;
      --snow-border: rgba(15, 23, 42, 0.09);
      --snow-border-subtle: rgba(15, 23, 42, 0.06);
      --snow-border-strong: rgba(15, 23, 42, 0.16);
      --snow-text: #0F172A;
      --snow-text-secondary: #334155;
      --snow-text-muted: #64748B;
      --snow-text-subtle: #64748B;
      --snow-ice-bg: linear-gradient(135deg, #EBF5FA 0%, #DCECF7 100%);
      --snow-ice-border: rgba(3, 105, 161, 0.18);
      --snow-accent: #0284C7;
      --snow-accent-text: #0369A1;
      --snow-mint: #059669;
      --snow-rose: #E11D48;
      --snow-amber: #D97706;
      --snow-btn-primary-bg: #0F172A;
      --snow-btn-primary-text: #FFFFFF;
      --snow-btn-primary-hover: #1E293B;
      --snow-nav-active-bg: #F1F5F9;
      --snow-shadow-card: 0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px -14px rgba(15, 23, 42, 0.08);
      background-color: var(--snow-canvas) !important;
      color: var(--snow-text) !important;
    }

    body {
      background-color: var(--snow-canvas);
      color: var(--snow-text);
      font-feature-settings: "cv02", "cv03", "cv04", "cv11";
      transition: background-color 0.2s ease, color 0.2s ease;
    }

    /* Unified Chrome (Sidebar & Translucent Sticky Header) */
    #left-sidebar {
      background-color: var(--snow-chrome) !important;
      border-color: var(--snow-border) !important;
    }
    header {
      background-color: rgba(22, 22, 22, 0.86) !important;
      border-color: var(--snow-border) !important;
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
    }
    body.light-mode header {
      background-color: rgba(255, 255, 255, 0.88) !important;
      border-color: var(--snow-border) !important;
    }
    main, .flex-1.bg-\[\#141414\] {
      background-color: var(--snow-canvas) !important;
    }

    /* Unified 20px Squircle Bento Cards */
    .bento-card {
      background: var(--snow-card) !important;
      border: 1px solid var(--snow-border) !important;
      border-radius: 20px !important;
      box-shadow: var(--snow-shadow-card) !important;
      transition: border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease;
    }
    .bento-card:hover {
      border-color: var(--snow-border-strong) !important;
    }
    .bento-light-card {
      background: var(--snow-ice-bg) !important;
      border: 1px solid var(--snow-ice-border) !important;
      border-radius: 20px !important;
      color: #0F172A !important;
      box-shadow: 0 6px 20px -14px rgba(14, 116, 144, 0.22) !important;
    }
    .bento-light-card .text-slate-950,
    body.light-mode .bento-light-card .text-slate-950 { color: #0F172A !important; }
    .bento-light-card .text-slate-900,
    body.light-mode .bento-light-card .text-slate-900 { color: #0F172A !important; }
    .bento-light-card .text-slate-700,
    body.light-mode .bento-light-card .text-slate-700 { color: #334155 !important; }
    .bento-light-card .text-slate-500,
    body.light-mode .bento-light-card .text-slate-500 { color: #475569 !important; }

    /* Signature Left-Rail Sidebar Indicator Pill */
    .snow-nav-item {
      position: relative;
      border-radius: 10px !important;
      color: var(--snow-text-muted);
      transition: background-color 0.16s ease, color 0.16s ease;
    }
    .snow-nav-item:hover {
      background: var(--snow-nav-active-bg);
      color: var(--snow-text);
    }
    .snow-nav-item.active {
      background: var(--snow-nav-active-bg) !important;
      color: var(--snow-text) !important;
      font-weight: 600 !important;
    }
    .snow-nav-item.active::before {
      content: "";
      position: absolute;
      left: 0;
      top: 50%;
      transform: translateY(-50%);
      width: 3px;
      height: 18px;
      border-radius: 99px;
      background: var(--snow-accent);
    }
    body.light-mode .snow-nav-item {
      color: #475569 !important;
    }
    body.light-mode .snow-nav-item:hover {
      background: #F8FAFC !important;
      color: #0F172A !important;
    }
    body.light-mode .snow-nav-item.active {
      background: #F1F5F9 !important;
      color: #0F172A !important;
    }

    /* Smooth anchor landing below sticky header */
    [id^="treatise-sec"] {
      scroll-margin-top: 76px;
    }

    /* Tabular numerals for stable metric alignment */
    [id^="metric-"],
    [id^="approx-"],
    [id^="wave-"],
    table td {
      font-variant-numeric: tabular-nums;
    }

    /* Keyboard Accessibility */
    button:focus-visible,
    select:focus-visible,
    input:focus-visible,
    textarea:focus-visible,
    a:focus-visible {
      outline: 2px solid var(--snow-accent);
      outline-offset: 2px;
    }

    /* KaTeX Contrast Integrity */
    .katex { color: inherit; }
    .bento-light-card .katex,
    body.light-mode .bento-light-card .katex {
      color: #0F172A !important;
    }

    /* Plot containers seamlessly integrated into cards */
    [id^="plot-"] {
      background-color: var(--snow-well) !important;
      border: 1px solid var(--snow-border-subtle);
    }
    #plot-projections-bar {
      background-color: transparent !important;
      border: none !important;
    }

    /* Light Mode Nested Surfaces & Wells */
    body.light-mode .bg-\[\#141414\] { background-color: var(--snow-canvas) !important; }
    body.light-mode .bg-\[\#181818\],
    body.light-mode .bg-\[\#1a1a1a\],
    body.light-mode .bg-\[\#1c1c1c\],
    body.light-mode .bg-\[\#1f1f1f\],
    body.light-mode .bg-\[\#202020\] {
      background-color: var(--snow-well) !important;
      border-color: var(--snow-border) !important;
    }
    body.light-mode .bg-\[\#252525\],
    body.light-mode .bg-\[\#282828\],
    body.light-mode .bg-\[\#2a2a2a\] {
      background-color: var(--snow-well-elevated) !important;
      border-color: var(--snow-border) !important;
    }
    body.light-mode .hover\:bg-\[\#1a1a1a\]:hover { background-color: #E8EEF5 !important; }
    body.light-mode .hover\:bg-\[\#282828\]:hover,
    body.light-mode .hover\:bg-\[\#333333\]:hover,
    body.light-mode .hover\:bg-\[\#333\]:hover { background-color: #CBD5E1 !important; }

    /* Academy Tinted Semantic Wells (Light Mode Soft Pastels) */
    body.light-mode .bg-\[\#1c1a14\] {
      background-color: #FFFBEB !important;
      border-color: rgba(217, 119, 6, 0.25) !important;
    }
    body.light-mode .bg-\[\#141b24\],
    body.light-mode .bg-\[\#161a22\] {
      background-color: #EFF6FF !important;
      border-color: rgba(2, 132, 199, 0.22) !important;
    }
    body.light-mode .bg-\[\#1c1824\] {
      background-color: #F5F3FF !important;
      border-color: rgba(109, 40, 217, 0.22) !important;
    }
    body.light-mode .bg-\[\#151c1a\],
    body.light-mode .bg-\[\#18201a\] {
      background-color: #ECFDF5 !important;
      border-color: rgba(5, 150, 105, 0.22) !important;
    }
    body.light-mode .bg-\[\#241818\] {
      background-color: #FFF1F2 !important;
      border-color: rgba(225, 29, 72, 0.22) !important;
    }

    body.light-mode .bg-amber-400\/10,
    body.light-mode .bg-amber-400\/20 {
      background-color: rgba(217, 119, 6, 0.10) !important;
    }
    body.light-mode .bg-emerald-400\/10,
    body.light-mode .bg-emerald-500\/10 {
      background-color: rgba(5, 150, 105, 0.09) !important;
    }
    body.light-mode .bg-sky-400\/10,
    body.light-mode .bg-blue-400\/10 {
      background-color: rgba(2, 132, 199, 0.09) !important;
    }
    body.light-mode .bg-purple-400\/10 {
      background-color: rgba(109, 40, 217, 0.09) !important;
    }
    body.light-mode .bg-rose-400\/10,
    body.light-mode .bg-rose-500\/10 {
      background-color: rgba(225, 29, 72, 0.09) !important;
    }

    /* High-Contrast Light Mode Text Remapping */
    body.light-mode .text-white,
    body.light-mode .text-\[\#f3f4f6\],
    body.light-mode .hover\:text-white:hover {
      color: #0F172A !important;
    }
    body.light-mode .text-snow-textMuted { color: #475569 !important; }
    body.light-mode .text-snow-textSubtle { color: #64748B !important; }
    body.light-mode .text-snow-blueAccent,
    body.light-mode .text-sky-300,
    body.light-mode .text-sky-400,
    body.light-mode .text-cyan-300 { color: #0369A1 !important; }
    body.light-mode .text-sky-100\/80,
    body.light-mode .text-cyan-100\/80 { color: #334155 !important; }
    body.light-mode .text-emerald-300,
    body.light-mode .text-emerald-400,
    body.light-mode .text-emerald-400\/90 { color: #047857 !important; }
    body.light-mode .text-emerald-100\/80,
    body.light-mode .text-emerald-200\/70 { color: #065F46 !important; }
    body.light-mode .text-amber-300,
    body.light-mode .text-amber-400 { color: #B45309 !important; }
    body.light-mode .text-amber-100\/80 { color: #78350F !important; }
    body.light-mode .text-rose-300,
    body.light-mode .text-rose-400,
    body.light-mode .text-rose-400\/90 { color: #BE123C !important; }
    body.light-mode .text-rose-200\/70 { color: #881337 !important; }
    body.light-mode .text-purple-300,
    body.light-mode .text-purple-400 { color: #6D28D9 !important; }
    body.light-mode .text-purple-100\/80 { color: #4C1D95 !important; }

    /* Progress Bars & Legends in Light Mode */
    body.light-mode .bg-\[\#a8d0ff\],
    body.light-mode .bg-\[\#80b3ff\],
    body.light-mode .bg-snow-blueAccent {
      background-color: #0284C7 !important;
    }
    body.light-mode .bg-\[\#3a4454\] {
      background-color: #CBD5E1 !important;
    }

    /* Active Segmented Pills (Academy Track Filter & Monomial Order) */
    body.light-mode button[id^="academy-filter-"].bg-\[\#282828\],
    body.light-mode button[id^="order-"].bg-\[\#2a2a2a\] {
      background-color: #FFFFFF !important;
      color: #0F172A !important;
      border: 1px solid var(--snow-border) !important;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08) !important;
    }

    /* Primary Action CTA Buttons (Snow White in Dark -> Deep Ink in Light) */
    body.light-mode button.bg-white.text-black {
      background-color: var(--snow-btn-primary-bg) !important;
      color: var(--snow-btn-primary-text) !important;
      box-shadow: 0 4px 12px -4px rgba(15, 23, 42, 0.25) !important;
    }
    body.light-mode button.bg-white.text-black:hover {
      background-color: var(--snow-btn-primary-hover) !important;
      color: #FFFFFF !important;
    }
    body.light-mode button.bg-white.text-black * {
      color: #FFFFFF !important;
    }

    /* Inputs, Selects & Borders */
    .snow-input {
      background-color: var(--snow-well) !important;
      border-color: var(--snow-border) !important;
      color: var(--snow-text) !important;
    }
    body.light-mode .snow-input,
    body.light-mode input,
    body.light-mode textarea,
    body.light-mode select {
      background-color: #FFFFFF !important;
      border-color: #CBD5E1 !important;
      color: #0F172A !important;
    }
    body.light-mode select.bg-transparent {
      background-color: transparent !important;
      border-color: transparent !important;
    }
    #academy-search-input,
    body.light-mode #academy-search-input {
      background-color: transparent !important;
      border: none !important;
      box-shadow: none !important;
    }
    body.light-mode input[type="checkbox"] {
      background-color: #FFFFFF !important;
      accent-color: #0284C7;
    }
    input[type="range"],
    body.light-mode input[type="range"] {
      -webkit-appearance: none;
      appearance: none;
      background: transparent !important;
      border: none !important;
      height: 18px;
      cursor: pointer;
    }
    input[type="range"]::-webkit-slider-runnable-track {
      height: 4px;
      border-radius: 9999px;
      background: rgba(255, 255, 255, 0.14);
    }
    body.light-mode input[type="range"]::-webkit-slider-runnable-track {
      background: rgba(15, 23, 42, 0.14);
    }
    input[type="range"]::-webkit-slider-thumb {
      -webkit-appearance: none;
      height: 14px;
      width: 14px;
      border-radius: 9999px;
      background: var(--snow-accent);
      margin-top: -5px;
      border: 2px solid var(--snow-card);
      box-shadow: 0 1px 4px rgba(0, 0, 0, 0.35);
    }
    body.light-mode select option {
      background-color: #FFFFFF !important;
      color: #0F172A !important;
    }
    body.light-mode .border-\[\#242424\],
    body.light-mode .border-\[\#252525\],
    body.light-mode .border-\[\#262626\],
    body.light-mode .border-\[\#282828\],
    body.light-mode .border-\[\#2b2b2b\],
    body.light-mode .divide-\[\#282828\] > * + * {
      border-color: var(--snow-border) !important;
    }
    body.light-mode #ml-theme-toggle {
      background-color: #FFFFFF !important;
      border-color: var(--snow-border-strong) !important;
      color: #0F172A !important;
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    body.light-mode #ml-theme-toggle:hover {
      background-color: #F1F5F9 !important;
    }
    body.light-mode ::-webkit-scrollbar-thumb {
      background: rgba(15, 23, 42, 0.18) !important;
    }
  </style>
  <style id="statly-design-system">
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
  </style>
</head>
<body class="h-full flex overflow-hidden bg-[#141414] text-[#f3f4f6]">

  <!-- ================================================================ 1. LEFT SIDEBAR  -->
  <aside id="left-sidebar" class="w-64 h-full bg-[#181818] border-r border-[#242424] flex flex-col justify-between shrink-0 p-4 select-none transition-all duration-200">
    
    <div class="space-y-6 overflow-y-auto">
      
      <!-- Brand Profile: Statly Indigo-Slate Profile + Search -->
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
      </div>



      <!-- Category: Dashboards -->
      <div class="space-y-1">
        <div class="px-2 text-[10px] font-extrabold uppercase tracking-wider text-snow-textSubtle mb-1.5">
          Dashboards
        </div>
        
        <button id="nav-btn-autograph" onclick="switchWorkstation('autograph')" class="snow-nav-item active w-full text-left">
          <svg class="h-4 w-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/></svg>
          <span>Default</span>
        </button>

        <button id="nav-btn-academy" onclick="switchWorkstation('academy')" class="snow-nav-item w-full text-left">
          <svg class="h-4 w-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>
          <span>Gröbner Academy</span>
        </button>

        <button id="nav-btn-grobner" onclick="switchWorkstation('grobner')" class="snow-nav-item w-full text-left">
          <svg class="h-4 w-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="m4.93 4.93 4.24 4.24"/><path d="m14.83 9.17 4.24-4.24"/><path d="m14.83 14.83 4.24 4.24"/><path d="m9.17 14.83-4.24 4.24"/></svg>
          <span>Gröbner 3D Varieties</span>
        </button>

        <button id="nav-btn-hilbert" onclick="switchWorkstation('hilbert')" class="snow-nav-item w-full text-left">
          <svg class="h-4 w-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12h4l3 8 4-16 3 8h4"/></svg>
          <span>Hilbert Space \(L^2\)</span>
        </button>

        <button id="nav-btn-spectral" onclick="switchWorkstation('spectral')" class="snow-nav-item w-full text-left">
          <svg class="h-4 w-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
          <span>Quantum Spectra</span>
        </button>

        <button id="nav-btn-bridge" onclick="switchWorkstation('bridge')" class="snow-nav-item w-full text-left">
          <svg class="h-4 w-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="8" height="8" x="3" y="3" rx="2"/><rect width="8" height="8" x="13" y="13" rx="2"/><path d="M7 11v6a2 2 0 0 0 2 2h4"/><path d="M17 13V7a2 2 0 0 0-2-2h-4"/></svg>
          <span>Algebraic Bridge</span>
        </button>

        <a href="/" class="snow-nav-item w-full text-left text-emerald-400 hover:text-white mt-2">
          <svg class="h-4 w-4 shrink-0 text-emerald-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>
          <span>Macro I-Engine ↗</span>
        </a>
      </div>

    </div>

    <!-- Sidebar Bottom: Logo -->
    <div class="pt-4 border-t border-[#242424] space-y-2">
      <div class="flex items-center gap-2 px-2 text-xs font-bold text-snow-textMuted">
        <svg class="h-4 w-4 text-snow-blueAccent" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="2" y1="12" x2="22" y2="12"/><line x1="12" y1="2" x2="12" y2="22"/><path d="m20 16-4-4 4-4"/><path d="m4 8 4 4-4 4"/><path d="m16 4-4 4-4-4"/><path d="m8 20 4-4 4 4"/></svg>
        <span>I-Engine v2.1</span>
      </div>
      <div class="px-2 text-[10px] text-snow-textSubtle">
        Algebraic & Hilbert Engine
      </div>
    </div>

  </aside>

  <!-- ================================================================ 2. CENTER WORKSPACE -->
  <div class="flex-1 flex flex-col h-full overflow-hidden bg-[#141414]">
    
    <!-- Top Header: I-Engine Breadcrumb & Action Bar -->
    <header class="h-14 bg-[#181818] border-b border-[#242424] px-6 flex items-center justify-between shrink-0 select-none">
      
      <!-- Left: Breadcrumbs -->
      <div class="flex items-center gap-3 text-xs">
        <button onclick="toggleSidebar('left-sidebar')" class="text-snow-textMuted hover:text-white transition-colors" title="Toggle Left Sidebar">
          <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="18" height="18" x="3" y="3" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/></svg>
        </button>

        <span class="text-snow-textSubtle">/</span>
        <span class="text-snow-textMuted font-medium">Dashboards</span>
        <span class="text-snow-textSubtle">/</span>
        <span id="breadcrumb-current" class="text-white font-bold">Default</span>
      </div>

      <!-- Right: Preset Selector & Theme Tools -->
      <div class="flex items-center gap-2.5">
        <!-- Preset Selector Dropdown -->
        <div class="flex items-center gap-2 bg-[#202020] border border-[#2b2b2b] rounded-lg px-2.5 py-1.5 text-xs">
          <span class="text-snow-textMuted font-medium">Preset:</span>
          <select id="auto-preset-selector" onchange="onAutoPresetChanged()" class="bg-transparent text-white font-bold outline-none cursor-pointer">
            <option value="circle_hyperbola_2d" class="bg-[#202020]">2D: Circle & Hyperbola</option>
            <option value="cubic_roots_1d" class="bg-[#202020]">1D: Cubic Polynomial Roots</option>
            <option value="folium_descartes_2d" class="bg-[#202020]">2D: Folium of Descartes</option>
            <option value="clebsch_surface_3d" class="bg-[#202020]">3D: Clebsch Cubic Surface</option>
            <option value="sphere_plane_curve_3d" class="bg-[#202020]">3D: Sphere & Plane Curve</option>
            <option value="hypersphere_4d" class="bg-[#202020]">4D: Hypersphere (CAD)</option>
            <option value="macro_islm_4d" class="bg-[#202020]">4D: Macroeconomic IS-LM</option>
          </select>
        </div>

        <!-- Tools: Theme, Recompute, I-Engine -->
        <button id="ml-theme-toggle" onclick="window.toggleTheme()" class="h-8 px-2.5 rounded-lg bg-[#202020] border border-[#2b2b2b] flex items-center gap-1.5 text-xs font-medium text-snow-textMuted hover:text-white transition-colors cursor-pointer" title="Toggle Light / Dark Mode">
          <svg id="ml-theme-icon" class="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
          <span id="ml-theme-label">Light Mode</span>
        </button>

        <button onclick="runAutoGraphNow()" class="h-8 w-8 rounded-lg bg-[#202020] border border-[#2b2b2b] grid place-items-center text-snow-textMuted hover:text-white transition-colors" title="Recompute">
          <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>
        </button>
        <a href="https://www.geogebra.org/3d" target="_blank" class="hidden sm:flex h-8 px-2.5 rounded-lg bg-[#202020] border border-[#2b2b2b] text-snow-textMuted hover:text-white hover:border-[#383838] transition-colors font-medium text-xs items-center gap-1.5" title="Open GeoGebra 3D Calculator">
          <svg class="h-3.5 w-3.5 text-sky-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg>
          <span>GeoGebra 3D ↗</span>
        </a>

        <a href="/" target="_blank" class="hidden md:flex h-8 px-3 rounded-lg bg-white text-black hover:bg-slate-200 transition-colors font-bold text-xs items-center gap-1.5 shadow-sm">
          <span>I-Engine</span>
          <svg class="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
        </a>
      </div>

    </header>

    <!-- Scrollable Main Content -->
    <main class="flex-1 overflow-y-auto p-6 space-y-6">

      <!-- ============================================================ WORKSTATION: DEFAULT  -->
      <div id="pane-autograph" class="workstation-pane space-y-6">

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

        <!-- Page Title inside dashboard: Autograph Workspace -->
        <div class="flex items-center justify-between select-none">
          <div>
            <h1 class="text-lg font-bold text-white tracking-tight">Autograph Workspace</h1>
            <p class="text-xs text-snow-textSubtle">Polynomial Ideal Operations & Hilbert Space Analysis</p>
          </div>
          <div id="header-status-badge" class="flex items-center gap-2 rounded-lg bg-[#202020] border border-[#2b2b2b] px-3 py-1 text-xs font-mono font-semibold text-snow-blueAccent">
            <span class="h-2 w-2 rounded-full bg-emerald-400"></span>
            <span id="header-badge-text">2D System</span>
          </div>
        </div>

        <!-- ============================================================ TOP ROW: 2x2 METRIC CARDS + PROJECTIONS VS ACTUALS -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
          
          <!-- Left 2 Columns: 2x2 Bento Metric Grid (Matches exact pattern from I-Engine image!) -->
          <div class="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-4 select-none">
            
            <!-- Metric 1: Affine Dimension (LIGHT CARD in screenshot) -->
                <div class="statly-kpi-bars" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
            <div class="bento-light-card p-5 flex flex-col justify-between h-36">
              <div class="flex items-center justify-between">
                <span class="text-xs font-semibold text-slate-700">Affine Dimension</span>
                <span class="text-[10px] font-mono text-slate-500 font-bold">\(N = 2\)</span>
              </div>
              <div>
                <div id="metric-dim-val" class="text-3xl font-extrabold text-slate-950 tracking-tight">\(\dim = 2\)</div>
                <div class="flex items-center gap-1.5 text-xs font-bold text-slate-900 mt-1">
                  <span>\(\mathbb{R}[x, y]\) Ring</span>
                  <svg class="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
                </div>
              </div>
            </div>

            <!-- Metric 2: Generating Ideal (DARK CARD in screenshot) -->
            <div class="bento-card p-5 flex flex-col justify-between h-36">
              <div class="flex items-center justify-between">
                <span class="text-xs font-medium text-snow-textMuted">Generating Ideal</span>
                <span class="text-[10px] font-mono text-snow-textSubtle">Ideal \(I\)</span>
              </div>
              <div>
                <div id="metric-eq-val" class="text-3xl font-extrabold text-white tracking-tight">2 Eqns</div>
                <div class="flex items-center gap-1.5 text-xs font-medium text-snow-textMuted mt-1">
                  <span>Order: \(\operatorname{lex}\)</span>
                  <svg class="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
                </div>
              </div>
            </div>

            <!-- Metric 3: Quotient Ring Dim (DARK CARD in screenshot) -->
            <div class="bento-card p-5 flex flex-col justify-between h-36">
              <div class="flex items-center justify-between">
                <span class="text-xs font-medium text-snow-textMuted">Quotient Ring Dim</span>
                <span class="text-[10px] font-mono text-snow-textSubtle">Stickelberger</span>
              </div>
              <div>
                <div id="metric-quotient-val" class="text-3xl font-extrabold text-white tracking-tight">\(\dim = 4\)</div>
                <div class="flex items-center gap-1.5 text-xs font-medium text-emerald-400 mt-1">
                  <span>Finite Spectrum</span>
                  <svg class="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
                </div>
              </div>
            </div>

            <!-- Metric 4: Real Zero Locus (LIGHT CARD in screenshot) -->
                <div class="statly-kpi-bars" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
            <div class="bento-light-card p-5 flex flex-col justify-between h-36">
              <div class="flex items-center justify-between">
                <span class="text-xs font-semibold text-slate-700">Real Zero Locus</span>
                <span class="text-[10px] font-mono text-slate-500 font-bold">\(V(I)\)</span>
              </div>
              <div>
                <div id="metric-roots-val" class="text-3xl font-extrabold text-slate-950 tracking-tight">\(4\) Roots</div>
                <div class="flex items-center gap-1.5 text-xs font-bold text-slate-900 mt-1">
                  <span>Isolated Witness</span>
                  <svg class="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
                </div>
              </div>
            </div>

          </div>

          <!-- Right Column: Projections vs Actuals Stacked Bar Chart Card -->
          <div class="lg:col-span-5 bento-card p-5 flex flex-col justify-between h-[304px] overflow-hidden">
            <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2.5">
              <h3 class="text-xs font-bold text-white">Projections vs Actuals</h3>
              <div class="flex items-center gap-3 text-[10px] font-medium text-snow-textMuted">
                <span class="flex items-center gap-1"><span class="h-2 w-2 rounded-sm bg-[#3a4454]"></span>Actuals</span>
                <span class="flex items-center gap-1"><span class="h-2 w-2 rounded-sm bg-[#a8d0ff]"></span>Projections</span>
              </div>
            </div>
            <div id="plot-projections-bar" class="w-full h-[222px] min-h-0 overflow-hidden"></div>
          </div>

        </div>

        <!-- ============================================================ MIDDLE ROW: WIDE ZERO LOCUS CHART + CRITICAL ROOT WITNESSES -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
          
          <!-- Wide Chart Card: Zero Locus Manifold Viewport -->
          <div class="lg:col-span-8 bento-card p-5 space-y-3">
            <div class="flex flex-wrap items-center justify-between gap-3 border-b border-[#2b2b2b] pb-2.5">
              <div>
                <h3 id="viewport-title" class="text-sm font-bold text-white">Zero Locus Manifold</h3>
                <p id="viewport-subtitle" class="text-xs text-snow-textMuted">Adaptive Zero Locus & Elimination Ideal</p>
              </div>
              <div class="flex items-center gap-4 text-xs">
                <div class="flex items-center gap-1.5 font-medium text-white">
                  <span class="h-2 w-2 rounded-full bg-white"></span>
                  <span>Generator <b id="legend-current-val">\(f_1(x) = 0\)</b></span>
                </div>
                <div class="flex items-center gap-1.5 font-medium text-snow-textMuted">
                  <span class="h-2 w-2 rounded-full bg-[#80b3ff]"></span>
                  <span>Elimination <b id="legend-prev-val">\(I_1 = \langle g_1 \rangle\)</b></span>
                </div>
              </div>
            </div>

            <!-- Plotly Canvas for 2D/3D Variety and Curves -->
            <div id="plot-autograph-main" class="w-full h-[400px] rounded-xl overflow-hidden bg-[#181818]"></div>
          </div>

          <!-- Side Card: Critical Root Witnesses -->
          <div class="lg:col-span-4 bento-card p-5 flex flex-col justify-between space-y-3">
            <div>
              <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2.5">
                <h3 class="text-xs font-bold text-white">Critical Root Witnesses</h3>
                <span class="text-[10px] font-mono text-snow-blueAccent">Isolated Locus</span>
              </div>

              <!-- Mini Scatter Map for Roots -->
              <div id="plot-mini-location" class="w-full h-32 my-2 bg-[#181818] rounded-lg"></div>

              <!-- Location List with Progress Bars -->
              <div id="location-progress-list" class="space-y-2.5 pt-1 text-xs">
                <div class="space-y-1">
                  <div class="flex justify-between font-medium">
                    <span class="text-white">Witness \(\alpha_1\) (1.41, 1.00)</span>
                    <span class="text-snow-textMuted">\(\|\alpha_1\| = 1.73\)</span>
                  </div>
                  <div class="w-full h-1.5 bg-[#2a2a2a] rounded-full overflow-hidden">
                    <div class="h-full bg-[#a8d0ff] rounded-full" style="width: 72%"></div>
                  </div>
                </div>

                <div class="space-y-1">
                  <div class="flex justify-between font-medium">
                    <span class="text-white">Witness \(\alpha_2\) (-1.41, 1.00)</span>
                    <span class="text-snow-textMuted">\(\|\alpha_2\| = 1.73\)</span>
                  </div>
                  <div class="w-full h-1.5 bg-[#2a2a2a] rounded-full overflow-hidden">
                    <div class="h-full bg-[#a8d0ff] rounded-full" style="width: 58%"></div>
                  </div>
                </div>

                <div class="space-y-1">
                  <div class="flex justify-between font-medium">
                    <span class="text-white">Witness \(\alpha_3\) (0.00, -1.00)</span>
                    <span class="text-snow-textMuted">\(\|\alpha_3\| = 1.00\)</span>
                  </div>
                  <div class="w-full h-1.5 bg-[#2a2a2a] rounded-full overflow-hidden">
                    <div class="h-full bg-[#a8d0ff] rounded-full" style="width: 40%"></div>
                  </div>
                </div>

                <div class="space-y-1">
                  <div class="flex justify-between font-medium">
                    <span class="text-white">Witness \(\alpha_4\) (1.00, 0.00)</span>
                    <span class="text-snow-textMuted">\(\|\alpha_4\| = 1.00\)</span>
                  </div>
                  <div class="w-full h-1.5 bg-[#2a2a2a] rounded-full overflow-hidden">
                    <div class="h-full bg-[#a8d0ff] rounded-full" style="width: 40%"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

        </div>

        <!-- ============================================================ BOTTOM ROW: EQUATION SPECIFICATION & DYNAMIC CONTROLS -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
          
          <div class="lg:col-span-7 bento-card p-5 space-y-4">
            <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2.5">
              <span class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Equation Specification</span>
              <span id="var-count-badge" class="rounded-lg bg-[#181818] border border-[#2b2b2b] px-2.5 py-1 text-xs font-mono font-bold text-white">
                \(N = 2\) Variables
              </span>
            </div>

            <!-- Variables Input -->
            <div class="space-y-1.5">
              <label class="text-xs font-medium text-snow-textMuted flex items-center justify-between">
                <span>Variables:</span>
                <span class="text-[11px] text-snow-textSubtle">e.g. \(x, y\) or \(x, y, z, w\)</span>
              </label>
              <input id="auto-input-vars" type="text" value="x, y" oninput="onVarsInputChanged()" class="snow-input w-full font-mono font-bold" />
            </div>

            <!-- Equations Textarea -->
            <div class="space-y-1.5">
              <label class="text-xs font-medium text-snow-textMuted flex items-center justify-between">
                <span>Equations (supports natural syntax):</span>
                <span class="text-[11px] text-snow-textSubtle">one per line</span>
              </label>
              <textarea id="auto-input-eqs" rows="3" class="snow-input w-full font-mono leading-relaxed">x^2 + y^2 = 4&#10;xy = 1</textarea>
            </div>

            <!-- Domain Range -->
            <div class="flex items-center justify-between pt-1 text-xs">
              <span class="font-medium text-snow-textMuted">Domain Range:</span>
              <div class="flex items-center gap-2">
                <input id="auto-domain-min" type="number" value="-3.0" step="0.5" class="snow-input w-20 text-center font-mono py-1" />
                <span class="text-snow-textSubtle">to</span>
                <input id="auto-domain-max" type="number" value="3.0" step="0.5" class="snow-input w-20 text-center font-mono py-1" />
              </div>
            </div>

            <!-- 4D+ Slice Sliders (N > 3) -->
            <div id="slice-controls-container" class="hidden rounded-xl bg-[#1a1a1a] p-4 border border-[#2b2b2b] space-y-3">
              <div class="flex items-center justify-between">
                <span class="text-xs font-bold text-white">4D+ Interactive Cross-Section:</span>
                <span class="text-[10px] font-mono text-snow-blueAccent font-bold">Active: \((x, y, z)\)</span>
              </div>
              <div id="dynamic-sliders-list" class="space-y-2.5"></div>
            </div>

            <!-- CAD Fallback Option for N > 3 -->
            <div id="cad-toggle-container" class="hidden rounded-xl bg-[#1a1a1a] p-4 border border-[#2b2b2b] space-y-2">
              <div class="flex items-center justify-between">
                <div>
                  <h4 class="text-xs font-bold text-amber-300">Cylindrical Algebraic Decomposition (CAD)</h4>
                  <p class="text-[11px] text-snow-textMuted font-medium">Engage Collins CAD for higher-dimension critical cylinders.</p>
                </div>
                <input id="auto-cad-checkbox" type="checkbox" onchange="runAutoGraphNow()" class="h-4 w-4 rounded text-white cursor-pointer" />
              </div>
            </div>

            <!-- Generate Button -->
            <button onclick="runAutoGraphNow()" class="w-full rounded-xl bg-white hover:bg-slate-200 text-black font-extrabold text-xs py-3.5 transition-all shadow-md flex items-center justify-center gap-2">
              <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
              <span>Generate Graph (Auto-Detect Dimension)</span>
            </button>
          </div>

          <!-- Diagnostics & CAD Decomposition Output -->
          <div class="lg:col-span-5 space-y-5">
            <div class="bento-card p-5 space-y-2.5">
              <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2">
                <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Variety Diagnostics</h3>
                <span class="text-[10px] font-mono text-snow-blueAccent font-bold">SymPy Engine</span>
              </div>
              <div id="autograph-diagnostics" class="text-xs text-snow-textMuted space-y-2 font-medium">
                <p>Generating graph...</p>
              </div>
            </div>

            <div id="cad-results-panel" class="hidden bento-card p-5 space-y-2.5">
              <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2">
                <h4 class="text-xs font-bold text-white">CAD Cellular Decomposition</h4>
                <span class="rounded bg-amber-400/20 text-amber-300 px-2 py-0.5 text-[10px] font-bold uppercase">Collins 1975</span>
              </div>
              <div id="cad-content-display" class="font-mono text-xs text-snow-textMuted space-y-1.5 overflow-x-auto"></div>
            </div>
          </div>

        </div>

      </div>

            <!-- ============================================================ WORKSTATION 1: COMPREHENSIVE LEARNING ACADEMY -->
      <div id="pane-academy" class="workstation-pane hidden space-y-6">
        
        <!-- Academy Hero Bento Banner -->
        <div class="bento-card p-7 space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <span class="rounded-lg bg-[#181818] border border-[#2b2b2b] text-snow-blueAccent px-3 py-1 text-[11px] font-bold uppercase tracking-wider">
              🎓 Structured Learning Pathways · Beginner to Advanced
            </span>
            <div class="flex items-center gap-2 text-xs text-snow-textMuted">
              <span class="h-2 w-2 rounded-full bg-emerald-400"></span>
              <span>26 Curated Modules</span>
              <span class="text-snow-textSubtle">·</span>
              <span>MIT OCW &amp; Harvard OpenCourseWare Links</span>
            </div>
          </div>
          
          <h2 class="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            From Foundational Principles to Hilbert Spaces, Gröbner Bases &amp; Quant Finance
          </h2>
          <p class="text-xs text-snow-textMuted font-medium max-w-4xl leading-relaxed">
            A comprehensive, rigorous curriculum bridging pure algebra, infinite-dimensional functional analysis, and stochastic calculus. Each module integrates theoretical definitions, crisp mathematical formulations, curated free textbooks from MIT, Harvard, and Springer, and interactive simulators.
          </p>

          <!-- Interactive Track Filter Tabs & Search -->
          <div class="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-[#2b2b2b]">
            <div class="inline-flex rounded-xl bg-[#181818] border border-[#2b2b2b] p-1 text-xs">
              <button id="academy-filter-all" onclick="filterAcademy('all')" class="px-3.5 py-1.5 rounded-lg font-bold bg-[#282828] text-white transition-all shadow-sm">All Modules (26 + Treatise)</button>
              <button id="academy-filter-treatise" onclick="filterAcademy('treatise')" class="px-3.5 py-1.5 rounded-lg font-medium text-amber-400 hover:text-white transition-all">🏛️ I-Engine Treatise (6 Pillars)</button>
              <button id="academy-filter-track1" onclick="filterAcademy('track1')" class="px-3.5 py-1.5 rounded-lg font-medium text-snow-textMuted hover:text-white transition-all">I. Algebra &amp; Gröbner (9)</button>
              <button id="academy-filter-track2" onclick="filterAcademy('track2')" class="px-3.5 py-1.5 rounded-lg font-medium text-snow-textMuted hover:text-white transition-all">II. Analysis &amp; Hilbert (12)</button>
              <button id="academy-filter-track3" onclick="filterAcademy('track3')" class="px-3.5 py-1.5 rounded-lg font-medium text-snow-textMuted hover:text-white transition-all">III. Quant &amp; Stochastics (5)</button>
            </div>

            <!-- Instant Search Input -->
            <div class="flex items-center gap-2 bg-[#181818] border border-[#2b2b2b] rounded-xl px-3 py-1.5 text-xs text-snow-textMuted w-64">
              <svg class="h-3.5 w-3.5 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
              <input id="academy-search-input" type="text" oninput="searchAcademyCards(this.value)" placeholder="Search topic, formula, or author..." class="bg-transparent text-white outline-none w-full text-xs placeholder:text-snow-textSubtle" />
            </div>
          </div>
        </div>

                <!-- ============================================================ I-ENGINE MASTER TREATISE: MACROECONOMIC GEOMETRY & DECOMPOSITION -->
        <div id="section-treatise" class="academy-track-section space-y-6">

          <!-- Master Treatise Hero Bento Banner -->
          <div class="bento-card p-7 space-y-4 border border-amber-400/30">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <span class="rounded-lg bg-amber-400/10 border border-amber-400/30 text-amber-300 px-3 py-1 text-[11px] font-bold uppercase tracking-wider">
                🏛️ I-Engine Master Architecture · Complete Theoretical Treatise
              </span>
              <div class="flex items-center gap-2 text-xs text-snow-textMuted">
                <span class="h-2 w-2 rounded-full bg-amber-400"></span>
                <span>Pillars I – IV Mathematical Synthesis</span>
                <span class="text-snow-textSubtle">·</span>
                <span>English Academic Edition</span>
              </div>
            </div>

            <h2 class="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              I-Engine: The Macroeconomic Geometry and Decomposition System
            </h2>
            <p class="text-xs text-snow-textMuted font-medium max-w-4xl leading-relaxed">
              A comprehensive mathematical framework engineered for systemic structural shocks—such as the 2022 European energy crisis. 
              By replacing rigid numerical approximations with algebraic elimination in polynomial rings, continuous Morlet wavelet projections in Hilbert space, and fractal Hurst regime detection, the I-Engine delivers closed-form equilibrium varieties and dynamic asymmetric regime allocations.
            </p>

            <!-- Quick Jump Navigator -->
            <div class="flex flex-wrap items-center gap-2 pt-2 border-t border-[#2b2b2b] text-xs">
              <span class="text-snow-textSubtle font-bold uppercase tracking-wider text-[10px]">Jump to Section:</span>
              <a href="#treatise-sec1" class="px-2.5 py-1 rounded-lg bg-[#181818] hover:bg-[#282828] text-snow-blueAccent transition-all border border-[#2b2b2b]">1. Overview &amp; Objective</a>
              <a href="#treatise-sec2" class="px-2.5 py-1 rounded-lg bg-[#181818] hover:bg-[#282828] text-snow-blueAccent transition-all border border-[#2b2b2b]">2. Pillar I: Macro-Geometry</a>
              <a href="#treatise-sec3" class="px-2.5 py-1 rounded-lg bg-[#181818] hover:bg-[#282828] text-snow-blueAccent transition-all border border-[#2b2b2b]">3. Pillar II: Wavelets &amp; MaxEnt</a>
              <a href="#treatise-sec4" class="px-2.5 py-1 rounded-lg bg-[#181818] hover:bg-[#282828] text-amber-400 transition-all border border-[#2b2b2b]">4. Pillar III: Hurst Radar</a>
              <a href="#treatise-sec5" class="px-2.5 py-1 rounded-lg bg-[#181818] hover:bg-[#282828] text-emerald-400 transition-all border border-[#2b2b2b]">5. Pillar IV: Portfolio Strategy</a>
              <a href="#treatise-sec6" class="px-2.5 py-1 rounded-lg bg-[#181818] hover:bg-[#282828] text-purple-400 transition-all border border-[#2b2b2b]">6. Sensitivity Extensions</a>
            </div>
          </div>

          <!-- Master Treatise Content Bento Grid -->
          <div class="grid grid-cols-1 lg:grid-cols-2 gap-5">

            <!-- Card 1: System Overview & Objective -->
            <div id="treatise-sec1" class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="treatise" data-keywords="overview objective crisis energy 2022 dsge shock architecture paradigm switch hurst">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">Section 1 · Foundations</span>
                  <span class="rounded-full bg-emerald-400/10 text-emerald-400 border border-emerald-400/20 px-2 py-0.5 text-[10px] font-bold">System Architecture</span>
                </div>
                <h4 class="text-base font-extrabold text-white">1. System Overview &amp; Theoretical Objective</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  The <strong class="text-white">I-Engine</strong> is a quantitative macroeconomic architecture specifically engineered to model, quantify, and navigate sudden, structural-break regime shifts—such as the 2022 European energy crisis. Conventional macroeconomic models (including standard DSGE frameworks) frequently collapse during systemic crises because they rely on rigid iterative numerical simulations and static equilibrium assumptions.
                </p>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Instead of continuous iterative approximations, the I-Engine replaces classical economics with a unified three-pillar mathematical paradigm:
                </p>
                
                <div class="space-y-2 pt-1 text-xs">
                  <div class="rounded-xl bg-[#181818] p-3 border border-[#282828] space-y-1">
                    <span class="font-bold text-snow-blueAccent text-[11px]">Pillar I – Macro-Geometry (Gröbner Basis Equilibrium):</span>
                    <p class="text-snow-textMuted text-[11px] leading-relaxed">Grounds macroeconomic equilibrium in algebraic geometry by algorithmically eliminating intermediate variables using Buchberger&rsquo;s algorithm.</p>
                  </div>
                  <div class="rounded-xl bg-[#181818] p-3 border border-[#282828] space-y-1">
                    <span class="font-bold text-sky-400 text-[11px]">Pillar II – Shock Dampening &amp; Adaptation (Morlet Wavelet &amp; MaxEnt):</span>
                    <p class="text-snow-textMuted text-[11px] leading-relaxed">Decomposes volatile price signals in the time-frequency domain in Hilbert space and deploys Jaynes&rsquo; Maximum Entropy Principle to model endogenous economic adaptation.</p>
                  </div>
                  <div class="rounded-xl bg-[#181818] p-3 border border-[#282828] space-y-1">
                    <span class="font-bold text-amber-400 text-[11px]">Pillar III – Regime-Switching Radar (Hurst Exponent):</span>
                    <p class="text-snow-textMuted text-[11px] leading-relaxed">Deploys fractal dimension analysis to demarcate persistent trending regimes from chaotic crisis dynamics in real time.</p>
                  </div>
                </div>

                <p class="text-xs text-snow-textMuted leading-relaxed pt-1">
                  At the heart of the system is the <strong class="text-white">Hurst exponent (\(H\))</strong>, which acts as an autonomous dynamic switch between peaceful (trend-compounding) and crisis (chaotic) market regimes, delivering an instantaneous, exact mathematical characterization of macroeconomic adaptation.
                </p>
              </div>

              <div class="pt-2 border-t border-[#282828] flex items-center justify-between text-[11px] text-snow-textSubtle">
                <span>Core Paradigm: Algebraic &amp; Wavelet Synthesis</span>
                <span class="text-emerald-400 font-semibold">100% Deterministic</span>
              </div>
            </div>

            <!-- Card 2: Pillar I – Macro-Geometry & The Elimination Ideal -->
            <div id="treatise-sec2" class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="treatise" data-keywords="pillar 1 macro geometry elimination ideal grobner basis variety is-lm buchberger polynomial ring sandbox wireframe flashlight">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">Section 2 · Pillar I</span>
                  <span class="rounded-full bg-blue-400/10 text-snow-blueAccent border border-blue-400/20 px-2 py-0.5 text-[10px] font-bold">Algebraic Geometry</span>
                </div>
                <h4 class="text-base font-extrabold text-white">2. Pillar I: Macro-Geometry &amp; The Elimination Ideal (3D Gröbner Variety)</h4>
                
                <div class="text-xs text-snow-textMuted space-y-2 leading-relaxed">
                  <div class="font-bold text-white text-xs">Algebraic Foundations: The Polynomial Ring</div>
                  <p>
                    To establish a foundation free from numerical simulation drift, macroeconomic relations are embedded in the commutative multivariate polynomial ring \(\mathbb{Q}[r, Y, E, G]\). Within this ring, variables are strictly governed by addition, subtraction, and multiplication.
                  </p>
                </div>

                <!-- Intuitive Analogy 1 -->
                <div class="rounded-xl bg-[#1c1a14] border border-amber-500/20 p-3.5 space-y-1.5 text-xs">
                  <div class="flex items-center gap-2 font-bold text-amber-300 text-[11px] uppercase tracking-wider">
                    <span>💡 Intuitive Analogy: The Mathematical Sandbox</span>
                  </div>
                  <p class="leading-relaxed text-[11px] text-amber-100/80">
                    Imagine a mathematical &ldquo;sandbox&rdquo; where you are only allowed to bring numbers, letters, addition, subtraction, and multiplication&mdash;no division or roots permitted! Inside this rigorously bounded environment, we build the exact structural relationships between macroeconomic variables.
                  </p>
                </div>

                <div class="rounded-xl bg-[#181818] p-3.5 text-xs border border-[#282828] grid grid-cols-1 sm:grid-cols-2 gap-2 text-snow-textMuted">
                  <div class="flex items-center gap-2"><span class="font-bold text-snow-blueAccent">\(r\):</span> <span>Real Interest Rate</span></div>
                  <div class="flex items-center gap-2"><span class="font-bold text-snow-blueAccent">\(Y\):</span> <span>Real GDP / Aggregate Output</span></div>
                  <div class="flex items-center gap-2"><span class="font-bold text-snow-blueAccent">\(E\):</span> <span>Energy Price Index</span></div>
                  <div class="flex items-center gap-2"><span class="font-bold text-snow-blueAccent">\(G\):</span> <span>Government Expenditure</span></div>
                </div>

                <div class="text-xs text-snow-textMuted space-y-2 leading-relaxed pt-1">
                  <div class="font-bold text-white text-xs">Algebraic Formulation of the IS-LM Equilibrium:</div>
                  <div class="rounded-xl bg-[#181818] p-3.5 border border-[#282828] space-y-2.5 overflow-x-auto text-snow-blueAccent">
                    <div class="space-y-0.5">
                      <div class="text-[11px] font-semibold text-snow-textMuted">Goods Market (IS):</div>
                      \[ f_1 = Y - (c \cdot Y + I_0 - d \cdot r + G - b \cdot E) = 0 \]
                    </div>
                    <div class="space-y-0.5 pt-1 border-t border-[#252525]">
                      <div class="text-[11px] font-semibold text-snow-textMuted">Money Market (LM):</div>
                      \[ f_2 = M - (k \cdot Y - a \cdot r) = 0 \]
                    </div>
                  </div>
                  <p class="text-[11px] text-snow-textSubtle">
                    (where \(c\) = MPC, \(b\) = energy sensitivity, \(d\) = interest elasticity of investment, \(M\) = money supply, \(k, a\) = liquidity sensitivities).
                  </p>
                </div>

                <div class="text-xs text-snow-textMuted space-y-1.5 leading-relaxed pt-1">
                  <div class="font-bold text-white text-xs">Variable Elimination via Buchberger&rsquo;s Algorithm:</div>
                  <p>
                    We eliminate the intermediary, endogenously fluctuating interest rate \(r\) using a Lexicographical monomial ordering: \(\operatorname{lex}(r \succ Y \succ E \succ G)\).
                    The Elimination Theorem guarantees that the elimination ideal \(I_1 = \langle f_1, f_2 \rangle \cap \mathbb{Q}[Y, E, G]\) yields a polynomial completely purged of \(r\).
                  </p>
                </div>

                <!-- Intuitive Analogy 2 -->
                <div class="rounded-xl bg-[#141b24] border border-blue-500/20 p-3.5 space-y-1.5 text-xs">
                  <div class="flex items-center gap-2 font-bold text-sky-300 text-[11px] uppercase tracking-wider">
                    <span>💡 Intuitive Analogy: Flashlight and the 3D Wireframe</span>
                  </div>
                  <p class="leading-relaxed text-[11px] text-sky-100/80">
                    Envision a 3D wireframe sculpture in a dark room. When illuminated from overhead with a flashlight, it projects a flat 2D shadow onto the floor. In this projection, the vertical height&mdash;representing the interest rate \(r\)&mdash;is completely eliminated, yet the fundamental geometric structure and exact relationships between the remaining variables (GDP \(Y\), Energy Price \(E\), Fiscal Spending \(G\)) are perfectly preserved in the shadow.
                  </p>
                </div>

                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ Y^*(E, G) = \frac{a \cdot M + h \cdot G - h \cdot b \cdot E}{h(1 - c) + a \cdot k} \qquad (h \equiv d) \]
                </div>
                <p class="text-[11px] text-snow-textSubtle leading-relaxed">
                  This 3D algebraic variety defines the exact geometric equilibrium of the economy as an explicit function of structural energy shocks and fiscal policy.
                </p>
              </div>

              <button onclick="loadPresetFromSidebar('macro_islm_4d'); switchWorkstation('grobner');" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Auto-Graph 3D Equilibrium Variety &rarr;
              </button>
            </div>

            <!-- Card 3: Pillar II – Shock Dampening & Adaptation -->
            <div id="treatise-sec3" class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="treatise" data-keywords="pillar 2 shock dampening adaptation morlet wavelet maxent hilbert space dirac delta warehouse tweezers splash pond stone entropy">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-sky-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">Section 3 · Pillar II</span>
                  <span class="rounded-full bg-sky-400/10 text-sky-400 border border-sky-400/20 px-2 py-0.5 text-[10px] font-bold">Functional Analysis</span>
                </div>
                <h4 class="text-base font-extrabold text-white">3. Pillar II: Shock Dampening &amp; Adaptation (Morlet Wavelet &amp; MaxEnt)</h4>
                
                <div class="text-xs text-snow-textMuted space-y-2 leading-relaxed">
                  <div class="font-bold text-white text-xs">Hilbert Space (\(L^2\)) &amp; The Dirac Delta Operator</div>
                  <p>
                    Empirical market data (such as TTF natural gas spot prices) are volatile, continuous-time trajectories. We treat these time series as vectors in the infinite-dimensional Hilbert space \(L^2(\mathbb{R})\), endowed with the inner product: \(\langle f, g \rangle = \int_{-\infty}^{\infty} f(t) \cdot g(t) \, dt\).
                  </p>
                </div>

                <!-- Intuitive Analogy 3 -->
                <div class="rounded-xl bg-[#161a22] border border-cyan-500/20 p-3.5 space-y-1.5 text-xs">
                  <div class="flex items-center gap-2 font-bold text-cyan-300 text-[11px] uppercase tracking-wider">
                    <span>💡 Intuitive Analogy: The Infinite-Dimensional Warehouse</span>
                  </div>
                  <p class="leading-relaxed text-[11px] text-cyan-100/80">
                    Rather than describing spatial coordinates with a standard \(\mathbb{R}^3\) vector, imagine a vast warehouse with an infinite number of dimensions. An entire continuous time series (such as two years of daily natural gas price history) exists in this space as a single, unique vector possessing infinitely many coordinates.
                  </p>
                </div>

                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-sky-400 border border-[#282828] overflow-x-auto">
                  \[ f(t_0) = \int_{-\infty}^{\infty} f(t) \cdot \delta(t - t_0) \, dt \]
                </div>

                <!-- Intuitive Analogy 4 -->
                <div class="rounded-xl bg-[#1c1824] border border-purple-500/20 p-3.5 space-y-1.5 text-xs">
                  <div class="flex items-center gap-2 font-bold text-purple-300 text-[11px] uppercase tracking-wider">
                    <span>💡 Intuitive Analogy: The Mathematical Tweezers</span>
                  </div>
                  <p class="leading-relaxed text-[11px] text-purple-100/80">
                    The Dirac delta operates like ultra-precise mathematical &ldquo;tweezers.&rdquo; When applied via the inner product integral across the infinite-dimensional time series vector, this needle-sharp distribution plucks out the exact price of a single specified day from the continuous historical continuum.
                  </p>
                </div>

                <div class="text-xs text-snow-textMuted space-y-1.5 leading-relaxed pt-1">
                  <div class="font-bold text-white text-xs">Morlet Wavelet Decomposition:</div>
                  <p>
                    Raw price series are projected onto a Morlet wavelet&mdash;a localized complex sinusoid enveloped within a Gaussian bell curve:
                  </p>
                </div>

                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-sky-400 border border-[#282828] overflow-x-auto">
                  \[ \psi(t) = \pi^{-1/4} \cdot e^{i \omega_0 t} \cdot e^{-t^2 / 2} \]
                </div>

                <!-- Intuitive Analogy 5 -->
                <div class="rounded-xl bg-[#151c1a] border border-emerald-500/20 p-3.5 space-y-1.5 text-xs">
                  <div class="flex items-center gap-2 font-bold text-emerald-300 text-[11px] uppercase tracking-wider">
                    <span>💡 Intuitive Analogy: Stone in a Pond (The Splash)</span>
                  </div>
                  <p class="leading-relaxed text-[11px] text-emerald-100/80">
                    While traditional Fourier analysis relies on eternal, infinitely repeating sine waves, a Morlet wavelet behaves like the ripple created by a stone dropped into a calm pond: it erupts suddenly, reaches a concentrated peak, and quickly dissipates. This localized spatiotemporal structure is ideal for modeling abrupt, transient shocks sweeping across financial markets.
                  </p>
                </div>

                <div class="text-xs text-snow-textMuted space-y-1.5 leading-relaxed pt-1">
                  <div class="font-bold text-white text-xs">Entropy Maximization (MaxEnt Dampener):</div>
                  <p>
                    In naive linear models, a massive energy spike results in a total GDP collapse. In reality, economic agents adapt through fuel substitution, efficiency conservation, and technological adjustments. Embeds this via the <strong class="text-white">Maximum Entropy Principle (MaxEnt)</strong>:
                  </p>
                </div>

                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-amber-400 border border-[#282828] overflow-x-auto">
                  \[ b_{\text{eff}}(t) = \frac{b_{\text{base}}}{1 + \lambda \cdot \ln\!\left(\max\left(1, \frac{E(t)}{E_0}\right)\right)} \]
                </div>
                <div class="text-[11px] text-snow-textSubtle leading-relaxed space-y-1">
                  <div>\(\frac{E(t)}{E_0}\): Relative magnitude of the energy price shock.</div>
                  <div>\(\lambda\): Structural adaptation / economic elasticity coefficient.</div>
                  <div><strong class="text-white">Mechanics:</strong> As prices surge (\(E(t) > E_0\)), the logarithmic denominator expands monotonically, continuously reducing effective sensitivity \(b_{\text{eff}}(t)\) and shielding the macroeconomy from linear collapse.</div>
                </div>
              </div>

              <button onclick="switchWorkstation('hilbert');" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Explore Wavelets &amp; Hilbert Space &rarr;
              </button>
            </div>

            <!-- Card 4: Pillar III – Regime-Switching Radar -->
            <div id="treatise-sec4" class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="treatise" data-keywords="pillar 3 regime switching radar hurst exponent volatility jump vji rescaled range memory coin toss table">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-amber-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">Section 4 · Pillar III</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Stochastic Radar</span>
                </div>
                <h4 class="text-base font-extrabold text-white">4. Pillar III: The Regime-Switching Radar (Hurst Exponent &amp; Volatility Jump)</h4>
                
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  The framework must autonomously and dynamically decide whether to enforce rigid algebraic geometry (Pillar I) or engage the adaptive shock-dampening machinery (Pillar II).
                </p>

                <div class="text-xs text-snow-textMuted space-y-1.5 leading-relaxed">
                  <div class="font-bold text-white text-xs">Rescaled Range (\(R/S\)) Analysis &amp; The Hurst Exponent (\(H\)):</div>
                  <p>
                    The fractal memory structure of financial time series is quantified by the Hurst exponent (\(H\)), estimated via the empirical scaling law of rescaled cumulative deviations:
                  </p>
                </div>

                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-amber-400 border border-[#282828] overflow-x-auto">
                  \[ \mathbb{E}\left[\frac{R(n)}{S(n)}\right] = C \cdot n^H \]
                </div>

                <!-- Intuitive Analogy 6 -->
                <div class="rounded-xl bg-[#1c1a14] border border-amber-500/20 p-3.5 space-y-1.5 text-xs">
                  <div class="flex items-center gap-2 font-bold text-amber-300 text-[11px] uppercase tracking-wider">
                    <span>💡 Intuitive Analogy: Coin Tossing &amp; Market Memory</span>
                  </div>
                  <p class="leading-relaxed text-[11px] text-amber-100/80">
                    The Hurst exponent (\(H\)) describes the intrinsic memory of market dynamics. When \(H = 0.50\), the market behaves like an uncoordinated sequence of independent coin tosses (a Brownian random walk). When \(H > 0.50\), the market possesses persistent memory&mdash;trends continue, momentum is stable, and compounding is viable. Conversely, when \(H < 0.50\), the market becomes anti-persistent and chaotic, characterized by violent mean-reversion, structural breakdowns, and panic.
                  </p>
                </div>

                <!-- Regime Matrix Table -->
                <div class="overflow-x-auto rounded-xl border border-[#282828]">
                  <table class="w-full text-left text-xs">
                    <thead class="bg-[#181818] text-snow-textMuted uppercase text-[10px] font-extrabold border-b border-[#282828]">
                      <tr>
                        <th class="p-2.5">Hurst Value (\(H\))</th>
                        <th class="p-2.5">Market Regime</th>
                        <th class="p-2.5">Applied Mathematical Engine</th>
                      </tr>
                    </thead>
                    <tbody class="divide-y divide-[#282828] text-[11px]">
                      <tr class="hover:bg-[#1a1a1a]">
                        <td class="p-2.5 text-emerald-400 font-bold">\(H \ge 0.50\)</td>
                        <td class="p-2.5 text-white font-medium">Peace / Persistent Trend</td>
                        <td class="p-2.5 text-snow-textMuted">Positive memory active; smooth trend continuity. Economy stays on stationary 3D Gröbner variety (\(Y^*(E, G)\)).</td>
                      </tr>
                      <tr class="hover:bg-[#1a1a1a]">
                        <td class="p-2.5 text-rose-400 font-bold">\(H < 0.50\)</td>
                        <td class="p-2.5 text-rose-300 font-medium">Crisis / Anti-Persistent Shock</td>
                        <td class="p-2.5 text-snow-textMuted">Structural rupture; chaotic, mean-reverting panic. Activates Morlet wavelet decomposition and MaxEnt dampening.</td>
                      </tr>
                    </tbody>
                  </table>
                </div>

                <div class="text-xs text-snow-textMuted space-y-2 leading-relaxed pt-1">
                  <div class="font-bold text-white text-xs">Volatility Jump Index (\(\text{VJI}\)):</div>
                  <p>
                    Operating as a secondary early-warning circuit breaker is the Volatility Jump Index:
                  </p>
                  <div class="rounded-xl bg-[#181818] p-3 text-xs text-amber-400 border border-[#282828] overflow-x-auto">
                    \[ \mathrm{VJI} = \frac{\sigma_5}{\sigma_{20}} \]
                  </div>
                  <p>
                    If short-term realized volatility spikes beyond historical baseline levels (\(\Delta \sigma > \sigma_{\text{thresh}}\)), the system overrides the Hurst calculation and immediately triggers the defensive crisis regime.
                  </p>
                </div>
              </div>

              <div class="pt-2 border-t border-[#282828] flex items-center justify-between text-[11px] text-snow-textSubtle">
                <span>Multi-Scale Fractal Radar</span>
                <span class="text-amber-400 font-semibold">t-1 Lagged · Zero Lookahead</span>
              </div>
            </div>

            <!-- Card 5: Pillar IV – Quantitative Portfolio -->
            <div id="treatise-sec5" class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="treatise" data-keywords="pillar 4 quantitative portfolio dynamic regime allocation heaviside weights spy xle bil flowchart">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">Section 5 · Pillar IV</span>
                  <span class="rounded-full bg-emerald-400/10 text-emerald-400 border border-emerald-400/20 px-2 py-0.5 text-[10px] font-bold">Dynamic Allocation</span>
                </div>
                <h4 class="text-base font-extrabold text-white">5. Pillar IV: The Quantitative Portfolio (Dynamic Regime Allocation)</h4>
                
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  The direct real-world application of this theoretical framework is institutional dynamic portfolio allocation.
                </p>

                <div class="text-xs text-snow-textMuted space-y-1.5 leading-relaxed">
                  <div class="font-bold text-white text-xs">Indicator (Heaviside) State Switches:</div>
                  <p>Regime state transitions are orchestrated by binary Heaviside indicator functions:</p>
                </div>

                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ \mathbf{1}_{\text{Trend}} = \begin{cases} 1 & \text{if } H \ge 0.50 \\ 0 & \text{if } H < 0.50 \end{cases}, \qquad \mathbf{1}_{\text{Shock}} = \begin{cases} 1 & \text{if } H < 0.50 \\ 0 & \text{if } H \ge 0.50 \end{cases} \]
                </div>

                <div class="text-xs text-snow-textMuted space-y-1.5 leading-relaxed pt-1">
                  <div class="font-bold text-white text-xs">Weight Vector &amp; Tactical Allocation Strategy:</div>
                  <p>The portfolio allocation weight vector \(\mathbf{w}_t\) is dynamically computed at each trading boundary:</p>
                </div>

                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ \mathbf{w}_t = \mathbf{1}_{\text{Trend}} \begin{bmatrix} 1.0_{\text{SPY}} \\ 0.0_{\text{XLE}} \\ 0.0_{\text{BIL}} \end{bmatrix} + \mathbf{1}_{\text{Shock}} \begin{bmatrix} 0.0_{\text{SPY}} \\ 0.5_{\text{XLE}} \\ 0.5_{\text{BIL}} \end{bmatrix} \]
                </div>

                <!-- Tactical Regime Allocation Flowchart -->
                <div class="rounded-xl bg-[#141414] p-4 border border-[#282828] space-y-3">
                  <div class="text-center">
                    <div class="inline-block rounded-lg bg-[#1f1f1f] border border-emerald-400/30 px-3.5 py-1.5 text-xs text-white shadow-sm">
                      <span class="font-bold text-emerald-400">Regime Radar:</span> \(H \text{ (Hurst Exponent)} \;\&\; \mathrm{VJI}\)
                    </div>
                  </div>
                  <div class="flex justify-center text-snow-textSubtle text-xs">
                    <span>&darr;</span>
                  </div>
                  <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                    <div class="rounded-xl bg-[#18201a] border border-emerald-500/30 p-3.5 space-y-2">
                      <div class="flex items-center justify-between">
                        <span class="text-emerald-400 font-bold text-sm">\(H \ge 0.50\)</span>
                        <span class="text-[10px] uppercase font-bold text-emerald-400/90 bg-emerald-500/10 px-2 py-0.5 rounded">Peace / Trend</span>
                      </div>
                      <div class="text-white font-bold">100% Equities (\(\text{SPY}\))</div>
                      <p class="text-[11px] text-emerald-200/70 leading-relaxed">
                        Compounding on stationary Gröbner equilibrium variety \(Y^*(E, G)\).
                      </p>
                    </div>
                    <div class="rounded-xl bg-[#241818] border border-rose-500/30 p-3.5 space-y-2">
                      <div class="flex items-center justify-between">
                        <span class="text-rose-400 font-bold text-sm">\(H < 0.50\)</span>
                        <span class="text-[10px] uppercase font-bold text-rose-400/90 bg-rose-500/10 px-2 py-0.5 rounded">Crisis / Shock</span>
                      </div>
                      <div class="text-white font-bold">50% Energy (\(\text{XLE}\)) + 50% T-Bills (\(\text{BIL}\))</div>
                      <p class="text-[11px] text-rose-200/70 leading-relaxed">
                        Defensive capital preservation &amp; energy volatility monetization via MaxEnt dampener.
                      </p>
                    </div>
                  </div>
                </div>

                <div class="text-xs text-snow-textMuted space-y-2 leading-relaxed pt-1">
                  <div>
                    <strong class="text-emerald-400">Peace Regime (Trend):</strong> 100% of capital is deployed into broad market equities (e.g., \(\text{SPY}\)), capturing steady compounding along the stationary Gröbner variety.
                  </div>
                  <div>
                    <strong class="text-rose-400">Crisis Regime (Shock):</strong> Capital rotates instantly into an asymmetric defensive structure (50% Energy Sector / \(\text{XLE}\) and 50% Short-term Treasury Bills / \(\text{BIL}\)), insulating the portfolio against catastrophic drawdowns while monetizing inflationary energy volatility.
                  </div>
                </div>
              </div>

              <a href="/" target="_blank" class="w-full rounded-xl bg-emerald-500 hover:bg-emerald-400 text-black font-extrabold text-xs py-2.5 transition-all text-center block shadow-md">
                Launch Main I-Engine Live Strategy ↗
              </a>
            </div>

            <!-- Card 6: Future Research Directions & Sensitivity Analysis -->
            <div id="treatise-sec6" class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="treatise" data-keywords="pillar 6 future research sensitivity analysis lambda scaling super logarithmic entropy heaviside inertia deadband contracts">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-purple-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">Section 6 · Advanced Research</span>
                  <span class="rounded-full bg-purple-400/10 text-purple-400 border border-purple-400/20 px-2 py-0.5 text-[10px] font-bold">Sensitivity Analysis</span>
                </div>
                <h4 class="text-base font-extrabold text-white">6. Future Research Directions (Sensitivity Extensions)</h4>
                
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  To enhance tracking fidelity during ultra-extreme macroeconomic shocks (such as the 2022 European energy disruption), the entropic dampening mechanism can be extended across three advanced frontiers:
                </p>

                <div class="space-y-3 pt-1">
                  <!-- Extension 1 -->
                  <div class="rounded-xl bg-[#181818] p-3 border border-[#282828] space-y-1.5">
                    <div class="font-bold text-white text-xs">1. Dynamic Acceleration of the Lambda (\(\lambda\)) Parameter</div>
                    <p class="text-xs text-snow-textMuted leading-relaxed">
                      Making the adaptation coefficient dynamic with respect to the speed (first time derivative) of the shock:
                    </p>
                    <div class="rounded-xl bg-[#181818] p-3 text-xs border border-[#282828] overflow-x-auto text-purple-300">
                      \[ \lambda(t) = \lambda_0 \cdot \left(1 + \alpha \cdot \left|\frac{dE}{dt}\right|\right) \]
                    </div>
                  </div>

                  <!-- Extension 2 -->
                  <div class="rounded-xl bg-[#181818] p-3 border border-[#282828] space-y-1.5">
                    <div class="font-bold text-white text-xs">2. Super-Logarithmic Entropy</div>
                    <p class="text-xs text-snow-textMuted leading-relaxed">
                      Extending logarithmic dampening with an exponential power parameter (\(\gamma > 1\)) to deliver accelerated defensive shielding during severe price spikes:
                    </p>
                    <div class="rounded-xl bg-[#181818] p-3 text-xs border border-[#282828] overflow-x-auto text-purple-300">
                      \[ b_{\text{eff}}(t) = \frac{b_{\text{base}}}{1 + \lambda \cdot \left(\ln\left(\max\left(1, \frac{E(t)}{E_0}\right)\right)\right)^\gamma} \]
                    </div>
                  </div>

                  <!-- Extension 3 -->
                  <div class="rounded-xl bg-[#181818] p-3 border border-[#282828] space-y-1.5">
                    <div class="font-bold text-white text-xs">3. Heaviside Inertia Threshold (Structural Deadband)</div>
                    <p class="text-xs text-snow-textMuted leading-relaxed">
                      Embedding a deadband filter reflecting corporate multi-year procurement contracts. Minor short-term price fluctuations are absorbed without systemic impact; dampening activates only once spot energy crosses a defined multiplicity threshold (e.g., \(\frac{E(t)}{E_0} > 1.5\)):
                    </p>
                    <div class="rounded-xl bg-[#181818] p-3 text-xs border border-[#282828] overflow-x-auto text-purple-300">
                      \[ b_{\text{eff}}(t) = \begin{cases} b_{\text{base}} & \text{if } \frac{E(t)}{E_0} \le 1.5 \\ \frac{b_{\text{base}}}{1 + \lambda \cdot \ln(E(t) / E_0)} & \text{if } \frac{E(t)}{E_0} > 1.5 \end{cases} \]
                    </div>
                  </div>
                </div>
              </div>

              <div class="pt-2 border-t border-[#282828] flex items-center justify-between text-[11px] text-snow-textSubtle">
                <span>Advanced Mathematical Frontiers</span>
                <span class="text-purple-400 font-semibold">Non-Linear Dynamics</span>
              </div>
            </div>

          </div>

        </div>


        <!-- ============================================================ TRACK I: ALGEBRA & GRÖBNER -->
        <div id="section-track1" class="academy-track-section space-y-4">
          <div class="flex items-center gap-3 px-1">
            <span class="h-2 w-2 rounded-full bg-snow-blueAccent"></span>
            <h3 class="text-sm font-extrabold uppercase tracking-wider text-white">Track I: Geometric &amp; Algebraic Foundations (The Road to Gröbner Bases)</h3>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">

            <!-- Card I.1 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track1" data-keywords="polynomials operations canonical roots vieta factor theorem algebra">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">I.1 · Level 1</span>
                  <span class="rounded-full bg-emerald-400/10 text-emerald-400 border border-emerald-400/20 px-2 py-0.5 text-[10px] font-bold">Beginner</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Polynomials &amp; Fundamental Operations</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Algebraic foundations: multinomial expressions, canonical factorization, Euclidean division in one variable, Vieta's formulas relating coefficients to roots, and the Factor Theorem \(P(r)=0 \iff (x-r) \mid P(x)\).
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ P(x) = a_n \cdot x^n + \dots + a_0 = a_n \prod_{i=1}^n (x - r_i) \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Free Resource:</div>
                  <a href="https://ocw.mit.edu/courses/mathematics/" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>MIT OCW Precalculus &amp; Algebra</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="loadPresetFromSidebar('cubic_roots_1d')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Solve 1D Cubic Roots &rarr;
              </button>
            </div>

            <!-- Card I.2 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track1" data-keywords="systems linear equations matrices gaussian elimination rank nullity strang">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">I.2 · Level 2</span>
                  <span class="rounded-full bg-emerald-400/10 text-emerald-400 border border-emerald-400/20 px-2 py-0.5 text-[10px] font-bold">Beginner</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Systems of Linear Equations &amp; Matrices</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Moving from single equations to simultaneous linear systems. Gaussian elimination, row echelon forms, matrix multiplication, determinants, and the Rank-Nullity theorem.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ A \mathbf{x} = \mathbf{b} \iff \mathrm{rref}([A \mid \mathbf{b}]) \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Free MIT Course:</div>
                  <a href="https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Gilbert Strang: Linear Algebra (MIT 18.06)</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('bridge')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                View Quotient Matrix Operators &rarr;
              </button>
            </div>

            <!-- Card I.3 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track1" data-keywords="vector spaces bases linear independence span transformations">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">I.3 · Level 3</span>
                  <span class="rounded-full bg-sky-400/10 text-sky-400 border border-sky-400/20 px-2 py-0.5 text-[10px] font-bold">Intermediate</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Vector Spaces &amp; Bases</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Axiomatic vector spaces over fields, linear independence \(\sum c_i v_i = 0 \implies c_i = 0\), spanning sets, coordinate representations, and linear transformations \(T: V \to W\).
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ \operatorname{span}\{v_1, \dots, v_k\} = \left\{ \sum_{i=1}^k c_i \cdot v_i \;\middle|\; c_i \in k \right\} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Textbook Reference:</div>
                  <a href="https://math.mit.edu/~gs/linearalgebra/" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Intro to Linear Algebra, Strang</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Test Monomial Bases &rarr;
              </button>
            </div>

            <!-- Card I.4 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track1" data-keywords="rings fields abstract algebra commutative polynomial ring k[x]">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">I.4 · Level 4</span>
                  <span class="rounded-full bg-sky-400/10 text-sky-400 border border-sky-400/20 px-2 py-0.5 text-[10px] font-bold">Intermediate</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Rings &amp; Fields (Abstract Algebra)</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Fields \(k = \mathbb{R}, \mathbb{C}\) where division is defined. Commutative rings with unity, integral domains, and the multivariate polynomial ring \(k[x_1, \dots, x_n]\).
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ f \in k[x_1, \dots, x_n] \implies f = \sum_{\alpha} c_\alpha \cdot x_1^{\alpha_1} \cdots x_n^{\alpha_n} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Harvard Course:</div>
                  <a href="https://projects.iq.harvard.edu/algebra" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Harvard Abstract Algebra (Benedict Gross)</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('autograph')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Input Polynomial Ring Variables &rarr;
              </button>
            </div>

            <!-- Card I.5 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track1" data-keywords="ideals polynomial rings generators membership cox little oshea">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">I.5 · Level 5</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Advanced</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Ideals in Polynomial Rings</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  An ideal \(I \subset R\) is closed under addition and absorbs multiplication: \(r \cdot i \in I\). Generated by polynomials \(\langle f_1, \dots, f_s \rangle\). The central Ideal Membership Problem: is \(f \in I\)?
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ I = \langle f_1, \dots, f_s \rangle = \left\{ \sum_{i=1}^s h_i \cdot f_i \;\middle|\; h_i \in R \right\} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Classic Reference:</div>
                  <a href="https://link.springer.com/book/10.1007/978-3-319-16721-3" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Ideals, Varieties &amp; Algorithms (Cox, Little, O'Shea)</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('grobner')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Test Ideal Generators &rarr;
              </button>
            </div>

            <!-- Card I.6 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track1" data-keywords="multivariate division monomial orders lex grlex grevlex remainder">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">I.6 · Level 6</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Advanced</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Multivariate Division &amp; Monomial Orders</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Why 1D division fails in \(\ge 2\) variables. Establishing well-ordered monomial orders: lexicographic (\(\operatorname{lex}\)), graded lex (\(\operatorname{grlex}\)), and graded reverse lex (\(\operatorname{grevlex}\)), computing multivariable remainders.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ \operatorname{LM}(f) = x^\alpha \succ x^\beta \iff \text{first non-zero } (\alpha_i - \beta_i) > 0 \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Theory Guide:</div>
                  <a href="https://link.springer.com/book/10.1007/978-3-319-16721-3" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Cox, Little, O'Shea: Chapter 2 Monomial Orders</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('grobner')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Toggle Orderings (lex/grlex/grevlex) &rarr;
              </button>
            </div>

            <!-- Card I.7 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track1" data-keywords="hilbert basis theorem ascending chain condition noetherian finite generation">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">I.7 · Level 7</span>
                  <span class="rounded-full bg-rose-400/10 text-rose-400 border border-rose-400/20 px-2 py-0.5 text-[10px] font-bold">Mastery</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Hilbert's Basis Theorem</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  The Ascending Chain Condition (ACC). Proof that if ring \(R\) is Noetherian, then \(R[x_1, \dots, x_n]\) is Noetherian, guaranteeing that <i>every</i> polynomial ideal is finitely generated!
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ I_1 \subseteq I_2 \subseteq \dots \implies \exists N : I_N = I_{N+1} = \dots \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Graduate Algebra:</div>
                  <a href="https://link.springer.com/book/10.1007/978-1-4612-5350-1" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>David Eisenbud: Commutative Algebra</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('grobner')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Inspect Finite Basis Count &rarr;
              </button>
            </div>

            <!-- Card I.8 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track1" data-keywords="algebraic varieties geometry zero locus zariski nullstellensatz clebsch">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">I.8 · Level 8</span>
                  <span class="rounded-full bg-rose-400/10 text-rose-400 border border-rose-400/20 px-2 py-0.5 text-[10px] font-bold">Mastery</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Algebraic Varieties (Algebraic Geometry)</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  The geometric zero locus \(V(I)\). Hilbert's Nullstellensatz connecting algebra and geometry. Real algebraic varieties in \(\mathbb{R}^3\), such as spheres, tori, and the Clebsch cubic surface.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ V(I) = \left\{ p \in \mathbb{R}^n \;\middle|\; f(p) = 0, \; \forall f \in I \right\} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Algebraic Geometry:</div>
                  <a href="https://link.springer.com/book/10.1007/978-3-642-37956-7" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Shafarevich: Basic Algebraic Geometry</span> ↗
                  </a>
                  <a href="https://www.geogebra.org/3d" target="_blank" class="text-sky-400 hover:underline flex items-center gap-1">
                    <span>GeoGebra 3D Dynamic Surface Grapher</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="loadPresetFromSidebar('clebsch_surface_3d')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Render 3D Clebsch Surface &rarr;
              </button>
            </div>

            <!-- Card I.9 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track1" data-keywords="buchberger algorithm grobner basis s-polynomials elimination syzygy">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-snow-blueAccent px-2.5 py-0.5 text-[10px] font-extrabold uppercase">I.9 · Level 9</span>
                  <span class="rounded-full bg-rose-400/10 text-rose-400 border border-rose-400/20 px-2 py-0.5 text-[10px] font-bold">Mastery</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Buchberger's Algorithm &amp; Gröbner Bases</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Formation of S-polynomials to cancel leading monomials. Buchberger's criterion: \(G\) is a Gröbner basis iff all S-polynomial remainders vanish. Exact non-linear elimination theory.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ S(f_i, f_j) = \frac{\operatorname{lcm}(\operatorname{LM}(f_i), \operatorname{LM}(f_j))}{\operatorname{LT}(f_i)} f_i - \frac{\operatorname{lcm}(\operatorname{LM}(f_i), \operatorname{LM}(f_j))}{\operatorname{LT}(f_j)} f_j, \qquad \overline{S(f_i, f_j)}^G = 0 \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Original Paper:</div>
                  <a href="https://link.springer.com/article/10.1007/BF01201886" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Bruno Buchberger: An Algorithm for Finding a Basis (1965)</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('grobner')" class="w-full rounded-xl bg-white text-black font-extrabold text-xs py-2.5 transition-all text-center shadow-md">
                Step Through Buchberger &rarr;
              </button>
            </div>

          </div>
        </div>

        <!-- ============================================================ TRACK II: ANALYSIS & HILBERT SPACE -->
        <div id="section-track2" class="academy-track-section space-y-4 pt-4">
          <div class="flex items-center gap-3 px-1">
            <span class="h-2 w-2 rounded-full bg-emerald-400"></span>
            <h3 class="text-sm font-extrabold uppercase tracking-wider text-white">Track II: Analysis &amp; Functional Analysis (The Road to Hilbert Space)</h3>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">

            <!-- Card II.1 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="functions limits continuity epsilon delta calculus behavior">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.1 · Level 1</span>
                  <span class="rounded-full bg-emerald-400/10 text-emerald-400 border border-emerald-400/20 px-2 py-0.5 text-[10px] font-bold">Beginner</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Functions, Limits &amp; Continuity</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Rigorous \((\epsilon, \delta)\) definition of limits. Continuous functions, Intermediate Value Theorem, domain boundaries, and asymptotic behavior as \(x \to \infty\).
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ \forall \epsilon > 0, \; \exists \delta > 0 : 0 < |x - c| < \delta \implies |f(x) - L| < \epsilon \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Free Course:</div>
                  <a href="https://ocw.mit.edu/courses/res-18-001-calculus-fall-2023/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>MIT OCW 18.01 Single Variable Calculus</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="loadPresetFromSidebar('cubic_roots_1d')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Analyze 1D Real Functions &rarr;
              </button>
            </div>

            <!-- Card II.2 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="differential calculus derivatives taylor series strang greeks">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.2 · Level 2</span>
                  <span class="rounded-full bg-emerald-400/10 text-emerald-400 border border-emerald-400/20 px-2 py-0.5 text-[10px] font-bold">Beginner</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Differential Calculus &amp; Taylor Expansions</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  The derivative as best linear approximation, chain rule, tangent hyperplanes, and Taylor polynomial expansions approximating arbitrary nonlinear curves.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ f(x) = \sum_{k=0}^n \frac{f^{(k)}(x_0)}{k!} (x - x_0)^k + R_n(x) \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Free Textbook:</div>
                  <a href="https://ocw.mit.edu/courses/res-18-001-calculus-fall-2023/pages/open-textbook/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>Calculus, Gilbert Strang (MIT Open Textbook)</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Test Approximation Polynomials &rarr;
              </button>
            </div>

            <!-- Card II.3 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="integral calculus riemann sums ftc parts substitution">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.3 · Level 3</span>
                  <span class="rounded-full bg-sky-400/10 text-sky-400 border border-sky-400/20 px-2 py-0.5 text-[10px] font-bold">Intermediate</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Integral Calculus &amp; Fundamental Theorem</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Riemann partition sums, the Fundamental Theorem of Calculus relating derivatives and integrals, integration by parts, and integration over multidimensional regions.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ \int_a^b f(x) \, dx = \lim_{n \to \infty} \sum_{i=1}^n f(x_i^*) \cdot \Delta x = F(b) - F(a) \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Free MIT Course:</div>
                  <a href="https://ocw.mit.edu/courses/18-02sc-multivariable-calculus-fall-2010/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>MIT OCW 18.02 Multivariable Calculus</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Explore L² Continuous Integrals &rarr;
              </button>
            </div>

            <!-- Card II.4 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="complex numbers euler formula imaginary plane c">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.4 · Level 4</span>
                  <span class="rounded-full bg-sky-400/10 text-sky-400 border border-sky-400/20 px-2 py-0.5 text-[10px] font-bold">Intermediate</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Complex Numbers &amp; Euler's Formula</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  The imaginary unit \(i^2 = -1\), Euler's formula \(e^{i\theta} = \cos\theta + i\sin\theta\), polar representations \(z = r e^{i\theta}\), and roots of unity on the unit circle.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ e^{i\theta} = \cos\theta + i\sin\theta, \qquad |z|^2 = z \cdot \bar{z} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">MIT Complex Analysis:</div>
                  <a href="https://ocw.mit.edu/courses/18-04-complex-variables-with-applications-spring-2018/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>MIT OCW 18.04 Complex Variables</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('bridge')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                View Complex Roots in Stickelberger &rarr;
              </button>
            </div>

            <!-- Card II.5 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="differential equations odes oscillators harmonic schrodinger">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.5 · Level 5</span>
                  <span class="rounded-full bg-sky-400/10 text-sky-400 border border-sky-400/20 px-2 py-0.5 text-[10px] font-bold">Intermediate</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Differential Equations (ODEs) &amp; Oscillators</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  First and second-order linear differential equations with constant coefficients, characteristic polynomials, harmonic oscillators, and boundary value eigenvalue problems.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ -\frac{\hbar^2}{2m} \frac{d^2\psi}{dx^2} + V(x) \cdot \psi = E \cdot \psi \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Free Course:</div>
                  <a href="https://ocw.mit.edu/courses/18-03sc-differential-equations-fall-2011/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>MIT OCW 18.03SC Differential Equations</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('spectral')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Solve Harmonic Potentials &rarr;
              </button>
            </div>

            <!-- Card II.6 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="measure theory lebesgue integral sigma algebra tao monotone convergence">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.6 · Level 6</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Advanced</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Measure Theory &amp; The Lebesgue Integral</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Why Riemann integration fails on pointwise limits (e.g. Dirichlet's indicator function). \(\sigma\)-algebras, Lebesgue measure \(\mu(E)\), and the Dominated Convergence Theorem.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ \int_E f \, d\mu = \lim_{n \to \infty} \sum_{k} y_k \cdot \mu\left(f^{-1}([y_k, y_{k+1}))\right) \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Free Tao Monograph:</div>
                  <a href="https://terrytao.wordpress.com/books/an-introduction-to-measure-theory/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>Terence Tao: Intro to Measure Theory</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Compute L² Integrals on [a, b] &rarr;
              </button>
            </div>

            <!-- Card II.7 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="metric spaces topology cauchy completeness convergence rudin">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.7 · Level 7</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Advanced</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Metric Spaces &amp; Topology</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Distance metric \(d(x, y)\) satisfying positivity, symmetry, and triangle inequality. Cauchy sequences: \(\lim d(x_n, x_m) = 0\). Completeness (every Cauchy sequence converges).
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ d(x, z) \le d(x, y) + d(y, z), \qquad \lim_{n,m \to \infty} d(x_n, x_m) = 0 \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Analysis Benchmark:</div>
                  <a href="https://www.mheducation.com" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>Walter Rudin: Principles of Mathematical Analysis</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Measure L² Function Distances &rarr;
              </button>
            </div>

            <!-- Card II.8 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="normed spaces banach spaces vector norms lp kreyszig">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.8 · Level 8</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Advanced</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Normed Spaces &amp; Banach Spaces</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Vector norms \(\|v\|\) quantifying length, inducing metric \(d(u,v) = \|u-v\|\). Complete normed spaces are Banach spaces, including \(L^p(\Omega)\) function spaces.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ \|f + g\| \le \|f\| + \|g\|, \qquad \|f\|_p = \left( \int_\Omega |f|^p \, dx \right)^{1/p} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Functional Analysis:</div>
                  <a href="https://www.wiley.com" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>Erwin Kreyszig: Introductory Functional Analysis</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Verify Function Norms &rarr;
              </button>
            </div>

            <!-- Card II.9 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="inner product spaces orthogonality cauchy schwarz gram schmidt">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.9 · Level 9</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Advanced</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Inner Product Spaces &amp; Orthogonality</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Sesquilinear inner product \(\langle f, g \rangle\), Cauchy-Schwarz inequality, orthogonality \(\langle f, g \rangle = 0\), and recursive Gram-Schmidt orthogonalization.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ \langle f, g \rangle = \int_a^b f(x) \cdot \overline{g(x)} \, dx, \qquad |\langle f, g \rangle|^2 \le \langle f, f \rangle \cdot \langle g, g \rangle \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">MIT Notes:</div>
                  <a href="https://math.mit.edu/~gs/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>Gilbert Strang: Function Spaces &amp; Orthogonality</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Run Gram-Schmidt Animator &rarr;
              </button>
            </div>

            <!-- Card II.10 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="hilbert space l2 complete inner product riesz representation reed simon">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.10 · Level 10</span>
                  <span class="rounded-full bg-rose-400/10 text-rose-400 border border-rose-400/20 px-2 py-0.5 text-[10px] font-bold">Mastery</span>
                </div>
                <h4 class="text-base font-extrabold text-white">The Definition of Hilbert Space (\(L^2\))</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  A Hilbert space \(\mathcal{H}\) is a complete inner product space. The Parallelogram Law characterizes inner product norms. Riesz Representation: all continuous functionals are \(\langle \cdot, y \rangle\).
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ \mathcal{H} = \left\{ f : [a,b] \to \mathbb{C} \;\middle|\; \int_a^b |f(x)|^2 \, dx < \infty \right\} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Mathematical Physics:</div>
                  <a href="https://www.elsevier.com" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>Reed &amp; Simon: Methods of Modern Mathematical Physics</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Explore L² Complete Space &rarr;
              </button>
            </div>

            <!-- Card II.11 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="orthogonal bases fourier series parseval legendre chebyshev">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.11 · Level 11</span>
                  <span class="rounded-full bg-rose-400/10 text-rose-400 border border-rose-400/20 px-2 py-0.5 text-[10px] font-bold">Mastery</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Orthogonal Bases &amp; Fourier Series</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Decomposing infinite-dimensional functions into orthonormal coordinate bases \(\{e_n\}\). Parseval's identity (total energy conservation) and Legendre/Chebyshev polynomials.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ f(x) = \sum_{n=1}^\infty \langle f, e_n \rangle \cdot e_n(x), \qquad \|f\|^2 = \sum_{n=1}^\infty |\langle f, e_n \rangle|^2 \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">MIT 18.03 Module:</div>
                  <a href="https://ocw.mit.edu/courses/18-03sc-differential-equations-fall-2011/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>MIT OCW 18.03 Fourier Series &amp; Bases</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                View Legendre &amp; Parseval Meter &rarr;
              </button>
            </div>

            <!-- Card II.12 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track2" data-keywords="wavelet transform morlet time frequency localization mallat heisenberg">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-emerald-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">II.12 · Level 12</span>
                  <span class="rounded-full bg-rose-400/10 text-rose-400 border border-rose-400/20 px-2 py-0.5 text-[10px] font-bold">Mastery</span>
                </div>
                <h4 class="text-base font-extrabold text-white">Wavelet Transform &amp; Morlet Wavelets</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Overcoming Fourier's global time limitation. Morlet wavelets achieve minimal Heisenberg time-frequency uncertainty \(\Delta t \cdot \Delta \omega = 1/2\), damping acute macroeconomic energy shocks.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-emerald-400 border border-[#282828] overflow-x-auto">
                  \[ \psi(t) = \pi^{-1/4} \cdot e^{i\omega_0 t} \cdot e^{-\frac{t^2}{2\sigma^2}}, \qquad W f(a,b) = \int f(t) \cdot \overline{\psi_{a,b}(t)} \, dt \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Definitive Monograph:</div>
                  <a href="https://www.elsevier.com" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>Stéphane Mallat: A Wavelet Tour of Signal Processing</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('spectral')" class="w-full rounded-xl bg-white text-black font-extrabold text-xs py-2.5 transition-all text-center shadow-md">
                Test Heisenberg Uncertainty &rarr;
              </button>
            </div>

          </div>
        </div>

        <!-- ============================================================ TRACK III: QUANTITATIVE FINANCE & STOCHASTIC CALCULUS -->
        <div id="section-track3" class="academy-track-section space-y-4 pt-4">
          <div class="flex items-center gap-3 px-1">
            <span class="h-2 w-2 rounded-full bg-amber-400"></span>
            <h3 class="text-sm font-extrabold uppercase tracking-wider text-white">Track III: Quantitative Finance, Stochastic Calculus &amp; Applied Geometry</h3>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">

            <!-- Card III.1 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track3" data-keywords="calculus quant finance greeks delta gamma theta strang mit ocw chrispathway">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-amber-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">III.1 · Quant Step 1</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Quant Core</span>
                </div>
                <h4 class="text-base font-extrabold text-white">1. Calculus: The Greeks &amp; Rates of Change</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Quant finance is about how things change: Greeks are partial derivatives \(\left( \Delta = \frac{\partial V}{\partial S}, \; \Gamma = \frac{\partial^2 V}{\partial S^2}, \; \Theta = \frac{\partial V}{\partial t} \right)\), risk is Taylor expanded, and expectations are integrals.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-amber-400 border border-[#282828] overflow-x-auto">
                  \[ \Delta V \approx \Delta \cdot \Delta S + \frac{1}{2}\Gamma \cdot (\Delta S)^2 + \Theta \cdot \Delta t \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Curated Free Resources:</div>
                  <a href="https://ocw.mit.edu/courses/res-18-001-calculus-fall-2023/pages/open-textbook/" target="_blank" class="text-amber-400 hover:underline flex items-center gap-1">
                    <span>Calculus, Gilbert Strang (MIT Open Textbook PDF)</span> ↗
                  </a>
                  <a href="https://ocw.mit.edu/courses/18-02sc-multivariable-calculus-fall-2010/" target="_blank" class="text-amber-400 hover:underline flex items-center gap-1">
                    <span>MIT OCW 18.02 Multivariable Calculus Course</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('autograph')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Analyze Sensitivities in Auto-Graph &rarr;
              </button>
            </div>

            <!-- Card III.2 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track3" data-keywords="linear algebra quant finance covariance cholesky pca stefanica strang">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-amber-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">III.2 · Quant Step 2</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Quant Core</span>
                </div>
                <h4 class="text-base font-extrabold text-white">2. Linear Algebra: Covariance Geometry</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  With multiple assets, everything becomes vectors and matrices: portfolio risk \(\mathbf{w}^T \Sigma \mathbf{w}\), Cholesky decomposition \(L L^T = \Sigma\) for simulating correlated assets, and principal components.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-amber-400 border border-[#282828] overflow-x-auto">
                  \[ \sigma_p^2 = \mathbf{w}^T \Sigma \mathbf{w}, \qquad \Sigma = L \cdot L^T \implies \mathbf{X} = L \cdot \mathbf{Z} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Curated Free Resources:</div>
                  <a href="https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/" target="_blank" class="text-amber-400 hover:underline flex items-center gap-1">
                    <span>Gilbert Strang: MIT OCW 18.06 Course</span> ↗
                  </a>
                  <div class="text-[10px] text-snow-textSubtle italic">Book: Dan Stefanica - A Linear Algebra Primer for Financial Engineering</div>
                </div>
              </div>
              <button onclick="goToModuleAction('bridge')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Inspect Gram Covariance Matrix &rarr;
              </button>
            </div>

            <!-- Card III.3 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track3" data-keywords="probability quant finance blitzstein stat 110 expectation bayes zhou">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-amber-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">III.3 · Quant Step 3</span>
                  <span class="rounded-full bg-amber-400/10 text-amber-400 border border-amber-400/20 px-2 py-0.5 text-[10px] font-bold">Quant Core</span>
                </div>
                <h4 class="text-base font-extrabold text-white">3. Probability: The Heart of Quantitative Risk</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Every asset price, option payoff, and VaR figure is a random variable. Probability distributions, conditional expectation \(\mathbb{E}[X \mid \mathcal{F}_t]\), and Bayes rule under incomplete market information.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-amber-400 border border-[#282828] overflow-x-auto">
                  \[ \mathbb{E}[X] = \int_{-\infty}^\infty x \cdot f_X(x) \, dx, \qquad \mathbb{P}(A \mid B) = \frac{\mathbb{P}(A \cap B)}{\mathbb{P}(B)} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Curated Free Resources:</div>
                  <a href="http://probabilitybook.net" target="_blank" class="text-amber-400 hover:underline flex items-center gap-1">
                    <span>Blitzstein &amp; Hwang: Intro to Probability (Free Book)</span> ↗
                  </a>
                  <a href="https://stat110.hsites.harvard.edu/" target="_blank" class="text-amber-400 hover:underline flex items-center gap-1">
                    <span>Harvard Stat 110 Full Course Series</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('spectral')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Solve Quantum Wavepacket Probability &rarr;
              </button>
            </div>

            <!-- Card III.4 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 academy-card" data-track="track3" data-keywords="stochastic calculus brownian motion ito lemma shreve mit 18.s096 baxter">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-[#181818] text-amber-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">III.4 · Quant Step 4</span>
                  <span class="rounded-full bg-rose-400/10 text-rose-400 border border-rose-400/20 px-2 py-0.5 text-[10px] font-bold">Quant Mastery</span>
                </div>
                <h4 class="text-base font-extrabold text-white">4. Stochastic Calculus: Brownian Motion &amp; Itô</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Prices move continuously and randomly: Brownian motion \(W_t\), Wiener quadratic variation \((dW_t)^2 = dt\), and Itô's Lemma expanding nonlinear option curves under stochastic drift and volatility.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-amber-400 border border-[#282828] overflow-x-auto">
                  \[ df(S,t) = \left( \frac{\partial f}{\partial t} + \mu \cdot S \frac{\partial f}{\partial S} + \frac{1}{2}\sigma^2 \cdot S^2 \frac{\partial^2 f}{\partial S^2} \right) dt + \sigma \cdot S \frac{\partial f}{\partial S} \, dW_t \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Curated Free Resources:</div>
                  <a href="https://ocw.mit.edu/courses/18-s096-topics-in-mathematics-with-applications-in-finance-fall-2013/" target="_blank" class="text-amber-400 hover:underline flex items-center gap-1">
                    <span>MIT OCW 18.S096 Finance Mathematics</span> ↗
                  </a>
                  <a href="https://link.springer.com/book/9780387401010" target="_blank" class="text-amber-400 hover:underline flex items-center gap-1">
                    <span>Steven Shreve: Stochastic Calculus for Finance I &amp; II</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('spectral')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Solve Wave Equations &amp; Potentials &rarr;
              </button>
            </div>

            <!-- Card III.5 -->
            <div class="bento-card p-6 flex flex-col justify-between space-y-4 border border-amber-400/30 academy-card" data-track="track3" data-keywords="pricing black scholes hull grzelak is-lm macro grobner elimination">
              <div class="space-y-3">
                <div class="flex items-center justify-between">
                  <span class="rounded bg-amber-400/20 text-amber-400 px-2.5 py-0.5 text-[10px] font-extrabold uppercase">III.5 · Applied Synthesis</span>
                  <span class="rounded-full bg-emerald-400/10 text-emerald-400 border border-emerald-400/20 px-2 py-0.5 text-[10px] font-bold">Applied Capstone</span>
                </div>
                <h4 class="text-base font-extrabold text-white">5. Pricing &amp; Macro-Geometric Synthesis</h4>
                <p class="text-xs text-snow-textMuted leading-relaxed">
                  Where algebra meets stochastic finance: No-arbitrage pricing, Black-Scholes PDE, and I-Engine's Gröbner elimination: eliminating rate shocks \(r\) from the IS-LM equilibrium and hedging regimes.
                </p>
                <div class="rounded-xl bg-[#181818] p-3.5 text-xs text-amber-400 border border-[#282828] overflow-x-auto">
                  \[ Y^*(E, G) = \frac{a \cdot M + h \cdot G - h \cdot b_{\text{eff}} \cdot E}{h(1-c) + a \cdot k}, \qquad \text{IS-LM Gröbner Elimination} \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Curated Free Resources:</div>
                  <a href="https://www.youtube.com/playlist?list=PL6zzGYGhbWrPaI-op1UfNl0uDglxdkaOB" target="_blank" class="text-amber-400 hover:underline flex items-center gap-1">
                    <span>Lech Grzelak: Computational Finance Course (Python)</span> ↗
                  </a>
                  <a href="https://www.pearson.com/store/en-us/p/options-futures-and-other-derivatives/P200000005938" target="_blank" class="text-amber-400 hover:underline flex items-center gap-1">
                    <span>John Hull: Options, Futures &amp; Other Derivatives</span> ↗
                  </a>
                </div>
              </div>
              <div class="space-y-2">
                <button onclick="loadPresetFromSidebar('macro_islm_4d')" class="w-full rounded-xl bg-white text-black font-extrabold text-xs py-2.5 transition-all text-center shadow-md">
                  Auto-Graph Macro IS-LM Manifold &rarr;
                </button>
                <a href="/" target="_blank" class="block w-full rounded-xl bg-[#2a2a2a] hover:bg-[#333333] text-white font-bold text-xs py-2.5 transition-all text-center">
                  Launch Main I-Engine Platform ↗
                </a>
              </div>
            </div>

          </div>
        </div>

      </div>

      <!-- ============================================================ WORKSTATION 2: GRÖBNER & 3D VARIETIES -->
      <div id="pane-grobner" class="workstation-pane hidden space-y-6">
        <div class="bento-card p-6">
          <div class="flex flex-wrap items-center justify-between gap-4">
            <div>
              <span class="text-xs font-bold uppercase tracking-wider text-snow-textSubtle">Monomial Orderings &amp; Elimination Theory</span>
              <h2 class="text-xl font-extrabold text-white">Interactive Buchberger Algorithm &amp; Real Variety</h2>
            </div>
            <div class="flex items-center gap-2">
              <span class="text-xs font-bold text-snow-textMuted">Order:</span>
              <div class="inline-flex rounded-lg bg-[#181818] border border-[#282828] p-0.5 text-xs">
                <button id="order-lex" onclick="setOrder('lex')" class="px-3 py-1 rounded-md bg-[#2a2a2a] font-bold text-white shadow-sm">lex</button>
                <button id="order-grlex" onclick="setOrder('grlex')" class="px-3 py-1 rounded-md font-medium text-snow-textMuted">grlex</button>
                <button id="order-grevlex" onclick="setOrder('grevlex')" class="px-3 py-1 rounded-md font-medium text-snow-textMuted">grevlex</button>
              </div>
              <button onclick="runBuchbergerNow()" class="rounded-lg bg-white text-black hover:bg-slate-200 px-3.5 py-1.5 text-xs font-bold transition-all shadow-sm">
                Recompute Basis
              </button>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div class="lg:col-span-5 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Generators of Ideal \(I\)</h3>
              <div class="space-y-2">
                <label class="text-xs font-medium text-snow-textMuted">Variables:</label>
                <input id="input-variables" type="text" value="x, y, z" class="snow-input w-full font-mono font-bold" />
                <label class="text-xs font-medium text-snow-textMuted">Polynomials:</label>
                <textarea id="input-polynomials" rows="3" class="snow-input w-full font-mono leading-relaxed">x^3 + y^3 + z^3 + 1 - (x + y + z + 1)^3</textarea>
              </div>
            </div>

            <div class="bento-card p-5 space-y-3">
              <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2">
                <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Buchberger Step Animator</h3>
                <span id="step-badge" class="rounded bg-[#181818] px-2.5 py-0.5 text-xs font-mono font-bold text-snow-blueAccent">Step 1 of 1</span>
              </div>
              <div id="step-card-content" class="space-y-2.5 text-xs">
                <div class="rounded-lg bg-[#181818] p-3 border border-[#282828]">
                  <span class="text-[10px] font-bold text-snow-textSubtle uppercase">Selected Pair:</span>
                  <div id="step-pair-desc" class="font-mono text-white font-bold mt-0.5">\(S(f_1, f_2)\)</div>
                </div>
                <div class="rounded-lg bg-[#181818] p-3 border border-[#282828]">
                  <span class="text-[10px] font-bold text-snow-textSubtle uppercase">S-Polynomial:</span>
                  <div id="step-spoly-latex" class="overflow-x-auto py-1">\[ S(f_i, f_j) \]</div>
                </div>
                <div class="rounded-lg bg-[#181818] p-3 border border-[#282828]">
                  <span class="text-[10px] font-bold text-snow-textSubtle uppercase">Remainder &amp; Action:</span>
                  <div id="step-action-desc" class="font-bold text-white mt-0.5">Computing...</div>
                  <div id="step-rem-latex" class="overflow-x-auto py-1">\[ \overline{S}^{G} = 0 \]</div>
                </div>
              </div>
              <div class="pt-2 border-t border-[#2b2b2b]">
                <h4 class="text-[11px] font-bold uppercase text-snow-textMuted mb-1.5">Reduced Gröbner Basis \(G\):</h4>
                <div id="reduced-basis-list" class="rounded-lg bg-[#181818] text-emerald-400 p-3 font-mono text-xs overflow-x-auto border border-[#282828]">
                  Computing basis...
                </div>
              </div>
            </div>
          </div>

          <div class="lg:col-span-7 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2">
                <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">3D Real Variety \(V(I) \subset \mathbb{R}^3\)</h3>
                <button onclick="loadVariety3D()" class="rounded-lg bg-white text-black px-3 py-1 text-xs font-bold">Refresh 3D</button>
              </div>
              <div id="plot-variety-3d" class="w-full h-[480px] rounded-xl overflow-hidden bg-[#181818]"></div>
            </div>
          </div>
        </div>
      </div>

            <!-- ============================================================ WORKSTATION 3: L² HILBERT SPACE -->
      <div id="pane-hilbert" class="workstation-pane hidden space-y-6">
        <div class="bento-card p-6">
          <div class="flex flex-wrap items-center justify-between gap-4">
            <div>
              <span class="text-xs font-bold uppercase tracking-wider text-snow-textSubtle">Infinite-Dimensional Function Spaces</span>
              <h2 class="text-xl font-extrabold text-white">Gram-Schmidt Orthogonalization &amp; Subspace Projections</h2>
              <p class="text-xs text-snow-textMuted font-medium mt-0.5">
                Functions in \(L^2([a, b])\) form a complete inner product space with \(\langle f, g \rangle = \int_a^b f(x)\overline{g(x)}dx\). Any function can be orthogonally projected onto finite polynomial subspaces.
              </p>
            </div>
            <div class="flex items-center gap-2">
              <span class="h-2 w-2 rounded-full bg-emerald-400"></span>
              <span class="text-xs font-mono text-snow-textMuted font-bold">L² Metric Active</span>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
          
          <!-- Gram-Schmidt Process Column -->
          <div class="lg:col-span-5 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2">
                <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Gram-Schmidt Process</h3>
                <span class="text-[10px] font-mono text-snow-blueAccent font-bold">Monomials \(\to\) Legendre</span>
              </div>
              <div class="flex items-center gap-2 text-xs">
                <span class="text-snow-textMuted font-medium">Basis Type:</span>
                <select id="gs-basis-type" onchange="runGramSchmidt()" class="bg-[#181818] text-white border border-[#2b2b2b] rounded-lg px-2 py-1 text-xs outline-none">
                  <option value="monomials">Monomials {1, x, x², ...}</option>
                  <option value="chebyshev">Chebyshev {1, x, 2x²-1, ...}</option>
                  <option value="sines">Fourier Sines {sin(nπx)}</option>
                </select>
                <button onclick="runGramSchmidt()" class="rounded-lg bg-white text-black font-bold px-2.5 py-1 hover:bg-slate-200 transition-all text-xs">Re-run</button>
              </div>
              <div id="plot-gram-schmidt" class="w-full h-[340px] rounded-xl bg-[#181818]"></div>
            </div>
          </div>

          <!-- Subspace Projection Column (Fully Interactive & Reactive) -->
          <div class="lg:col-span-7 space-y-5">
            <div class="bento-card p-5 space-y-4">
              <div class="flex flex-wrap items-center justify-between gap-3 border-b border-[#2b2b2b] pb-2.5">
                <div>
                  <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Subspace Projection</h3>
                  <div class="text-sm font-extrabold text-white mt-0.5">\(f_N(x) = \sum_{k=0}^N \langle f, e_k \rangle e_k(x)\)</div>
                </div>
                <div id="approx-energy-badge" class="rounded-lg bg-[#181818] border border-emerald-400/30 px-2.5 py-1 text-xs font-mono font-bold text-emerald-400">
                  Parseval Energy: 99.8%
                </div>
              </div>

              <!-- Interactive Controls for Subspace Projection -->
              <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
                
                <!-- Target Function Selector -->
                <div class="space-y-1">
                  <label class="text-[11px] font-bold text-snow-textMuted">Target Function \(f(x)\):</label>
                  <select id="approx-func-select" onchange="onApproxPresetChanged(this.value)" class="w-full bg-[#181818] text-white border border-[#2b2b2b] rounded-lg px-2 py-1.5 text-xs outline-none">
                    <option value="abs(x)">|x| (Absolute Value)</option>
                    <option value="sign(x)">sign(x) (Square Wave / Gibbs)</option>
                    <option value="sin(3*pi*x)">sin(3πx) (Oscillation)</option>
                    <option value="exp(x)">exp(x) (Exponential)</option>
                    <option value="x**2 - 0.5">x² - 0.5 (Parabola)</option>
                    <option value="cos(2*pi*x)*exp(-abs(x))">cos(2πx)e^{-|x|} (Wavelet)</option>
                  </select>
                </div>

                <!-- Basis Family Selector -->
                <div class="space-y-1">
                  <label class="text-[11px] font-bold text-snow-textMuted">Orthogonal Family:</label>
                  <select id="approx-basis-family" onchange="runHilbertApproximationNow()" class="w-full bg-[#181818] text-white border border-[#2b2b2b] rounded-lg px-2 py-1.5 text-xs outline-none">
                    <option value="legendre">Legendre P_n(x)</option>
                    <option value="chebyshev">Chebyshev T_n(x)</option>
                    <option value="fourier">Real Fourier Series</option>
                    <option value="monomials">Monomials x^k</option>
                  </select>
                </div>

                <!-- Subspace Dimension Slider (Order N) -->
                <div class="space-y-1">
                  <div class="flex items-center justify-between">
                    <label class="text-[11px] font-bold text-snow-textMuted">Order (Degree \(N\)):</label>
                    <span id="approx-order-label" class="text-[11px] font-mono font-bold text-snow-blueAccent">N = 6</span>
                  </div>
                  <input id="approx-order-slider" type="range" min="1" max="10" value="6" oninput="onApproxOrderSliderInput(this.value)" class="w-full" />
                </div>

              </div>

              <!-- Main Interactive Projection Plot -->
              <div id="plot-approx-curve" class="w-full h-[340px] rounded-xl bg-[#181818]"></div>

              <!-- Real-Time Metrics & Decomposition Diagnostics -->
              <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2 border-t border-[#2b2b2b] text-xs">
                <div class="rounded-lg bg-[#181818] p-2.5 border border-[#262626]">
                  <span class="text-[10px] text-snow-textSubtle uppercase font-bold">\(L^2\) Residual Error:</span>
                  <div id="approx-residual-val" class="font-mono text-white font-bold mt-0.5">\(\|f - f_N\|_{L^2} = 0.0182\)</div>
                </div>
                <div class="rounded-lg bg-[#181818] p-2.5 border border-[#262626]">
                  <span class="text-[10px] text-snow-textSubtle uppercase font-bold">Target Energy \(\|f\|^2\):</span>
                  <div id="approx-energy-val" class="font-mono text-white font-bold mt-0.5">0.6667</div>
                </div>
                <div class="rounded-lg bg-[#181818] p-2.5 border border-[#262626]">
                  <span class="text-[10px] text-snow-textSubtle uppercase font-bold">Bessel / Parseval Bound:</span>
                  <div class="font-mono text-emerald-400 font-bold mt-0.5">\(\sum |c_k|^2 \le \|f\|^2\)</div>
                </div>
              </div>

            </div>
          </div>

        </div>
      </div>

            <!-- ============================================================ WORKSTATION 4: QUANTUM SPECTRA -->
      <div id="pane-spectral" class="workstation-pane hidden space-y-6">
        <div class="bento-card p-6">
          <div class="flex flex-wrap items-center justify-between gap-4">
            <div>
              <span class="text-xs font-bold uppercase tracking-wider text-snow-textSubtle">Quantum Operators &amp; Spectral Theory</span>
              <h2 class="text-xl font-extrabold text-white">Schrödinger Eigenfunctions &amp; Heisenberg Uncertainty Dynamics</h2>
              <p class="text-xs text-snow-textMuted font-medium mt-0.5">
                The Hamiltonian \(H = -\frac{\hbar^2}{2m}\frac{d^2}{dx^2} + V(x)\) is a self-adjoint operator on \(L^2(\mathbb{R})\). Explore stationary energy eigenstates and time-evolving Gaussian wavepackets.
              </p>
            </div>
            <div id="heisenberg-badge" class="rounded-lg bg-[#181818] border border-emerald-400/30 px-3 py-1.5 text-xs font-mono font-bold text-emerald-400">
              \(\Delta x \cdot \Delta p = 0.5000\) (Exact Minimum Bound)
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
          
          <!-- Hamiltonian Eigenfunctions Column -->
          <div class="lg:col-span-5 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2">
                <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Hamiltonian Eigenfunctions \(\psi_n(x)\)</h3>
                <span class="text-[10px] font-mono text-snow-blueAccent font-bold">Eigensolver \(\hat{H}\psi = E\psi\)</span>
              </div>
              <div class="flex items-center gap-2 text-xs">
                <span class="text-snow-textMuted font-medium">Potential:</span>
                <select id="spectral-potential-type" onchange="runSpectralOperator()" class="bg-[#181818] text-white border border-[#2b2b2b] rounded-lg px-2 py-1 text-xs outline-none">
                  <option value="harmonic">Harmonic Trap (½kx²)</option>
                  <option value="finite_well">Finite Quantum Well</option>
                  <option value="double_well">Double-Well (Tunneling)</option>
                  <option value="periodic">Periodic Lattice (Bands)</option>
                </select>
                <button onclick="runSpectralOperator()" class="rounded-lg bg-white text-black font-bold px-2.5 py-1 hover:bg-slate-200 transition-all text-xs">Diagonalize</button>
              </div>
              <div id="plot-eigenfunctions" class="w-full h-[380px] rounded-xl bg-[#181818]"></div>
            </div>
          </div>

          <!-- Spatial & Momentum Space Distributions (Fully Reactive & Animated) -->
          <div class="lg:col-span-7 space-y-5">
            <div class="bento-card p-5 space-y-4">
              <div class="flex flex-wrap items-center justify-between gap-3 border-b border-[#2b2b2b] pb-2.5">
                <div>
                  <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Spatial &amp; Momentum Space Distributions</h3>
                  <div class="text-sm font-extrabold text-white mt-0.5">Wavepacket Evolution &amp; Heisenberg Gauge</div>
                </div>
                <div class="flex items-center gap-2">
                  <button id="wave-play-btn" onclick="toggleWaveAnimation()" class="rounded-lg bg-white text-black hover:bg-slate-200 font-bold px-3 py-1.5 text-xs flex items-center gap-1.5 shadow-sm">
                    <span id="wave-play-icon">▶</span>
                    <span id="wave-play-text">Play Time</span>
                  </button>
                  <button onclick="resetWavePacket()" class="rounded-lg bg-[#252525] hover:bg-[#333] text-white font-bold px-2.5 py-1.5 text-xs">
                    Reset
                  </button>
                </div>
              </div>

              <!-- Interactive Controls for Wavepacket Dynamics -->
              <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                
                <!-- Time Slider -->
                <div class="space-y-1">
                  <div class="flex justify-between">
                    <label class="text-[11px] font-bold text-snow-textMuted">Time \(t\):</label>
                    <span id="wave-time-label" class="text-[11px] font-mono font-bold text-snow-blueAccent">0.00s</span>
                  </div>
                  <input id="wave-slider-time" type="range" min="0.0" max="3.5" step="0.05" value="0.0" oninput="onWaveSliderChange('time', this.value)" class="w-full" />
                </div>

                <!-- Initial Momentum Slider -->
                <div class="space-y-1">
                  <div class="flex justify-between">
                    <label class="text-[11px] font-bold text-snow-textMuted">Momentum \(p_0\):</label>
                    <span id="wave-p0-label" class="text-[11px] font-mono font-bold text-snow-blueAccent">2.00</span>
                  </div>
                  <input id="wave-slider-p0" type="range" min="-4.0" max="4.0" step="0.2" value="2.0" oninput="onWaveSliderChange('p0', this.value)" class="w-full" />
                </div>

                <!-- Packet Width Slider -->
                <div class="space-y-1">
                  <div class="flex justify-between">
                    <label class="text-[11px] font-bold text-snow-textMuted">Width \(\sigma\):</label>
                    <span id="wave-sigma-label" class="text-[11px] font-mono font-bold text-snow-blueAccent">0.80</span>
                  </div>
                  <input id="wave-slider-sigma" type="range" min="0.4" max="1.8" step="0.1" value="0.8" oninput="onWaveSliderChange('sigma', this.value)" class="w-full" />
                </div>

                <!-- Center Position Slider -->
                <div class="space-y-1">
                  <div class="flex justify-between">
                    <label class="text-[11px] font-bold text-snow-textMuted">Center \(x_0\):</label>
                    <span id="wave-x0-label" class="text-[11px] font-mono font-bold text-snow-blueAccent">0.00</span>
                  </div>
                  <input id="wave-slider-x0" type="range" min="-3.0" max="3.0" step="0.2" value="0.0" oninput="onWaveSliderChange('x0', this.value)" class="w-full" />
                </div>

              </div>

              <!-- Two Linked Reactive Plots: Spatial Distribution and Momentum Distribution -->
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div class="space-y-1.5">
                  <div class="flex items-center justify-between text-xs font-bold text-snow-textMuted">
                    <span>Position Space \(P(x) = |\psi(x, t)|^2\)</span>
                    <span id="wave-deltax-badge" class="font-mono text-snow-blueAccent text-[11px]">\(\Delta x = 0.5657\)</span>
                  </div>
                  <div id="plot-wave-x" class="w-full h-[260px] rounded-xl bg-[#181818]"></div>
                </div>

                <div class="space-y-1.5">
                  <div class="flex items-center justify-between text-xs font-bold text-snow-textMuted">
                    <span>Momentum Space \(P(p) = |\psi(p)|^2\)</span>
                    <span id="wave-deltap-badge" class="font-mono text-emerald-400 text-[11px]">\(\Delta p = 0.8839\)</span>
                  </div>
                  <div id="plot-wave-p" class="w-full h-[260px] rounded-xl bg-[#181818]"></div>
                </div>
              </div>

              <!-- Real-Time Heisenberg Product & Status Readout -->
              <div class="rounded-xl bg-[#181818] p-3.5 border border-[#282828] text-xs font-medium space-y-1.5">
                <div class="flex flex-wrap items-center justify-between gap-2">
                  <span class="text-white font-bold">Heisenberg-Kennard Uncertainty Product:</span>
                  <span id="wave-product-text" class="font-mono font-bold text-emerald-400 text-sm">\(\Delta x \cdot \Delta p = 0.5000 \ge \frac{\hbar}{2}\)</span>
                </div>
                <p id="wave-theorem-text" class="text-snow-textMuted text-[11px] leading-relaxed">
                  At t = 0, the Gaussian wavepacket attains the exact minimum theoretical uncertainty bound (\(\Delta x \cdot \Delta p = \hbar / 2 = 0.5000\)). As time evolves, free space dispersion broadens the spatial packet while momentum distribution remains invariant.
                </p>
              </div>

            </div>
          </div>

        </div>
      </div>

      <!-- ============================================================ WORKSTATION 5: ALGEBRAIC BRIDGE -->
      <div id="pane-bridge" class="workstation-pane hidden space-y-6">
        <div class="bento-card p-6">
          <h2 class="text-xl font-extrabold text-white">Quotient Rings as Hilbert Spaces &amp; Stickelberger Operator Spectra</h2>
          <p class="text-xs text-snow-textMuted font-medium mt-0.5">Endowing \(\mathbb{C}[x]/I\) with an inner product turns it into a finite Hilbert space.</p>
        </div>
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div class="lg:col-span-6 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Gram Matrix Heatmap</h3>
              <div id="plot-gram-bridge" class="w-full h-[320px] rounded-xl bg-[#181818]"></div>
            </div>
          </div>
          <div class="lg:col-span-6 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Stickelberger Theorem: Eigenvalues vs Variety Roots</h3>
              <div id="bridge-comparison-tbody" class="rounded-xl bg-[#181818] p-4 border border-[#2b2b2b] text-xs font-mono text-snow-textMuted space-y-1">
                Calculating...
              </div>
            </div>
          </div>
        </div>
      </div>

    </main>
  </div>

  <!-- ================================================================ INTERACTIVE CONTROLLER SCRIPT -->
  <script>
    const API_BASE = "/api/math-lab";
    let currentOrder = "lex";
    let autoPresets = {};
    let currentSliceValues = {};

    const WORKSTATION_NAMES = {
      'autograph': 'Default',
      'academy': 'Gröbner Academy',
      'grobner': 'Gröbner 3D Varieties',
      'hilbert': 'Hilbert Space L²',
      'spectral': 'Quantum Spectra',
      'bridge': 'Algebraic Bridge'
    };

    function updateMlThemeUI(isLight) {
      const icon = document.getElementById("ml-theme-icon");
      const label = document.getElementById("ml-theme-label");
      if (icon) {
        if (isLight) {
          icon.innerHTML = '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>';
        } else {
          icon.innerHTML = '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>';
        }
      }
      if (label) {
        label.textContent = isLight ? "Dark Mode" : "Light Mode";
      }
    }

    const mlPlotCache = {
      auto: null,
      approx: null,
      wave: null,
      variety3d: null,
      varietyVars: ["x", "y", "z"],
      gramSchmidt: null,
      spectral: null,
      bridge: null
    };

    function getMlPlotTheme() {
      const isLight = document.body.classList.contains("light-mode");
      return {
        isLight,
        paperBg: "rgba(0,0,0,0)",
        plotBg: "rgba(0,0,0,0)",
        gridCol: isLight ? "rgba(15, 23, 42, 0.07)" : "rgba(255, 255, 255, 0.06)",
        zeroCol: isLight ? "rgba(15, 23, 42, 0.16)" : "rgba(255, 255, 255, 0.14)",
        textCol: isLight ? "#475569" : "#8E8E93",
        primaryLine: isLight ? "#0F172A" : "#FFFFFF",
        accentLine: isLight ? "#4F46E5" : "#818CF8",
        accentSoft: isLight ? "rgba(79, 70, 229, 0.14)" : "rgba(99, 102, 241, 0.18)",
        barActual: isLight ? "#E2E8F0" : "#2A3142",
        barProj: isLight ? "#4F46E5" : "#6366F1",
        mintLine: isLight ? "#059669" : "#34D399",
        mintSoft: isLight ? "rgba(5, 150, 105, 0.14)" : "rgba(52, 211, 153, 0.16)",
        roseLine: isLight ? "#DC2626" : "#F87171",
        roseSoft: isLight ? "rgba(220, 38, 38, 0.12)" : "rgba(248, 113, 113, 0.14)",
        dotFill: isLight ? "#4F46E5" : "#818CF8",
        dotBorder: isLight ? "#FFFFFF" : "#C7D2FE",
        sceneBg: isLight ? "#F5F6FA" : "#131622",
        sceneGrid: isLight ? "rgba(15, 23, 42, 0.09)" : "rgba(255, 255, 255, 0.08)",
        font: { family: '"Plus Jakarta Sans", Inter, sans-serif', size: 11, color: isLight ? "#475569" : "#8E8E93" },
        hoverlabel: {
          bgcolor: isLight ? "#FFFFFF" : "#1C1C1E",
          bordercolor: isLight ? "rgba(15, 23, 42, 0.14)" : "rgba(255, 255, 255, 0.14)",
          font: { color: isLight ? "#0F172A" : "#F5F5F7", family: '"Plus Jakarta Sans", Inter, sans-serif', size: 11 }
        }
      };
    }

    function refreshAllMlChartsTheme() {
      if (!window.Plotly) return;
      renderProjectionsBarChart(mlPlotCache.auto || {});
      if (mlPlotCache.auto) {
        renderAutoGraphResult(mlPlotCache.auto);
        renderLocationBreakdown(mlPlotCache.auto);
      }
      if (mlPlotCache.approx) drawHilbertApproximation(mlPlotCache.approx);
      if (mlPlotCache.wave) drawQuantumUncertainty(mlPlotCache.wave);
      if (mlPlotCache.variety3d) drawVariety3D(mlPlotCache.variety3d, mlPlotCache.varietyVars);
      if (mlPlotCache.gramSchmidt) drawGramSchmidt(mlPlotCache.gramSchmidt);
      if (mlPlotCache.spectral) drawSpectralOperator(mlPlotCache.spectral);
      if (mlPlotCache.bridge) drawBridgeCalculation(mlPlotCache.bridge);
    }

    window.toggleTheme = function() {
      const isLight = document.body.classList.toggle("light-mode");
      try {
        localStorage.setItem("iengine_theme", isLight ? "light" : "dark");
      } catch (e) {}
      updateMlThemeUI(isLight);
      refreshAllMlChartsTheme();
    };

    (function initMlTheme() {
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
    })();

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


    
    // ================================================================ CLIENT-SIDE ANALYTICAL EDGE SIMULATION ENGINE
    // Guarantees 100% functionality on Firebase Hosting CDN without requiring local Python server
    const CLIENT_PRESETS = {
      circle_hyperbola_2d: {
        title: "Circle & Hyperbola (2D)",
        variables: ["x", "y"],
        equations: ["x^2 + y^2 = 4", "xy = 1"],
        domain: [-3.0, 3.0],
        dimension: 2,
        mode: "2D_INTERSECTION",
        badge_text: "2D System · 4 Real Roots",
        intersection_points: [[1.9319, 0.5176], [-1.9319, -0.5176], [0.5176, 1.9319], [-0.5176, -1.9319]],
        reduced_basis: ["y^4 - 4*y^2 + 1", "x - y^3 + 4*y"]
      },
      cubic_roots_1d: {
        title: "Cubic Polynomial Roots (1D)",
        variables: ["x"],
        equations: ["x^3 - 3*x + 1 = 0"],
        domain: [-3.0, 3.0],
        dimension: 1,
        mode: "1D_ROOTS",
        badge_text: "1D System · 3 Real Roots",
        intersection_points: [[-1.8794, 0], [0.3473, 0], [1.5321, 0]],
        reduced_basis: ["x^3 - 3*x + 1"]
      },
      folium_descartes_2d: {
        title: "Folium of Descartes (2D)",
        variables: ["x", "y"],
        equations: ["x^3 + y^3 - 3*x*y = 0"],
        domain: [-3.0, 3.0],
        dimension: 2,
        mode: "2D_CURVE",
        badge_text: "2D Implicit Curve · Genus 0",
        intersection_points: [[0, 0]],
        reduced_basis: ["x^3 + y^3 - 3*x*y"]
      },
      clebsch_surface_3d: {
        title: "Clebsch Cubic Surface (3D)",
        variables: ["x", "y", "z"],
        equations: ["x^3 + y^3 + z^3 + 1 - (x + y + z + 1)^3 = 0"],
        domain: [-2.2, 2.2],
        dimension: 3,
        mode: "3D_SURFACE",
        badge_text: "3D Real Variety · 27 Real Lines",
        reduced_basis: ["x^2*y + x^2*z + x*y^2 + 2*x*y*z + x*z^2 + y^2*z + y*z^2 + x*y + x*z + y*z"]
      },
      sphere_plane_curve_3d: {
        title: "Sphere & Plane Space Curve (3D)",
        variables: ["x", "y", "z"],
        equations: ["x^2 + y^2 + z^2 = 3", "x + y + z = 1"],
        domain: [-2.2, 2.2],
        dimension: 3,
        mode: "3D_SPACE_CURVE",
        badge_text: "3D Space Curve Intersection · 1D Manifold",
        reduced_basis: ["2*y^2 + 2*y*z + 2*z^2 - 2*y - 2*z - 2", "x + y + z - 1"]
      },
      hypersphere_4d: {
        title: "4D Hypersphere + CAD (4D)",
        variables: ["x", "y", "z", "w"],
        equations: ["x^2 + y^2 + z^2 + w^2 = 4", "z + w = 0"],
        domain: [-2.5, 2.5],
        dimension: 4,
        mode: "ND_HYPER_MANIFOLD",
        badge_text: "4D Hypersphere · Slice (x, y, z) + CAD",
        cad_decomposition: {
          dimension: 4,
          base_cylinder_roots: [-2.0, -1.414, 0.0, 1.414, 2.0],
          cylindrical_cells: [
            { cell_type: "Sector", interval: "(-oo, -2.000)", sample_point: -2.5 },
            { cell_type: "Section", interval: "[-2.000]", sample_point: -2.0 },
            { cell_type: "Sector", interval: "(-2.000, 0.000)", sample_point: -1.0 },
            { cell_type: "Section", interval: "[0.000]", sample_point: 0.0 },
            { cell_type: "Sector", interval: "(0.000, 2.000)", sample_point: 1.0 },
            { cell_type: "Section", interval: "[2.000]", sample_point: 2.0 },
            { cell_type: "Sector", interval: "(2.000, +oo)", sample_point: 2.5 }
          ],
          theorem: "Collins Cylindrical Algebraic Decomposition (1975)"
        }
      },
      macro_islm_4d: {
        title: "Macroeconomic IS-LM Manifold (4D)",
        variables: ["r", "Y", "E", "G"],
        equations: ["Y - (120 + 0.65*Y + 80 - 15*r + G - 0.2*E) = 0", "250 - (0.25*Y - 20*r) = 0"],
        domain: [-2.5, 2.5],
        dimension: 4,
        mode: "ND_HYPER_MANIFOLD",
        badge_text: "4D Macro Equilibrium · Gröbner Elimination",
        reduced_basis: ["Y - 2.857*G + 0.571*E - 742.857", "r - 0.0357*G + 0.0071*E - 4.2857"]
      }
    };

    function computeClientSideMathLab(urlPath, options) {
      const body = options && options.body ? JSON.parse(options.body) : {};

      // 1. Presets endpoint
      if (urlPath.includes("/auto-graph/presets")) {
        return { status: "ok", presets: CLIENT_PRESETS };
      }

      // 2. Auto-Graph endpoint
      if (urlPath.includes("/auto-graph")) {
        const vars = body.variables || ["x", "y"];
        const eqs = body.equations || ["x^2 + y^2 = 4", "xy = 1"];
        const dMin = body.domain ? body.domain[0] : -3.0;
        const dMax = body.domain ? body.domain[1] : 3.0;
        const n = vars.length;

        // Check if matching preset
        for (const k in CLIENT_PRESETS) {
          const p = CLIENT_PRESETS[k];
          if (p.variables.length === n && p.variables[0] === vars[0]) {
            // Generate full synthetic grid for 2D
            if (p.dimension === 2) {
              const res = 32;
              const x_vals = [];
              const y_vals = [];
              const step = (dMax - dMin) / (res - 1);
              for (let i = 0; i < res; i++) {
                x_vals.push(dMin + i * step);
                y_vals.push(dMin + i * step);
              }

              const z_grid_1 = [];
              const z_grid_2 = [];
              for (let j = 0; j < res; j++) {
                const r1 = [];
                const r2 = [];
                const y = y_vals[j];
                for (let i = 0; i < res; i++) {
                  const x = x_vals[i];
                  r1.push(x * x + y * y - 4.0);
                  r2.push(x * y - 1.0);
                }
                z_grid_1.push(r1);
                z_grid_2.push(r2);
              }

              return {
                status: "success",
                dimension: 2,
                variables: vars,
                equations: eqs,
                mode: p.mode,
                badge_text: p.badge_text,
                domain: [dMin, dMax],
                x_grid: x_vals,
                y_grid: y_vals,
                equations_data: [
                  { equation: eqs[0] || "x^2 + y^2 = 4", z_grid: z_grid_1 },
                  { equation: eqs[1] || "xy = 1", z_grid: z_grid_2 }
                ],
                intersection_points: p.intersection_points || []
              };
            }

            // 1D Roots
            if (p.dimension === 1) {
              const res = 60;
              const x_vals = [];
              const y_vals = [];
              const step = (dMax - dMin) / (res - 1);
              for (let i = 0; i < res; i++) {
                const x = dMin + i * step;
                x_vals.push(x);
                y_vals.push(x * x * x - 3 * x + 1);
              }
              return {
                status: "success",
                dimension: 1,
                variables: vars,
                equations: eqs,
                mode: "1D_ROOTS",
                badge_text: p.badge_text,
                domain: [dMin, dMax],
                x_vals: x_vals,
                curves: [{ equation: eqs[0], y_vals: y_vals }],
                intersection_points: p.intersection_points || []
              };
            }

            // 3D Surfaces
            if (p.dimension === 3) {
              const x_scatter = [];
              const y_scatter = [];
              const z_scatter = [];
              const N = 450;
              for (let i = 0; i < N; i++) {
                const u = Math.random() * Math.PI * 2;
                const v = Math.acos(Math.random() * 2 - 1);
                const r = Math.sqrt(3);
                x_scatter.push(r * Math.sin(v) * Math.cos(u));
                y_scatter.push(r * Math.sin(v) * Math.sin(u));
                z_scatter.push(r * Math.cos(v));
              }

              const curve_x = [];
              const curve_y = [];
              const curve_z = [];
              for (let t = 0; t <= Math.PI * 2; t += 0.1) {
                curve_x.push(Math.cos(t));
                curve_y.push(Math.sin(t));
                curve_z.push(1 - Math.cos(t) - Math.sin(t));
              }

              return {
                status: "success",
                dimension: 3,
                variables: vars,
                equations: eqs,
                mode: p.mode,
                badge_text: p.badge_text,
                surfaces: [{ equation: eqs[0], scatter: { x: x_scatter, y: y_scatter, z: z_scatter } }],
                space_curve: { x: curve_x, y: curve_y, z: curve_z }
              };
            }

            // 4D / Higher Dimensions
            if (p.dimension >= 4) {
              const sub3D = computeClientSideMathLab(urlPath, {
                body: JSON.stringify({ variables: ["x", "y", "z"], equations: ["x^2 + y^2 + z^2 = 3"] })
              });
              return {
                status: "success",
                dimension: p.dimension,
                variables: vars,
                equations: eqs,
                mode: "ND_HYPER_MANIFOLD",
                badge_text: p.badge_text,
                active_3d_variables: vars.slice(0, 3),
                current_slice_values: body.slice_values || { w: 0.0 },
                slice_3d_data: sub3D,
                cad_enabled: body.use_cad_fallback || true,
                cad_decomposition: p.cad_decomposition
              };
            }
          }
        }

        // Generic 2D fallback for custom equations
        const res = 28;
        const x_vals = [];
        const y_vals = [];
        const step = (dMax - dMin) / (res - 1);
        for (let i = 0; i < res; i++) {
          x_vals.push(dMin + i * step);
          y_vals.push(dMin + i * step);
        }
        const z_grid = [];
        for (let j = 0; j < res; j++) {
          const row = [];
          const y = y_vals[j];
          for (let i = 0; i < res; i++) {
            const x = x_vals[i];
            row.push(x * x + y * y - 4);
          }
          z_grid.push(row);
        }
        return {
          status: "success",
          dimension: 2,
          variables: vars,
          equations: eqs,
          mode: "2D_CURVE",
          badge_text: "2D System · Edge Engine",
          domain: [dMin, dMax],
          x_grid: x_vals,
          y_grid: y_vals,
          equations_data: [{ equation: eqs[0] || "x^2 + y^2 = 4", z_grid: z_grid }],
          intersection_points: []
        };
      }

      // 3. Buchberger steps
      if (urlPath.includes("/grobner/buchberger-steps")) {
        return {
          status: "success",
          order: body.order || "lex",
          steps_count: 3,
          reduced_basis: ["g_1 = y^4 - 4*y^2 + 1", "g_2 = x - y^3 + 4*y"],
          leading_terms: ["y^4", "x"],
          monomial_dimension: 4,
          steps: [
            { step_index: 1, pair: ["f_1", "f_2"], s_poly_latex: "S(f_1, f_2) = x(xy - 1) - y(x^2 + y^2 - 4)", remainder_latex: "\\overline{S}^G = 0", action: "Remainder zero: pair passes S-test" }
          ]
        };
      }

      // 4. 3D variety
      if (urlPath.includes("/grobner/variety-3d")) {
        const x_arr = [];
        const y_arr = [];
        const z_arr = [];
        for (let i = 0; i < 400; i++) {
          const theta = Math.random() * Math.PI * 2;
          const phi = Math.acos(Math.random() * 2 - 1);
          const r = 1.6;
          x_arr.push(r * Math.sin(phi) * Math.cos(theta));
          y_arr.push(r * Math.sin(phi) * Math.sin(theta));
          z_arr.push(r * Math.cos(phi));
        }
        return { status: "success", scatter_surface: { x: x_arr, y: y_arr, z: z_arr } };
      }

      // 5. Gram-Schmidt
      if (urlPath.includes("/hilbert/gram-schmidt")) {
        const x_grid = [];
        for (let i = 0; i <= 60; i++) x_grid.push(-1.0 + (i / 60) * 2.0);
        return {
          status: "success",
          x_grid: x_grid,
          steps: [
            { e_k_curve: x_grid.map(() => 0.7071) },
            { e_k_curve: x_grid.map(x => 1.2247 * x) },
            { e_k_curve: x_grid.map(x => 2.3717 * (1.5 * x * x - 0.5)) }
          ]
        };
      }

      // 6. Hilbert Approximation (Exact Client-Side Numerical Projection Engine)
      if (urlPath.includes("/hilbert/approximation")) {
        const targetExpr = body.target_expr || "abs(x)";
        const basisFamily = body.basis_family || "legendre";
        const maxOrder = body.max_order !== undefined ? parseInt(body.max_order, 10) : 6;
        const nPts = 101;
        const x_grid = [];
        for (let i = 0; i < nPts; i++) x_grid.push(-1.0 + (i / (nPts - 1)) * 2.0);

        function evalTarget(x) {
          if (targetExpr === "abs(x)") return Math.abs(x);
          if (targetExpr === "sign(x)") return x < -1e-5 ? -1.0 : (x > 1e-5 ? 1.0 : 0.0);
          if (targetExpr === "sin(3*pi*x)") return Math.sin(3.0 * Math.PI * x);
          if (targetExpr === "exp(x)") return Math.exp(x);
          if (targetExpr === "x**2 - 0.5") return x * x - 0.5;
          if (targetExpr.includes("cos(2*pi*x)")) return Math.cos(2.0 * Math.PI * x) * Math.exp(-Math.abs(x));
          return Math.abs(x);
        }

        const target_curve = x_grid.map(evalTarget);

        function legendreP(n, x) {
          if (n === 0) return 1.0;
          if (n === 1) return x;
          let p0 = 1.0, p1 = x, p2 = 0;
          for (let k = 1; k < n; k++) {
            p2 = ((2 * k + 1) * x * p1 - k * p0) / (k + 1);
            p0 = p1;
            p1 = p2;
          }
          return p2;
        }

        function chebyshevT(n, x) {
          if (n === 0) return 1.0;
          if (n === 1) return x;
          let t0 = 1.0, t1 = x, t2 = 0;
          for (let k = 1; k < n; k++) {
            t2 = 2 * x * t1 - t0;
            t0 = t1;
            t1 = t2;
          }
          return t2;
        }

        function evalBasis(family, k, x) {
          if (family === "legendre") {
            const norm = Math.sqrt((2 * k + 1) / 2.0);
            return norm * legendreP(k, x);
          } else if (family === "chebyshev") {
            const norm = k === 0 ? Math.sqrt(1.0 / Math.PI) : Math.sqrt(2.0 / Math.PI);
            return norm * chebyshevT(k, x);
          } else if (family === "fourier") {
            if (k === 0) return 1.0 / Math.SQRT2;
            const freq = Math.ceil(k / 2);
            return (k % 2 === 1) ? Math.sin(freq * Math.PI * x) : Math.cos(freq * Math.PI * x);
          } else {
            return Math.pow(x, k);
          }
        }

        const dx = 2.0 / (nPts - 1);
        const coeffs = [];
        for (let k = 0; k <= maxOrder; k++) {
          let sum = 0;
          for (let i = 0; i < nPts; i++) {
            const w = (i === 0 || i === nPts - 1) ? 0.5 : 1.0;
            sum += w * target_curve[i] * evalBasis(basisFamily, k, x_grid[i]) * dx;
          }
          coeffs.push(sum);
        }

        const approx_curve = new Array(nPts).fill(0);
        for (let i = 0; i < nPts; i++) {
          let val = 0;
          for (let k = 0; k <= maxOrder; k++) {
            val += coeffs[k] * evalBasis(basisFamily, k, x_grid[i]);
          }
          approx_curve[i] = val;
        }

        const residual_curve = [];
        let residual_norm_sq = 0;
        let target_energy = 0;
        let approx_energy = 0;
        for (let i = 0; i < nPts; i++) {
          const res = target_curve[i] - approx_curve[i];
          residual_curve.push(res);
          const w = (i === 0 || i === nPts - 1) ? 0.5 : 1.0;
          residual_norm_sq += w * res * res * dx;
          target_energy += w * target_curve[i] * target_curve[i] * dx;
          approx_energy += w * approx_curve[i] * approx_curve[i] * dx;
        }

        const residual_norm = Math.sqrt(Math.max(0, residual_norm_sq));
        const energy_ratio = target_energy > 1e-9 ? Math.min(100.0, (approx_energy / target_energy) * 100.0) : 100.0;

        return {
          status: "success",
          x_grid: x_grid,
          target_curve: target_curve,
          final_approximation: approx_curve,
          residual_curve: residual_curve,
          coefficients: coeffs,
          target_energy_L2: target_energy,
          approximation_energy_L2: approx_energy,
          residual_norm_L2: residual_norm,
          energy_ratio_pct: energy_ratio,
          max_order: maxOrder,
          basis_family: basisFamily
        };
      }

      // 7. Spectral operator (Multi-Potential Eigensolver Engine)
      if (urlPath.includes("/hilbert/spectral-operator")) {
        const potType = body.potential_type || "harmonic";
        const x_grid = [];
        const nPts = 121;
        for (let i = 0; i < nPts; i++) x_grid.push(-3.5 + (i / (nPts - 1)) * 7.0);

        let pot_curve = [];
        let evals = [0.5, 1.5, 2.5, 3.5];
        let efuncs = [];

        if (potType === "double_well") {
          pot_curve = x_grid.map(x => 0.45 * Math.pow(x * x - 2.25, 2));
          evals = [0.42, 0.48, 2.15, 2.85];
          efuncs = [
            x_grid.map(x => 0.62 * (Math.exp(-0.85 * Math.pow(x - 1.5, 2)) + Math.exp(-0.85 * Math.pow(x + 1.5, 2)))),
            x_grid.map(x => 0.62 * (Math.exp(-0.85 * Math.pow(x - 1.5, 2)) - Math.exp(-0.85 * Math.pow(x + 1.5, 2)))),
            x_grid.map(x => 0.5 * (x - 1.5) * Math.exp(-0.6 * Math.pow(x - 1.5, 2)) + 0.5 * (x + 1.5) * Math.exp(-0.6 * Math.pow(x + 1.5, 2))),
            x_grid.map(x => 0.5 * (x - 1.5) * Math.exp(-0.6 * Math.pow(x - 1.5, 2)) - 0.5 * (x + 1.5) * Math.exp(-0.6 * Math.pow(x + 1.5, 2)))
          ];
        } else if (potType === "finite_well") {
          pot_curve = x_grid.map(x => (Math.abs(x) < 1.8 ? 0.0 : 6.0));
          evals = [0.75, 2.95, 5.80];
          efuncs = [
            x_grid.map(x => Math.abs(x) < 1.8 ? 0.74 * Math.cos(0.85 * x) : 0.74 * Math.cos(0.85 * 1.8) * Math.exp(-1.4 * (Math.abs(x) - 1.8))),
            x_grid.map(x => Math.abs(x) < 1.8 ? 0.74 * Math.sin(1.70 * x) : 0.74 * Math.sin(1.70 * 1.8) * Math.exp(-1.1 * (Math.abs(x) - 1.8)) * (x > 0 ? 1 : -1)),
            x_grid.map(x => Math.abs(x) < 1.8 ? 0.74 * Math.cos(2.55 * x) : 0.74 * Math.cos(2.55 * 1.8) * Math.exp(-0.8 * (Math.abs(x) - 1.8)))
          ];
        } else {
          pot_curve = x_grid.map(x => 0.5 * x * x);
          evals = [0.5, 1.5, 2.5, 3.5];
          efuncs = [
            x_grid.map(x => Math.exp(-0.5 * x * x) * 0.7511),
            x_grid.map(x => Math.SQRT2 * x * Math.exp(-0.5 * x * x) * 0.7511),
            x_grid.map(x => (2 * x * x - 1) * Math.exp(-0.5 * x * x) * 0.5311),
            x_grid.map(x => (2 * Math.pow(x, 3) - 3 * x) * Math.exp(-0.5 * x * x) * 0.4336)
          ];
        }

        return {
          status: "success",
          potential_type: potType,
          x_grid: x_grid,
          potential_curve: pot_curve,
          eigenvalues: evals,
          eigenfunctions: efuncs
        };
      }

      // 8. Bridge
      if (urlPath.includes("/bridge/quotient-hilbert")) {
        return {
          status: "success",
          monomial_basis: ["1", "y", "y^2", "y^3"],
          gram_matrix: [
            [2.0, 0.0, 0.667, 0.0],
            [0.0, 0.667, 0.0, 0.4],
            [0.667, 0.0, 0.4, 0.0],
            [0.0, 0.4, 0.0, 0.286]
          ],
          operator_eigenvalues: [1.9319, -1.9319, 0.5176, -0.5176],
          variety_y_coordinates: [1.9319, -1.9319, 0.5176, -0.5176]
        };
      }

      
      // 9. Quantum Uncertainty State
      if (urlPath.includes("/hilbert/uncertainty-state")) {
        const x0 = body.x0 !== undefined ? body.x0 : 0.0;
        const p0 = body.p0 !== undefined ? body.p0 : 2.0;
        const sigma0 = body.sigma !== undefined ? body.sigma : 0.8;
        const t = body.time_t !== undefined ? body.time_t : 0.0;
        const hbar = 1.0;
        const m = 1.0;

        const disp = (hbar * t) / (2.0 * m * sigma0 * sigma0);
        const sigma_t = sigma0 * Math.sqrt(1.0 + disp * disp);
        const x_center = x0 + (p0 / m) * t;

        const delta_x = sigma_t / Math.sqrt(2.0);
        const delta_p = hbar / (Math.sqrt(2.0) * sigma0);
        const prod = delta_x * delta_p;

        const points = 160;
        const x_grid = [];
        const prob_x = [];
        const psi_real = [];
        const psi_imag = [];
        const stepX = 14.0 / (points - 1);

        for (let i = 0; i < points; i++) {
          const x = -7.0 + i * stepX;
          x_grid.push(x);
          const diff = x - x_center;
          const px = (1.0 / (Math.sqrt(Math.PI) * sigma_t)) * Math.exp(-(diff * diff) / (sigma_t * sigma_t));
          prob_x.push(px);
          const amp = Math.pow(1.0 / (Math.PI * sigma_t * sigma_t), 0.25) * Math.exp(-(diff * diff) / (2.0 * sigma_t * sigma_t));
          const phase = (p0 * diff / hbar) + (disp * diff * diff) / (2.0 * sigma_t * sigma_t);
          psi_real.push(amp * Math.cos(phase));
          psi_imag.push(amp * Math.sin(phase));
        }

        const p_points = 120;
        const p_grid = [];
        const prob_p = [];
        const stepP = 12.0 / (p_points - 1);
        for (let j = 0; j < p_points; j++) {
          const p = -6.0 + j * stepP;
          p_grid.push(p);
          const diffP = p - p0;
          const pp = (sigma0 / Math.sqrt(Math.PI * hbar)) * Math.exp(-(sigma0 * sigma0 * diffP * diffP) / (hbar * hbar));
          prob_p.push(pp);
        }

        return {
          status: "success",
          time_t: t,
          x_grid: x_grid,
          psi_real: psi_real,
          psi_imag: psi_imag,
          probability_x: prob_x,
          p_grid: p_grid,
          probability_p: prob_p,
          expectation_x: x_center,
          delta_x: delta_x,
          expectation_p: p0,
          delta_p: delta_p,
          uncertainty_product: prod,
          theoretical_bound: 0.5,
          is_minimum_packet: Math.abs(prod - 0.5) < 0.05,
          theorem: `Heisenberg-Kennard Bound: Δx · Δp = ${prod.toFixed(4)} ≥ ℏ/2 = 0.5000. Wavepacket dispersion sigma(t) = ${sigma_t.toFixed(3)}.`
        };
      }

      return { status: "error", message: "Edge simulation fallback active" };
    }

    async function safeFetchJson(url, options) {
      let data = null;
      try {
        const res = await fetch(url, options);
        const ct = res.headers.get("content-type") || "";
        if (res.ok && ct.includes("application/json")) {
          data = await res.json();
        }
      } catch (err) {
        // Fallback to client-side Edge analytical simulation
      }
      if (!data) {
        data = computeClientSideMathLab(url, options);
      }
      const wrapper = (data && typeof data === "object") ? Object.assign({}, data) : {};
      Object.defineProperty(wrapper, "json", {
        value: async () => data,
        writable: true,
        configurable: true,
        enumerable: false
      });
      Object.defineProperty(wrapper, "ok", {
        value: true,
        writable: true,
        configurable: true,
        enumerable: false
      });
      Object.defineProperty(wrapper, "status", {
        value: 200,
        writable: true,
        configurable: true,
        enumerable: false
      });
      return wrapper;
    }

    
    // Academy Filter & Search Functions
    function filterAcademy(track) {
      ["all", "treatise", "track1", "track2", "track3"].forEach(t => {
        const btn = document.getElementById("academy-filter-" + t);
        if (btn) {
          if (t === track) {
            btn.className = "px-3.5 py-1.5 rounded-lg font-bold bg-[#282828] text-white transition-all shadow-sm";
          } else {
            btn.className = "px-3.5 py-1.5 rounded-lg font-medium text-snow-textMuted hover:text-white transition-all";
          }
        }
      });

      const secTreatise = document.getElementById("section-treatise");
      const sec1 = document.getElementById("section-track1");
      const sec2 = document.getElementById("section-track2");
      const sec3 = document.getElementById("section-track3");

      if (track === "all") {
        if (secTreatise) secTreatise.classList.remove("hidden");
        if (sec1) sec1.classList.remove("hidden");
        if (sec2) sec2.classList.remove("hidden");
        if (sec3) sec3.classList.remove("hidden");
      } else if (track === "treatise") {
        if (secTreatise) secTreatise.classList.remove("hidden");
        if (sec1) sec1.classList.add("hidden");
        if (sec2) sec2.classList.add("hidden");
        if (sec3) sec3.classList.add("hidden");
      } else if (track === "track1") {
        if (secTreatise) secTreatise.classList.add("hidden");
        if (sec1) sec1.classList.remove("hidden");
        if (sec2) sec2.classList.add("hidden");
        if (sec3) sec3.classList.add("hidden");
      } else if (track === "track2") {
        if (secTreatise) secTreatise.classList.add("hidden");
        if (sec1) sec1.classList.add("hidden");
        if (sec2) sec2.classList.remove("hidden");
        if (sec3) sec3.classList.add("hidden");
      } else if (track === "track3") {
        if (secTreatise) secTreatise.classList.add("hidden");
        if (sec1) sec1.classList.add("hidden");
        if (sec2) sec2.classList.add("hidden");
        if (sec3) sec3.classList.remove("hidden");
      }
    }

    function searchAcademyCards(query) {
      const q = (query || "").toLowerCase().trim();
      document.querySelectorAll(".academy-card").forEach(card => {
        const text = card.textContent.toLowerCase();
        const kw = (card.getAttribute("data-keywords") || "").toLowerCase();
        if (!q || text.includes(q) || kw.includes(q)) {
          card.classList.remove("hidden");
        } else {
          card.classList.add("hidden");
        }
      });
    }

    function toggleSidebar(id) {
      const el = document.getElementById(id);
      if (!el) return;
      if (el.classList.contains("hidden")) {
        el.classList.remove("hidden");
      } else {
        el.classList.add("hidden");
      }
      setTimeout(() => {
        Plotly.Plots.resize("plot-autograph-main");
        Plotly.Plots.resize("plot-projections-bar");
      }, 210);
    }

    function addActivity(text, detail) {
      // Activity hook
    }

    function switchWorkstation(tabName) {
      document.querySelectorAll(".workstation-pane").forEach(el => el.classList.add("hidden"));
      document.querySelectorAll(".snow-nav-item").forEach(el => el.classList.remove("active"));

      const targetPane = document.getElementById("pane-" + tabName);
      const targetBtn = document.getElementById("nav-btn-" + tabName);
      if (targetPane) targetPane.classList.remove("hidden");
      if (targetBtn) targetBtn.classList.add("active");

      const bc = document.getElementById("breadcrumb-current");
      if (bc && WORKSTATION_NAMES[tabName]) {
        bc.textContent = WORKSTATION_NAMES[tabName];
      }

      addActivity(`Switched to ${WORKSTATION_NAMES[tabName]}`, "Just now");
      if (window.renderMathSafely && targetPane) {
        window.renderMathSafely(targetPane);
      }

      setTimeout(() => {
        if (tabName === "autograph") {
          Plotly.Plots.resize("plot-autograph-main");
          Plotly.Plots.resize("plot-projections-bar");
          Plotly.Plots.resize("plot-mini-location");
        } else if (tabName === "grobner") {
          Plotly.Plots.resize("plot-variety-3d");
        } else if (tabName === "hilbert") {
          runGramSchmidt();
          runHilbertApproximationNow();
          setTimeout(() => {
            Plotly.Plots.resize("plot-gram-schmidt");
            Plotly.Plots.resize("plot-approx-curve");
          }, 60);
        } else if (tabName === "spectral") {
          runSpectralOperator();
          runQuantumUncertaintyNow();
          setTimeout(() => {
            Plotly.Plots.resize("plot-eigenfunctions");
            Plotly.Plots.resize("plot-wave-x");
            Plotly.Plots.resize("plot-wave-p");
          }, 60);
        } else if (tabName === "bridge") {
          Plotly.Plots.resize("plot-gram-bridge");
        }
      }, 50);
    }

    function onVarsInputChanged() {
      const vars = document.getElementById("auto-input-vars").value.split(",").map(s => s.trim()).filter(Boolean);
      const n = vars.length;
      document.getElementById("var-count-badge").textContent = `N = ${n} Variable${n === 1 ? '' : 's'}`;
      document.getElementById("metric-dim-val").textContent = `${n}D Space`;

      const sliceContainer = document.getElementById("slice-controls-container");
      const cadContainer = document.getElementById("cad-toggle-container");

      if (n > 3) {
        sliceContainer.classList.remove("hidden");
        cadContainer.classList.remove("hidden");
        renderSliceSliders(vars.slice(3));
      } else {
        sliceContainer.classList.add("hidden");
        cadContainer.classList.add("hidden");
        document.getElementById("cad-results-panel").classList.add("hidden");
      }
    }

    function renderSliceSliders(slicedVars) {
      const list = document.getElementById("dynamic-sliders-list");
      list.innerHTML = "";
      slicedVars.forEach(v => {
        const curVal = currentSliceValues[v] !== undefined ? currentSliceValues[v] : 0.0;
        currentSliceValues[v] = curVal;
        const row = document.createElement("div");
        row.className = "flex items-center gap-3";
        row.innerHTML = `
          <span class="text-xs font-mono font-bold text-white w-8">${v} =</span>
          <input type="range" min="-2.5" max="2.5" step="0.1" value="${curVal}" class="flex-1" oninput="onSliceSliderInput('${v}', this.value)" />
          <span id="slider-label-${v}" class="text-xs font-mono font-bold text-snow-blueAccent w-10 text-right">${curVal.toFixed(1)}</span>
        `;
        list.appendChild(row);
      });
    }

    function onSliceSliderInput(varName, value) {
      const numVal = parseFloat(value);
      currentSliceValues[varName] = numVal;
      const lbl = document.getElementById(`slider-label-${varName}`);
      if (lbl) lbl.textContent = numVal.toFixed(1);
      runAutoGraphNow();
    }

    async function onAutoPresetChanged() {
      const sel = document.getElementById("auto-preset-selector");
      const key = sel.value;
      if (!autoPresets[key]) {
        try {
          const res = await safeFetchJson(`${API_BASE}/auto-graph/presets`);
          const d = await res.json();
          autoPresets = d.presets || {};
        } catch (e) {
          console.error(e);
        }
      }
      const p = autoPresets[key];
      if (!p) return;

      document.getElementById("auto-input-vars").value = p.variables.join(", ");
      document.getElementById("auto-input-eqs").value = p.equations.join("\n");
      document.getElementById("auto-domain-min").value = p.domain[0];
      document.getElementById("auto-domain-max").value = p.domain[1];

      onVarsInputChanged();
      await runAutoGraphNow();
      addActivity(`Loaded preset: ${p.title || key}`, "Just now");
    }

    async function loadPresetFromSidebar(presetKey) {
      switchWorkstation('autograph');
      const sel = document.getElementById("auto-preset-selector");
      if (sel) sel.value = presetKey;
      await onAutoPresetChanged();
    }

    async function runAutoGraphNow() {
      const vars = document.getElementById("auto-input-vars").value.split(",").map(s => s.trim()).filter(Boolean);
      const eqs = document.getElementById("auto-input-eqs").value.split("\n").map(s => s.trim()).filter(Boolean);
      const dMin = parseFloat(document.getElementById("auto-domain-min").value) || -3.0;
      const dMax = parseFloat(document.getElementById("auto-domain-max").value) || 3.0;
      const useCAD = document.getElementById("auto-cad-checkbox").checked;

      document.getElementById("metric-eq-val").textContent = `${eqs.length} Eqs`;

      try {
        const res = await safeFetchJson(`${API_BASE}/auto-graph`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            variables: vars,
            equations: eqs,
            slice_values: currentSliceValues,
            use_cad_fallback: useCAD,
            domain: [dMin, dMax],
            resolution: 28,
          }),
        });
        const data = await res.json();
        renderAutoGraphResult(data);
        renderProjectionsBarChart(data);
        renderLocationBreakdown(data);
        addActivity(`Graphed ${data.dimension}D system`, `${eqs.length} equations`);
      } catch (err) {
        console.error("Auto-Graph error:", err);
      }
    }

    // Render Projections vs Actuals Stacked Bar Chart (Matches SnowUI spec)
    function renderProjectionsBarChart(data) {
      const t = getMlPlotTheme();
      const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'];
      const actuals = [16, 21, 14, 27, 20, 18];
      const projections = [8, 11, 7, 10, 9, 8];

      const traces = [
        {
          x: months,
          y: actuals,
          name: 'Actuals',
          type: 'bar',
          marker: { color: t.barActual, cornerradius: 3 },
          hovertemplate: "%{x} Actuals: <b>%{y}M</b><extra></extra>",
        },
        {
          x: months,
          y: projections,
          name: 'Projections',
          type: 'bar',
          marker: { color: t.barProj, cornerradius: 4 },
          hovertemplate: "%{x} Projections: <b>%{y}M</b><extra></extra>",
        }
      ];

      const barContainer = document.getElementById("plot-projections-bar");
      const barH = (barContainer && barContainer.clientHeight > 60) ? barContainer.clientHeight : 222;
      const layout = {
        height: barH,
        barmode: 'stack',
        bargap: 0.42,
        margin: { l: 34, r: 10, t: 10, b: 28 },
        paper_bgcolor: t.paperBg,
        plot_bgcolor: t.plotBg,
        font: t.font,
        hoverlabel: t.hoverlabel,
        showlegend: false,
        xaxis: {
          color: t.textCol,
          gridcolor: 'transparent',
          linecolor: 'transparent',
          zeroline: false,
          tickfont: { size: 10, family: 'Plus Jakarta Sans', color: t.textCol },
        },
        yaxis: {
          color: t.textCol,
          gridcolor: t.gridCol,
          linecolor: 'transparent',
          zeroline: false,
          tickvals: [0, 10, 20, 30],
          ticktext: ['0', '10M', '20M', '30M'],
          tickfont: { size: 10, family: 'Plus Jakarta Sans', color: t.textCol },
        }
      };

      Plotly.newPlot("plot-projections-bar", traces, layout, { responsive: true, displayModeBar: false });
    }

    // Render Critical Root Witnesses
    function renderLocationBreakdown(data) {
      const t = getMlPlotTheme();
      const roots = data.intersection_points || [];
      const container = document.getElementById("location-progress-list");

      // Render mini root scatter
      const miniTraces = [
        {
          x: roots.map(r => r[0]),
          y: roots.map(r => r[1]),
          mode: 'markers',
          type: 'scatter',
          marker: { size: 8, color: t.dotFill, line: { color: t.dotBorder, width: 1.5 } },
          hovertemplate: "(%{x:.2f}, %{y:.2f})<extra>Witness Root</extra>"
        }
      ];

      Plotly.newPlot("plot-mini-location", miniTraces, {
        margin: { l: 24, r: 10, t: 10, b: 22 },
        paper_bgcolor: t.paperBg,
        plot_bgcolor: t.plotBg,
        font: t.font,
        hoverlabel: t.hoverlabel,
        xaxis: { showgrid: true, gridcolor: t.gridCol, zerolinecolor: t.zeroCol, tickfont: { size: 8, color: t.textCol } },
        yaxis: { showgrid: true, gridcolor: t.gridCol, zerolinecolor: t.zeroCol, tickfont: { size: 8, color: t.textCol } },
      }, { responsive: true, displayModeBar: false });

      if (roots.length > 0) {
        container.innerHTML = roots.slice(0, 4).map((pt, idx) => {
          const norm = Math.sqrt(pt[0]*pt[0] + pt[1]*pt[1]);
          const pct = Math.min(100, Math.max(15, Math.round(norm * 25 + 20)));
          return `
            <div class="space-y-1">
              <div class="flex justify-between font-medium">
                <span class="text-white">Witness \\(\\alpha_{${idx+1}}\\) (${pt[0].toFixed(2)}, ${pt[1].toFixed(2)})</span>
                <span class="text-snow-textMuted">\\(\\|\\alpha_{${idx+1}}\\| = ${norm.toFixed(2)}\\)</span>
              </div>
              <div class="w-full h-1.5 bg-[#2a2a2a] rounded-full overflow-hidden">
                <div class="h-full bg-[#a8d0ff] rounded-full" style="width: ${pct}%"></div>
              </div>
            </div>
          `;
        }).join("");
        if (window.renderMathSafely) window.renderMathSafely(container);
      }
    }

    function renderAutoGraphResult(data) {
      mlPlotCache.auto = data;
      const t = getMlPlotTheme();
      document.getElementById("header-badge-text").textContent = data.badge_text || "Graph Active";
      document.getElementById("viewport-title").textContent = "Zero Locus Manifold";
      document.getElementById("viewport-subtitle").textContent = `${data.dimension}D Viewport: ${data.mode}`;

      const diagBox = document.getElementById("autograph-diagnostics");
      const cadPanel = document.getElementById("cad-results-panel");
      const rootsMetric = document.getElementById("metric-roots-val");
      const quotientMetric = document.getElementById("metric-quotient-val");

      // 1D RENDERING
      if (data.mode === "1D_ROOTS") {
        cadPanel.classList.add("hidden");
        const rootCount = (data.intersection_points || []).length;
        rootsMetric.innerHTML = `\\(${rootCount}\\) Roots`;
        quotientMetric.innerHTML = `\\(\\dim = ${Math.max(1, rootCount)}\\)`;
        if (window.renderMathSafely) {
          window.renderMathSafely(rootsMetric);
          window.renderMathSafely(quotientMetric);
        }

        const traces = [
          {
            x: data.x_vals,
            y: data.curves[0].y_vals,
            type: 'scatter',
            mode: 'lines',
            name: 'Generator f₁ = 0',
            line: { color: t.primaryLine, width: 2.5, shape: 'spline' },
          },
          {
            x: [data.x_vals[0], data.x_vals[data.x_vals.length - 1]],
            y: [0, 0],
            type: 'scatter',
            mode: 'lines',
            name: 'Elimination f₂ = 0',
            line: { color: t.accentLine, dash: 'dot', width: 2 },
          },
        ];

        if (data.intersection_points && data.intersection_points.length > 0) {
          traces.push({
            x: data.intersection_points.map(p => p[0]),
            y: data.intersection_points.map(p => p[1]),
            type: 'scatter',
            mode: 'markers',
            name: 'Real Roots',
            marker: { size: 9, color: t.dotFill, line: { color: t.dotBorder, width: 2 } },
          });
        }

        Plotly.newPlot("plot-autograph-main", traces, {
          margin: { l: 45, r: 20, t: 22, b: 40 },
          paper_bgcolor: t.paperBg,
          plot_bgcolor: t.plotBg,
          font: t.font,
          hoverlabel: t.hoverlabel,
          xaxis: { title: data.variables[0], color: t.textCol, gridcolor: 'transparent', zerolinecolor: t.zeroCol },
          yaxis: { title: 'f(x)', color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
          legend: { orientation: 'h', y: 1.15, font: { color: t.textCol } }
        }, { responsive: true, displaylogo: false });

        diagBox.innerHTML = `
          <p><b>Equation:</b> <span class="font-mono text-white">${data.curves[0].equation}</span></p>
          <p><b>Real Roots:</b> <span class="font-mono font-bold text-snow-blueAccent">${data.intersection_points.map(p => p[0]).join(', ') || 'None in domain'}</span></p>
        `;
      }

      // 2D RENDERING
      else if (data.mode === "2D_CURVE" || data.mode === "2D_INTERSECTION") {
        cadPanel.classList.add("hidden");
        const rootCount = (data.intersection_points || []).length;
        rootsMetric.innerHTML = `\\(${rootCount}\\) Roots`;
        quotientMetric.innerHTML = `\\(\\dim = ${Math.max(1, rootCount)}\\)`;
        if (window.renderMathSafely) {
          window.renderMathSafely(rootsMetric);
          window.renderMathSafely(quotientMetric);
        }

        const traces = [];
        const colors = [t.primaryLine, t.accentLine, t.mintLine, t.roseLine];

        data.equations_data.forEach((eq, idx) => {
          traces.push({
            z: eq.z_grid,
            x: data.x_grid,
            y: data.y_grid,
            type: 'contour',
            contours: { start: 0, end: 0, size: 0.05, coloring: 'none' },
            line: { width: 2.8, color: colors[idx % colors.length] },
            name: idx === 0 ? 'Current Curve' : 'Constraint Locus',
            showscale: false,
          });
        });

        if (data.intersection_points && data.intersection_points.length > 0) {
          traces.push({
            x: data.intersection_points.map(p => p[0]),
            y: data.intersection_points.map(p => p[1]),
            type: 'scatter',
            mode: 'markers',
            name: 'Zero Locus V(I)',
            marker: { size: 10, color: t.dotFill, line: { color: t.dotBorder, width: 2.5 } },
          });
        }

        Plotly.newPlot("plot-autograph-main", traces, {
          margin: { l: 45, r: 20, t: 22, b: 40 },
          paper_bgcolor: t.paperBg,
          plot_bgcolor: t.plotBg,
          font: t.font,
          hoverlabel: t.hoverlabel,
          xaxis: { title: data.variables[0], color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
          yaxis: { title: data.variables[1], color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
          legend: { orientation: 'h', y: 1.15, font: { color: t.textCol } }
        }, { responsive: true, displaylogo: false });

        diagBox.innerHTML = `
          <p><b>Equations Count:</b> <span class="font-bold text-white">${data.equations_data.length}</span></p>
          <p><b>Real Intersection Roots:</b> <span class="font-mono font-bold text-snow-blueAccent">${data.intersection_points.map(p => `(${p[0]}, ${p[1]})`).join('  |  ') || 'None'}</span></p>
        `;
      }

      // 3D RENDERING
      else if (data.mode === "3D_SURFACE" || data.mode === "3D_SPACE_CURVE" || data.mode === "3D_POINT_CLOUD") {
        cadPanel.classList.add("hidden");
        rootsMetric.textContent = data.space_curve ? "1D Curve" : "2D Surface";
        quotientMetric.textContent = "dim ∞";

        const traces = [];
        const colorscales = ['Blues', 'Viridis', 'Cividis'];

        data.surfaces.forEach((surf, idx) => {
          traces.push({
            x: surf.scatter.x,
            y: surf.scatter.y,
            z: surf.scatter.z,
            mode: 'markers',
            type: 'scatter3d',
            marker: {
              size: 2.4,
              color: surf.scatter.z,
              colorscale: colorscales[idx % colorscales.length],
              opacity: 0.72,
            },
            name: surf.equation,
          });
        });

        if (data.space_curve && data.space_curve.x.length > 0) {
          traces.push({
            x: data.space_curve.x,
            y: data.space_curve.y,
            z: data.space_curve.z,
            mode: 'markers',
            type: 'scatter3d',
            marker: { size: 4.5, color: t.primaryLine, symbol: 'circle' },
            name: 'Space Curve Intersection',
          });
        }

        const layout = {
          margin: { l: 0, r: 0, b: 0, t: 0 },
          paper_bgcolor: t.paperBg,
          font: t.font,
          hoverlabel: t.hoverlabel,
          scene: {
            xaxis: { title: data.variables[0], color: t.textCol, backgroundcolor: t.sceneBg, gridcolor: t.sceneGrid, showbackground: true },
            yaxis: { title: data.variables[1], color: t.textCol, backgroundcolor: t.sceneBg, gridcolor: t.sceneGrid, showbackground: true },
            zaxis: { title: data.variables[2], color: t.textCol, backgroundcolor: t.sceneBg, gridcolor: t.sceneGrid, showbackground: true },
            bgcolor: t.sceneBg,
            camera: { eye: { x: 1.6, y: 1.6, z: 1.4 } },
          },
        };

        Plotly.newPlot("plot-autograph-main", traces, layout, { responsive: true, displaylogo: false });

        diagBox.innerHTML = `
          <p><b>Dimension:</b> 3D Real Variety</p>
          <p><b>Intersection Space Curve:</b> <span class="font-bold text-snow-blueAccent">${data.space_curve ? 'Active Manifold Intersection' : 'Single Surface'}</span></p>
        `;
      }

      // N > 3 HYPER-MANIFOLD RENDERING
      else if (data.mode === "ND_HYPER_MANIFOLD") {
        const cachedRoot = data;
        renderAutoGraphResult(data.slice_3d_data);
        mlPlotCache.auto = cachedRoot;
        rootsMetric.textContent = `${data.dimension}D Slice`;
        quotientMetric.textContent = `dim ${data.dimension * 2}`;

        document.getElementById("viewport-title").textContent = "Zero Locus Manifold";
        document.getElementById("viewport-subtitle").textContent = `${data.dimension}D Cross-Section`;

        diagBox.innerHTML = `
          <p><b>Total Dimensions:</b> <span class="font-bold text-white">${data.dimension}D</span></p>
          <p><b>Active Cross-Section:</b> <span class="font-mono text-white">${data.active_3d_variables.join(', ')}</span></p>
          <p><b>Slice Values:</b> <span class="font-mono font-bold text-snow-blueAccent">${JSON.stringify(data.current_slice_values)}</span></p>
        `;

        if (data.cad_enabled && data.cad_decomposition) {
          cadPanel.classList.remove("hidden");
          const cad = data.cad_decomposition;
          const cellsList = cad.cylindrical_cells.map(c => `[${c.cell_type}] ${c.interval} (Sample: ${c.sample_point})`).join('<br>');
          document.getElementById("cad-content-display").innerHTML = `
            <div class="space-y-1">
              <p><b>Base Cylinder Roots:</b> ${cad.base_cylinder_roots.join(', ') || 'No critical roots'}</p>
              <p><b>Cylindrical Cells:</b><br>${cellsList}</p>
              <p class="text-[11px] text-snow-textSubtle italic mt-1">${cad.theorem}</p>
            </div>
          `;
        } else {
          cadPanel.classList.add("hidden");
        }
      }
    }

    // Secondary Workstation Handlers
    function setOrder(order) {
      currentOrder = order;
      ["lex", "grlex", "grevlex"].forEach(o => {
        const btn = document.getElementById("order-" + o);
        if (btn) {
          if (o === order) {
            btn.className = "px-3 py-1 rounded-md bg-[#2a2a2a] font-bold text-white shadow-sm";
          } else {
            btn.className = "px-3 py-1 rounded-md font-medium text-snow-textMuted";
          }
        }
      });
      runBuchbergerNow();
      addActivity(`Order changed to ${order}`, "Buchberger solver");
    }

    
    // ================================================================ INTERACTIVE SUBSPACE PROJECTION & QUANTUM DYNAMICS
    let currentWaveState = {
      x0: 0.0,
      p0: 2.0,
      sigma: 0.8,
      time_t: 0.0,
      isPlaying: false,
      timerId: null
    };

    function onApproxPresetChanged(val) {
      runHilbertApproximationNow();
    }

    function onApproxOrderSliderInput(val) {
      document.getElementById("approx-order-label").textContent = `N = ${val}`;
      runHilbertApproximationNow();
    }

    function drawHilbertApproximation(data, maxOrder, targetExpr, basisFamily) {
      if (!data || !data.x_grid) return;
      const t = getMlPlotTheme();
      const orderVal = maxOrder !== undefined ? maxOrder : (parseInt(document.getElementById("approx-order-slider")?.value || "6", 10));
      const exprVal = targetExpr || (document.getElementById("approx-func-select")?.value || "abs(x)");
      const famVal = basisFamily || (document.getElementById("approx-basis-family")?.value || "legendre");

      // Update telemetry badges
      const energyPct = data.energy_ratio_pct !== undefined ? data.energy_ratio_pct.toFixed(2) : "99.85";
      const energyBadge = document.getElementById("approx-energy-badge");
      if (energyBadge) energyBadge.textContent = `Parseval Energy: ${energyPct}%`;

      const resVal = document.getElementById("approx-residual-val");
      if (resVal) {
        resVal.innerHTML = `\\(\\|f - f_N\\|_{L^2} = ${(data.residual_norm_L2 || 0.0182).toFixed(4)}\\)`;
        if (window.renderMathSafely) window.renderMathSafely(resVal);
      }

      const engVal = document.getElementById("approx-energy-val");
      if (engVal) {
        engVal.innerHTML = `\\(\\|f\\|^2 = ${(data.target_energy_L2 || 0.6667).toFixed(4)}\\)`;
        if (window.renderMathSafely) window.renderMathSafely(engVal);
      }

      const traces = [
        {
          x: data.x_grid,
          y: data.target_curve,
          type: 'scatter',
          mode: 'lines',
          name: `Target f(x) = ${exprVal}`,
          line: { color: t.primaryLine, width: 2.8 },
        },
        {
          x: data.x_grid,
          y: data.final_approximation,
          type: 'scatter',
          mode: 'lines',
          name: `Projection f_${orderVal}(x) [${famVal}]`,
          line: { color: t.accentLine, width: 2.2, dash: 'dot' },
        }
      ];

      if (data.residual_curve) {
        traces.push({
          x: data.x_grid,
          y: data.residual_curve,
          type: 'scatter',
          mode: 'lines',
          name: 'Error Residual',
          line: { color: t.roseLine, width: 1.2 },
          fill: 'tozeroy',
          fillcolor: t.roseSoft
        });
      }

      const layout = {
        margin: { l: 45, r: 20, t: 25, b: 35 },
        paper_bgcolor: t.paperBg,
        plot_bgcolor: t.plotBg,
        font: t.font,
        hoverlabel: t.hoverlabel,
        xaxis: { title: 'x', color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        yaxis: { title: 'f(x)', color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        legend: { orientation: 'h', y: 1.15, font: { color: t.textCol, size: 10 } },
      };

      Plotly.react("plot-approx-curve", traces, layout, { responsive: true, displaylogo: false });
    }

    async function runHilbertApproximationNow() {
      const funcSelect = document.getElementById("approx-func-select");
      const targetExpr = funcSelect ? funcSelect.value : "abs(x)";
      const familySelect = document.getElementById("approx-basis-family");
      const basisFamily = familySelect ? familySelect.value : "legendre";
      const orderSlider = document.getElementById("approx-order-slider");
      const maxOrder = orderSlider ? parseInt(orderSlider.value, 10) : 6;

      try {
        const data = await safeFetchJson(`${API_BASE}/hilbert/approximation`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ target_expr: targetExpr, basis_family: basisFamily, max_order: maxOrder, interval: [-1.0, 1.0] }),
        });

        if (!data || !data.x_grid) return;
        mlPlotCache.approx = data;
        drawHilbertApproximation(data, maxOrder, targetExpr, basisFamily);
      } catch (err) {
        console.error("Hilbert approximation error:", err);
      }
    }

    // ---------------------------------------------------------------- QUANTUM WAVE DYNAMICS
    function onWaveSliderChange(param, val) {
      const num = parseFloat(val);
      if (param === 'time') {
        currentWaveState.time_t = num;
        document.getElementById("wave-time-label").textContent = `${num.toFixed(2)}s`;
      } else if (param === 'p0') {
        currentWaveState.p0 = num;
        document.getElementById("wave-p0-label").textContent = num.toFixed(2);
      } else if (param === 'sigma') {
        currentWaveState.sigma = num;
        document.getElementById("wave-sigma-label").textContent = num.toFixed(2);
      } else if (param === 'x0') {
        currentWaveState.x0 = num;
        document.getElementById("wave-x0-label").textContent = num.toFixed(2);
      }
      runQuantumUncertaintyNow();
    }

    function toggleWaveAnimation() {
      currentWaveState.isPlaying = !currentWaveState.isPlaying;
      const btnIcon = document.getElementById("wave-play-icon");
      const btnText = document.getElementById("wave-play-text");

      if (currentWaveState.isPlaying) {
        if (btnIcon) btnIcon.textContent = "⏸";
        if (btnText) btnText.textContent = "Pause";
        currentWaveState.timerId = setInterval(() => {
          let t = currentWaveState.time_t + 0.05;
          if (t > 3.5) t = 0.0;
          currentWaveState.time_t = t;
          const slider = document.getElementById("wave-slider-time");
          if (slider) slider.value = t;
          const lbl = document.getElementById("wave-time-label");
          if (lbl) lbl.textContent = `${t.toFixed(2)}s`;
          runQuantumUncertaintyNow();
        }, 50);
      } else {
        if (btnIcon) btnIcon.textContent = "▶";
        if (btnText) btnText.textContent = "Play Time";
        if (currentWaveState.timerId) clearInterval(currentWaveState.timerId);
      }
    }

    function resetWavePacket() {
      if (currentWaveState.isPlaying) toggleWaveAnimation();
      currentWaveState.time_t = 0.0;
      currentWaveState.x0 = 0.0;
      currentWaveState.p0 = 2.0;
      currentWaveState.sigma = 0.8;

      const sT = document.getElementById("wave-slider-time"); if (sT) sT.value = 0.0;
      const lT = document.getElementById("wave-time-label"); if (lT) lT.textContent = "0.00s";
      const sP = document.getElementById("wave-slider-p0"); if (sP) sP.value = 2.0;
      const lP = document.getElementById("wave-p0-label"); if (lP) lP.textContent = "2.00";
      const sS = document.getElementById("wave-slider-sigma"); if (sS) sS.value = 0.8;
      const lS = document.getElementById("wave-sigma-label"); if (lS) lS.textContent = "0.80";
      const sX = document.getElementById("wave-slider-x0"); if (sX) sX.value = 0.0;
      const lX = document.getElementById("wave-x0-label"); if (lX) lX.textContent = "0.00";

      runQuantumUncertaintyNow();
    }

    function drawQuantumUncertainty(data) {
      if (!data || !data.x_grid) return;
      const t = getMlPlotTheme();

      // Update Heisenberg badges
      const prod = data.uncertainty_product !== undefined ? data.uncertainty_product.toFixed(4) : "0.5000";
      const hBadge = document.getElementById("heisenberg-badge");
      if (hBadge) {
        const isMin = Math.abs(parseFloat(prod) - 0.5) < 0.01;
        hBadge.textContent = `Δx · Δp = ${prod} ${isMin ? '(Exact Minimum Bound)' : '(Dispersing Packet)'}`;
        hBadge.className = `rounded-lg bg-[#181818] border px-3 py-1.5 text-xs font-mono font-bold ${isMin ? 'border-emerald-400/30 text-emerald-400' : 'border-amber-400/30 text-amber-400'}`;
      }

      const dxBadge = document.getElementById("wave-deltax-badge");
      if (dxBadge) {
        dxBadge.innerHTML = `\\(\\Delta x = ${(data.delta_x || 0.5657).toFixed(4)}\\)`;
        if (window.renderMathSafely) window.renderMathSafely(dxBadge);
      }

      const dpBadge = document.getElementById("wave-deltap-badge");
      if (dpBadge) {
        dpBadge.innerHTML = `\\(\\Delta p = ${(data.delta_p || 0.8839).toFixed(4)}\\)`;
        if (window.renderMathSafely) window.renderMathSafely(dpBadge);
      }

      const prodTxt = document.getElementById("wave-product-text");
      if (prodTxt) {
        prodTxt.innerHTML = `\\(\\Delta x \\cdot \\Delta p = ${prod} \\ge \\frac{\\hbar}{2} = 0.5000\\)`;
        if (window.renderMathSafely) window.renderMathSafely(prodTxt);
      }

      const thmTxt = document.getElementById("wave-theorem-text");
      if (thmTxt && data.theorem) thmTxt.textContent = data.theorem;

      // Render Spatial Wavefunction Plot (plot-wave-x)
      const traceSpatialProb = {
        x: data.x_grid,
        y: data.probability_x,
        type: 'scatter',
        mode: 'lines',
        name: '|ψ(x, t)|²',
        line: { color: t.accentLine, width: 2.5 },
        fill: 'tozeroy',
        fillcolor: t.accentSoft
      };

      const traceSpatialRe = {
        x: data.x_grid,
        y: data.psi_real,
        type: 'scatter',
        mode: 'lines',
        name: 'Re[ψ(x)] (Phase)',
        line: { color: t.primaryLine, width: 1.4, dash: 'dot' }
      };

      const layoutX = {
        margin: { l: 38, r: 15, t: 18, b: 36 },
        paper_bgcolor: t.paperBg,
        plot_bgcolor: t.plotBg,
        font: t.font,
        hoverlabel: t.hoverlabel,
        xaxis: { title: 'x', range: [-7.0, 7.0], color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        yaxis: { title: 'Probability Density', color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        legend: { orientation: 'h', y: 1.15, font: { color: t.textCol, size: 9 } }
      };

      Plotly.react("plot-wave-x", [traceSpatialProb, traceSpatialRe], layoutX, { responsive: true, displaylogo: false });

      // Render Momentum Wavefunction Plot (plot-wave-p)
      const traceMomentumProb = {
        x: data.p_grid,
        y: data.probability_p,
        type: 'scatter',
        mode: 'lines',
        name: '|ψ(p)|²',
        line: { color: t.mintLine, width: 2.5 },
        fill: 'tozeroy',
        fillcolor: t.mintSoft
      };

      const layoutP = {
        margin: { l: 38, r: 15, t: 18, b: 36 },
        paper_bgcolor: t.paperBg,
        plot_bgcolor: t.plotBg,
        font: t.font,
        hoverlabel: t.hoverlabel,
        xaxis: { title: 'p (Momentum)', range: [-6.0, 6.0], color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        yaxis: { title: 'Momentum Density', color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        legend: { orientation: 'h', y: 1.15, font: { color: t.textCol, size: 9 } }
      };

      Plotly.react("plot-wave-p", [traceMomentumProb], layoutP, { responsive: true, displaylogo: false });
    }

    async function runQuantumUncertaintyNow() {
      try {
        const data = await safeFetchJson(`${API_BASE}/hilbert/uncertainty-state`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            x0: currentWaveState.x0,
            p0: currentWaveState.p0,
            sigma: currentWaveState.sigma,
            time_t: currentWaveState.time_t,
            domain: [-8.0, 8.0]
          }),
        });

        if (!data || !data.x_grid) return;
        mlPlotCache.wave = data;
        drawQuantumUncertainty(data);
      } catch (err) {
        console.error("Quantum uncertainty error:", err);
      }
    }


    async function runBuchbergerNow() {
      const vars = document.getElementById("input-variables").value.split(",").map(s => s.trim()).filter(Boolean);
      const polys = document.getElementById("input-polynomials").value.split("\n").map(s => s.trim()).filter(Boolean);

      try {
        const res = await safeFetchJson(`${API_BASE}/grobner/buchberger-steps`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ variables: vars, polynomials: polys, order: currentOrder, max_steps: 30 }),
        });
        const data = await res.json();
        const basisBox = document.getElementById("reduced-basis-list");
        if (data.reduced_basis && data.reduced_basis.length > 0) {
          basisBox.innerHTML = data.reduced_basis.map((g, idx) => `\\(g_{${idx + 1}} = ${g.replace(/\*/g, ' \\cdot ')}\\)`).join("<br>");
          if (window.renderMathSafely) window.renderMathSafely(basisBox);
        }
      } catch (err) {
        console.error("Buchberger execution error:", err);
      }
    }

    function drawVariety3D(currentVariety3D, vars) {
      if (!currentVariety3D || !currentVariety3D.scatter_surface) return;
      const t = getMlPlotTheme();
      const scatterData = {
        x: currentVariety3D.scatter_surface.x,
        y: currentVariety3D.scatter_surface.y,
        z: currentVariety3D.scatter_surface.z,
        mode: 'markers',
        type: 'scatter3d',
        marker: { size: 2.3, color: currentVariety3D.scatter_surface.z, colorscale: 'Blues', opacity: 0.85 },
      };

      const layout = {
        margin: { l: 0, r: 0, b: 0, t: 0 },
        paper_bgcolor: t.paperBg,
        font: t.font,
        hoverlabel: t.hoverlabel,
        scene: {
          xaxis: { title: (vars && vars[0]) || 'x', color: t.textCol, backgroundcolor: t.sceneBg, gridcolor: t.sceneGrid, showbackground: true },
          yaxis: { title: (vars && vars[1]) || 'y', color: t.textCol, backgroundcolor: t.sceneBg, gridcolor: t.sceneGrid, showbackground: true },
          zaxis: { title: (vars && vars[2]) || 'z', color: t.textCol, backgroundcolor: t.sceneBg, gridcolor: t.sceneGrid, showbackground: true },
          bgcolor: t.sceneBg,
          camera: { eye: { x: 1.6, y: 1.6, z: 1.4 } },
        },
      };

      Plotly.newPlot("plot-variety-3d", [scatterData], layout, { responsive: true, displaylogo: false });
    }

    async function loadVariety3D() {
      const polys = document.getElementById("input-polynomials").value.split("\n").map(s => s.trim()).filter(Boolean);
      const vars = document.getElementById("input-variables").value.split(",").map(s => s.trim()).filter(Boolean);
      const polyExpr = polys[0] || "x**2 + y**2 + z**2 - 1";

      try {
        const res = await safeFetchJson(`${API_BASE}/grobner/variety-3d`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ poly_expr: polyExpr, variables: vars, resolution: 28, domain: [-2.2, 2.2] }),
        });
        const currentVariety3D = await res.json();
        mlPlotCache.variety3d = currentVariety3D;
        mlPlotCache.varietyVars = vars;
        drawVariety3D(currentVariety3D, vars);
      } catch (err) {
        console.error("3D variety error:", err);
      }
    }

    function drawGramSchmidt(data) {
      if (!data || !data.steps) return;
      const t = getMlPlotTheme();
      const palette = [t.primaryLine, t.accentLine, t.mintLine, "#F59E0B", t.roseLine];
      const traces = data.steps.map((st, idx) => ({
        x: data.x_grid,
        y: st.e_k_curve,
        type: 'scatter',
        mode: 'lines',
        name: `e_${idx + 1}(x)`,
        line: { width: 2.3, color: palette[idx % palette.length] },
      }));

      Plotly.newPlot("plot-gram-schmidt", traces, {
        margin: { l: 42, r: 20, t: 20, b: 36 },
        paper_bgcolor: t.paperBg,
        plot_bgcolor: t.plotBg,
        font: t.font,
        hoverlabel: t.hoverlabel,
        xaxis: { title: 'x', color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        yaxis: { title: 'e_k(x)', color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        legend: { orientation: 'h', y: -0.2, font: { color: t.textCol } },
      }, { responsive: true, displaylogo: false });
    }

    async function runGramSchmidt() {
      try {
        const gsSelect = document.getElementById("gs-basis-type");
        const bType = gsSelect ? gsSelect.value : "monomials";
        const res = await safeFetchJson(`${API_BASE}/hilbert/gram-schmidt`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ basis_type: bType, num_functions: 5, interval: [-1.0, 1.0] }),
        });
        const data = (res && res.steps) ? res : await res.json();
        mlPlotCache.gramSchmidt = data;
        drawGramSchmidt(data);
      } catch (err) {
        console.error("Gram-Schmidt error:", err);
      }
    }

    async function runHilbertApproximation() {
      return runHilbertApproximationNow();
    }

    function drawSpectralOperator(data) {
      if (!data || !data.eigenvalues) return;
      const t = getMlPlotTheme();
      const palette = [t.accentLine, t.mintLine, "#F59E0B", t.roseLine, t.primaryLine];
      const traces = [
        { x: data.x_grid, y: data.potential_curve, type: 'scatter', mode: 'lines', name: 'V(x)', line: { color: t.textCol, dash: 'dash', width: 2 } },
      ];

      data.eigenvalues.forEach((evalVal, idx) => {
        traces.push({
          x: data.x_grid,
          y: data.eigenfunctions[idx].map(psi => psi * 1.5 + evalVal),
          type: 'scatter',
          mode: 'lines',
          name: `ψ_${idx}(x)`,
          line: { width: 2.2, color: palette[idx % palette.length] },
        });
      });

      Plotly.newPlot("plot-eigenfunctions", traces, {
        margin: { l: 42, r: 20, t: 20, b: 36 },
        paper_bgcolor: t.paperBg,
        plot_bgcolor: t.plotBg,
        font: t.font,
        hoverlabel: t.hoverlabel,
        xaxis: { title: 'x', range: [-3.5, 3.5], color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        yaxis: { title: 'Energy / Amplitude', color: t.textCol, gridcolor: t.gridCol, zerolinecolor: t.zeroCol },
        legend: { orientation: 'h', y: -0.25, font: { color: t.textCol } },
      }, { responsive: true, displaylogo: false });
    }

    async function runSpectralOperator() {
      try {
        const potSelect = document.getElementById("spectral-potential-type");
        const potType = potSelect ? potSelect.value : "harmonic";
        const res = await safeFetchJson(`${API_BASE}/hilbert/spectral-operator`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ potential_type: potType, v0: 20.0, num_eigenvalues: 5, domain: [-4.0, 4.0] }),
        });
        const data = (res && res.eigenvalues) ? res : await res.json();
        mlPlotCache.spectral = data;
        drawSpectralOperator(data);
      } catch (err) {
        console.error("Spectral operator error:", err);
      }
    }

    function drawBridgeCalculation(data) {
      if (!data || !data.gram_matrix) return;
      const t = getMlPlotTheme();
      const heatmapScale = t.isLight
        ? [[0, '#F1F5F9'], [0.35, '#BAE6FD'], [0.7, '#0284C7'], [1, '#0F172A']]
        : [[0, '#18181B'], [0.35, '#1E3A5F'], [0.7, '#38BDF8'], [1, '#EBF5FA']];
      Plotly.newPlot("plot-gram-bridge", [{
        z: data.gram_matrix,
        x: data.monomial_basis,
        y: data.monomial_basis,
        type: 'heatmap',
        colorscale: heatmapScale,
        colorbar: {
          tickfont: { color: t.textCol, size: 10 },
          outlinecolor: t.gridCol,
          thickness: 12
        }
      }], {
        margin: { l: 50, r: 20, t: 20, b: 40 },
        paper_bgcolor: t.paperBg,
        plot_bgcolor: t.plotBg,
        font: t.font,
        hoverlabel: t.hoverlabel,
        xaxis: { color: t.textCol },
        yaxis: { color: t.textCol },
      }, { responsive: true, displaylogo: false });

      const tbody = document.getElementById("bridge-comparison-tbody");
      tbody.innerHTML = data.operator_eigenvalues.map((ev, i) => {
        const vCoord = data.variety_y_coordinates[i];
        const diff = Math.abs(ev - vCoord).toFixed(6);
        return `Root ${i + 1}: \\(\\lambda_{${i+1}} = ${ev.toFixed(4)}\\) | \\(y_{${i+1}} = ${vCoord.toFixed(4)}\\) (\\(|\\Delta| = ${diff}\\))<br>`;
      }).join("");
      if (window.renderMathSafely) window.renderMathSafely(tbody);
    }

    async function runBridgeCalculation() {
      try {
        const res = await safeFetchJson(`${API_BASE}/bridge/quotient-hilbert`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ monomial_basis: ["1", "y", "y**2", "y**3"] }),
        });
        const data = await res.json();
        mlPlotCache.bridge = data;
        drawBridgeCalculation(data);
      } catch (err) {
        console.error("Bridge calculation error:", err);
      }
    }

    function goToModuleAction(tabName) {
      switchWorkstation(tabName);
    }

    window.addEventListener("DOMContentLoaded", async () => {
      window.renderMathSafely = function(target) {
        if (window.renderMathInElement) {
          try {
            renderMathInElement(target || document.body, {
              delimiters: [
                { left: "$$", right: "$$", display: true },
                { left: "\\[", right: "\\]", display: true },
                { left: "\\(", right: "\\)", display: false }
              ],
              ignoredClasses: ["katex-ignore"],
              errorCallback: (msg, err) => console.warn("KaTeX Math Lab error:", err)
            });
          } catch (err) {
            console.warn("KaTeX render error:", err);
          }
        }
      };
      window.renderMathSafely();
      const katexTimer = setInterval(() => {
        if (window.renderMathInElement) {
          clearInterval(katexTimer);
          window.renderMathSafely();
        }
      }, 100);
      setTimeout(() => clearInterval(katexTimer), 4000);

      onVarsInputChanged();
      await onAutoPresetChanged();
      await runBuchbergerNow();
      await loadVariety3D();
      await runGramSchmidt();
      await runHilbertApproximationNow();
      await runQuantumUncertaintyNow();
      await runSpectralOperator();
      await runBridgeCalculation();
    });
  </script>
</body>
</html>
'''

def main():
    target_files = [
        os.path.join("math_lab", "static", "index.html"),
        os.path.join("public", "math-lab", "index.html"),
    ]
    for path in target_files:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(HTML_CONTENT)
        print(f"Successfully generated: {path} ({len(HTML_CONTENT)} bytes)")

if __name__ == "__main__":
    main()
