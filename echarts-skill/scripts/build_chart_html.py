#!/usr/bin/env python3
"""
build_chart_html.py — wrap an ECharts `option` into a polished, FLUID, self-contained HTML file.

Why this exists: every hand-written ECharts page repeats the same boilerplate, and most
"blank chart" / "won't resize" bugs come from getting it wrong (no resolvable size, no resize
observer, no dispose, wrong CDN, hardcoded pixel box that ignores the parent). This script bakes
the correct, *responsive* boilerplate in once.

Design stance (matches the skill's principles):
  • Inherent responsiveness, NO hardcoded dimensions by default. The chart fills its parent.
    Drop the generated `#__chart` div into a flex child or a grid cell and it scales with the
    layout. A ResizeObserver re-renders on container size changes (not just window resizes).
  • When a parent can't resolve a height (a chart in normal document flow), use `--aspect W:H`
    so height derives from width — still no fixed pixels.
  • Aesthetic flexibility, not just dark/light: `--card glass|neu|brutal|flat|none` applies a
    container visual language; `--backdrop` paints the page behind it (great for glass).

It injects your option source *verbatim*, so JS function formatters, gradients, etc. survive.

USAGE
  python build_chart_html.py --option option.js --out output/chart.html
  python build_chart_html.py --option option.js --out output/chart.html --card glass --backdrop "linear-gradient(135deg,#6d5efc,#1fd1b5)"
  python build_chart_html.py --option option.js --out output/chart.html --aspect 16:9 --card flat

The --option file may define a top-level `option` (const/var) OR `function getOption(echarts, chart){...}`
(use the function form when you need the `echarts` namespace — gradients, registerMap, etc.), or be a .json.

SIZING (pick one; default is fluid-fill)
  (default)            #__chart fills its parent: width:100%; height:100%. Standalone, it fills the viewport.
  --aspect W:H         height derives from width via CSS aspect-ratio (e.g. 16:9). No fixed height.
  --width / --height   explicit CSS sizes — an escape hatch; avoid unless the user insists.

AESTHETIC
  --card NAME          container style: glass | neu | brutal | flat | none (default none)
  --backdrop CSS       page background behind the card (color/gradient/url). Defaults per --card.
  --pad CSS            inner padding around the chart inside the card (default 16px; 0 for bleed)

OTHER
  --title TEXT         page <title> + visually-hidden <h1> (a11y)
  --renderer canvas|svg
  --theme NAME         built-in/registered theme name (e.g. dark, v5)
  --theme-file PATH --theme-name NAME   register a custom theme JSON before init
  --gl                 load echarts-gl (bar3D/scatter3D/globe/graphGL)
  --stat               load echarts-stat + register ecStat transforms.
                       NOTE: echarts-stat 1.2.0 (2020) predates v6 and may not run under
                       echarts@6 — if a --stat chart is blank, add --echarts-version 5.5.1,
                       or for a trend line use the dependency-free recipe in series-catalog.md.
  --map-file PATH --map-name NAME   registerMap(name, geojson) before setOption
  --echarts-version VER  pin the echarts CDN version (default 6.1.0)
"""
import argparse
import json
import os
import sys
import html as _html


