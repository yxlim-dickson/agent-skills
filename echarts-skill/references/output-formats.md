# Output formats — wrapping the same option for any target

The `option` is identical across targets; only the host wrapper changes. Priority order for this
skill: **(1) bare option → (2) framework component → (3) HTML → (4) pyecharts.**

## 1. Bare `option` object
Deliver the option for the user to drop into their own `setOption`. Two forms:
- **JS** (preferred when there are function formatters / gradients) — a `const option = {...}` (or
  a `getOption(echarts)` factory if it needs the namespace). Functions work.
- **JSON** (data-only) — portable across languages, but **functions are silently dropped**. If the
  chart needs a function formatter, either keep it JS or replace it with a string template +
  `valueFormatter` (see gotchas §2) and say so.

## 2. Framework components

### React — `echarts-for-react`
```bash
npm i echarts-for-react echarts
```
```jsx
import ReactECharts from 'echarts-for-react';

export function SalesChart({ data }) {
  const option = {
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: data.months },
    yAxis: { type: 'value' },
    series: [{ type: 'bar', data: data.values }]
  };
  return (
    <ReactECharts
      option={option}
      style={{ width: '100%', height: 400 }}        // give it a real height
      notMerge={true}                                // replace on data change, don't accrete
      onEvents={{ click: (p) => console.log(p.name) }}
    />
  );
}
```
The wrapper handles init/resize/dispose. For tree-shaking, pass a custom `echarts` instance via the
`echarts` prop after `echarts.use([...])`. Memoize `option` or pass `notMerge` to avoid stale
merges on re-render.

### Vue 3 — `vue-echarts`
```bash
npm i vue-echarts echarts
```
```vue
<script setup>
import { use } from 'echarts/core';
import { BarChart } from 'echarts/charts';
import { GridComponent, TooltipComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import VChart from 'vue-echarts';
use([BarChart, GridComponent, TooltipComponent, CanvasRenderer]);
const option = {
  tooltip: { trigger: 'axis' },
  xAxis: { type: 'category', data: ['A','B','C'] },
  yAxis: { type: 'value' },
  series: [{ type: 'bar', data: [10,20,15] }]
};
</script>
<template>
  <v-chart :option="option" style="width:100%;height:400px" autoresize />
</template>
```
`autoresize` wires the resize handler; the component disposes on unmount.

### Angular — `ngx-echarts`
```bash
npm i ngx-echarts echarts
```
```ts
// app.config.ts (standalone) or a module
import { provideEchartsCore } from 'ngx-echarts';
import * as echarts from 'echarts';
export const appConfig = { providers: [provideEchartsCore({ echarts })] };
```
```ts
@Component({
  selector: 'sales-chart', standalone: true, imports: [NgxEchartsDirective],
  template: `<div echarts [options]="chartOption" (chartClick)="onClick($event)"
                  style="width:100%;height:400px"></div>`
})
export class SalesChart {
  chartOption = {
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['A','B','C'] },
    yAxis: { type: 'value' },
    series: [{ type: 'bar', data: [10,20,15] }]
  };
  onClick(e: any) { console.log(e.name); }
}
```
Bind `[options]` (and optionally `[merge]` for partial updates); the directive manages init/resize/
dispose. The container needs a real height.

## 3. Self-contained HTML
Use the build script — it bakes in the sized container, `ResizeObserver`, dispose, CDN pins:
```bash
python scripts/build_chart_html.py --option option.js --out output/chart.html \
  --title "Q3 Sales" [--theme dark --background "#0b0e14"] [--gl] [--stat] [--responsive] \
  [--renderer svg] [--map-file world.json --map-name world] [--theme-file brand.json --theme-name brand]
```
Write the option to `option.js` first (as `const option = {...}` or `function getOption(echarts, chart){...}`).
See the script header for all flags.

## 4. pyecharts (Python)
pyecharts mirrors the option as a fluent builder. The mental mapping: each `add_xaxis`/`add_yaxis`
is a series, and `set_global_opts(...)` carries title/legend/tooltip/axes via `opts.*`.
```python
from pyecharts.charts import Bar
from pyecharts import options as opts

bar = (
    Bar()
    .add_xaxis(["Q1", "Q2", "Q3", "Q4"])
    .add_yaxis("2024", [320, 302, 301, 334])
    .add_yaxis("2025", [120, 132, 101, 134])
    .set_global_opts(
        title_opts=opts.TitleOpts(title="Sales"),
        tooltip_opts=opts.TooltipOpts(trigger="axis"),
    )
)
bar.render("output/chart.html")   # standalone HTML; or .render_notebook()
```
Caveats: pyecharts tracks a specific ECharts build (often behind latest v6) and **does not expose
every v6 option** — for newest series (`chord`, `matrix`) or exotic keys, drop to raw config via
`bar.options` / the `extra` hooks, or generate the JS option instead and embed it. JS function
formatters are written with `pyecharts.commons.utils.JsCode("function(p){...}")`. When the user
needs cutting-edge v6 features, prefer the JS option + HTML path over pyecharts.
