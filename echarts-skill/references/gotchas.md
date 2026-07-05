# Gotchas & debugging — why charts break and how to keep them correct

Deeper treatment of the correctness rules in SKILL.md, plus the things that surface only when a
chart misbehaves. Read this when a chart renders blank, looks wrong, won't update, or you're
writing host code by hand.

## 1. Blank / mis-sized charts

- **No container height → blank chart.** `init()` reads the DOM box; a `<div>` with no resolved
  height renders nothing. Give it real dimensions before init (`style="width:600px;height:400px"`),
  or pass explicit size: `echarts.init(dom, null, { width: 600, height: 400 })`. Percentage
  heights need a sized ancestor chain.
- **Hidden at init** (`display:none`, inactive tab) → size 0 → tiny/blank. Init when visible, or
  call `chart.resize()` after it becomes visible.
- **No resize handler → stretched/cropped** after layout changes. ECharts never auto-resizes.
  Use a `ResizeObserver` on the *container* (catches sidebar/flex reflow that `window.resize`
  misses):
  ```js
  new ResizeObserver(() => chart.resize()).observe(dom);
  ```
  Note `resize()` takes an **object**: `chart.resize({width:800,height:400})`. Positional args
  (`resize(800,400)`) are silently ignored.
- **Dispose on teardown.** When the node is removed/re-added (SPA routes, tabs), the old instance
  points at a dead node — call `chart.dispose()` on unmount and re-`init()` after remount, and
  disconnect the `ResizeObserver`. In React StrictMode / hot reload you can double-init; reuse via
  `echarts.getInstanceByDom(dom)` or dispose first.

`build_chart_html.py` handles sizing, `ResizeObserver`, and dispose for you — these bullets are
for when you write host code yourself.

## 2. Tooltip & label formatters

**String template vs callback.** String templates (`'{a}<br/>{b}: {c} ({d}%)'`) are
JSON-serializable, SSR-safe, and cover most needs. Use a **callback** only when you need logic,
number/date formatting, extra data fields, or HTML. Critically, **function formatters do not
survive `JSON.stringify`** — if the deliverable is a stored/JSON option or crosses a language
boundary, prefer string templates + `valueFormatter`, and flag any function you keep.

**Format just the number without rewriting the tooltip** (v5.3+): `tooltip.valueFormatter` keeps
the default markers/layout and only formats the value — far better than a full `formatter`
callback when all you want is `$` or decimals:
```js
tooltip: { trigger: 'axis', valueFormatter: (v) => v == null ? '–' : '$' + Number(v).toFixed(2) }
```

**The `params` object** passed to callbacks:
- `trigger:'item'` (and labels) → a **single** object.
- `trigger:'axis'` → an **array**, one entry per series at that x-position.
- Useful fields: `seriesName`, `seriesIndex`, `name`, `dataIndex`, `value` (scalar, `[x,y]`, or
  the dataset row — `console.log` once to confirm), `data` (the *original* item — read your extra
  fields via `params.data.myField`), `color`, `marker` (ready-made colored dot HTML), `percent`
  (pie/funnel), `axisValueLabel`.
```js
formatter: (ps) => `${ps[0].axisValueLabel}<br/>` +
  ps.map(p => `${p.marker}${p.seriesName}: ${p.value.toLocaleString()}`).join('<br/>')
```

**Numbers/dates/percent.** No built-in locale formatter beyond templates — use
`value.toLocaleString()` / `Intl.NumberFormat` / `Intl.DateTimeFormat` in a callback. Axis number
labels: `yAxis.axisLabel.formatter: '{value} kg'` or a function (`v => (v/1e6)+'M'`). Time-axis
labels accept a level template: `{ year:'{yyyy}', month:'{MMM}', day:'{d}' }`. Pie/funnel give
`{d}` / `params.percent` free; compute percentages yourself elsewhere.

**Tooltip clipping** — `confine:true` keeps it inside the chart DOM; `appendToBody:true` escapes
`overflow:hidden` ancestors; `renderMode:'richText'` draws inside canvas (SSR/snapshot-safe, no
HTML).

