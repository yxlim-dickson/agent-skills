# Layout, responsiveness & axis-label finesse

Two principles the skill treats as non-negotiable:
1. **Responsiveness is inherent — never hardcode dimensions.** A chart scales to its parent. If the
   parent is fluid (flex/grid), the chart follows.
2. **Axis labels are placed with intent** — purposeful spacing from the chart edge, readability
   first, rotation only when it earns its keep.

## 1. Sizing without hardcoded dimensions

ECharts needs a *resolvable* pixel box at render time, but "resolvable" ≠ "hardcoded". The chart
should inherit its size from the layout. Three correct patterns, in order of preference:

### a) Fill the parent (default)
Container is `width:100%; height:100%`; the **parent** decides the size. This is what
`build_chart_html.py` emits by default. The host must be inside something with a resolvable height:
- **Flex parent:** the chart host should be a flex child that can grow *and shrink*:
  `flex: 1 1 auto; min-width: 0; min-height: 0;`. The `min-*: 0` is essential — without it a flex
  item refuses to shrink below its content and the chart overflows.
- **Grid parent:** place the host in a grid cell; the track (`fr`, `minmax`, etc.) sizes it. Add
  `min-width:0; min-height:0` so it can shrink within the track.
- Always pair with a **ResizeObserver** on the container (not just `window.resize`, which misses
  sidebar collapses, flex reflow, and grid track changes):
  ```js
  const ro = new ResizeObserver(() => requestAnimationFrame(() => chart.resize()));
  ro.observe(containerEl);   // disconnect on teardown
  ```

### b) Aspect-ratio (when the parent can't resolve a height)
A chart in normal document flow (e.g. inside an article) has width but no intrinsic height. Derive
height from width — still no fixed pixels:
```css
#chart { width: 100%; aspect-ratio: 16 / 9; height: auto; }
```
Use `build_chart_html.py --aspect 16:9`. Good ratios: 16:9 / 2:1 (wide trends), 4:3 (denser),
1:1 (radial/pie), 3:4 (mobile-tall).

### c) Explicit size — escape hatch only
Fixed `px` is a last resort (a fixed widget slot, an email image). `--width/--height` exist for it,
but default away from them.

### Two reflow layers — keep them straight

