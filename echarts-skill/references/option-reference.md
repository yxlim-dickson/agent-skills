# Option reference — components, dataset, cross-cutting keys, instance API

The canonical per-key docs live at `https://echarts.apache.org/en/option.html#<component>.<path>`
(e.g. `#series-line.smooth`). This file is the map: what exists, what each piece does, and how
the pieces wire together.

## Mental model

An `option` is one plain object passed to `chart.setOption(option)`. Top-level keys are:
- **components** — single object *or* array (`title`, `xAxis`, `grid`, `legend`, `visualMap`,
  `dataZoom`, …),
- **`series`** — the array of marks (the actual chart),
- **`dataset`** — shared tabular data + transforms,
- **globals** — `color`, `backgroundColor`, `animation*`, `textStyle`, `aria`, `darkMode`,
  `useUTC`, `progressive`, etc.

Components are wired by **index/id**. A series binds to a coordinate system via
`xAxisIndex`/`yAxisIndex`/`polarIndex`/`geoIndex`/`calendarIndex`/`radarIndex`/
`singleAxisIndex`/`parallelIndex`/`gridIndex`, and to data via `datasetIndex`/`datasetId` +
`encode`.

## Top-level components

| Key | Purpose | Most-used keys |
|---|---|---|
| `title` | Main/sub title (array → multiple). | `text`, `subtext`, `left/top/right/bottom`, `textStyle`, `link`. v6 adds `coord`/`coordinateSystem` to place a title inside a `calendar`/`matrix` cell. |
| `legend` | Toggle series/data on/off. | `type:'plain'|'scroll'`, `data`, `orient`, `left/top/right/bottom`, `selectedMode`, `selected`, `formatter`, `icon`. v6 default sits at the bottom. |
| `grid` | Cartesian drawing box for x/y axes (array → multiple grids). | `left/top/right/bottom`, `width/height`, `containLabel` (v5) / `outerBounds` (v6), `backgroundColor`. |
| `xAxis`/`yAxis` | Cartesian axes (array → dual axes). | `type:'value'|'category'|'time'|'log'`, `data` (category only), `name`/`nameLocation`/`nameGap`, `min`/`max`/`scale`/`boundaryGap`, `interval`/`splitNumber`, `position`/`offset`, `inverse`, `axisLine`/`axisTick`/`axisLabel`/`splitLine`/`splitArea`, `gridIndex`. |
| `polar` + `radiusAxis` + `angleAxis` | Polar coordinate system. | `polar.center`/`radius`; `angleAxis.startAngle`/`clockwise`. |
| `radar` | Radar coordinate component (distinct from the radar *series*). | `indicator:[{name,max,min}]`, `shape:'polygon'|'circle'`, `center`, `radius`, `splitNumber`. |
| `dataZoom` | Zoom/pan a data window (array). | `type:'inside'|'slider'`, `xAxisIndex`/`yAxisIndex`, `start`/`end` (%) or `startValue`/`endValue`, `filterMode`, `minSpan`/`maxSpan`, `realtime`. |
| `visualMap` | Map values → color/size/opacity/symbol. | `type:'continuous'|'piecewise'`, `min`/`max`, `dimension`, `seriesIndex`, `inRange`/`outOfRange`, `pieces` (piecewise), `calculable`, `orient`, `text`. |
| `tooltip` | Hover/click popup (global, per-series, or per-axis). | `trigger:'item'|'axis'|'none'`, `axisPointer:{type:'line'|'shadow'|'cross'}`, `formatter`, `valueFormatter` (v5.3+), `confine`, `appendToBody`, `position`, `renderMode:'html'|'richText'`. |
| `axisPointer` | Global crosshair shared across grids (enables linked pointers). | `link`, `type`, `label`, `snap`, `triggerTooltip`. |
| `toolbox` | Built-in buttons. | `feature.saveAsImage`, `feature.dataZoom`, `feature.magicType:{type:['line','bar','stack']}`, `feature.restore`, `feature.dataView`, `feature.brush`. |
| `brush` | Rect/polygon selection for highlight/cross-filter. | `toolbox:['rect','polygon','lineX','lineY','keep','clear']`, `brushMode`, `brushLink`, `seriesIndex`, `inBrush`/`outOfBrush`. |
| `geo` | Standalone geographic coord system. | `map`, `roam`, `center`, `zoom`/`scaleLimit`, `regions`, `nameProperty`, `projection` (v5.3+), `itemStyle`/`emphasis`/`label`. |
| `parallel` + `parallelAxis` | Parallel-coordinates system + its axes. | `parallel.layout`, `axisExpandable`; `parallelAxis.dim`/`type`/`data`/`min`/`max`. |
| `singleAxis` | One 1-D axis (themeRiver, scatter-on-a-line). | `type`, `orient`, position keys. |
| `calendar` | Calendar coord system for heatmaps. | `range`, `cellSize`, `orient`, `dayLabel`/`monthLabel`/`yearLabel`. |
| `timeline` | Playable steps; each swaps in `options[i]` (paired with top-level `options:[...]`). | `axisType`, `data`, `autoPlay`, `playInterval`, `currentIndex`. |
| `graphic` | Free-form shapes/text/images overlaid on the chart. | `elements:[{type:'rect'|'circle'|'image'|'text'|'group'|'path', left/top, shape, style, z, draggable, onclick}]`. |
| `matrix` (v6) | Matrix coordinate system to lay components/series into cells. | grid of `x`/`y` dimensions; place items with `coord`. |
| `dataset` | Shared data + transforms. | `source`, `dimensions`, `sourceHeader`, `transform`, `fromDatasetIndex`/`fromTransformResult`. |
| `aria` | Accessibility: auto descriptions + decal patterns. | `enabled`, `label`, `decal:{show:true}`. |
| globals | `color` (palette array), `backgroundColor`, `textStyle`, `darkMode`, `useUTC`, `animation`/`animationDuration`/`animationEasing`/`animationDelay` (delay/duration may be `(idx)=>ms` for stagger), `progressive`/`progressiveThreshold`, `blendMode`, `hoverLayerThreshold`. |

