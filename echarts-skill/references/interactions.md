# Interactivity — events, dispatchAction, zoom, brush, linked charts, drill-down

ECharts interactivity is two-way: **listen** with `chart.on(...)` and **drive** with
`chart.dispatchAction(...)`. Components like `dataZoom`/`brush`/`tooltip`/`legend` provide the UI;
events let you react; `dispatchAction` lets external UI control the chart.

## Events
```js
chart.on('click', (p) => drillInto(p.name));          // p: seriesIndex, dataIndex, name, value, data, componentType
chart.on('click', { seriesName: 'Revenue' }, cb);     // scope to avoid axis/legend clicks
chart.on('legendselectchanged', (e) => e.selected);   // which series are on
chart.on('datazoom', (e) => reload(e.start, e.end));  // zoom window changed (% or startValue/endValue)
chart.on('brushselected', (e) => e.batch[0].selected);// lasso/rect selection
chart.on('finished', () => snapshot());               // drawing+animation done (before getDataURL)
```
Two families: **mouse** (`click`,`dblclick`,`mouseover`,`mouseout`,`mousemove`,`globalout`,
`contextmenu`) and **action** events fired after an interaction or `dispatchAction`
(`legendselectchanged`,`datazoom`,`brushselected`,`selectchanged`,`highlight`/`downplay`,
`timelinechanged`,`restore`,`rendered`,`finished`). `chart.off('click', handler)` removes.

## dispatchAction (drive the chart from code/UI)
```js
chart.dispatchAction({ type: 'highlight', seriesIndex: 0, dataIndex: 3 });   // emphasize
chart.dispatchAction({ type: 'showTip', seriesIndex: 0, dataIndex: 2 });     // pop a tooltip
chart.dispatchAction({ type: 'dataZoom', start: 20, end: 60 });              // move the zoom window
chart.dispatchAction({ type: 'legendToggleSelect', name: 'Email' });        // toggle a series
chart.dispatchAction({ type: 'select', seriesIndex: 0, dataIndex: [1,2] });  // programmatic select
```
Batch with `{ type:'dataZoom', batch:[{...},{dataZoomIndex:1,...}] }`.