# --- aesthetic card presets: (card css, default backdrop, default chart bg, default text color) ---
CARDS = {
    "none":   ("",  "#ffffff", "transparent", "#1f2933"),
    "flat":   ("background:#ffffff;border:1px solid #e6e8eb;border-radius:14px;"
               "box-shadow:0 1px 3px rgba(16,24,40,.06);",
               "#f4f6f8", "transparent", "#1f2933"),
    "glass":  ("background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.35);"
               "border-radius:20px;box-shadow:0 8px 32px rgba(17,12,46,.18);"
               "backdrop-filter:blur(14px) saturate(140%);-webkit-backdrop-filter:blur(14px) saturate(140%);",
               "linear-gradient(135deg,#6d5efc 0%,#1fd1b5 100%)", "transparent", "#f5f7ff"),
    "neu":    ("background:#e8ecf3;border-radius:24px;border:1px solid rgba(255,255,255,.6);"
               "box-shadow:12px 12px 24px #c5cad3, -12px -12px 24px #ffffff;",
               "#e8ecf3", "transparent", "#41506b"),
    "brutal": ("background:#fdfd96;border:3px solid #111111;border-radius:0;"
               "box-shadow:10px 10px 0 #111111;",
               "#13c1ff", "transparent", "#111111"),
}


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{title}</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; height: 100%; }}
  /* Page backdrop — paints behind the card (set per --card / --backdrop). */
  body {{ background: {backdrop}; }}
  /* The host fills its parent. Standalone it fills the viewport; embedded it fills a flex/grid cell.
     In a flex parent, the host already stretches; add `min-height:0` so it can shrink too.
     `container-type: inline-size` makes the host a QUERY CONTAINER, so the chrome below reflows to
     the host's OWN width via @container — not the viewport. This is what you want for a chart in a
     fluid grid cell: it adapts to the cell, regardless of screen size. */
  #__host {{ width: 100%; height: 100%; min-height: 0; padding: {outer_pad}; display: flex;
    container-type: inline-size; container-name: chartcard; }}
  /* The card carries the visual language. It flexes to fill the host. */
  #__card {{ flex: 1 1 auto; min-width: 0; min-height: 0; padding: {pad}; {card_css} }}
  /* The chart fills the card. {size_comment} */
  #__chart {{ {chart_size} min-width: 0; }}
  /* Container-query reflow of the card chrome (not the canvas — ECharts handles that via its own
     container-based `media` option). Tighten padding when the CARD is narrow, whatever the screen. */
  @container chartcard (max-width: 480px) {{ #__card {{ padding: 10px; }} }}
  .__sr-only {{ position:absolute; width:1px; height:1px; padding:0; margin:-1px;
    overflow:hidden; clip:rect(0,0,0,0); white-space:nowrap; border:0; }}
  @media (prefers-reduced-motion: reduce) {{ * {{ scroll-behavior: auto; }} }}
</style>
{cdn_tags}
</head>
<body>
<h1 class="__sr-only">{title}</h1>
<div id="__host"><div id="__card"><div id="__chart" role="img" aria-label="{title}"></div></div></div>
<script>
{option_source}
</script>
<script>
(function () {{
  var dom = document.getElementById('__chart');
  var chart = echarts.init(dom, {theme_arg}, {{ renderer: '{renderer}' }});
{registrations}
  var __opt = (typeof option !== 'undefined')
    ? option
    : (typeof getOption === 'function' ? getOption(echarts, chart) : null);
  if (!__opt) {{ throw new Error('No `option` or getOption() found in the option source.'); }}
  chart.setOption(__opt);

  // ECharts never auto-resizes. Observe the CONTAINER (catches flex/grid/sidebar reflow,
  // which window 'resize' misses). rAF-throttled so rapid layout changes stay smooth.
  var frame = 0;
  function relayout() {{ cancelAnimationFrame(frame); frame = requestAnimationFrame(function () {{ chart.resize(); }}); }}
  if (typeof ResizeObserver !== 'undefined') {{ new ResizeObserver(relayout).observe(dom); }}
  else {{ window.addEventListener('resize', relayout); }}
  window.addEventListener('beforeunload', function () {{ chart.dispose(); }});
  window.__echart = chart;   // for console tinkering / external control
}})();
</script>
</body>
</html>
"""


def cdn_script(src):
    return '<script src="{}"></script>'.format(src)


def build(args):
    # --- option source (verbatim, preserves JS functions) ---
    if not os.path.isfile(args.option):
        sys.exit("error: --option file not found: {}".format(args.option))
    raw = open(args.option, encoding="utf-8").read()
    if args.option.lower().endswith(".json"):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as e:
            sys.exit("error: --option .json did not parse: {}".format(e))
        option_source = "const option = " + json.dumps(data, ensure_ascii=False) + ";"
    else:
        option_source = raw

    # --- aesthetic card ---
    card_css, dflt_backdrop, _chart_bg, _text = CARDS.get(args.card, CARDS["none"])
    backdrop = args.backdrop if args.backdrop is not None else dflt_backdrop
    pad = args.pad if args.pad is not None else ("0" if args.card == "none" else "16px")
    outer_pad = "0" if args.card == "none" else "clamp(12px, 3vw, 32px)"

    # --- sizing (fluid-fill default; aspect; or explicit override) ---
    if args.aspect:
        try:
            w, h = args.aspect.split(":")
            float(w); float(h)
        except Exception:
            sys.exit("error: --aspect must look like 16:9")
        chart_size = "width: 100%; aspect-ratio: {} / {}; height: auto;".format(w.strip(), h.strip())
        size_comment = "Height derives from width via aspect-ratio — no fixed pixels."
    elif args.width or args.height:
        chart_size = "width: {}; height: {};".format(args.width or "100%", args.height or "420px")
        size_comment = "Explicit size (escape hatch)."
    else:
        chart_size = "width: 100%; height: 100%;"
        size_comment = "Fills the parent (flex/grid friendly)."

    # --- CDN tags ---
    ver = args.echarts_version
    tags = [cdn_script("https://cdn.jsdelivr.net/npm/echarts@{}/dist/echarts.min.js".format(ver))]
    if args.gl:
        tags.append(cdn_script("https://cdn.jsdelivr.net/npm/echarts-gl@2/dist/echarts-gl.min.js"))
    if args.stat:
        tags.append(cdn_script("https://cdn.jsdelivr.net/npm/echarts-stat@1/dist/ecStat.min.js"))
    cdn_tags = "\n".join(tags)

    # --- theme (registerTheme must run before init → head pre-script; named themes go to init) ---
    theme_arg = "null"
    pre_script = ""
    if args.theme_file:
        if not os.path.isfile(args.theme_file):
            sys.exit("error: --theme-file not found: {}".format(args.theme_file))
        theme_json = open(args.theme_file, encoding="utf-8").read().strip()
        name = args.theme_name or "customTheme"
        pre_script = "<script>\necharts.registerTheme('{}', {});\n</script>".format(name, theme_json)
        theme_arg = "'{}'".format(name)
    elif args.theme:
        theme_arg = "'{}'".format(args.theme)

    # --- registrations inside the IIFE, before setOption ---
    reg_lines = []
    if args.stat:
        reg_lines.append(
            "  if (window.ecStat && ecStat.transform) {\n"
            "    echarts.registerTransform(ecStat.transform.regression);\n"
            "    echarts.registerTransform(ecStat.transform.histogram);\n"
            "    echarts.registerTransform(ecStat.transform.clustering);\n"
            "    echarts.registerTransform(ecStat.transform.aggregate);\n"
            "  }"
        )
    if args.map_file:
        if not os.path.isfile(args.map_file):
            sys.exit("error: --map-file not found: {}".format(args.map_file))
        geo = open(args.map_file, encoding="utf-8").read().strip()
        reg_lines.append("  echarts.registerMap('{}', {});".format(args.map_name or "customMap", geo))
    registrations = "\n".join(reg_lines)

    title = _html.escape(args.title or "ECharts chart")
    out = TEMPLATE.format(
        title=title, backdrop=backdrop, outer_pad=outer_pad, pad=pad, card_css=card_css,
        chart_size=chart_size, size_comment=size_comment,
        cdn_tags=cdn_tags + ("\n" + pre_script if pre_script else ""),
        option_source=option_source, theme_arg=theme_arg, renderer=args.renderer,
        registrations=registrations,
    )
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    open(args.out, "w", encoding="utf-8").write(out)
    print("wrote {} ({} bytes) — card={}, sizing={}".format(
        args.out, len(out), args.card, "aspect" if args.aspect else ("explicit" if (args.width or args.height) else "fluid-fill")))


def main():
    p = argparse.ArgumentParser(description="Wrap an ECharts option into a fluid self-contained HTML file.")
    p.add_argument("--option", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--title", default=None)
    p.add_argument("--aspect", default=None, help="W:H, e.g. 16:9 — derive height from width (no fixed px)")
    p.add_argument("--width", default=None, help="explicit CSS width (escape hatch)")
    p.add_argument("--height", default=None, help="explicit CSS height (escape hatch)")
    p.add_argument("--card", default="none", choices=list(CARDS.keys()), help="container visual language")
    p.add_argument("--backdrop", default=None, help="page background behind the card")
    p.add_argument("--pad", default=None, help="inner padding inside the card (default 16px; 0 to bleed)")
    p.add_argument("--renderer", default="canvas", choices=["canvas", "svg"])
    p.add_argument("--theme", default=None)
    p.add_argument("--theme-file", default=None)
    p.add_argument("--theme-name", default=None)
    p.add_argument("--gl", action="store_true")
    p.add_argument("--stat", action="store_true")
    p.add_argument("--map-file", default=None)
    p.add_argument("--map-name", default=None)
    p.add_argument("--echarts-version", default="6.1.0")
    build(p.parse_args())


if __name__ == "__main__":
    main()
