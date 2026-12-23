"""A/B test for show-your-workings.

For each eval: fresh temp project, one prompt via `claude -p`. Arms: `with`
(skill installed in .claude/skills) and `without` (no skill). A judge model
then grades the final answer against the eval's assertions.

Checks per run:
  skill    - did the agent invoke show-your-workings?
  ok       - did invocation match should_trigger? (without arm: expects no)
  passed   - assertions the judge marked as met, out of total

Usage: python run_ab.py [--only 0,2] [--model sonnet] [--judge sonnet] [--runs 1]
                       [--arms with,without]
Transcripts, answers and grades go to evals/show-your-workings/results/<timestamp>/.
"""
import argparse, json, re, shutil, subprocess, sys, tempfile, time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = "show-your-workings"
SKILL_DIR = HERE.parents[1] / SKILL  # evals live outside the skill
JUDGE_PROMPT = """You are grading an assistant's answer against assertions.
Be strict: an assertion passes only if the answer clearly does what it says.

QUESTION:
{question}

ANSWER:
{answer}

ASSERTIONS:
{assertions}

Reply with only a JSON array, one object per assertion in order:
[{{"assertion": "...", "pass": true|false, "evidence": "short quote or reason"}}]"""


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


def analyse(stream):
    """Whether the skill fired, and the visible answer text."""
    used, text = False, []
    for ev in events(stream):
        if ev.get("type") != "assistant":
            continue
        for block in ev["message"].get("content", []):
            if block.get("type") == "text":
                text.append(block["text"])
            elif block.get("type") == "tool_use":
                inp = json.dumps(block.get("input", {}))
                used |= SKILL in inp and (block["name"] == "Skill" or "SKILL.md" in inp)
    return used, "\n".join(text)


def judge(question, answer, assertions, model):
    listed = "\n".join(f"{i + 1}. {a}" for i, a in enumerate(assertions))
    prompt = JUDGE_PROMPT.format(question=question, answer=answer, assertions=listed)
    for _ in range(3):  # the judge occasionally returns no parseable JSON
        out = claude(["-p", prompt, "--output-format", "text",
                      *(["--model", model] if model else [])], tempfile.gettempdir())
        m = re.search(r"\[.*\]", out, re.S)
        try:
            grades = json.loads(m.group(0)) if m else []
        except json.JSONDecodeError:
            grades = []
        if len(grades) == len(assertions):
            return grades
    return None


def run_one(ev, arm, model, judge_model, out, n=0):
    tmp = Path(tempfile.mkdtemp(prefix="syw-"))
    if arm == "with":
        shutil.copytree(SKILL_DIR, tmp / ".claude" / "skills" / SKILL)
    tag = f"{ev['id']}-{ev['name']}-{arm}-r{n}"
    stream = claude(["-p", ev["prompt"], "--output-format", "stream-json", "--verbose",
                     *(["--model", model] if model else [])], tmp)
    shutil.rmtree(tmp, ignore_errors=True)
    (out / f"{tag}.jsonl").write_text(stream, encoding="utf-8")
    used, answer = analyse(stream)
    (out / f"{tag}.answer.md").write_text(answer, encoding="utf-8")
    grades = judge(ev["prompt"], answer, ev["assertions"], judge_model)
    (out / f"{tag}.grades.json").write_text(json.dumps(grades, indent=2), encoding="utf-8")
    expect = ev["should_trigger"] if arm == "with" else False
    # An ungraded run counts as 0/0, not 0/N, so judge failures don't skew totals.
    return tag, {"skill": used, "trigger_ok": used == expect,
                 "passed": sum(bool(g.get("pass")) for g in grades or []),
                 "total": len(ev["assertions"]) if grades else 0,
                 "judge_failed": grades is None, "chars": len(answer)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated eval ids")
    ap.add_argument("--model")
    ap.add_argument("--judge", default="sonnet", help="model that grades assertions")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--arms", default="with,without")
    a = ap.parse_args()
    evals = json.loads((HERE / "evals.json").read_text(encoding="utf-8"))["evals"]
    if a.only:
        keep = {int(i) for i in a.only.split(",")}
        evals = [e for e in evals if e["id"] in keep]
    out = HERE / "results" / time.strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True)
    rows, totals = {}, defaultdict(lambda: defaultdict(int))
    for ev in evals:
        for arm in a.arms.split(","):
            for n in range(a.runs):
                tag, res = run_one(ev, arm, a.model, a.judge, out, n)
                rows[tag] = res
                t = totals[arm]
                t["runs"] += 1
                t["trigger_ok"] += res["trigger_ok"]
                t["passed"] += res["passed"]
                t["total"] += res["total"]
                print(f"{tag:<36} skill={res['skill']!s:<5} ok={res['trigger_ok']!s:<5} "
                      f"passed={res['passed']}/{res['total']} chars={res['chars']}"
                      f"{' JUDGE_FAILED' if res['judge_failed'] else ''}", flush=True)
    print("\nTotals:")
    for arm, t in totals.items():
        print(f"  {arm:<8} trigger_ok={t['trigger_ok']}/{t['runs']} "
              f"assertions={t['passed']}/{t['total']}")
    (out / "summary.json").write_text(json.dumps(
        {"rows": rows, "totals": totals}, indent=2), encoding="utf-8")
    print(f"\nResults: {out}")


if __name__ == "__main__":
    main()