## dataZoom (zoom & pan)
Usually pair an invisible `inside` (wheel/pinch/drag) with a visible `slider`:
```js
dataZoom: [
  { type: 'inside', xAxisIndex: 0 },
  { type: 'slider', xAxisIndex: 0, realtime: false }   // realtime:false smooths big-data drags
]
```
`filterMode:'filter'|'weakFilter'|'empty'|'none'` controls whether out-of-window data is dropped
(affects other axes' auto-scaling). Listen to `datazoom` to lazy-load or re-downsample the visible
range for large series (see `performance-and-ssr.md`).

## brush (rectangular / lasso selection, cross-filtering)
Add the `brush` component (+ usually `toolbox.feature.brush`), then react:
```js
option = { brush: { toolbox: ['rect','polygon','clear'], xAxisIndex: 0 }, /* ... */ };
chart.on('brushselected', (e) => highlightRows(e.batch[0].selected));
```
Combine with `connect` to coordinate selection across charts.

## Linked charts (shared tooltip/zoom/legend + combined export)
```js
chart1.group = 'g1'; chart2.group = 'g1';
echarts.connect('g1');               // or echarts.connect([chart1, chart2])
// echarts.disconnect('g1') to unlink; getConnectedDataURL() exports them as one image
```

## Click-to-drill / dynamic updates
Swap data on click, using merge control so stale series clear:
```js
chart.on('click', (p) => {
  const detail = drilldownData[p.name];
  if (!detail) return;
  chart.setOption({ xAxis: { data: detail.cats }, series: [{ data: detail.values }] },
                  { replaceMerge: ['series'] });
});
```
Keep a stack for a "back" action. For animated type/shape morphing between states (bar→pie,
parent→children), use **`universalTransition`**:
```js
series: [{ type: 'bar', id: 'main', universalTransition: { enabled: true }, /* ... */ }]
// then setOption a new series with the same id / matching dataGroupId — ECharts morphs between them
```

## Purposeful interaction & animation (design intent)

Interaction and motion should serve comprehension, not decoration. Default to *less*, and make each
piece earn its place.

**Interaction — every affordance answers a question the user actually has:**
- Add `dataZoom` only when the series is long enough that detail is lost at full extent — not by reflex.
- Use `emphasis.focus:'self'|'series'|'adjacency'` to *isolate* — hovering one node/series fades the
  rest so the user can read it. This is the highest-value interaction for dense charts (sankey/graph/
  multi-series). Pair with a `blur` state for the faded elements.
- `tooltip` is detail-on-demand: keep the chart uncluttered and let the tooltip carry the precise
  numbers. Prefer `valueFormatter` so values are formatted without rebuilding the tooltip.
- Click should do something meaningful (drill-down, cross-filter, navigation) — don't bind clicks
  that have no effect. Scope handlers (`chart.on('click','series',cb)`) so axis/legend clicks don't
  misfire.
- Linked/`connect`ed charts when several views share an x-axis (shared crosshair beats hunting across
  panels).

### Stacked bar/column: emphasize the hovered category

ECharts does **not** have a built-in `emphasis.focus: 'column'` mode. On stacked bars, native hover
emphasizes the single bar segment under the pointer, not all stacked series at that category. For a
fast, crosshair-aligned category cue, prefer the built-in axis pointer shadow instead of mutating
every data point on pointer movement:

```js
tooltip: {
  trigger: 'axis',
  axisPointer: {
    type: 'shadow',
    shadowStyle: { color: 'rgba(0,0,0,0.08)' },
  },
}
```

If the product really needs "focused column bright, every other column dimmed", use a custom
data-index update — but treat it as a **high-cost interaction**. ECharts has to diff/merge every
point you mutate and repaint the canvas on pointer movement, so this can feel laggy even at modest
sizes (for example 48 periods × 5 stacked series = 240 point objects per move):

```js
chart.on('updateAxisPointer', (event) => {
  const axisValue = event.axesInfo?.find((axis) => axis.axisDim === 'x')?.value;
  const dataIndex = categories.findIndex((category) => String(category) === String(axisValue));
  if (dataIndex < 0 || dataIndex === activeIndex) return;
  activeIndex = dataIndex;

  chart.setOption({
    animationDurationUpdate: 80,
    animationDelayUpdate: 0,
    series: option.series.map((series) => ({
      id: series.id,
      data: series.data.map((point, index) => ({
        ...point,
        itemStyle: { ...point.itemStyle, opacity: index === dataIndex ? 1 : 0.2 },
      })),
    })),
  }, { lazyUpdate: true, silent: true });
});
```

Only reach for that heavier pattern when the visual payoff is worth the pointer-move cost. Always
drive it from `updateAxisPointer` (not raw `mouseover`) so it follows the visible tooltip/crosshair,
skip repeated updates for the same `dataIndex`, keep update animation short, and make sure your
React/ECharts wrapper actually forwards the `updateAxisPointer` event — forgetting that merge step
makes the interaction silently never run.

**Animation — motion that aids reading, not motion for its own sake:**
- **Object constancy on update:** give series/data stable `id`s and use `universalTransition` so when
  data changes, marks *morph* rather than teleport — the eye tracks what changed. This is the point of
  animation: showing change, not entertaining.
- **Staggered reveal to establish reading order:** `animationDelay: (i) => i * 30` (and
  `animationDelayUpdate`) introduces bars/points in sequence so the structure reads left-to-right.
  Keep total reveal under ~600ms; long intros annoy.
- **Restraint on big/streaming data:** `animation:false` once point counts are high or updates are
  frequent — animation there is jank, not insight.
- **Respect user settings:** honor `prefers-reduced-motion` (e.g. set `animation:false` when the media
  query matches) for accessibility.
- Easing: `animationEasing:'cubicOut'` for entrances feels calm; avoid bouncy easings on data viz.

**Per-series-type defaults differ a lot — so animation looks inconsistent unless you make it
deliberate.** Animation is *on by default everywhere* (`animation:true`, `animationThreshold:2000`),
but the visible entrance varies sharply by series:
- **Prominent by default:** `line` (the line draws / area grows), `bar` (bars grow up), `scatter`
  (points scale in), `candlestick`, `pie` (sweeps). These read as "animated."
- **Subtle by default:** `heatmap`, `sankey`, `chord`, `graph`, `treemap` — mostly a quick fade,
  easy to miss.
- **No entrance animation:** **`custom` (`renderItem`) series**. `renderItem` returns static shapes,
  so a Gantt/violin/custom chart just appears. To animate it, add a per-element `transition` and an
  initial state in `renderItem` (e.g. start `style.opacity:0` or a zero-width rect and let ECharts
  tween to the real value), or stage it with `setOption` + `universalTransition`.

For a **consistent, intentional feel across a dashboard**, set the same entrance explicitly rather
than relying on per-type defaults: a root `animationDuration: 600, animationEasing: 'cubicOut'` (plus
a light `animationDelay: i => i*30` where a reading order helps), and for subtle/`custom` types add
the entrance yourself. Decide *once* whether a given chart should animate and apply it uniformly —
don't let the series type decide for you.

The test for any interaction or animation: *does it help the user understand the data faster or more
accurately?* If not, cut it.

## Mobile interaction
Enable a coarse pointer for tappable thin lines/small points: init opt `useCoarsePointer:true`
(auto-on for touch) + tune `pointerSize`. Prefer `dataZoom:{type:'inside'}` for pinch/drag; keep a
`slider` for discoverability.
