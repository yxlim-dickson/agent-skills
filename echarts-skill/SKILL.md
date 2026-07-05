---
name: echarts
description: >-
  Build, edit, or debug Apache ECharts visualizations. Use when the user names ECharts,
  e-charts, apache echarts, asks for an ECharts option/config, says their app already uses
  ECharts, or needs an ECharts chart from data, a spec, or a screenshot. Covers bar, line, pie,
  scatter, gauge, heatmap, treemap, sunburst, sankey, chord, graph/network, radar, candlestick,
  boxplot, geo/map, calendar, parallel, and 3D/GL charts. Handles styling/theming, responsive
  sizing, interactivity, performance, server-side rendering, and outputs as an option,
  standalone HTML, framework component, or pyecharts. Do not use for other charting libraries or
  generic chart-choice advice with no ECharts context.
---

# ECharts

Build any Apache ECharts visualization with precision, then deliver it in whatever form the
user needs.

## The one idea that makes this tractable

**An ECharts chart is a single `option` object** passed to `chart.setOption(option)`. That
object is the whole game. Every output format — a runnable HTML file, a React/Vue/Angular
component, pyecharts — is a *thin wrapper around the same option*. So the work is always:

1. **Get the `option` exactly right** (this is where ECharts' real depth lives), then
2. **Wrap it** for the requested environment.

Master the option and you can produce any chart under any condition. Default to **ECharts v6
(6.1.0)**; see `references/v6-and-loading.md` for what changed from v5.

## Workflow

### 1. Pin down five things (use sensible defaults; ask only if a wrong guess is costly)

| Decision | How to resolve it |
|---|---|
| **Chart type(s)** | What is being shown? Comparison→bar, trend→line, part-of-whole→pie/treemap/sunburst, correlation→scatter, distribution→boxplot/histogram, flow→sankey/chord, relationships→graph, geography→map/geo, KPI→gauge. Multiple series can mix types on one coordinate system. |
| **Data shape** | Tabular rows/columns → use the `dataset` component + `encode` (cleanest, lets series share data and enables transforms). Nested/node-link (tree, graph, sankey, treemap, sunburst) → use `series.data` directly. |
| **Coordinate system** | `grid` (cartesian x/y) is the default; others: `polar`, `radar`, `geo`, `calendar`, `parallel`, `singleAxis`, `matrix` (v6), or `grid3D`/`globe` (GL). The series type usually implies it. |
| **Customization** | Theming, interactions, big-data handling, custom rendering — pull in the matching reference file (see map below) only when the request calls for it. |
| **Output format** | option object · HTML · React/Vue/Angular component · pyecharts. Default to a self-contained HTML page when the user just wants "a chart" they can see; deliver the bare option when they're dropping it into an existing app. |

### 2. Build the `option`

- **Start from a known-good skeleton.** Don't write a series type from memory — open
  `references/series-catalog.md` and copy the minimal working `option` for that series, then
  adapt. This is the single biggest lever on precision: a correct starting point can't be
  subtly wrong about which keys a series needs.
- **Bind the data.** Prefer `dataset: { source: [...] }` + `series.encode: { x, y }` for
  tabular data. Reach for inline `series.data` for hierarchical/relational series.
- **Layer components** as the request needs them: `title`, `legend`, `tooltip`, axes,
  `visualMap` (heatmaps/choropleth), `dataZoom` (zoom/pan), `toolbox` (export/restore),
  `markLine`/`markPoint`/`markArea` (annotations). Full inventory in
  `references/option-reference.md`.
- **Style and state.** `itemStyle`/`lineStyle`/`areaStyle`/`label` for looks;
  `emphasis`/`blur`/`select` for hover/selection. Theming guidance in
  `references/theming-and-aesthetics.md`.

### 3. Run the correctness checklist (below) before delivering

### 4. Wrap for the target

| Target | How |
|---|---|
| **`option` only** | Deliver the option as JS (preserves function formatters) or JSON (data-only, note that functions are dropped). |
| **HTML** | `python scripts/build_chart_html.py --option option.js --out output/chart.html [--title ... --card glass|neu|brutal|flat --backdrop "<css>" --aspect 16:9 --theme dark --gl --stat]`. Write your option to a `.js` file first (it may define `const option = {...}` *or* `function getOption(echarts, chart){ return {...} }` — use the function form when you need `echarts.graphic` gradients, `registerMap`, etc.). The script bakes in a **fluid, parent-filling** container, `ResizeObserver`, dispose, and the v6 CDN — so the page can't have the classic "blank/won't-resize/hardcoded-size" bugs. `--card` applies an aesthetic (see below). |
| **React / Vue / Angular** | Same option, framework wrapper. Canonical snippets (echarts-for-react, vue-echarts, ngx-echarts) in `references/output-formats.md`. |
| **pyecharts** | Translate the option to pyecharts' fluent API. Mapping + caveats in `references/output-formats.md`. |

### 5. Validate

- If `echarts` is installed in the project: `node scripts/validate_option.mjs option.js`
  renders it headlessly (SSR→SVG) and fails loudly on a broken option. This is the surest
  proof it actually renders.
- Otherwise, open the generated HTML in a browser (it loads ECharts from CDN).
- Either way, re-read the user's request and confirm every named requirement (each series,
  axis label, color, interaction) is present.

