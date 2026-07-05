# Aesthetics — adapting a chart to ANY visual language

Goal: a chart that looks like it belongs in *this* product — whether the design language is flat,
glassmorphic, neumorphic, brutalist, editorial, or a specific brand. Dark vs light is just one
small axis of this; don't treat it as the whole job.

## Where a chart's look actually comes from (three layers)

A rendered ECharts chart's appearance is the sum of:
1. **The option/theme** — palette (`color`), `backgroundColor`, `textStyle` (font), and the
   styling of axes / lines / areas / labels / tooltip. This is what ECharts draws.
2. **The container ("card") CSS** — background, border, radius, shadow, blur. ECharts can't draw a
   `backdrop-filter`; effects like glass/neumorphism live on the DOM element around the canvas.
3. **The page backdrop** — what sits behind the card (a gradient, image, or solid). Glass needs
   something colorful behind it to refract.

So "make it glassmorphic" = translucent chart `backgroundColor:'transparent'` + a card with
`backdrop-filter:blur()` + a vivid page backdrop. Translating a design language means setting all
three deliberately. `build_chart_html.py` exposes layers 2–3 via `--card` and `--backdrop`; you
set layer 1 in the option/theme.

## Design-language recipes

Each recipe = a chart-side option fragment + the container treatment (the `--card` preset bakes the
container in; values shown so you can replicate in React/Vue/Angular too).

### Flat / minimal (default for dashboards, SaaS)
- **Chart:** clean palette, hairline split lines, no shadows. `splitLine.lineStyle.color:'#eef2f7'`,
  `axisLine.show:false` on the value axis, subtle `axisLabel` color `#64748b`.
- **Card:** `background:#fff; border:1px solid #e6e8eb; border-radius:14px; box-shadow:0 1px 3px rgba(16,24,40,.06)`.
- Build: `--card flat`.

### Glassmorphism (overlays, hero sections, modern marketing)
- **Chart:** `backgroundColor:'transparent'`; light text (`textStyle.color:'#f5f7ff'`); series with
  some translucency (`itemStyle.opacity:0.9`, soft gradients); muted, luminous palette.
- **Card:** `background:rgba(255,255,255,.14); backdrop-filter:blur(14px) saturate(140%);
  border:1px solid rgba(255,255,255,.35); border-radius:20px; box-shadow:0 8px 32px rgba(17,12,46,.18)`.
- **Backdrop:** a vivid gradient/photo (`linear-gradient(135deg,#6d5efc,#1fd1b5)`).
- Build: `--card glass` (sets a default gradient backdrop; override with `--backdrop`).

### Neumorphism (soft, tactile, single-hue UIs)
- **Chart:** `backgroundColor:'transparent'`; low-contrast monochrome palette tinted toward the
  surface color; muted labels (`#41506b`); minimal grid lines.
- **Card:** same hue as the page (`#e8ecf3`) with **dual shadows**
  `box-shadow:12px 12px 24px #c5cad3, -12px -12px 24px #fff; border-radius:24px`. The page backdrop
  must match the card color for the effect to read.
- Build: `--card neu`.

### Brutalism (editorial, bold, anti-corporate)
- **Chart:** high-contrast, primary/loud palette; thick series borders (`itemStyle.borderColor:'#111',
  borderWidth:2`); monospace `textStyle.fontFamily:'ui-monospace, monospace'`; hard tooltip
  (`borderColor:'#111', borderWidth:2, borderRadius:0`); no animation easing softness.
- **Card:** `background:#fdfd96; border:3px solid #111; border-radius:0; box-shadow:10px 10px 0 #111`
  (hard offset shadow, no blur), loud flat backdrop.
- Build: `--card brutal`.

### Editorial / print (reports, PDF, data journalism)
- **Chart:** restrained palette (often 1–2 accent colors + greys), serif or humanist `fontFamily`,
  direct labels over legends, generous whitespace, `renderer:'svg'` for crisp vector output. Thin
  rules, no chartjunk. Frequently a single highlighted series with the rest greyed.

### Brand-driven
- Encode the brand into a **registered theme** (below) once; every chart inherits it. Map brand
  primary/secondary/tertiary into `color`, brand ink into `textStyle.color` and axis colors, brand
  surface into the card. Keep type to the brand font with a system fallback.

## Custom themes (the durable way to stay consistent)

A theme is a partial `option` of defaults keyed by component type — register once, reuse everywhere:
```js
echarts.registerTheme('brand', {
  color: ['#2563eb','#16a34a','#f59e0b','#dc2626','#7c3aed'],
  backgroundColor: 'transparent',                 // let the card show through
  textStyle: { fontFamily: 'Inter, system-ui, sans-serif', color: '#334155' },
  title: { textStyle: { color: '#0f172a', fontWeight: 600 } },
  categoryAxis: { axisLine: { lineStyle: { color: '#cbd5e1' } }, axisLabel: { color: '#475569' } },
  valueAxis: { splitLine: { lineStyle: { color: '#eef2f7' } }, axisLabel: { color: '#94a3b8' } },
  legend: { textStyle: { color: '#475569' } },
  tooltip: { backgroundColor: 'rgba(15,23,42,.92)', borderWidth: 0, textStyle: { color: '#fff' } }
});
```
Feed it to the build script with `--theme-file brand.json --theme-name brand`, or `echarts.init(dom,'brand')`
in app code. The Theme Builder (`echarts.apache.org/en/theme-builder.html`) exports a registerable JSON.

## Palette discipline (applies to every style)
- Keep categorical series to ~6–8 colors; beyond that, change the encoding (small multiples, a
  `visualMap` ramp) rather than adding colors.
- **Sequential/diverging data** (heatmap, choropleth) → `visualMap.inRange.color` with a
  perceptually-ordered ramp, never the categorical palette. Sequential blues
  `['#e0f3f8','#abd9e9','#74add1','#4575b4']`; diverging
  `['#313695','#74add1','#fee090','#f46d43','#a50026']`.
- **Gradients** for area fills (subtle, single-hue — needs the `echarts` namespace, so use the
  `getOption(echarts, chart)` form):
  ```js
  areaStyle: { color: new echarts.graphic.LinearGradient(0,0,0,1,[
    { offset:0, color:'rgba(37,99,235,.45)' }, { offset:1, color:'rgba(37,99,235,0)' }]) }
  ```

## Dark mode (one axis, not the goal)
`darkMode:true` re-derives auto label colors; pair with a dark card + dark-tuned palette. v6 supports
**runtime theme switching** without re-init — register a light and a dark theme and swap on
`matchMedia('(prefers-color-scheme: dark)')`. But remember dark/light is orthogonal to the design
language above: a glass chart can be light-on-vivid or dark-on-vivid.

## Typography & restraint (every style)
- Set `textStyle.fontFamily` once at the theme/root; labels, axes, legend, tooltip inherit it.
- Title ~16–18px / 600; axis & legend ~12px. Let v6's auto label layout prevent collisions.
- Cut chartjunk: drop needless split lines, heavy borders, shadows on the data itself; prefer direct
  labels or a single highlighted series over a crowded legend. Ink should belong to the data.
