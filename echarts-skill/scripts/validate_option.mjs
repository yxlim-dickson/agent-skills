#!/usr/bin/env node
/*
 * validate_option.mjs — render an ECharts option headlessly (SSR → SVG) to prove it's valid.
 *
 * ECharts' server-side rendering path (ssr:true, renderer:'svg') runs in plain Node with
 * NO canvas/DOM dependency. If setOption throws or the SVG comes back empty, the option is
 * broken — this catches schema mistakes, bad references, and runtime formatter errors that
 * a human eyeballing the JSON would miss. This is the cheapest path to "it actually renders".
 *
 * USAGE
 *   node validate_option.mjs path/to/option.js [--width 800] [--height 500] [--gl] [--stat]
 *
 * The option file may define a top-level `option` (const/var) OR a function
 * `getOption(echarts, chart)`; both forms are supported, same as build_chart_html.py.
 *
 * REQUIREMENT: `echarts` must be resolvable (npm i echarts@6, or run from a dir that has it).
 * If it isn't installed, the script prints a clear, non-fatal message and exits 2 so callers
 * can fall back to opening the HTML preview in a browser instead.
 *
 * EXIT CODES:  0 = valid (SVG produced)   1 = option threw / empty   2 = echarts not available
 */
import { readFileSync } from 'node:fs'

const writeErr = (message) => {
  process.stderr.write(`${message}\n`)
}

const writeOut = (message) => {
  process.stdout.write(`${message}\n`)
}

const formatError = (error) => error?.stack ?? error

const args = process.argv.slice(2)
if (!args.length || args[0].startsWith('--')) {
  writeErr(
    'usage: node validate_option.mjs <option.js|option.json> [--width N] [--height N] [--gl] [--stat]',
  )
  process.exit(1)
}
const file = args[0]
const getFlag = (name, dflt) => {
  const i = args.indexOf(`--${name}`)
  return i >= 0 && args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : dflt
}
const width = parseInt(getFlag('width', '800'), 10)
const height = parseInt(getFlag('height', '500'), 10)
const wantGl = args.includes('--gl')
const wantStat = args.includes('--stat')

let echarts
try {
  echarts = await import('echarts')
  echarts = echarts.default || echarts
} catch {
  writeErr('echarts not installed — cannot SSR-validate. Install with `npm i echarts@6`,')
  writeErr('or skip validation and open the generated HTML in a browser to verify visually.')
  process.exit(2)
}
if (wantStat) {
  try {
    const ecStat = await import('echarts-stat')
    const t = (ecStat.default || ecStat).transform
    for (const k of ['regression', 'histogram', 'clustering', 'aggregate']) {
      if (t[k]) echarts.registerTransform(t[k])
    }
  } catch {
    writeErr('(note) echarts-stat not installed; ecStat:* transforms will fail if used.')
  }
}
if (wantGl) {
  try {
    await import('echarts-gl')
  } catch {
    writeErr(
      '(note) echarts-gl not installed; 3D/GL series will not render in SSR (GL needs WebGL anyway).',
    )
  }
}

// Resolve the option object from the file, supporting both `option` and getOption() forms.
let option
try {
  const raw = readFileSync(file, 'utf-8')
  if (file.toLowerCase().endsWith('.json')) {
    option = JSON.parse(raw)
  } else {
    const fn = new Function(
      'echarts',
      raw +
        '\n; return (typeof option !== "undefined") ? option : (typeof getOption === "function" ? getOption(echarts) : null);',
    )
    option = fn(echarts)
  }
} catch (e) {
  writeErr(`FAILED to load option source:\n${formatError(e)}`)
  process.exit(1)
}
if (!option) {
  writeErr(`FAILED: no \`option\` or getOption() found in ${file}`)
  process.exit(1)
}

try {
  const chart = echarts.init(null, null, { renderer: 'svg', ssr: true, width, height })
  chart.setOption(option)
  const svg = chart.renderToSVGString()
  chart.dispose()
  if (!svg || svg.indexOf('<svg') === -1) {
    writeErr('FAILED: render produced no SVG output.')
    process.exit(1)
  }
  writeOut(`OK: option rendered to a ${svg.length}-char SVG (${width}x${height}).`)
  process.exit(0)
} catch (e) {
  writeErr(`FAILED during render:\n${formatError(e)}`)
  process.exit(1)
}
