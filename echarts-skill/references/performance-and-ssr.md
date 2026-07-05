# Performance (large data) & server-side rendering

## Choosing the renderer
`echarts.init(dom, theme, { renderer: 'canvas' | 'svg' })`.
- **Canvas (default)** — better for large data, heavy animation, heatmaps, and pixel export.
  Enable `useDirtyRect: true` (v5+) to repaint only changed regions — big win for dashboards with
  frequent partial updates.
- **SVG** — better for many small crisp charts, vector/print/PDF output, lower memory in some
  many-instance cases, and **SSR string output**. Sharp at any zoom.
Rule: lots of points or animation → Canvas; lots of small crisp charts / vector export / SSR → SVG.

## Large datasets — branch by chart type
- **Lines:** `sampling: 'lttb'` (Largest-Triangle-Three-Buckets keeps the visual shape with far
  fewer points; also `'average'`/`'max'`/`'min'`/`'minmax'`) **plus** `symbol: false` /
  `showSymbol: false` so per-point markers don't dominate. This is the standard fix for 10k–1M
  point lines.
- **Scatter / bar:** `large: true` + `largeThreshold` (default ~2000) switches to a batched render
  path. Note it helps scatter/bar (not line) and is per-series.
- **Huge point counts:** `progressive` (points/frame) + `progressiveThreshold` render incrementally
  so the UI thread isn't blocked.
- **Millions of points:** ECharts isn't designed to draw them all. Downsample upstream, or
  **per-zoom-window**: listen to `datazoom`, recompute a 2k–5k-point slice for the visible range,
  and `setOption` the reduced data. For GPU-scale, use the GL series (`scatterGL`/`linesGL`,
  `graphGL`) from echarts-gl.
- **Streaming:** `chart.appendData({ seriesIndex, data })` adds points without rebuilding the
  series (not supported with `dataset`).

## General hygiene
- `animation: false` for big/streaming charts.
- Prefer `dataset` over hand-splitting data into each series; reuse one `source`.
- Batch many changes into a single `setOption`; avoid per-point labels at scale.
- One `dataZoom` over several; `realtime:false` on sliders for big data.

## Server-side rendering → static SVG string (v5.3+)
Zero-dependency, pure Node — great for PDFs, emails, Markdown, fast first paint. Pass a **null
container**, `ssr:true`, `renderer:'svg'`, and **explicit width/height** (no DOM to measure):
```js
const echarts = require('echarts');                 // or: import * as echarts from 'echarts'
const chart = echarts.init(null, null, { renderer: 'svg', ssr: true, width: 600, height: 400 });
chart.setOption({ animation: false, /* ... */ });   // disable animation for a clean static frame
const svg = chart.renderToSVGString();              // return over HTTP or write to a file
chart.dispose();
```
Caveats: SSR output is **non-interactive** (no tooltip/hover/legend toggle) without client
hydration; GL/3D series need WebGL and won't SSR; for server-side **PNG** use the Canvas path with
`node-canvas` (`echarts.setCanvasCreator`). `scripts/validate_option.mjs` uses exactly this SSR
path to prove an option renders.