## 3. Data semantics

- **Axis `type` is the #1 silent distortion.** `category` aligns series by index to `axis.data`;
  `value` computes its own range (don't pass `data`); `time` spaces points by real time and
  formats ticks; `log` needs values > 0. Dates on a `category` axis come out evenly spaced and
  mis-ordered — use `time`.
- **`null`/`'-'` for missing, never `0`.** Zero is a real point that bends lines and inflates
  stacks; null leaves a gap (`connectNulls:true` to bridge). Keep null items in their index slot
  on category axes so alignment holds.
- **Series ↔ axis alignment.** For category axes, `series.data[i]` maps to `axis.data[i]`
  positionally — different lengths/orders land values on the wrong labels. Prefer `dataset` +
  `encode` so ECharts matches by dimension, not manual indexing. ECharts does **not** auto-sort
  object data; sort yourself or use a `sort` transform.
- **`legend` matches by name.** Items must equal `series.name` (or data-item `name` for
  single-series pie/funnel). Omit `legend.data` to auto-derive and avoid dead toggles.
- **`stack` = shared string + same axis.** Different strings sit side-by-side. Mixed signs/nulls →
  `stackStrategy`. Percentage stacks are not automatic — normalize to 0–100 first.
- **`visualMap` must bracket the data** and point `dimension` at the value column, or values clamp
  to a single color (heatmaps default the dimension to the last data dimension — set it
  explicitly). v6 adds `unboundedRange` for open-ended ranges.
- **Long labels clipped** — v5: `grid.containLabel:true` + tune `grid.left/right`. v6: overflow/
  overlap prevention is on by default; if it shifts things oddly, `grid.outerBoundsMode:'none'`
  or `axisLabel`/`nameMoveOverlap` tweaks. Rotate dense category labels with `axisLabel.rotate:45`
  or thin with `axisLabel.interval`/`hideOverlap`.

## 4. Updates & lifecycle

- **`setOption` merges by default.** Re-calling deep-merges, so removed series persist. Use
  `setOption(opt, { notMerge: true })` to replace wholesale, or
  `setOption(opt, { replaceMerge: ['series'] })` to swap specific component types (give components
  stable `id`s to control matching). This is the usual fix for "old data won't go away" and for
  drill-down.
- **Streaming** — `chart.appendData({seriesIndex, data})` adds points without rebuilding (not
  supported with `dataset`). Turn `animation:false` for rapid updates; batch many changes into one
  `setOption`.

## 5. Accessibility & export

- **ARIA is off by default.** `aria: { enabled: true }` auto-generates a screen-reader description.
  For dense charts the auto text is noise — override with `aria.label.description`. *Tree-shaking
  trap:* `AriaComponent` isn't bundled by default — `echarts.use(AriaComponent)` or `aria` no-ops.
- **Colorblind-safe patterns** — `aria: { enabled: true, decal: { show: true } }` overlays textures
  in addition to color.
- **Export** — `chart.getDataURL({type:'png', pixelRatio:2, backgroundColor:'#fff'})` (set
  `pixelRatio≥2` for retina; canvas is transparent by default, so set a background or expect
  transparency). Built-in button: `toolbox.feature.saveAsImage`. SVG renderer → use
  `chart.renderToSVGString()` for vector export (see `performance-and-ssr.md`).

## 6. Known limitations to design around

- No built-in number/locale formatting beyond templates → a function formatter, which breaks JSON
  serialization. Decide the formatter strategy up front.
- `large`/`largeThreshold` ≈ **scatter/bar only**, not line, and per-series (many small series
  don't benefit). For big lines use `sampling:'lttb'` + `symbol:false`.
- ECharts isn't built to draw millions of raw points — downsample upstream or per-zoom-window.
- Tree-shaken builds must `echarts.use([...])` every component + a renderer, or features silently
  no-op.
- SSR output is non-interactive (no tooltip/hover) without client hydration.
- v6 default layout ≠ v5 (legend bottom, new axis-label engine) — pin the `'v5'` theme to
  reproduce a v5 look.
