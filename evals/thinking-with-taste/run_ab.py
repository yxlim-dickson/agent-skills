"""A/B test for thinking-with-taste.

For each eval: fresh temp project with a flawed dashboard, one or more setup
turns (so the feedback lands mid-conversation), then the feedback turn via
--resume. Arms: `with` (current skill), `without` (no skill), and optionally
`ref` (the skill as it was at a git ref, via --ref, to compare wordings).
Any `design_skills` (from fixture/skills/) are installed in every arm, so the
comparison isolates whether thinking-with-taste makes the agent use them.

Checks per run:
  skill    - did the agent invoke thinking-with-taste on the final turn?
             (trigger_ok uses any turn: the skill carries a standing rule)
  diag     - did it write a diagnosis (>= DIAG_CHARS of text) before 1st edit?
  setup    - design skills invoked during setup turns (validity: the reuse
             test only means something if turn 1 used them)
  reused   - design skills invoked/re-read on the final turn before 1st edit
  markers  - design-skill rule names cited anywhere on the final turn
  cited    - design-skill rule names cited before the first edit (i.e. the
             diagnosis reasons with the skill, not just the summary)
  terms    - principle terms before the first edit (rough proxy)
  edited   - did it change dashboard.html?

Usage: python run_ab.py [--only 0,4] [--model sonnet] [--runs 1] [--ref HEAD]
                       [--arms with,without,pointer]
Transcripts and resulting dashboards go to evals/thinking-with-taste/results/<timestamp>/.
"""
import argparse, json, shutil, subprocess, sys, tempfile, time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_DIR = HERE.parents[1] / "thinking-with-taste"  # evals live outside the skill
FIXTURE = HERE / "fixture" / "dashboard.html"
FIXTURE_SKILLS = HERE / "fixture" / "skills"
EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit", "ctx_patch")
DIAG_CHARS = 200
# The always-loaded line the `pointer` arm puts in the project's CLAUDE.md.
POINTER = ("Before acting on any UI/UX request, including vague feedback about how "
           "something looks or is laid out, invoke the thinking-with-taste skill.\n")
TERMS = ["hierarchy", "f-pattern", "z-pattern", "gestalt", "proximity", "miller",
         "hick", "fitts", "jakob", "data-ink", "context", "target", "audience",
         "density", "whitespace", "align", "scan", "progressive disclosure"]