## Correctness checklist — the rules that prevent most broken charts

These are the failure modes that bite repeatedly. Each has a *why* so you can reason about
edge cases rather than pattern-match. Fuller treatment in `references/gotchas.md`.

1. **Pick the axis `type` deliberately.** `category` (discrete labels; needs `data[]`, series
   align by index) · `value` (continuous numeric; *no* `data`, ECharts computes the range) ·
   `time` (dates/timestamps — spacing is proportional to real time and ticks auto-format;
   using `category` for dates gives evenly-spaced, wrongly-ordered ticks) · `log` (all values
   must be > 0). Choosing wrong is the most common silent distortion.

2. **Charts are responsive by default — never hardcode dimensions.** The chart fills its parent;
   if the parent is fluid (flex/grid), it follows. ECharts still needs a *resolvable* height at
   `init` (none → blank chart), but "resolvable" means **inherited from the layout** (a flex child
   with `min-height:0`, a grid track) or **derived via `aspect-ratio`** — not a fixed pixel value.
   Always pair with a `ResizeObserver` on the container (catches flex/grid reflow that
   `window.resize` misses) and `dispose()` on teardown. `build_chart_html.py` does all of this
   (fluid-fill default, `--aspect W:H` fallback, never a hardcoded height). Full patterns for flex/
   grid parents, `media` breakpoints, and axis-label spacing: `references/layout-and-responsiveness.md`.

3. **`legend` toggles by name.** Each `legend` item must match a `series.name` (or, for
   single-series pie/funnel, a data item `name`). Mismatches show a dead legend entry. Easiest
   safe path: omit `legend.data` and let ECharts derive names from the series.

4. **`stack`: series stack iff they share the same `stack` string** and the same axis.
   Different strings → side-by-side. Percentage-stacked charts are *not* automatic — normalize
   the data to 0–100 yourself.

5. **Use `null` (or `'-'`) for missing data, never `0`.** A real zero distorts lines, stacks,
   and scales; `null` leaves a proper gap (`connectNulls` to bridge).

6. **`setOption` merges by default.** Calling it again deep-merges, so removed series linger.
   Pass `{ notMerge: true }` to replace wholesale, or `{ replaceMerge: ['series'] }` to swap
   specific components (essential for drill-down/updates).

7. **Formatters: prefer string templates + `valueFormatter`; treat function formatters as a
   deliberate choice.** `formatter: '{b}: {c} ({d}%)'` and `tooltip.valueFormatter: v => ...`
   cover most needs and stay JSON-serializable. A full function `formatter` is required for
   real logic, but it **cannot survive `JSON.stringify`** — so if the deliverable is a JSON
   option (stored config, cross-language pipeline), flag that the function won't serialize and
   offer the string-template path. (Functions are fine in JS/HTML/framework outputs.)

8. **`visualMap` must bracket the data.** Its `min`/`max` need to span the real value range and
   `dimension` must point at the value column, or everything clamps to one color.

9. **Tree-shaken (npm) builds must register every piece.** With `echarts/core`, import each
   `*Chart`, each `*Component` (Grid, Tooltip, Legend, DataZoom, VisualMap, Aria, …) *and* a
   renderer, then `echarts.use([...])` before `init` — or that feature silently no-ops. The
   full-build CDN (what `build_chart_html.py` uses) needs none of this.

10. **v6 defaults differ from v5** (legend now at the bottom, new axis-label layout engine). If
    the goal is to reproduce an existing v5 look, init with the `'v5'` theme. See
    `references/v6-and-loading.md`.