## dataset + transform + encode

**Source shapes:** 2-D array with optional header row · array of objects · column-oriented
(`{dimensions, source}` with `seriesLayoutBy:'column'|'row'`).

**Mapping → series:** a series binds via `datasetIndex` (default 0) and `encode` decides which
columns feed which roles:
```js
series: { type: 'bar', datasetIndex: 0,
  encode: { x: 'product', y: ['2024','2025'], tooltip: [1,2], itemName: 0, seriesName: 1 } }
```
`encode` roles vary by coordinate system: cartesian `x`/`y`; polar `radius`/`angle`; geo
`lng`/`lat`; plus `value`, `itemName`, `seriesName`, `tooltip`, `label`, `itemId`. Reference
dimensions by header **name** or numeric **index**.

**Transforms** — a downstream `dataset` declares `transform` and pulls input via
`fromDatasetIndex`/`fromDatasetId` (default 0):
```js
dataset: [
  { source: [...] },
  { transform: { type: 'filter', config: { dimension: 'Year', '=': 2011 } } }
]
```
- **`filter`** — `config` is a condition `{dimension, eq|lt|lte|gt|gte|ne|reg|'='|...}`, combine
  with parallel `and`/`or`/`not`.
- **`sort`** — `config:{ dimension, order:'asc'|'desc' }` (array for multi-key; `parser:'time'`).
- **`boxplot`** (built-in) — raw value arrays → box stats (result 0) + outliers (result 1).
- **Piped** — `transform` can be an **array**, applied in sequence.
- **Multiple outputs** — grab a non-default output with `fromTransformResult: N`.
- `transform.print:true` — dev-only debug dump.

**External stats (echarts-stat / ecStat)** — register once, reference by namespaced type:
```js
import { transform } from 'echarts-stat';
echarts.registerTransform(transform.regression);   // also histogram, clustering, aggregate
dataset: [{ source }, { transform: { type: 'ecStat:regression', config: { method: 'linear' } } }]
```
- `ecStat:histogram` — `config.method:'squareRoot'|'scott'|'freedmanDiaconis'|'sturges'`.
- `ecStat:regression` — `config.method:'linear'|'exponential'|'logarithmic'|'polynomial'`,
  `order`, `formulaOn`.
- `ecStat:clustering` — `config.clusterCount`, `outputType`, `outputClusterIndexDimension`.
- `ecStat:aggregate` — group-by + `sum`/`average`/`count`/`min`/`max`/`Q1`/`Q3`/`median`.

(The HTML build script registers all four ecStat transforms when you pass `--stat`.)

> **echarts-stat ↔ v6 caveat (important).** `echarts-stat` (ecStat) was last released **1.2.0 in
> 2020** (the echarts-5 era) and is effectively unmaintained. Its `ecStat:*` transforms register
> fine but **may not execute correctly under echarts@6** — a chart can come up blank or throw at
> `setOption`. If you need a statistical transform on a v6 chart and it misbehaves, either pin
> echarts to a 5.x line (`build_chart_html.py --echarts-version 5.5.1`) **or**, for the common
> case of a **regression / trend line**, skip the plugin entirely and compute the fit in a few
> lines of plain JS (dependency-free, works on any version) — see the "Trend line without ecStat"
> recipe in `series-catalog.md`. Prefer the dependency-free path when the deliverable must be a
> single robust v6 file.

## Cross-cutting keys (appear on most series + data items)

**Style objects**
- `itemStyle` — fill: `color`, `borderColor/Width/Type/Radius`, `opacity`, `shadowBlur/Color`,
  `decal`.
- `lineStyle` — stroke: `color`, `width`, `type:'solid'|'dashed'|'dotted'|number[]`, `curveness`,
  `cap`, `opacity`.
