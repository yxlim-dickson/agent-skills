# ECharts v6, loading, and tree-shaking

## Versions
- **Target `echarts@6.1.0`** (latest stable; 6.0.0 shipped Jul 2025, 6.1.0 May 2026). v5's last
  line was 5.6.0.
- v6 is **largely backward compatible** with v5 — most v5 option objects render unchanged.

## What's new in v6 (worth using)
- **New default theme** — token-based palette + spacing; **legend defaults to the bottom**.
- **Runtime theme switching** and **dark-mode** adaptation without re-init (see theming ref).
- **New series / systems:** `chord` (chord diagram), `matrix` (coordinate system to lay out
  components/series in cells), scatter **jitter**, **broken axis** (axis breaks for large-magnitude
  data), enhanced candlestick. Custom-series-based **violin/contour/stage/bar-range/line-range**.
- **Reusable custom series** — `echarts.registerCustomSeries(type, renderItem)`; custom series can
  be npm-published.
- **Axis label auto-layout** — overflow/overlap prevention on by default.
- Assorted: graph `thumbnail`, sankey roaming, `roamTrigger`, markLine/Point/Area gain
  `z`/`relativeTo`, tooltip `displayTransition`, visualMap `unboundedRange`, legend `triggerEvent`.

## Breaking changes v5 → v6 (the only ones that usually bite)
1. **Default theme changed** — colors *and* default component positions (legend→bottom). To
   restore the v5 look entirely: import `echarts/theme/v5` and init with theme `'v5'`. To restore
   only the v5 palette, set `color: ['#5470c6','#91cc75','#fac858','#ee6666','#73c0de','#3ba272','#fc8452','#9a60b4','#ea7ccc']`.
   (The old v5 `light` theme was renamed `echarts/theme/rainbow`.)
2. **Axis label/name layout** — overflow + name/label overlap prevention now on by default, so
   positions may shift. Opt out with `grid.outerBoundsMode:'none'` and/or
   `xAxis/yAxis.nameMoveOverlap:false`.
3. **Rich-text inheritance** — `label.rich`/`textStyle.rich` now inherit font props from the plain
   label. Restore old behavior with `richInheritPlainLabel:false`.

Everything else in the v5 `option` schema can be treated as compatible.

## Loading

**Full build via CDN (what `build_chart_html.py` uses — no build step, everything included):**
```html
<script src="https://cdn.jsdelivr.net/npm/echarts@6.1.0/dist/echarts.min.js"></script>
<!-- optional plugins, AFTER echarts: -->
<script src="https://cdn.jsdelivr.net/npm/echarts-gl@2/dist/echarts-gl.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/echarts-stat@1/dist/ecStat.min.js"></script>
```
(unpkg mirror: `https://unpkg.com/echarts@6/dist/echarts.min.js`.)

**npm:** `npm install echarts@6` (→ 6.1.0). Import everything:
```js
import * as echarts from 'echarts';
```

**Tree-shaking (`echarts/core`) — smallest bundle.** You must register every chart, every
component you use, *and* a renderer, before `init`:
```js
import * as echarts from 'echarts/core';
import { BarChart, LineChart } from 'echarts/charts';
import { GridComponent, TooltipComponent, TitleComponent, LegendComponent,
         DatasetComponent, TransformComponent, DataZoomComponent, VisualMapComponent } from 'echarts/components';
import { LabelLayout, UniversalTransition } from 'echarts/features';
import { CanvasRenderer } from 'echarts/renderers'; // or SVGRenderer
echarts.use([BarChart, LineChart, GridComponent, TooltipComponent, TitleComponent,
             LegendComponent, DatasetComponent, TransformComponent, DataZoomComponent,
             VisualMapComponent, LabelLayout, UniversalTransition, CanvasRenderer]);
```
Rules: charts → `*Chart` from `echarts/charts`; components → `*Component` from `echarts/components`;
a renderer is **mandatory**; forgetting any used component makes that feature silently no-op.
TypeScript: compose a minimal option type with `ComposeOption<...>` from `echarts/core`.

## Plugins
- **echarts-gl** (3D/GL: `bar3D`,`scatter3D`,`line3D`,`surface`,`map3D`,`globe`,`graphGL`,
  `scatterGL`,`flowGL`). Script tag after echarts, or `import 'echarts-gl'`. **Caveat:** the
  echarts-gl README still officially states "compatible with ECharts 5.x"; an echarts-gl 2.1.0
  shipped alongside echarts 6.1.0 but v6 compatibility isn't *officially documented*. If 3D is
  critical and you hit issues, verify echarts-gl 2.1.0 against echarts 6.1.0, or pin echarts to 5.x
  for GL-heavy work. GL series also require WebGL (won't render in SSR).
- **echarts-stat / ecStat** (regression, histogram, clustering, aggregate as `ecStat:*` dataset
  transforms). Register with `echarts.registerTransform(transform.regression)` etc. **Caveat:**
  ecStat's last release is **1.2.0 (2020)** and it's effectively unmaintained — its transforms
  register under echarts@6 but **may not execute correctly on v6** (blank chart / throw). If a
  `--stat` chart misbehaves, pin echarts to 5.x (`--echarts-version 5.5.1`); for a regression/trend
  line specifically, prefer the dependency-free JS fit in `series-catalog.md` (works on any
  version). Same "verify before relying on it under v6" caution as echarts-gl above.