## Design principles — what separates a generated chart from a *designed* one

The correctness rules keep a chart from breaking; these make it good. Apply them by default, not
only when asked.

- **Aesthetic flexibility — match the product's visual language, not a generic default.** A chart's
  look is three layers: the option/theme (palette, type, axis/line styling, `backgroundColor`), the
  container "card" (border, radius, shadow, `backdrop-filter`), and the page backdrop. Translate the
  asked-for language — flat, **glassmorphic**, **neumorphic**, **brutalist**, editorial, brand — by
  setting all three deliberately. Dark/light is just one axis of this, not the whole task. The build
  script's `--card`/`--backdrop` cover the container layers; recipes in
  `references/theming-and-aesthetics.md`.
- **Responsive by default — no hardcoded dimensions, container-aware not viewport-aware.** (See
  correctness rule #2.) The chart scales to its parent; reach for `aspect-ratio` when the parent has
  no intrinsic height. Reflow to the *container*, not the screen: ECharts' own `media` option queries
  already match the chart's container size (a common misconception is that they're viewport-based —
  they aren't), and for the surrounding DOM chrome use **CSS `@container` queries**, not `@media`.
  Details in `references/layout-and-responsiveness.md`.
- **Axis labels with finesse.** Give labels purposeful breathing room from the chart edge
  (`grid … containLabel`, `axisLabel.margin`, `nameGap`), keep them horizontal and readable
  (rotate only as a last resort — prefer `hideOverlap`, `interval`, compact `formatter`), and label
  axes whose units aren't obvious. Details in `references/layout-and-responsiveness.md`.
- **Purposeful interaction & animation.** Every affordance answers a real question; every animation
  shows change or establishes reading order. Use `emphasis.focus` to isolate, `universalTransition`
  for object-constant updates, a light `animationDelay` stagger for reveal — and turn animation off
  for big/streaming data or `prefers-reduced-motion`. See `references/interactions.md`.

## Reference map — read the file that matches the task

| Read this | When |
|---|---|
| `references/series-catalog.md` | **Almost always** — minimal working `option` per series type (line, bar, pie, scatter, radar, tree, treemap, sunburst, boxplot, candlestick, heatmap, map, parallel, lines, graph, sankey, funnel, gauge, pictorialBar, themeRiver, custom, chord, and GL/3D). Your starting point. |
| `references/option-reference.md` | Full inventory of top-level components, `dataset`/`transform`/`encode`, cross-cutting style/state keys, and the instance API (events, `dispatchAction`, `connect`, export). |
| `references/gotchas.md` | Deeper debugging + correctness: container sizing, formatters & the `params` object, null handling, update/merge semantics, accessibility. |
| `references/theming-and-aesthetics.md` | Adapting to any visual language — flat, glass, neumorphic, brutalist, editorial, brand; custom themes, palettes, gradients, dark mode (incl. v6 runtime switching), typography. |
| `references/layout-and-responsiveness.md` | Fluid sizing for flex/grid parents (no hardcoded dims), `aspect-ratio` fallback, `media` breakpoints, and axis-label placement finesse (edge spacing, rotation discipline, compact formatting). |
| `references/interactions.md` | Events, `dispatchAction`, `dataZoom`, `brush`, linked charts (`connect`), click-to-drill, dynamic updates, `universalTransition` morphing, and **purposeful** interaction/animation principles. |
| `references/performance-and-ssr.md` | Large data (`sampling:'lttb'`, `large`, `progressive`, `appendData`), canvas vs svg, and server-side rendering to a static SVG string. |
| `references/output-formats.md` | Wrapping the option: HTML, React (echarts-for-react), Vue (vue-echarts), Angular (ngx-echarts), pyecharts. |
| `references/v6-and-loading.md` | v6 vs v5 (new `chord`/`matrix`, breaking defaults), CDN/npm loading, tree-shaking, echarts-gl & echarts-stat. |

## Default posture

When the user just says "make me a chart of X", don't over-ask. Pick the chart type their data
implies, build a clean, well-labeled option with finessed axes and a tasteful default aesthetic,
and wrap it as a **fluid, responsive** self-contained HTML page in `output/` (fills its parent, no
hardcoded size). Tell them what you made (and how to drop the option into their own app if they'd
rather). Offer the deeper knobs — a specific design language (glass/neumorphic/brutalist/brand),
interactions, other output formats — as next steps rather than gating the first result on them.