- `areaStyle` — fill under line/radar: `color` (string or gradient), `opacity`, `origin`.
- `label` — text on marks: `show`, `position`, `formatter`, `color`, `fontSize`, `rotate`,
  `distance`, `rich`, `overflow`. `labelLine` styles leader lines (pie/funnel). `labelLayout`
  does collision avoidance (`hideOverlap`, `moveOverlap`).

**Interaction states** (unified v5+) — each series/data item may override style per state:
- `emphasis` — on hover/highlight. `emphasis.focus:'none'|'self'|'series'|'ancestor'|'descendant'|'adjacency'`, `blurScope`.
- `blur` — applied to non-focused items when something else is emphasized.
- `select` — applied to selected items; enable via `selectedMode:true|'single'|'multiple'`.

**Annotations** (per series)
- `markPoint` — `data:[{type:'max'|'min'|'average'}|{name,coord:[x,y]}]`.
- `markLine` — `data:[{type:'average'},{xAxis:value},[{coord},{coord}]]`, `silent`, `lineStyle`.
- `markArea` — `data:[[{xAxis:'a'},{xAxis:'b'}]]` shaded regions.

**Formatter templates** (string form) — `{a}` series name · `{b}` data name/category · `{c}`
value · `{d}` percent (pie/funnel) · `{c0}`/`{c1}` index into a value array · `{@dimName}` /
`{@[idx]}` for dataset dimensions. Callback form and the `params` object: see `gotchas.md` §2.

**Axis types** — `value` (continuous; no `data`) · `category` (discrete; needs `data`;
`boundaryGap:true` for bars) · `time` (temporal; auto tick formatting) · `log` (`logBase`,
values > 0).

**Other recurring keys** — `symbol`/`symbolSize`/`symbolRotate`/`symbolOffset`, `clip`, `silent`,
`cursor`, `z`/`zlevel`/`z2` (draw order; separate canvas per `zlevel`), `colorBy:'series'|'data'`,
`stack`/`stackStrategy`, `sampling`, `large`/`largeThreshold`, `universalTransition`.

## Instance / global API

```js
const chart = echarts.init(dom, theme?, {
  renderer: 'canvas' | 'svg',   // svg = crisp print / SSR; canvas = big data / animation
  devicePixelRatio: window.devicePixelRatio,
  useDirtyRect: false,          // v5+ partial-repaint perf
  useCoarsePointer, pointerSize,// v5.4 bigger touch hit area
  ssr: false, width, height,    // v5.3 server-side SVG (renderToSVGString)
  locale: 'EN'
});
```

**setOption**
```js
chart.setOption(option, { notMerge, lazyUpdate, replaceMerge, silent });
```
- `notMerge` (default false) — true discards the previous option.
- `replaceMerge: ['series','xAxis']` (v5+) — replace, not merge, named component types (use
  `id`s to control matching) so removed components actually disappear.
- `lazyUpdate` — defer the re-render to next frame.

**Lifecycle/sizing** — `chart.resize({width?,height?})` (call on container resize; positional
args are ignored — must be an object) · `chart.getOption()` (merged option, all arrays) ·
`chart.clear()` · `chart.dispose()` / `echarts.dispose(target)` · `echarts.getInstanceByDom(dom)`
· `chart.showLoading()/hideLoading()`.

**Events** — two families: mouse (`click`,`dblclick`,`mouseover`,`mouseout`,`mousemove`,
`globalout`,`contextmenu`) and action (`legendselectchanged`,`datazoom`,`brushselected`,
`selectchanged`,`highlight`/`downplay`,`timelinechanged`,`finished`,`rendered`).
```js
chart.on('click', { seriesIndex: 0 }, (p) => {...});   // optional query filter
chart.off('click', handler);
```

**dispatchAction** (drive interaction programmatically)
```js
chart.dispatchAction({ type: 'highlight', seriesIndex: 0, dataIndex: 3 });
chart.dispatchAction({ type: 'dataZoom', start: 20, end: 30 });
chart.dispatchAction({ type: 'showTip', seriesIndex: 0, dataIndex: 2 });
```
Common types: `highlight`/`downplay`, `select`/`unselect`/`toggleSelect`, `showTip`/`hideTip`,
`dataZoom`, `legendToggleSelect`, `brush`, `restore`, `timelineChange`.

**Export & linking** — `chart.getDataURL({type:'png'|'svg', pixelRatio, backgroundColor})` ·
`chart.getConnectedDataURL()` · `echarts.connect('group')` / per-instance `chart.group='group'`
(shared tooltip/zoom/legend across charts) · `chart.appendData({seriesIndex,data})` (streaming;
not with `dataset`) · `chart.convertToPixel`/`convertFromPixel` (overlays).

**Registration helpers** — `echarts.registerTheme(name, themeObj)` ·
`echarts.registerMap(name, {geoJSON}|geoJson, specialAreas?)` / `{svg}` (v5.1+) ·
`echarts.registerTransform(t)` · `echarts.registerLocale(name,cfg)` ·
`echarts.registerCustomSeries(type, renderItem)` (v6) · `echarts.use([...])` (tree-shaking).
