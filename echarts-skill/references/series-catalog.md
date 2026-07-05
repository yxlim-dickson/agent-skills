# Series catalog — minimal working `option` per chart type

Copy the skeleton for the series you need, then adapt. Each is a complete, valid v6 `option`
(the object you pass to `setOption`). They are deliberately minimal so the *shape* is obvious;
layer on `title`/`legend`/`tooltip`/styling from `option-reference.md` as needed.

Conventions used below: `data` inline for clarity, but prefer `dataset` + `encode` for tabular
charts (see the dataset section at the end). Every value-axis omits `data`; every category axis
supplies it.

## Table of contents
- Cartesian: [line](#line) · [bar](#bar) · [scatter / effectScatter](#scatter) · [candlestick](#candlestick) · [boxplot](#boxplot) · [heatmap](#heatmap-cartesian) · [pictorialBar](#pictorialbar) · [custom](#custom)
- Round/part-of-whole: [pie / doughnut / rose](#pie) · [funnel](#funnel) · [gauge](#gauge) · [radar](#radar)
- Hierarchy: [tree](#tree) · [treemap](#treemap) · [sunburst](#sunburst)
- Relational/flow: [graph (network)](#graph) · [sankey](#sankey) · [chord (v6)](#chord) · [lines (trajectories)](#lines)
- Time/stream: [themeRiver](#themeriver) · [calendar heatmap](#calendar-heatmap)
- Other coordinate systems: [polar](#polar) · [parallel](#parallel)
- Geo: [map (choropleth)](#map) · [geo + scatter](#geo-scatter)
- 3D / GL: [bar3D / scatter3D / surface / globe / graphGL](#gl-3d)
- Mixing types & dual axes: [combo](#combo)
- [Using `dataset` + `encode`](#dataset)

---

## line
Trend over an ordered axis. Add `areaStyle:{}` for an area chart, `smooth:true` to curve,
`stack:'total'` to stack, `step:'middle'` for a step chart.
```js
option = {
  tooltip: { trigger: 'axis' },
  xAxis: { type: 'category', data: ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'] },
  yAxis: { type: 'value' },
  series: [{ type: 'line', data: [120,132,101,134,90,230,210], smooth: true }]
};
```
Time axis variant (use `time`, not `category`, for real dates):
```js
option = {
  tooltip: { trigger: 'axis' },
  xAxis: { type: 'time' },
  yAxis: { type: 'value' },
  series: [{ type: 'line', showSymbol: false,
    data: [['2026-01-01',120],['2026-02-01',150],['2026-03-01',105]] }]
};
```

## bar
Comparison across categories. Horizontal = swap which axis is `category`. Stack with a shared
`stack` name. Bar race uses `realtimeSort:true` + frequent `setOption`.
```js
option = {
  tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
  legend: {},
  xAxis: { type: 'category', data: ['Q1','Q2','Q3','Q4'] },
  yAxis: { type: 'value' },
  series: [
    { name: '2024', type: 'bar', data: [320,302,301,334] },
    { name: '2025', type: 'bar', data: [120,132,101,134] }
  ]
};
```
Horizontal stacked:
```js
option = {
  legend: {}, tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
  xAxis: { type: 'value' },
  yAxis: { type: 'category', data: ['North','South','East','West'] },
  series: [
    { name: 'Online',  type: 'bar', stack: 'total', data: [120,132,101,134] },
    { name: 'Offline', type: 'bar', stack: 'total', data: [220,182,191,234] }
  ]
};
```

## scatter
Correlation/bubble. `symbolSize` may be a number or `(val) => size` for a bubble chart.
`effectScatter` adds a ripple (good for highlighting a few points).
```js
option = {
  xAxis: {}, yAxis: {},
  series: [{
    type: 'scatter',
    symbolSize: (d) => Math.sqrt(d[2]) * 3,   // 3rd dim drives bubble size
    data: [[10,8.04,40],[8,6.95,90],[13,7.58,30],[9,8.81,55],[11,8.33,70]]
  }]
};
```

## scatter + trend line (without ecStat — v6-safe)
A regression/trend line **without depending on echarts-stat** (which is unmaintained and may not
run under v6 — see `option-reference.md`). Compute the least-squares fit in plain JS and plot it as
a normal `line` series. Works on any ECharts version; use the `getOption(echarts)` form so it drops
straight into `build_chart_html.py` (no `--stat` needed).
```js
function getOption(echarts) {
  const pts = [[42,3.8],[45,4.2],[50,4.9],[55,5.4],[60,6.1],[66,6.5],[72,7.9],[79,8.2],[85,9.6]]; // [temp, power]
  // least-squares linear fit -> two endpoints for the line
  let n=pts.length, sx=0, sy=0, sxy=0, sxx=0;
  for (const [x,y] of pts){ sx+=x; sy+=y; sxy+=x*y; sxx+=x*x; }
  const slope=(n*sxy-sx*sy)/(n*sxx-sx*sx), b=(sy-slope*sx)/n;
  const xs=pts.map(p=>p[0]), x0=Math.min(...xs), x1=Math.max(...xs);
  const fit=[[x0, slope*x0+b],[x1, slope*x1+b]];
  return {
    legend: {}, tooltip: { trigger: 'item' },
    xAxis: { type:'value', name:'Temperature (°C)', scale:true },
    yAxis: { type:'value', name:'Power (MW)', scale:true },
    series: [
      { name:'Readings', type:'scatter', data:pts, symbolSize:10 },
      { name:`Trend  y=${slope.toFixed(2)}x+${b.toFixed(1)}`, type:'line', data:fit,
        showSymbol:false, lineStyle:{ width:2 } }
    ]
  };
}
```
For exponential/logarithmic/polynomial fits, either swap in the matching closed-form math or — if
you specifically want the dataset-transform pipeline — use ecStat with echarts pinned to 5.x.

## candlestick
OHLC financial. Data order is **[open, close, low, high]**.
```js
option = {
  xAxis: { type: 'category', data: ['Mon','Tue','Wed','Thu','Fri'] },
  yAxis: { scale: true },
  series: [{
    type: 'candlestick',
    data: [[20,34,10,38],[40,35,30,50],[31,38,33,44],[38,15,5,42],[16,28,12,34]]
  }]
};
```

## boxplot
Distribution (5-number summary). Easiest with the built-in `boxplot` dataset transform, which
turns raw value arrays into box stats:
```js
option = {
  dataset: [
    { source: [[850,740,900,1070,930],[960,940,960,940,880],[880,880,790,520,990]] },
    { transform: { type: 'boxplot' } },   // result[0] = boxes
    { fromDatasetIndex: 1, fromTransformResult: 1 }  // result[1] = outliers
  ],
  xAxis: { type: 'category' },
  yAxis: { type: 'value' },
  series: [
    { type: 'boxplot', datasetIndex: 1 },
    { type: 'scatter', datasetIndex: 2 }   // plot outliers
  ]
};
```

## heatmap (cartesian)
Density grid; **requires a `visualMap`** to map value → color.
```js
option = {
  tooltip: {},
  xAxis: { type: 'category', data: ['Mon','Tue','Wed','Thu','Fri'] },
  yAxis: { type: 'category', data: ['Morning','Noon','Evening'] },
  visualMap: { min: 0, max: 10, calculable: true, orient: 'horizontal', left: 'center', bottom: 0 },
  series: [{
    type: 'heatmap',
    data: [[0,0,5],[1,0,1],[2,0,0],[0,1,7],[1,1,3],[2,1,8],[0,2,2],[1,2,9],[2,2,4]],
    label: { show: true }
  }]
};
```

## pictorialBar
Bars drawn from repeated symbols/images (infographic style).
```js
option = {
  xAxis: { type: 'category', data: ['A','B','C'] },
  yAxis: {},
  series: [{
    type: 'pictorialBar', symbol: 'circle', symbolRepeat: true, symbolSize: [16,16],
    data: [5, 8, 3]
  }]
};
```

## custom
Render anything via `renderItem(params, api)`. Use for novel chart types (Gantt, violin,
candlestick variants). `api.value(i)` reads a data dimension; `api.coord([x,y])` projects to
pixels; return a shape descriptor.
```js
option = {
  xAxis: { type: 'value' }, yAxis: { type: 'category', data: ['T1','T2','T3'] },
  series: [{
    type: 'custom',
    renderItem: (params, api) => {
      const cat = api.value(0), start = api.coord([api.value(1), cat]), end = api.coord([api.value(2), cat]);
      const h = api.size([0,1])[1] * 0.6;
      return { type: 'rect',
        shape: { x: start[0], y: start[1]-h/2, width: end[0]-start[0], height: h },
        style: api.style() };
    },
    encode: { x: [1,2], y: 0 },
    data: [[0,5,10],[1,2,8],[2,6,9]]   // [category, start, end]
  }]
};
```

## pie
Part-of-whole. Doughnut = `radius:['40%','70%']`. Rose/nightingale = `roseType:'area'`.
```js
option = {
  tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
  legend: { top: 'bottom' },
  series: [{
    type: 'pie', radius: ['40%','70%'], avoidLabelOverlap: true,
    data: [
      { value: 1048, name: 'Search' }, { value: 735, name: 'Direct' },
      { value: 580, name: 'Email' },   { value: 484, name: 'Affiliate' }
    ],
    emphasis: { focus: 'self', itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.3)' } }
  }]
};
```

## funnel
Stage conversion.
```js
option = {
  series: [{
    type: 'funnel', left: '10%', width: '80%', sort: 'descending', gap: 2,
    label: { show: true, position: 'inside' },
    data: [
      { value: 100, name: 'Visit' }, { value: 80, name: 'Signup' },
      { value: 60, name: 'Trial' },  { value: 40, name: 'Paid' }
    ]
  }]
};
```

## gauge
Single KPI vs range. Colored arc via `axisLine.lineStyle.color: [[pct,color],...]`.
```js
option = {
  series: [{
    type: 'gauge', min: 0, max: 100,
    axisLine: { lineStyle: { width: 18, color: [[0.3,'#ee6666'],[0.7,'#fac858'],[1,'#91cc75']] } },
    detail: { formatter: '{value}%' },
    data: [{ value: 72, name: 'Uptime' }]
  }]
};
```

## radar
Multivariate comparison on a `radar` coordinate component (note: the coord component is separate
from the series).
```js
option = {
  radar: { indicator: [
    { name: 'Sales', max: 100 }, { name: 'Admin', max: 100 }, { name: 'Tech', max: 100 },
    { name: 'Support', max: 100 }, { name: 'Dev', max: 100 }, { name: 'Marketing', max: 100 }
  ]},
  series: [{
    type: 'radar', areaStyle: {},
    data: [
      { value: [60,73,85,40,90,70], name: 'Budget' },
      { value: [50,60,80,70,75,65], name: 'Actual' }
    ]
  }]
};
```

## tree
Node-link hierarchy. `data` is a single nested root `{name, children:[...]}`. `layout:'radial'`
for a radial tree.
```js
option = {
  series: [{
    type: 'tree', data: [{
      name: 'root', children: [
        { name: 'A', children: [{ name: 'A1' }, { name: 'A2' }] },
        { name: 'B', children: [{ name: 'B1' }] }
      ]
    }],
    left: '5%', right: '15%', top: '5%', bottom: '5%',
    symbolSize: 8, expandAndCollapse: true,
    label: { position: 'left', align: 'right' },
    leaves: { label: { position: 'right', align: 'left' } }
  }]
};
```

## treemap
Nested rectangles sized by value. `levels` styles each depth.
```js
option = {
  series: [{
    type: 'treemap',
    data: [
      { name: 'Eng', value: 40, children: [{ name: 'FE', value: 25 }, { name: 'BE', value: 15 }] },
      { name: 'Sales', value: 30, children: [{ name: 'NA', value: 20 }, { name: 'EU', value: 10 }] }
    ],
    levels: [{ itemStyle: { borderColor: '#fff', borderWidth: 2, gapWidth: 2 } }]
  }]
};
```

## sunburst
Radial hierarchy (data shape identical to treemap).
```js
option = {
  series: [{
    type: 'sunburst', radius: [0,'90%'],
    data: [
      { name: 'A', children: [{ name: 'A1', value: 5 }, { name: 'A2', value: 3 }] },
      { name: 'B', value: 4 }
    ],
    label: { rotate: 'radial' }
  }]
};
```

## graph
Network / relationships. `layout:'force'` auto-positions; `'none'` uses supplied x/y;
`'circular'` arranges on a ring. `categories` colors nodes by group.
```js
option = {
  tooltip: {},
  legend: [{ data: ['Group A','Group B'] }],
  series: [{
    type: 'graph', layout: 'force', roam: true,
    force: { repulsion: 120, edgeLength: 80 },
    categories: [{ name: 'Group A' }, { name: 'Group B' }],
    data: [
      { id: '0', name: 'Node 0', category: 0, symbolSize: 30 },
      { id: '1', name: 'Node 1', category: 0 },
      { id: '2', name: 'Node 2', category: 1 },
      { id: '3', name: 'Node 3', category: 1 }
    ],
    links: [{ source: '0', target: '1' }, { source: '0', target: '2' }, { source: '2', target: '3' }],
    label: { show: true }
  }]
};
```

## sankey
Flow with weighted links. `data` = nodes, `links` = `{source,target,value}`.
```js
option = {
  series: [{
    type: 'sankey', emphasis: { focus: 'adjacency' },
    data: [{ name: 'A' }, { name: 'B' }, { name: 'C' }, { name: 'D' }],
    links: [
      { source: 'A', target: 'B', value: 10 },
      { source: 'A', target: 'C', value: 5 },
      { source: 'B', target: 'D', value: 8 },
      { source: 'C', target: 'D', value: 4 }
    ]
  }]
};
```

## chord (v6)
Relationship matrix as a chord diagram (new in v6). Nodes in `data`, weighted `links`.
```js
option = {
  series: [{
    type: 'chord', radius: ['60%','70%'],
    data: [{ name: 'X' }, { name: 'Y' }, { name: 'Z' }],
    links: [
      { source: 'X', target: 'Y', value: 5 },
      { source: 'Y', target: 'Z', value: 3 },
      { source: 'Z', target: 'X', value: 2 }
    ]
  }]
};
```

## lines
Trajectories/flows between coordinates, optionally animated. Common on a `geo` system; here on
cartesian for portability.
```js
option = {
  xAxis: { min: 0, max: 10 }, yAxis: { min: 0, max: 10 },
  series: [{
    type: 'lines', coordinateSystem: 'cartesian2d', polyline: true,
    effect: { show: true, period: 4, trailLength: 0.5, symbol: 'arrow', symbolSize: 6 },
    lineStyle: { width: 2, opacity: 0.6, curveness: 0.2 },
    data: [{ coords: [[1,1],[4,6],[8,3]] }, { coords: [[2,8],[6,2],[9,9]] }]
  }]
};
```

## themeRiver
Stacked stream over time (uses an implicit `singleAxis`). Data rows are `[time, value, name]`.
```js
option = {
  tooltip: { trigger: 'axis' },
  singleAxis: { type: 'time' },
  series: [{
    type: 'themeRiver',
    data: [
      ['2026-01-01',10,'A'],['2026-01-02',15,'A'],['2026-01-03',12,'A'],
      ['2026-01-01',8,'B'],['2026-01-02',5,'B'],['2026-01-03',11,'B']
    ]
  }]
};
```

## calendar heatmap
Heatmap on a `calendar` coordinate system.
```js
option = {
  visualMap: { min: 0, max: 1000, orient: 'horizontal', left: 'center', top: 0 },
  calendar: { range: '2026', cellSize: ['auto', 16] },
  series: [{
    type: 'heatmap', coordinateSystem: 'calendar',
    data: [['2026-01-01', 120], ['2026-01-02', 300], ['2026-06-15', 880]]  // [date, value]
  }]
};
```

## polar
Any cartesian series can live on a `polar` system (bar shown). Define `polar` + `angleAxis` +
`radiusAxis`, and set `coordinateSystem:'polar'` on the series.
```js
option = {
  polar: {},
  angleAxis: { type: 'category', data: ['a','b','c','d'] },
  radiusAxis: {},
  series: [{ type: 'bar', coordinateSystem: 'polar', data: [2,4,3,5] }]
};
```

## parallel
High-dimensional comparison. Each `parallelAxis` is one dimension.
```js
option = {
  parallelAxis: [
    { dim: 0, name: 'Price' }, { dim: 1, name: 'Weight' },
    { dim: 2, name: 'Range' }, { dim: 3, name: 'Score' }
  ],
  series: [{
    type: 'parallel',
    data: [[12.99,2.1,400,88],[9.99,1.8,350,72],[15.99,2.5,500,95]]
  }]
};
```

## map
Choropleth. **Requires a registered map** (GeoJSON). The HTML build script can register one via
`--map-file world.json --map-name world`; in code: `echarts.registerMap('world', geoJson)`.
```js
// after echarts.registerMap('world', worldGeoJson)
option = {
  visualMap: { min: 0, max: 100, calculable: true, left: 0, bottom: 0 },
  series: [{
    type: 'map', map: 'world', roam: true,
    data: [{ name: 'China', value: 90 }, { name: 'India', value: 70 }, { name: 'Brazil', value: 40 }]
  }]
};
```

## geo + scatter
Points on a geographic canvas (uses `geo` + a series with `coordinateSystem:'geo'`).
```js
// after echarts.registerMap('world', worldGeoJson)
option = {
  geo: { map: 'world', roam: true },
  series: [{
    type: 'scatter', coordinateSystem: 'geo',
    data: [{ name: 'Singapore', value: [103.8, 1.35, 50] }],   // [lng, lat, size]
    symbolSize: (v) => v[2] / 5
  }]
};
```

## GL / 3D
Requires the **echarts-gl** package (HTML build: pass `--gl`). 3D coordinate systems are
`grid3D` / `geo3D` / `globe`. Example bar3D:
```js
// load echarts-gl before setOption
option = {
  visualMap: { max: 30, inRange: { color: ['#313695','#74add1','#fee090','#f46d43','#a50026'] } },
  xAxis3D: { type: 'category', data: ['a','b','c'] },
  yAxis3D: { type: 'category', data: ['x','y','z'] },
  zAxis3D: { type: 'value' },
  grid3D: { viewControl: { autoRotate: true } },
  series: [{
    type: 'bar3D',
    data: [[0,0,10],[1,0,5],[2,0,20],[0,1,15],[1,1,25],[2,1,8],[0,2,12],[1,2,3],[2,2,30]]
  }]
};
```
Other GL series: `scatter3D`, `line3D`, `surface` (`parametric` or heightmap), `map3D`,
`globe` (3D earth with `baseTexture`), `graphGL`/`scatterGL` (millions of points). See
`option-gl.html` and `references/v6-and-loading.md` for loading.

## combo
Mix series types on one grid; add a second y-axis with `yAxisIndex`.
```js
option = {
  tooltip: { trigger: 'axis' }, legend: {},
  xAxis: { type: 'category', data: ['Jan','Feb','Mar','Apr'] },
  yAxis: [{ type: 'value', name: 'Revenue' }, { type: 'value', name: 'Margin %', max: 100 }],
  series: [
    { name: 'Revenue', type: 'bar', data: [200,320,280,410] },
    { name: 'Margin %', type: 'line', yAxisIndex: 1, data: [22,28,25,31] }
  ]
};
```

## dataset
Decouple data from chart config; multiple series share one `source`, and `encode` maps columns
to roles. This is the preferred path for tabular data and unlocks the `transform` pipeline
(filter/sort/boxplot/ecStat — see `option-reference.md`).
```js
option = {
  legend: {}, tooltip: {},
  dataset: { source: [
    ['product', '2024', '2025'],
    ['Matcha',   43,     85],
    ['Latte',    83,     73],
    ['Mocha',    86,     65]
  ]},
  xAxis: { type: 'category' },   // first column auto-maps to the category axis
  yAxis: {},
  series: [
    { type: 'bar', encode: { x: 'product', y: '2024' } },
    { type: 'bar', encode: { x: 'product', y: '2025' } }
  ]
};
```
Array-of-objects source works too: `source: [{ product:'Matcha', '2024':43 }, ...]`. Reference
columns by header name or numeric index in `encode`.