A fluid chart has two things that should respond to the **container** (the grid/flex cell), not the
viewport: the **canvas** (axes, legend, labels — ECharts' job) and the surrounding **DOM chrome**
(card padding, a title, an HTML legend — CSS's job). Both have a *container-aware* tool; prefer them
over viewport `@media`, because a chart rarely cares how big the screen is, only how big its cell is.

**Layer 1 — the canvas: ECharts `media` option queries are already container-based.** A common
misconception is that ECharts `media` matches the viewport; it does not — `query.{minWidth,maxWidth,
minHeight,maxHeight,minAspectRatio,maxAspectRatio}` is matched against the **chart container's own
size**, re-evaluated on every `resize()`. So with the `ResizeObserver` in place, these reflows track
the cell, not the screen — exactly right. Use them to move the legend, loosen/tighten `grid` margins,
and thin labels/symbols when the *container* is narrow:
```js
chart.setOption({
  baseOption: { /* shared series, axes, tooltip */ },
  media: [
    { query: { maxWidth: 520 }, option: {                 // 520px = chart DOM width, not screen
        legend: { orient: 'horizontal', bottom: 0, top: 'auto' },
        grid: { left: 12, right: 12, top: 36, bottom: 56, containLabel: true },
        series: [{ label: { show: false } }] } },
    { query: { minWidth: 521 }, option: {
        legend: { orient: 'vertical', right: 8, top: 'middle' } } }
  ]
});
```

**Layer 2 — the DOM chrome: CSS container queries (`@container`), not `@media`.** For anything you
style in CSS around the canvas (card padding, a heading, a custom HTML legend), use container queries
so it reflows to the *card's* width. Make the host a query container, then query it:
```css
.chart-host { container-type: inline-size; container-name: chartcard; }
/* tighten padding / shrink the title when the CARD is narrow — regardless of screen size */
@container chartcard (max-width: 480px) {
  .chart-card  { padding: 10px; }
  .chart-title { font-size: 14px; }
  .chart-host .legend { flex-direction: row; }   /* an HTML legend, say */
}
```
`build_chart_html.py` already emits `container-type: inline-size` on its host plus a sample
`@container` rule — so the generated page is container-query-ready out of the box. Reach for viewport
`@media` only for genuinely page-level concerns (e.g., a print stylesheet); for a chart-in-a-cell,
container queries are the right default.

### Framework notes
- **React (echarts-for-react):** give the wrapper `width:100%;height:100%` (or `flex:1;min-height:0`)
  and add your own `ResizeObserver` calling `getEchartsInstance().resize()` — the component only
  auto-handles `window` resize. Don't set a fixed pixel height.
- **Vue (vue-echarts):** `<v-chart :option="o" autoresize style="width:100%;height:100%"/>` inside a
  sized flex/grid cell.
- **Angular (ngx-echarts):** the `[echarts]` host element fills its parent; ensure the parent (flex/
  grid) resolves a height; the directive observes resizes.

## 2. Axis-label finesse

v6 auto-prevents most label overlap, but *purposeful* placement still matters. The levers:

### Spacing between data and the chart edge
- **`grid` margins** are the primary control. Prefer `grid: { left, right, top, bottom, containLabel: true }`
  (v5) — `containLabel:true` makes the grid reserve exactly enough room for axis labels and names so
  nothing clips, and the plot area breathes. In v6 the new layout engine handles overflow by default;
  tune `grid.outerBounds` / margins for extra air.
- **`axisLabel.margin`** sets the gap between a tick label and the axis line (default 8). Nudge up
  (10–14) for a cleaner, less cramped feel; the user explicitly values this breathing room.
- **`nameGap`** controls the distance of the *axis name* from the labels; give a multi-digit value
  axis name enough gap (e.g. `nameGap: 40`) so the name doesn't collide with rotated labels.

### Readability over rotation
- **Rotate only when needed.** Horizontal labels read best. If category labels collide, try in order:
  (1) `axisLabel.hideOverlap: true` (drop some), (2) `axisLabel.interval` (show every Nth),
  (3) shorten via `formatter` (truncate/abbreviate), and only then (4) `axisLabel.rotate: 30–45`.
  A wall of vertical text is a last resort.
- **Compact numbers:** format big values so labels stay short and the axis stays narrow —
  `axisLabel.formatter: v => v >= 1e6 ? (v/1e6)+'M' : v >= 1e3 ? (v/1e3)+'k' : v`. Short labels mean
  a tighter left margin and more room for the plot.
- **Time axes:** let ECharts choose tick levels; for control, a level-aware formatter keeps ticks
  readable at any zoom: `axisLabel: { formatter: { year:'{yyyy}', month:'{MMM}', day:'{d} {MMM}' } }`.
  Set `axisLabel.hideOverlap:true` for dense ranges.

### Alignment & names
- **Name placement:** `name`, `nameLocation:'middle'|'end'`, `nameGap`, and `nameTextStyle` give the
  axis a proper title. For a value axis, `nameLocation:'end'` (top, terse units like "GWh") or
  `'middle'` with `nameGap` for a full label. Don't leave axes unlabeled when units aren't obvious.
- **First/last tick crowding:** `axisLabel.showMinLabel`/`showMaxLabel` can hide an edge label that
  collides with the adjacent axis; `boundaryGap` on a value axis (`[ '5%', '5%' ]`) keeps data off
  the very edge so end labels and markers aren't jammed against the frame.
- **Two y-axes:** give each a `name` and matching `axisLine.lineStyle.color` tied to its series color
  so the reader knows which scale is which.

### Quick "clean axes" starter
```js
grid: { left: 8, right: 16, top: 40, bottom: 8, containLabel: true },
xAxis: { type: 'category', axisTick: { show: false }, axisLine: { lineStyle: { color: '#cbd5e1' } },
         axisLabel: { color: '#475569', margin: 12, hideOverlap: true } },
yAxis: { type: 'value', name: 'GWh', nameGap: 16, axisLine: { show: false }, axisTick: { show: false },
         splitLine: { lineStyle: { color: '#eef2f7' } },
         axisLabel: { color: '#94a3b8', margin: 12, formatter: v => v >= 1000 ? (v/1000)+'k' : v } }
```
