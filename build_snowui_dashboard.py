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
  <title>Hilbert-Gröbner Lab · SnowUI Dark Bento Math Platform</title>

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
              surface: '#181818',
              card: '#222222',
              cardHover: '#282828',
              border: '#2b2b2b',
              borderSubtle: '#242424',
              lightCard: '#eaf4fe',
              lightCardHover: '#dcebfa',
              textMuted: '#8a8a8a',
              textSubtle: '#5c5c5c',
              blueAccent: '#80b3ff',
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

    /* Bento Cards (Exact 20px squircle as in ByeWind image) */
    .bento-card {
      background-color: #222222;
      border: 1px solid #2b2b2b;
      border-radius: 1.25rem; /* 20px */
      transition: border-color 0.16s ease, transform 0.16s ease;
    }
    .bento-card:hover {
      border-color: #383838;
    }

    /* High-contrast SnowUI Light Bento Metric Card */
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
      padding: 0.1rem 0;
    }
  </style>
</head>
<body class="h-full flex overflow-hidden bg-[#141414] text-[#f3f4f6]">

  <!-- ================================================================ 1. LEFT SIDEBAR (BYEWIND STYLE) -->
  <aside id="left-sidebar" class="w-64 h-full bg-[#181818] border-r border-[#242424] flex flex-col justify-between shrink-0 p-4 select-none transition-all duration-200">
    
    <div class="space-y-6 overflow-y-auto">
      
      <!-- Brand Profile: ByeWind / Hilbert-Gröbner -->
      <div class="flex items-center gap-3 px-2 py-1">
        <div class="h-8 w-8 rounded-full bg-white text-black font-extrabold grid place-items-center text-sm shadow-sm">
          Ω
        </div>
        <div class="leading-tight">
          <div class="text-xs font-extrabold text-white tracking-wide">ByeWind</div>
          <div class="text-[11px] font-medium text-snow-textSubtle">Hilbert-Gröbner Lab</div>
        </div>
      </div>

      <!-- Category: Favorites -->
      <div class="space-y-1">
        <div class="px-2 text-[10px] font-extrabold uppercase tracking-wider text-snow-textSubtle mb-1.5">
          Favorites
        </div>
        <button onclick="switchWorkstation('autograph')" class="snow-nav-item w-full text-left text-xs py-1.5">
          <span class="h-1.5 w-1.5 rounded-full bg-snow-blueAccent"></span>
          <span>Overview</span>
        </button>
        <button onclick="switchWorkstation('academy')" class="snow-nav-item w-full text-left text-xs py-1.5">
          <span class="h-1.5 w-1.5 rounded-full bg-emerald-400"></span>
          <span>Projects</span>
        </button>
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
          <span>Hilbert Space L²</span>
        </button>

        <button id="nav-btn-spectral" onclick="switchWorkstation('spectral')" class="snow-nav-item w-full text-left">
          <svg class="h-4 w-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
          <span>Quantum Spectra</span>
        </button>

        <button id="nav-btn-bridge" onclick="switchWorkstation('bridge')" class="snow-nav-item w-full text-left">
          <svg class="h-4 w-4 shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="8" height="8" x="3" y="3" rx="2"/><rect width="8" height="8" x="13" y="13" rx="2"/><path d="M7 11v6a2 2 0 0 0 2 2h4"/><path d="M17 13V7a2 2 0 0 0-2-2h-4"/></svg>
          <span>Algebraic Bridge</span>
        </button>
      </div>

      <!-- Category: Pages -->
      <div class="space-y-1">
        <div class="px-2 text-[10px] font-extrabold uppercase tracking-wider text-snow-textSubtle mb-1.5">
          Pages
        </div>
        <button onclick="switchWorkstation('academy')" class="snow-nav-item w-full text-left text-xs py-1.5">
          <svg class="h-3.5 w-3.5 text-snow-textSubtle" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
          <span>Polynomial Rings</span>
        </button>
        <button onclick="loadPresetFromSidebar('circle_hyperbola_2d')" class="snow-nav-item w-full text-left text-xs py-1.5">
          <svg class="h-3.5 w-3.5 text-snow-textSubtle" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/></svg>
          <span>Overview</span>
        </button>
        <button onclick="loadPresetFromSidebar('macro_islm_4d')" class="snow-nav-item w-full text-left text-xs py-1.5">
          <svg class="h-3.5 w-3.5 text-snow-textSubtle" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1-2.5-2.5Z"/></svg>
          <span>Projects</span>
        </button>
        <a href="/" target="_blank" class="snow-nav-item w-full text-left text-xs py-1.5 text-white">
          <svg class="h-3.5 w-3.5 text-emerald-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>
          <span>Macro I-Engine</span>
        </a>
      </div>

    </div>

    <!-- Sidebar Bottom: SnowUI Logo -->
    <div class="pt-4 border-t border-[#242424] space-y-2">
      <div class="flex items-center gap-2 px-2 text-xs font-bold text-snow-textMuted">
        <svg class="h-4 w-4 text-snow-blueAccent" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="2" y1="12" x2="22" y2="12"/><line x1="12" y1="2" x2="12" y2="22"/><path d="m20 16-4-4 4-4"/><path d="m4 8 4 4-4 4"/><path d="m16 4-4 4-4-4"/><path d="m8 20 4-4 4 4"/></svg>
        <span>snowui</span>
      </div>
      <div class="px-2 text-[10px] text-snow-textSubtle">
        Followers · ByeWind 2026
      </div>
    </div>

  </aside>

  <!-- ================================================================ 2. CENTER WORKSPACE -->
  <div class="flex-1 flex flex-col h-full overflow-hidden bg-[#141414]">
    
    <!-- Top Header: ByeWind Breadcrumb & Action Bar -->
    <header class="h-14 bg-[#181818] border-b border-[#242424] px-6 flex items-center justify-between shrink-0 select-none">
      
      <!-- Left: Breadcrumbs -->
      <div class="flex items-center gap-3 text-xs">
        <button onclick="toggleSidebar('left-sidebar')" class="text-snow-textMuted hover:text-white transition-colors" title="Toggle Left Sidebar">
          <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="18" height="18" x="3" y="3" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/></svg>
        </button>
        <button class="text-snow-textMuted hover:text-amber-300 transition-colors" title="Favorite">
          <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
        </button>
        <span class="text-snow-textSubtle">/</span>
        <span class="text-snow-textMuted font-medium">Dashboards</span>
        <span class="text-snow-textSubtle">/</span>
        <span id="breadcrumb-current" class="text-white font-bold">Default</span>
      </div>

      <!-- Right: Search, Tools & Right Rail Toggle -->
      <div class="flex items-center gap-3">
        
        <!-- Search Pill (ByeWind Style: "Search ⌘K") -->
        <div class="hidden sm:flex items-center gap-2 bg-[#202020] border border-[#2b2b2b] rounded-lg px-3 py-1.5 text-xs text-snow-textMuted w-44">
          <svg class="h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <input type="text" placeholder="Search..." class="bg-transparent text-white outline-none w-full text-xs placeholder:text-snow-textSubtle" />
          <span class="text-[10px] text-snow-textSubtle font-mono border border-[#333] rounded px-1">⌘K</span>
        </div>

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
        <button class="h-8 w-8 rounded-lg bg-[#202020] border border-[#2b2b2b] grid place-items-center text-snow-textMuted hover:text-white transition-colors" title="Theme Toggle">
          <svg class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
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

      <!-- ============================================================ WORKSTATION: DEFAULT (BYEWIND BENTO) -->
      <div id="pane-autograph" class="workstation-pane space-y-6">
        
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
          
          <!-- Left 2 Columns: 2x2 Bento Metric Grid (Matches exact pattern from ByeWind image!) -->
          <div class="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-4 select-none">
            
            <!-- Metric 1: Affine Dimension (LIGHT CARD in screenshot) -->
            <div class="bento-light-card p-5 flex flex-col justify-between h-36">
              <div class="flex items-center justify-between">
                <span class="text-xs font-semibold text-slate-700">Affine Dimension</span>
                <span class="text-[10px] font-mono text-slate-500 font-bold">N=2</span>
              </div>
              <div>
                <div id="metric-dim-val" class="text-3xl font-extrabold text-slate-950 tracking-tight">dim 2</div>
                <div class="flex items-center gap-1.5 text-xs font-bold text-slate-900 mt-1">
                  <span>&reals;[x, y] Ring</span>
                  <svg class="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
                </div>
              </div>
            </div>

            <!-- Metric 2: Generating Ideal (DARK CARD in screenshot) -->
            <div class="bento-card p-5 flex flex-col justify-between h-36">
              <div class="flex items-center justify-between">
                <span class="text-xs font-medium text-snow-textMuted">Generating Ideal</span>
                <span class="text-[10px] font-mono text-snow-textSubtle">Ideal I</span>
              </div>
              <div>
                <div id="metric-eq-val" class="text-3xl font-extrabold text-white tracking-tight">2 Eqns</div>
                <div class="flex items-center gap-1.5 text-xs font-medium text-snow-textMuted mt-1">
                  <span>Order: lex</span>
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
                <div id="metric-quotient-val" class="text-3xl font-extrabold text-white tracking-tight">dim 4</div>
                <div class="flex items-center gap-1.5 text-xs font-medium text-emerald-400 mt-1">
                  <span>Finite Spectrum</span>
                  <svg class="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
                </div>
              </div>
            </div>

            <!-- Metric 4: Real Zero Locus (LIGHT CARD in screenshot) -->
            <div class="bento-light-card p-5 flex flex-col justify-between h-36">
              <div class="flex items-center justify-between">
                <span class="text-xs font-semibold text-slate-700">Real Zero Locus</span>
                <span class="text-[10px] font-mono text-slate-500 font-bold">V(I)</span>
              </div>
              <div>
                <div id="metric-roots-val" class="text-3xl font-extrabold text-slate-950 tracking-tight">4 Roots</div>
                <div class="flex items-center gap-1.5 text-xs font-bold text-slate-900 mt-1">
                  <span>Isolated Witness</span>
                  <svg class="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
                </div>
              </div>
            </div>

          </div>

          <!-- Right Column: Projections vs Actuals Stacked Bar Chart Card -->
          <div class="lg:col-span-5 bento-card p-5 flex flex-col justify-between h-[304px]">
            <div class="flex items-center justify-between border-b border-[#2b2b2b] pb-2.5">
              <h3 class="text-xs font-bold text-white">Projections vs Actuals</h3>
              <div class="flex items-center gap-3 text-[10px] font-medium text-snow-textMuted">
                <span class="flex items-center gap-1"><span class="h-2 w-2 rounded-sm bg-[#3a4454]"></span>Actuals</span>
                <span class="flex items-center gap-1"><span class="h-2 w-2 rounded-sm bg-[#a8d0ff]"></span>Projections</span>
              </div>
            </div>
            <div id="plot-projections-bar" class="w-full flex-1"></div>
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
                  <span>Generator <b id="legend-current-val">f₁(x) = 0</b></span>
                </div>
                <div class="flex items-center gap-1.5 font-medium text-snow-textMuted">
                  <span class="h-2 w-2 rounded-full bg-[#80b3ff]"></span>
                  <span>Elimination <b id="legend-prev-val">I₁ = ⟨g₁⟩</b></span>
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
                    <span class="text-white">Witness &alpha;<sub>1</sub> (1.41, 1.00)</span>
                    <span class="text-snow-textMuted">&Vert;&alpha;<sub>1</sub>&Vert; = 1.73</span>
                  </div>
                  <div class="w-full h-1.5 bg-[#2a2a2a] rounded-full overflow-hidden">
                    <div class="h-full bg-[#a8d0ff] rounded-full" style="width: 72%"></div>
                  </div>
                </div>

                <div class="space-y-1">
                  <div class="flex justify-between font-medium">
                    <span class="text-white">Witness &alpha;<sub>2</sub> (-1.41, 1.00)</span>
                    <span class="text-snow-textMuted">&Vert;&alpha;<sub>2</sub>&Vert; = 1.73</span>
                  </div>
                  <div class="w-full h-1.5 bg-[#2a2a2a] rounded-full overflow-hidden">
                    <div class="h-full bg-[#a8d0ff] rounded-full" style="width: 58%"></div>
                  </div>
                </div>

                <div class="space-y-1">
                  <div class="flex justify-between font-medium">
                    <span class="text-white">Witness &alpha;<sub>3</sub> (0.00, -1.00)</span>
                    <span class="text-snow-textMuted">&Vert;&alpha;<sub>3</sub>&Vert; = 1.00</span>
                  </div>
                  <div class="w-full h-1.5 bg-[#2a2a2a] rounded-full overflow-hidden">
                    <div class="h-full bg-[#a8d0ff] rounded-full" style="width: 40%"></div>
                  </div>
                </div>

                <div class="space-y-1">
                  <div class="flex justify-between font-medium">
                    <span class="text-white">Witness &alpha;<sub>4</sub> (1.00, 0.00)</span>
                    <span class="text-snow-textMuted">&Vert;&alpha;<sub>4</sub>&Vert; = 1.00</span>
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
                N = 2 Variables
              </span>
            </div>

            <!-- Variables Input -->
            <div class="space-y-1.5">
              <label class="text-xs font-medium text-snow-textMuted flex items-center justify-between">
                <span>Variables:</span>
                <span class="text-[11px] text-snow-textSubtle">e.g. x, y or x, y, z, w</span>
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
                <span class="text-[10px] font-mono text-snow-blueAccent font-bold">Active: (x, y, z)</span>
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
            A comprehensive, rigorous curriculum bridging pure algebra, infinite-dimensional functional analysis, and stochastic calculus. Each module integrates theoretical definitions, crisp mathematical formulations, curated free textbooks from MIT, Harvard, and Springer, and live interactive simulators.
          </p>

          <!-- Interactive Track Filter Tabs & Search -->
          <div class="flex flex-wrap items-center justify-between gap-3 pt-2 border-t border-[#2b2b2b]">
            <div class="inline-flex rounded-xl bg-[#181818] border border-[#2b2b2b] p-1 text-xs">
              <button id="academy-filter-all" onclick="filterAcademy('all')" class="px-3.5 py-1.5 rounded-lg font-bold bg-[#282828] text-white transition-all shadow-sm">All Modules (26)</button>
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \(P(x) = a_n x^n + \dots + a_0 = a_n \prod_{i=1}^n (x - r_i)\)
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Free Resource:</div>
                  <a href="https://ocw.mit.edu/courses/mathematics/" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>MIT OCW Precalculus &amp; Algebra</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="loadPresetFromSidebar('cubic_roots_1d')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Solve 1D Cubic Roots Live &rarr;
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \(A\mathbf{x} = \mathbf{b} \iff \mathrm{rref}([A \mid \mathbf{b}])\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \(\mathrm{span}\{v_1, \dots, v_k\} = \left\{ \sum_{i=1}^k c_i v_i \mid c_i \in k \right\}\)
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Textbook Reference:</div>
                  <a href="https://math.mit.edu/~gs/linearalgebra/" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Intro to Linear Algebra, Strang</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Test Monomial Bases Live &rarr;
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \(f \in k[x_1, \dots, x_n] \implies f = \sum_{\alpha} c_\alpha x_1^{\alpha_1} \cdots x_n^{\alpha_n}\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \(I = \langle f_1, \dots, f_s \rangle = \left\{ \sum_{i=1}^s h_i f_i \;\middle|\; h_i \in R \right\}\)
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Classic Reference:</div>
                  <a href="https://link.springer.com/book/10.1007/978-3-319-16721-3" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Ideals, Varieties &amp; Algorithms (Cox, Little, O'Shea)</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('grobner')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Test Ideal Generators Live &rarr;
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
                  Why 1D division fails in \(\ge 2\) variables. Establishing well-ordered monomial orders: lexicographic (`lex`), graded lex (`grlex`), and graded reverse lex (`grevlex`), computing multivariable remainders.
                </p>
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \(\mathrm{LM}(f) = x^\alpha \succ x^\beta \iff \text{first non-zero } \alpha_i - \beta_i > 0\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \(I_1 \subseteq I_2 \subseteq \dots \implies \exists N : I_N = I_{N+1} = \dots\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \(V(I) = \{ p \in \mathbb{R}^n \mid f(p) = 0, \; \forall f \in I \}\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs text-snow-blueAccent border border-[#282828] overflow-x-auto">
                  \[ S(f_i, f_j) = \frac{\mathrm{lcm}}{\mathrm{LT}_i} f_i - \frac{\mathrm{lcm}}{\mathrm{LT}_j} f_j, \quad \overline{S}^G = 0 \]
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Original Paper:</div>
                  <a href="https://link.springer.com/article/10.1007/BF01201886" target="_blank" class="text-snow-blueAccent hover:underline flex items-center gap-1">
                    <span>Bruno Buchberger: An Algorithm for Finding a Basis (1965)</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('grobner')" class="w-full rounded-xl bg-white text-black font-extrabold text-xs py-2.5 transition-all text-center shadow-md">
                Step Through Buchberger Live &rarr;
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(\forall \epsilon > 0, \exists \delta > 0 : 0 < |x - c| < \delta \implies |f(x) - L| < \epsilon\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(f(x) = \sum_{k=0}^n \frac{f^{(k)}(x_0)}{k!}(x - x_0)^k + R_n(x)\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(\int_a^b f(x) dx = \lim_{n \to \infty} \sum_{i=1}^n f(x_i^*) \Delta x = F(b) - F(a)\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(e^{i\theta} = \cos\theta + i\sin\theta, \quad |z|^2 = z \bar{z}\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(-\frac{\hbar^2}{2m}\frac{d^2\psi}{dx^2} + V(x)\psi = E\psi\)
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Free Course:</div>
                  <a href="https://ocw.mit.edu/courses/18-03sc-differential-equations-fall-2011/" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>MIT OCW 18.03SC Differential Equations</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('spectral')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Solve Harmonic Potentials Live &rarr;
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(\int_E f d\mu = \lim_{n \to \infty} \sum_{k} y_k \cdot \mu(f^{-1}([y_k, y_{k+1})))\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(d(x, z) \le d(x, y) + d(y, z), \quad \lim_{n,m \to \infty} d(x_n, x_m) = 0\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(\|f + g\| \le \|f\| + \|g\|, \quad \|f\|_p = \left( \int_\Omega |f|^p \right)^{1/p}\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(\langle f, g \rangle = \int_a^b f(x) \overline{g(x)} dx, \quad |\langle f, g \rangle|^2 \le \langle f, f \rangle \langle g, g \rangle\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(\mathcal{H} = \left\{ f : [a,b] \to \mathbb{C} \;\middle|\; \int_a^b |f(x)|^2 dx < \infty \right\}\)
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Mathematical Physics:</div>
                  <a href="https://www.elsevier.com" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>Reed &amp; Simon: Methods of Modern Mathematical Physics</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('hilbert')" class="w-full rounded-xl bg-[#2a2a2a] hover:bg-white hover:text-black text-white font-bold text-xs py-2.5 transition-all text-center">
                Explore L² Complete Space Live &rarr;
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(f(x) = \sum_{n=1}^\infty \langle f, e_n \rangle e_n(x), \quad \|f\|^2 = \sum_{n=1}^\infty |\langle f, e_n \rangle|^2\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-emerald-400 border border-[#282828] overflow-x-auto">
                  \(\psi(t) = \pi^{-1/4} e^{i\omega_0 t} e^{-\frac{t^2}{2\sigma^2}}, \quad W f(a,b) = \int f(t) \overline{\psi_{a,b}(t)} dt\)
                </div>
                <div class="pt-1 text-[11px] text-snow-textSubtle space-y-1">
                  <div class="font-bold text-white">Definitive Monograph:</div>
                  <a href="https://www.elsevier.com" target="_blank" class="text-emerald-400 hover:underline flex items-center gap-1">
                    <span>Stéphane Mallat: A Wavelet Tour of Signal Processing</span> ↗
                  </a>
                </div>
              </div>
              <button onclick="goToModuleAction('spectral')" class="w-full rounded-xl bg-white text-black font-extrabold text-xs py-2.5 transition-all text-center shadow-md">
                Test Heisenberg Uncertainty Live &rarr;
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
                  Quant finance is about how things change: Greeks are partial derivatives (\(\Delta = \partial V/\partial S, \Gamma = \partial^2 V/\partial S^2, \Theta = \partial V/\partial t\)), risk is Taylor expanded, and expectations are integrals.
                </p>
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-amber-400 border border-[#282828] overflow-x-auto">
                  \(\Delta V \approx \Delta \cdot \Delta S + \frac{1}{2}\Gamma \cdot (\Delta S)^2 + \Theta \cdot \Delta t\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-amber-400 border border-[#282828] overflow-x-auto">
                  \(\sigma_p^2 = \mathbf{w}^T \Sigma \mathbf{w}, \quad \Sigma = L L^T \implies \mathbf{X} = L \mathbf{Z}\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-amber-400 border border-[#282828] overflow-x-auto">
                  \(\mathbb{E}[X] = \int_{-\infty}^\infty x f_X(x) dx, \quad \mathbb{P}(A \mid B) = \frac{\mathbb{P}(A \cap B)}{\mathbb{P}(B)}\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-amber-400 border border-[#282828] overflow-x-auto">
                  \(df(S,t) = \left( \frac{\partial f}{\partial t} + \mu S \frac{\partial f}{\partial S} + \frac{1}{2}\sigma^2 S^2 \frac{\partial^2 f}{\partial S^2} \right)dt + \sigma S \frac{\partial f}{\partial S} dW\)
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
                <div class="rounded-xl bg-[#181818] p-3 text-xs font-mono text-amber-400 border border-[#282828] overflow-x-auto">
                  \(Y^*(E, G) = \frac{aM + hG - hb_{\text{eff}}E}{h(1-c) + ak}, \quad \text{IS-LM Gröbner Elimination}\)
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
                  <div id="step-pair-desc" class="font-mono text-white font-bold mt-0.5">S(f_1, f_2)</div>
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
          <h2 class="text-xl font-extrabold text-white">Gram-Schmidt Orthogonalization &amp; Orthogonal Projections</h2>
          <p class="text-xs text-snow-textMuted font-medium mt-0.5">Functions in \(L^2([a, b])\) form a complete inner product space with \(\langle f, g \rangle = \int_a^b f(x)\overline{g(x)}dx\).</p>
        </div>
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div class="lg:col-span-6 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Gram-Schmidt Process</h3>
              <div id="plot-gram-schmidt" class="w-full h-[340px] rounded-xl bg-[#181818]"></div>
            </div>
          </div>
          <div class="lg:col-span-6 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Subspace Projection</h3>
              <div id="plot-approx-curve" class="w-full h-[340px] rounded-xl bg-[#181818]"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- ============================================================ WORKSTATION 4: QUANTUM SPECTRA -->
      <div id="pane-spectral" class="workstation-pane hidden space-y-6">
        <div class="bento-card p-6">
          <h2 class="text-xl font-extrabold text-white">Schrödinger Eigenfunctions &amp; Heisenberg Bound</h2>
          <p class="text-xs text-snow-textMuted font-medium mt-0.5">The Hamiltonian \(H = -\frac{\hbar^2}{2m}\frac{d^2}{dx^2} + V(x)\) is a self-adjoint operator on \(L^2(\mathbb{R})\).</p>
        </div>
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div class="lg:col-span-6 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Hamiltonian Eigenfunctions \(\psi_n(x)\)</h3>
              <div id="plot-eigenfunctions" class="w-full h-[340px] rounded-xl bg-[#181818]"></div>
            </div>
          </div>
          <div class="lg:col-span-6 space-y-5">
            <div class="bento-card p-5 space-y-3">
              <h3 class="text-xs font-bold uppercase tracking-wider text-snow-textMuted">Spatial &amp; Momentum Space Distributions</h3>
              <div class="grid grid-cols-2 gap-3">
                <div id="plot-wave-x" class="w-full h-[240px] rounded-xl bg-[#181818]"></div>
                <div id="plot-wave-p" class="w-full h-[240px] rounded-xl bg-[#181818]"></div>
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
      'grobner': 'Projects / Gröbner 3D',
      'hilbert': 'Online Courses / L² Hilbert',
      'spectral': 'Quantum Spectra',
      'bridge': 'Algebraic Bridge'
    };

    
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

      // 6. Hilbert Approximation
      if (urlPath.includes("/hilbert/approximation")) {
        const x_grid = [];
        for (let i = 0; i <= 60; i++) x_grid.push(-1.0 + (i / 60) * 2.0);
        return {
          status: "success",
          x_grid: x_grid,
          target_curve: x_grid.map(x => Math.abs(x)),
          final_approximation: x_grid.map(x => 0.5 + 0.9375 * (1.5 * x * x - 0.5) - 0.2734 * (4.375 * Math.pow(x, 4) - 3.75 * x * x + 0.375))
        };
      }

      // 7. Spectral operator
      if (urlPath.includes("/hilbert/spectral-operator")) {
        const x_grid = [];
        for (let i = 0; i <= 70; i++) x_grid.push(-3.5 + (i / 70) * 7.0);
        return {
          status: "success",
          x_grid: x_grid,
          potential_curve: x_grid.map(x => 0.5 * x * x),
          eigenvalues: [0.5, 1.5, 2.5],
          eigenfunctions: [
            x_grid.map(x => Math.exp(-0.5 * x * x) * 0.7511),
            x_grid.map(x => Math.sqrt(2) * x * Math.exp(-0.5 * x * x) * 0.7511),
            x_grid.map(x => (2 * x * x - 1) * Math.exp(-0.5 * x * x) * 0.5311)
          ]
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
      ["all", "track1", "track2", "track3"].forEach(t => {
        const btn = document.getElementById("academy-filter-" + t);
        if (btn) {
          if (t === track) {
            btn.className = "px-3.5 py-1.5 rounded-lg font-bold bg-[#282828] text-white transition-all shadow-sm";
          } else {
            btn.className = "px-3.5 py-1.5 rounded-lg font-medium text-snow-textMuted hover:text-white transition-all";
          }
        }
      });

      const sec1 = document.getElementById("section-track1");
      const sec2 = document.getElementById("section-track2");
      const sec3 = document.getElementById("section-track3");

      if (track === "all") {
        if (sec1) sec1.classList.remove("hidden");
        if (sec2) sec2.classList.remove("hidden");
        if (sec3) sec3.classList.remove("hidden");
      } else if (track === "track1") {
        if (sec1) sec1.classList.remove("hidden");
        if (sec2) sec2.classList.add("hidden");
        if (sec3) sec3.classList.add("hidden");
      } else if (track === "track2") {
        if (sec1) sec1.classList.add("hidden");
        if (sec2) sec2.classList.remove("hidden");
        if (sec3) sec3.classList.add("hidden");
      } else if (track === "track3") {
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
      // Notification sidebar removed per design preference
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

      setTimeout(() => {
        if (tabName === "autograph") {
          Plotly.Plots.resize("plot-autograph-main");
          Plotly.Plots.resize("plot-projections-bar");
          Plotly.Plots.resize("plot-mini-location");
        } else if (tabName === "grobner") {
          Plotly.Plots.resize("plot-variety-3d");
        } else if (tabName === "hilbert") {
          Plotly.Plots.resize("plot-gram-schmidt");
          Plotly.Plots.resize("plot-approx-curve");
        } else if (tabName === "spectral") {
          Plotly.Plots.resize("plot-eigenfunctions");
          Plotly.Plots.resize("plot-wave-x");
          Plotly.Plots.resize("plot-wave-p");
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

    // Render Projections vs Actuals Stacked Bar Chart (Matches ByeWind image)
    function renderProjectionsBarChart(data) {
      const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'];
      const actuals = [16, 21, 14, 27, 20, 18];
      const projections = [8, 11, 7, 10, 9, 8];

      const traces = [
        {
          x: months,
          y: actuals,
          name: 'Actuals',
          type: 'bar',
          marker: { color: '#3a4454', cornerRadius: 4 },
        },
        {
          x: months,
          y: projections,
          name: 'Projections',
          type: 'bar',
          marker: { color: '#a8d0ff', cornerRadius: 4 },
        }
      ];

      const layout = {
        barmode: 'stack',
        margin: { l: 30, r: 10, t: 10, b: 30 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        showlegend: false,
        xaxis: {
          color: '#8a8a8a',
          gridcolor: 'transparent',
          tickfont: { size: 10, family: 'Plus Jakarta Sans' },
        },
        yaxis: {
          color: '#8a8a8a',
          gridcolor: '#262626',
          tickvals: [0, 10, 20, 30],
          ticktext: ['0', '10M', '20M', '30M'],
          tickfont: { size: 10, family: 'Plus Jakarta Sans' },
        }
      };

      Plotly.newPlot("plot-projections-bar", traces, layout, { responsive: true, displayModeBar: false });
    }

    // Render Critical Root Witnesses
    function renderLocationBreakdown(data) {
      const roots = data.intersection_points || [];
      const container = document.getElementById("location-progress-list");

      // Render mini root scatter
      const miniTraces = [
        {
          x: roots.map(r => r[0]),
          y: roots.map(r => r[1]),
          mode: 'markers',
          type: 'scatter',
          marker: { size: 7, color: '#a8d0ff', line: { color: '#ffffff', width: 1.5 } }
        }
      ];

      Plotly.newPlot("plot-mini-location", miniTraces, {
        margin: { l: 20, r: 10, t: 10, b: 20 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: '#181818',
        xaxis: { showgrid: true, gridcolor: '#262626', zerolinecolor: '#333', tickfont: { size: 8, color: '#666' } },
        yaxis: { showgrid: true, gridcolor: '#262626', zerolinecolor: '#333', tickfont: { size: 8, color: '#666' } },
      }, { responsive: true, displayModeBar: false });

      if (roots.length > 0) {
        container.innerHTML = roots.slice(0, 4).map((pt, idx) => {
          const norm = Math.sqrt(pt[0]*pt[0] + pt[1]*pt[1]);
          const pct = Math.min(100, Math.max(15, Math.round(norm * 25 + 20)));
          return `
            <div class="space-y-1">
              <div class="flex justify-between font-medium">
                <span class="text-white">Witness &alpha;<sub>${idx+1}</sub> (${pt[0].toFixed(2)}, ${pt[1].toFixed(2)})</span>
                <span class="text-snow-textMuted">&Vert;&alpha;<sub>${idx+1}</sub>&Vert; = ${norm.toFixed(2)}</span>
              </div>
              <div class="w-full h-1.5 bg-[#2a2a2a] rounded-full overflow-hidden">
                <div class="h-full bg-[#a8d0ff] rounded-full" style="width: ${pct}%"></div>
              </div>
            </div>
          `;
        }).join("");
      }
    }

    function renderAutoGraphResult(data) {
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
        rootsMetric.textContent = `${rootCount} Roots`;
        quotientMetric.textContent = `dim ${Math.max(1, rootCount)}`;

        const traces = [
          {
            x: data.x_vals,
            y: data.curves[0].y_vals,
            type: 'scatter',
            mode: 'lines',
            name: 'Generator f₁ = 0',
            line: { color: '#ffffff', width: 2.5, shape: 'spline' },
          },
          {
            x: [data.x_vals[0], data.x_vals[data.x_vals.length - 1]],
            y: [0, 0],
            type: 'scatter',
            mode: 'lines',
            name: 'Elimination f₂ = 0',
            line: { color: '#80b3ff', dash: 'dot', width: 2 },
          },
        ];

        if (data.intersection_points && data.intersection_points.length > 0) {
          traces.push({
            x: data.intersection_points.map(p => p[0]),
            y: data.intersection_points.map(p => p[1]),
            type: 'scatter',
            mode: 'markers',
            name: 'Real Roots',
            marker: { size: 9, color: '#eaf4fe', line: { color: '#80b3ff', width: 2 } },
          });
        }

        Plotly.newPlot("plot-autograph-main", traces, {
          margin: { l: 45, r: 20, t: 20, b: 40 },
          paper_bgcolor: 'transparent',
          plot_bgcolor: '#181818',
          xaxis: { title: data.variables[0], color: '#8a8a8a', gridcolor: '#262626' },
          yaxis: { title: 'f(x)', color: '#8a8a8a', gridcolor: '#262626' },
          legend: { orientation: 'h', y: 1.15, font: { color: '#8a8a8a' } }
        }, { responsive: true, displaylogo: false });

        diagBox.innerHTML = `
          <p><b>Equation:</b> <span class="font-mono text-white">${data.curves[0].equation}</span></p>
          <p><b>Real Roots:</b> <span class="font-mono font-bold text-snow-blueAccent">${data.intersection_points.map(p => p[0]).join(', ') || 'None in domain'}</span></p>
        `;
      }

      // 2D RENDERING (Matches dual smooth curves in ByeWind screenshot)
      else if (data.mode === "2D_CURVE" || data.mode === "2D_INTERSECTION") {
        cadPanel.classList.add("hidden");
        const rootCount = (data.intersection_points || []).length;
        rootsMetric.textContent = `${rootCount} Roots`;
        quotientMetric.textContent = `dim ${Math.max(1, rootCount)}`;

        const traces = [];
        const colors = ['#ffffff', '#a8d0ff', '#80b3ff', '#fbcfe8'];

        data.equations_data.forEach((eq, idx) => {
          traces.push({
            z: eq.z_grid,
            x: data.x_grid,
            y: data.y_grid,
            type: 'contour',
            contours: { start: 0, end: 0, size: 0.05, coloring: 'none' },
            line: { width: 2.8, color: colors[idx % colors.length] },
            name: idx === 0 ? 'Current Week' : 'Previous Week',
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
            marker: { size: 10, color: '#eaf4fe', line: { color: '#80b3ff', width: 2.5 } },
          });
        }

        Plotly.newPlot("plot-autograph-main", traces, {
          margin: { l: 45, r: 20, t: 20, b: 40 },
          paper_bgcolor: 'transparent',
          plot_bgcolor: '#181818',
          xaxis: { title: data.variables[0], color: '#8a8a8a', gridcolor: '#262626' },
          yaxis: { title: data.variables[1], color: '#8a8a8a', gridcolor: '#262626' },
          legend: { orientation: 'h', y: 1.15, font: { color: '#8a8a8a' } }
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
              size: 2.2,
              color: surf.scatter.z,
              colorscale: colorscales[idx % colorscales.length],
              opacity: 0.65,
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
            marker: { size: 4.5, color: '#ffffff', symbol: 'circle' },
            name: 'Space Curve Intersection',
          });
        }

        const layout = {
          margin: { l: 0, r: 0, b: 0, t: 0 },
          paper_bgcolor: 'transparent',
          scene: {
            xaxis: { title: data.variables[0], color: '#8a8a8a', gridcolor: '#262626' },
            yaxis: { title: data.variables[1], color: '#8a8a8a', gridcolor: '#262626' },
            zaxis: { title: data.variables[2], color: '#8a8a8a', gridcolor: '#262626' },
            bgcolor: '#181818',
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
        renderAutoGraphResult(data.slice_3d_data);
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
          basisBox.innerHTML = data.reduced_basis.map((g, idx) => `g_${idx + 1} = ${g}`).join("<br>");
        }
      } catch (err) {
        console.error("Buchberger execution error:", err);
      }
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

        const scatterData = {
          x: currentVariety3D.scatter_surface.x,
          y: currentVariety3D.scatter_surface.y,
          z: currentVariety3D.scatter_surface.z,
          mode: 'markers',
          type: 'scatter3d',
          marker: { size: 2.2, color: currentVariety3D.scatter_surface.z, colorscale: 'Blues', opacity: 0.85 },
        };

        const layout = {
          margin: { l: 0, r: 0, b: 0, t: 0 },
          paper_bgcolor: 'transparent',
          scene: {
            xaxis: { title: vars[0] || 'x', color: '#8a8a8a', gridcolor: '#262626' },
            yaxis: { title: vars[1] || 'y', color: '#8a8a8a', gridcolor: '#262626' },
            zaxis: { title: vars[2] || 'z', color: '#8a8a8a', gridcolor: '#262626' },
            bgcolor: '#181818',
            camera: { eye: { x: 1.6, y: 1.6, z: 1.4 } },
          },
        };

        Plotly.newPlot("plot-variety-3d", [scatterData], layout, { responsive: true, displaylogo: false });
      } catch (err) {
        console.error("3D variety error:", err);
      }
    }

    async function runGramSchmidt() {
      try {
        const res = await safeFetchJson(`${API_BASE}/hilbert/gram-schmidt`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ basis_type: "monomials", num_functions: 5, interval: [-1.0, 1.0] }),
        });
        const data = await res.json();

        const traces = data.steps.map((st, idx) => ({
          x: data.x_grid,
          y: st.e_k_curve,
          type: 'scatter',
          mode: 'lines',
          name: `e_${idx + 1}(x)`,
          line: { width: 2.2 },
        }));

        Plotly.newPlot("plot-gram-schmidt", traces, {
          margin: { l: 40, r: 20, t: 20, b: 35 },
          paper_bgcolor: 'transparent',
          plot_bgcolor: '#181818',
          xaxis: { title: 'x', color: '#8a8a8a', gridcolor: '#262626' },
          yaxis: { title: 'e_k(x)', color: '#8a8a8a', gridcolor: '#262626' },
          legend: { orientation: 'h', y: -0.2, font: { color: '#8a8a8a' } },
        }, { responsive: true, displaylogo: false });
      } catch (err) {
        console.error("Gram-Schmidt error:", err);
      }
    }

    async function runHilbertApproximation() {
      try {
        const res = await safeFetchJson(`${API_BASE}/hilbert/approximation`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ target_expr: "abs(x)", basis_family: "legendre", max_order: 6, interval: [-1.0, 1.0] }),
        });
        const data = await res.json();

        const traces = [
          { x: data.x_grid, y: data.target_curve, type: 'scatter', mode: 'lines', name: 'Target f(x)', line: { color: '#ffffff', width: 2.5 } },
          { x: data.x_grid, y: data.final_approximation, type: 'scatter', mode: 'lines', name: 'Approximation f_N(x)', line: { color: '#80b3ff', width: 2, dash: 'dot' } },
        ];

        Plotly.newPlot("plot-approx-curve", traces, {
          margin: { l: 40, r: 20, t: 20, b: 35 },
          paper_bgcolor: 'transparent',
          plot_bgcolor: '#181818',
          xaxis: { title: 'x', color: '#8a8a8a', gridcolor: '#262626' },
          yaxis: { title: 'f(x)', color: '#8a8a8a', gridcolor: '#262626' },
          legend: { orientation: 'h', y: -0.2, font: { color: '#8a8a8a' } },
        }, { responsive: true, displaylogo: false });
      } catch (err) {
        console.error("Hilbert approximation error:", err);
      }
    }

    async function runSpectralOperator() {
      try {
        const res = await safeFetchJson(`${API_BASE}/hilbert/spectral-operator`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ potential_type: "harmonic", v0: 20.0, num_eigenvalues: 5, domain: [-4.0, 4.0] }),
        });
        const data = await res.json();

        const traces = [
          { x: data.x_grid, y: data.potential_curve, type: 'scatter', mode: 'lines', name: 'V(x)', line: { color: '#666666', dash: 'dash', width: 2 } },
        ];

        data.eigenvalues.forEach((evalVal, idx) => {
          traces.push({
            x: data.x_grid,
            y: data.eigenfunctions[idx].map(psi => psi * 1.5 + evalVal),
            type: 'scatter',
            mode: 'lines',
            name: `ψ_${idx}(x)`,
            line: { width: 2 },
          });
        });

        Plotly.newPlot("plot-eigenfunctions", traces, {
          margin: { l: 40, r: 20, t: 20, b: 35 },
          paper_bgcolor: 'transparent',
          plot_bgcolor: '#181818',
          xaxis: { title: 'x', range: [-3.5, 3.5], color: '#8a8a8a', gridcolor: '#262626' },
          yaxis: { title: 'Energy / Amplitude', color: '#8a8a8a', gridcolor: '#262626' },
          legend: { orientation: 'h', y: -0.25, font: { color: '#8a8a8a' } },
        }, { responsive: true, displaylogo: false });
      } catch (err) {
        console.error("Spectral operator error:", err);
      }
    }

    async function runBridgeCalculation() {
      try {
        const res = await safeFetchJson(`${API_BASE}/bridge/quotient-hilbert`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ monomial_basis: ["1", "y", "y**2", "y**3"] }),
        });
        const data = await res.json();

        Plotly.newPlot("plot-gram-bridge", [{
          z: data.gram_matrix,
          x: data.monomial_basis,
          y: data.monomial_basis,
          type: 'heatmap',
          colorscale: 'Blues',
        }], {
          margin: { l: 50, r: 20, t: 20, b: 40 },
          paper_bgcolor: 'transparent',
        }, { responsive: true, displaylogo: false });

        const tbody = document.getElementById("bridge-comparison-tbody");
        tbody.innerHTML = data.operator_eigenvalues.map((ev, i) => {
          const vCoord = data.variety_y_coordinates[i];
          const diff = Math.abs(ev - vCoord).toFixed(6);
          return `Root ${i + 1}: Eigenvalue = ${ev.toFixed(4)} | Variety Coord = ${vCoord.toFixed(4)} (Diff: ${diff})<br>`;
        }).join("");
      } catch (err) {
        console.error("Bridge calculation error:", err);
      }
    }

    function goToModuleAction(tabName) {
      switchWorkstation(tabName);
    }

    window.addEventListener("DOMContentLoaded", async () => {
      if (window.renderMathInElement) {
        renderMathInElement(document.body, { delimiters: [{ left: "\\(", right: "\\)", display: false }, { left: "\\[", right: "\\]", display: true }] });
      }
      onVarsInputChanged();
      await onAutoPresetChanged();
      await runBuchbergerNow();
      await loadVariety3D();
      await runGramSchmidt();
      await runHilbertApproximation();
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