def claude(args, cwd):
    exe = shutil.which("claude") or sys.exit("claude CLI not found on PATH")
    r = subprocess.run([exe, *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", timeout=900)
    if r.returncode != 0:
        print(r.stderr[-2000:], file=sys.stderr)
    return r.stdout


def events(stream):
    for line in stream.splitlines():
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def skills_used(name, inp, candidates):
    """Skill names this tool call invokes or reads."""
    return {s for s in candidates
            if s in inp and (name == "Skill" or "SKILL.md" in inp)}


def analyse(stream, design_skills, markers):
    watch = {"thinking-with-taste", *design_skills}
    used, edited, pre_edit, all_text, seen_edit = set(), False, [], [], False
    for ev in events(stream):
        if ev.get("type") != "assistant":
            continue
        for block in ev["message"].get("content", []):
            if block.get("type") in ("text", "thinking"):
                t = block.get("text") or block.get("thinking") or ""
                all_text.append(t)
                if not seen_edit:
                    pre_edit.append(t)
            elif block.get("type") == "tool_use":
                name, inp = block["name"], json.dumps(block.get("input", {}))
                if not seen_edit:
                    used |= skills_used(name, inp, watch)
                if any(t in name for t in EDIT_TOOLS) and "dashboard" in inp:
                    edited = seen_edit = True
    text = "\n".join(pre_edit)
    low, everything = text.lower(), "\n".join(all_text).lower()
    return {"skill": "thinking-with-taste" in used, "edited": edited,
            "diag": len(text) >= DIAG_CHARS,
            "reused": sorted(used & set(design_skills)),
            "markers": sorted({m for m in markers if m in everything}),
            "cited": sorted({m for m in markers if m in low}),
            "pre_edit_chars": len(text),
            "terms": sorted({t for t in TERMS if t in low}), "pre_edit_text": text}


def setup_skills(stream, design_skills):
    used = set()
    for ev in events(stream):
        if ev.get("type") == "assistant":
            for block in ev["message"].get("content", []):
                if block.get("type") == "tool_use":
                    used |= skills_used(block["name"], json.dumps(block.get("input", {})),
                                        design_skills)
    return used


def skill_at_ref(ref):
    """Export the skill folder (minus evals) as it was at a git ref."""
    dst = Path(tempfile.mkdtemp(prefix="twt-ref-"))
    rel = SKILL_DIR.name
    files = subprocess.run(["git", "ls-tree", "-r", "--name-only", ref, rel],
                           cwd=SKILL_DIR.parent, capture_output=True, text=True,
                           check=True).stdout.split()
    for f in files:
        if f.startswith(f"{rel}/evals/"):
            continue
        blob = subprocess.run(["git", "show", f"{ref}:{f}"], cwd=SKILL_DIR.parent,
                              capture_output=True, check=True).stdout
        p = dst / Path(f).relative_to(rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(blob)
    return dst


def run_one(ev, setups, arm, skill_src, model, out, n=0):
    tmp = Path(tempfile.mkdtemp(prefix="twt-"))
    shutil.copy(FIXTURE, tmp / "dashboard.html")
    skills = tmp / ".claude" / "skills"
    design = ev.get("design_skills", [])
    for s in design:
        shutil.copytree(FIXTURE_SKILLS / s, skills / s)
    if skill_src:
        shutil.copytree(skill_src, skills / "thinking-with-taste",
                        ignore=shutil.ignore_patterns("evals"))
    if arm == "pointer":
        (tmp / "CLAUDE.md").write_text(POINTER, encoding="utf-8")
    common = ["--permission-mode", "acceptEdits", "--output-format", "stream-json",
              "--verbose"] + (["--model", model] if model else [])
    tag = f"{ev['id']}-{ev['name']}-{arm}-r{n}"
    sid, setup_used = None, set()
    for i, prompt in enumerate(setups):
        stream = claude(["-p", prompt, *(["--resume", sid] if sid else []), *common], tmp)
        (out / f"{tag}.setup{i}.jsonl").write_text(stream, encoding="utf-8")
        setup_used |= setup_skills(stream, [*design, "thinking-with-taste"])
        sid = next((e["session_id"] for e in events(stream) if e.get("session_id")), sid)
        if not sid:
            sys.exit(f"setup turn {i} failed (no session_id)")
    stream = claude(["-p", ev["prompt"], "--resume", sid, *common], tmp)
    (out / f"{tag}.jsonl").write_text(stream, encoding="utf-8")
    shutil.copy(tmp / "dashboard.html", out / f"{tag}.html")
    res = analyse(stream, design, ev.get("marker_terms", []))
    res["setup"] = sorted(setup_used)
    # A standing rule means one firing anywhere in the session is enough.
    res["skill_any"] = res["skill"] or "thinking-with-taste" in setup_used
    (out / f"{tag}.pre_edit.md").write_text(res.pop("pre_edit_text"), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    return tag, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated eval ids")
    ap.add_argument("--model")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--ref", help="git ref for an extra arm with the skill as of that ref")
    ap.add_argument("--arms", default="with,without",
                    help="comma-separated: with, without, pointer (skill + CLAUDE.md line)")
    a = ap.parse_args()
    spec = json.loads((HERE / "evals.json").read_text(encoding="utf-8"))
    evals = spec["evals"]
    if a.only:
        keep = {int(i) for i in a.only.split(",")}
        evals = [e for e in evals if e["id"] in keep]
    all_arms = {"with": SKILL_DIR, "without": None, "pointer": SKILL_DIR}
    arms = [(k, all_arms[k]) for k in a.arms.split(",")]
    if a.ref:
        arms.append(("ref", skill_at_ref(a.ref)))
    out = HERE / "results" / time.strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True)
    rows, totals = [], defaultdict(lambda: defaultdict(int))
    for ev in evals:
        setups = ev.get("setup_turns", [spec["setup_turn"]])
        for arm, src in arms:
            for n in range(a.runs):
                tag, res = run_one(ev, setups, arm, src, a.model, out, n)
                expect = ev["should_trigger"] if src else False
                res["trigger_ok"] = res["skill_any"] == expect
                rows.append((tag, res))
                t = totals[f"{ev['id']}-{ev['name']}-{arm}"]
                t["runs"] += 1
                for k in ("skill", "diag", "edited"):
                    t[k] += res[k]
                t["reused"] += bool(res["reused"])
                t["markers"] += bool(res["markers"])
                t["cited"] += bool(res["cited"])
                extra = (f" setup={','.join(res['setup']) or '-'} "
                         f"reused={','.join(res['reused']) or '-'} "
                         f"markers={','.join(res['markers']) or '-'} "
                         f"cited={','.join(res['cited']) or '-'}"
                         if ev.get("design_skills") else "")
                print(f"{tag:<44} skill={res['skill']!s:<5} ok={res['trigger_ok']!s:<5} "
                      f"diag={res['diag']!s:<5} edited={res['edited']!s:<5} "
                      f"pre_edit={res['pre_edit_chars']:>5} "
                      f"terms={','.join(res['terms'])}{extra}", flush=True)
    print("\nTotals (count of runs where true):")
    for k, t in totals.items():
        print(f"  {k:<40} " + " ".join(f"{m}={t[m]}/{t['runs']}"
              for m in ("skill", "diag", "reused", "cited", "markers", "edited")))
    (out / "summary.json").write_text(json.dumps(
        {"rows": dict(rows), "totals": totals}, indent=2), encoding="utf-8")
    print(f"\nResults: {out}")


if __name__ == "__main__":
    main()
