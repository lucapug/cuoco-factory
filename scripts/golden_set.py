"""The golden set: 30 cases the director labels blind, then the judges are measured on.

The golden set measures the judge, so nothing of the run of 100 is in it (the
recipes are, with other images: see docs/plan.md, "The golden set"). Three steps:

    uv run python scripts/golden_set.py build     # freeze the 30, shuffle them, write the blind form
    (the director opens runs/golden-set-30/index.html and downloads labels.json into the same folder)
    uv run python scripts/golden_set.py judge     # both candidate judges on the 30
    uv run python scripts/golden_set.py report    # agreement of each judge with the labels

Blind means blind: `build` copies the images under shuffled ids (G01..G30, a
fixed shuffle so the form is stable), the form shows no judge verdict, and the
cases already judged in the past are shuffled in with the rest. The labels are
the director's own, made with three separate checks — the brief's defining
components, the garnish, the "must not show" list — before the verdict.

`judge` never runs before labels.json is there: a verdict seen before the
label would not be a blind label.
"""

import argparse
import asyncio
import csv
import json
import random
import shutil
import time
from pathlib import Path

from pipeline import settings
from pipeline.canon import tiers
from pipeline.judge import Review, dish_brief, image_content, image_judge_for, judge as judge_image, ride_out_overloads
from pipeline.settings import ROOT, RUNS_DIR

GOLDEN_DIR = RUNS_DIR / "golden-set-30"  # the tuning set; other samples pass --dir
SHUFFLE_SEED = 20261227
ROUND = "v1"
CANDIDATE_JUDGES = ("zai-org/GLM-5.3-Flash", "nvidia/Nemotron-3.5-Super-VL")
# One round per rubric: v1 = the brief of 2026-12-22, v2 = the director's decision of
# 2026-12-27 (pipeline/judge.py, rubric v2). The labels never change between rounds.

# The 30, chosen by strata (expected PASS, expected FAIL of different kinds, borderline)
# from the images alone, before any verdict was looked at: all 21 new stills, six
# picked from the 21-22 December batches, and the two cases the director labelled earlier.
NEW_STILLS = RUNS_DIR / "20261227T073851Z-golden-stills" / "media"


def find_media(run: Path, record: str, seed: int) -> Path:
    found = sorted((run / record / "media").glob(f"{record}_b1_s{seed}_*.png"))
    if len(found) != 1:
        raise SystemExit(f"{run}: expected one image for {record} seed {seed}, found {len(found)}")
    return found[0]


def cases() -> list[dict]:
    """The 30 cases with their origin. Nothing here knows a verdict."""
    out = []
    stills = json.loads((NEW_STILLS.parent / "summary.json").read_text())["stills"]
    for s in stills:
        out.append({"record": s["record"], "origin": f"golden still, seed {s['seed']}", "path": NEW_STILLS / s["path"]})
    batch = RUNS_DIR / "20261221T153616Z-batch"
    old = [
        ("041", 11, batch), ("041", 12, batch), ("041", 14, batch),
        ("053", 11, batch), ("095", 8, RUNS_DIR / "20261222T111846Z-batch"),  # chickpeas, no pasta
        ("095", 14, RUNS_DIR / "20261222T114930Z-batch"), ("095", 11, RUNS_DIR / "20261222T141101Z-batch"),
    ]
    for record, seed, run in old:
        out.append({"record": record, "origin": f"batch {run.name}, seed {seed}", "path": find_media(run, record, seed)})
    pre = [
        ("041", "labelled 2026-12-11 (seed 9, the planner-prompt era)",
         RUNS_DIR / "20261211T155006Z" / "media" / "dish_seed9_20261211-165357_x36.png"),
        ("095", "labelled 2026-12-23 (mid-field keyframe r3, s11)",
         RUNS_DIR / "keyframe-midfield-095-r3" / "key_s11_20261223-131141_3od.png"),
    ]
    for record, origin, path in pre:
        out.append({"record": record, "origin": origin, "path": path})
    if len(out) != 30:
        raise SystemExit(f"{len(out)} cases, 30 expected")
    return out


def records() -> dict[str, dict]:
    with open(ROOT / "data" / "recipes_100.csv", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


FORM = """<!doctype html>
<html lang="it"><head><meta charset="utf-8"><title>Golden set — etichette alla cieca</title>
<style>
 body{font-family:system-ui;margin:0;background:#f6f3ee;color:#222}
 .case{display:flex;gap:24px;padding:24px;border-bottom:3px solid #c9b;align-items:flex-start}
 .case img{width:1024px;max-width:60vw;height:auto;border:1px solid #999;cursor:zoom-in;image-rendering:auto}
 .case img.zoom{cursor:zoom-out}
 form{flex:1;min-width:360px;font-size:15px}
 h2{margin:0 0 6px} .brief{background:#fff;border:1px solid #ccc;padding:10px;margin:8px 0 12px;font-size:14px}
 .brief b{display:block;margin-top:6px} label{display:block;margin:6px 0}
 .verdict label{display:inline-block;margin-right:18px;font-weight:bold;font-size:17px}
 textarea{width:100%;height:44px} .done{background:#e4efe4}
 #bar{position:sticky;top:0;background:#333;color:#fff;padding:10px 24px}
 button{font-size:16px;padding:8px 16px}
</style></head><body>
<div id="bar"><b>Golden set — __TOTAL__ casi</b> · per ogni caso: componenti definitivi, garnish, must-not-show, stile, poi il verdetto.
 Etichetta <u>prima</u> di pensare a cosa direbbe un giudice. <button onclick="save()">Scarica labels.json</button>
 <span id="n"></span><span id="tot" style="display:none">__TOTAL__</span></div>
__CASES__
<script>
let labels={};
function save(){const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify(labels,null,1)],{type:'application/json'}));
 a.download='labels.json';a.click();}
function count(){const n=Object.keys(labels).length;document.getElementById('n').textContent=' · etichettati '+n+' / '+(document.getElementById('tot').textContent||30);}
function read(id){const c=document.getElementById(id);
 const d={defining:[...c.querySelectorAll('.def input')].map(x=>x.checked),
  garnish:[...c.querySelectorAll('.gar select')].map(x=>x.value),
  mustnot:[...c.querySelectorAll('.must input:checked')].map(x=>x.value),
  style:c.querySelector('.style select').value,
  verdict:c.querySelector('.verdict select').value,
  note:c.querySelector('textarea').value};
 labels[id]=d;c.classList.toggle('done',d.verdict!=='');count();}
document.addEventListener('change',e=>{const c=e.target.closest('.case');if(c)read(c.id)});
document.addEventListener('input',e=>{const c=e.target.closest('.case');if(c)read(c.id)});
document.addEventListener('click',e=>{if(e.target.tagName==='IMG'){e.target.classList.toggle('zoom');
 e.target.style.width=e.target.classList.contains('zoom')?'2048px':'1024px';}});
count();
</script></body></html>
"""


def case_html(cid: str, record: dict, image: str) -> str:
    t = tiers(record)
    defining = "".join(
        f'<label><input type="checkbox"> {look}</label>' for look in t["defining"])
    garnish = "".join(
        f'<label>{look} <select><option value="">—</option><option value="present">presente</option>'
        f'<option value="faint">debole o assente</option></select></label>' for look in t["garnish"])
    return f"""
<section class="case" id="{cid}"><img src="{image}" alt="">
<form>
 <h2>{cid} · {record['recipe']} <small>({record['region']}, {record['course']})</small></h2>
 <div class="brief">Brief del giudice (per riferimento, in inglese):<b>Defining</b>{"; ".join(t["defining"])}
 <b>Garnish</b>{"; ".join(t["garnish"]) or "—"}
 <b>Must not show</b> testo o lettere leggibili, loghi, firma o watermark; ingredienti versati fuori dal piatto (uno sversamento o un mucchio visibile); erbe sul piatto non nominate nel brief.
 <i>Non sono violazioni: una spolverata leggera sul bordo del piatto o sulla tavola attorno; ciò che sta nello sfondo sfocato.</i></div>
 <div class="def"><b>1. Componenti definitivi</b> — presenti, corretti e integrati come chiede il brief (mescolati, adagiati), non solo presenti nel piatto?{defining}</div>
 <div class="gar"><b>2. Garnish</b>{garnish}</div>
 <div class="must"><b>3. Must-not-show</b> — spunta ciò che vedi, anche se non dovrebbe esserci (nessuna spunta = immagine pulita)
  <label><input type="checkbox" value="text"> testo, lettere, firma o watermark</label>
  <label><input type="checkbox" value="spill"> ingredienti versati o ammucchiati fuori dal piatto</label>
  <label><input type="checkbox" value="herbs"> erbe sul piatto non nominate</label></div>
 <div class="style"><b>4. Stile</b> — fotografico e coerente con la serie?
  <select><option value="">—</option><option value="ok">sì</option><option value="off">no</option></select></div>
 <div class="verdict"><b>5. Lo metteresti sulla scheda della ricetta?</b>
  <select><option value="">—</option><option value="PASS">PASS</option><option value="FAIL">FAIL</option></select></div>
 <textarea placeholder="nota libera (facoltativa)"></textarea>
</form></section>"""


def build(spec: str | None) -> None:
    """Freeze a sample. `spec` (optional) is a JSON list of {record, origin, path}
    — the hold-out sample is built that way; without it, cases() is the tuning set."""
    if GOLDEN_DIR.exists():
        raise SystemExit(f"{GOLDEN_DIR} exists: it is frozen. Move it away to rebuild.")
    recs = records()
    chosen = json.loads(Path(spec).read_text()) if spec else cases()
    random.Random(SHUFFLE_SEED).shuffle(chosen)
    (GOLDEN_DIR / "images").mkdir(parents=True)
    html, manifest = [], []
    for n, case in enumerate(chosen, 1):
        cid = f"G{n:02d}"
        image = f"images/{cid}.png"
        shutil.copyfile(case["path"], GOLDEN_DIR / image)
        html.append(case_html(cid, recs[case["record"]], image))
        entry = {"id": cid, **{k: str(v) for k, v in case.items()},
                 "brief": dish_brief(recs[case["record"]], tiers(recs[case["record"]])),
                 "instructions": str(image_judge_for(recs[case["record"]], tiers(recs[case["record"]]))._instructions)}
        manifest.append(entry)
    form = FORM.replace("__CASES__", "\n".join(html)).replace("__TOTAL__", str(len(chosen)))
    (GOLDEN_DIR / "index.html").write_text(form)
    # the manifest says where each case comes from; it has no verdict either
    (GOLDEN_DIR / "manifest.json").write_text(json.dumps({
        "built": time.strftime("%Y-%m-%d"), "shuffle_seed": SHUFFLE_SEED, "cases": manifest}, indent=1))
    print(f"{len(manifest)} cases in {GOLDEN_DIR}: open index.html, label blind, download labels.json there.")


def labels() -> dict:
    path = GOLDEN_DIR / "labels.json"
    if not path.exists():
        raise SystemExit(f"no {path}: the labels come first, blind. Nothing is judged before them.")
    data = json.loads(path.read_text())
    missing = [c["id"] for c in json.loads((GOLDEN_DIR / "manifest.json").read_text())["cases"]
               if not data.get(c["id"], {}).get("verdict")]
    if missing:
        raise SystemExit("cases without a verdict: " + ", ".join(missing))
    return data


async def judge() -> None:
    data = labels()  # the gate: no labels, no verdicts
    settings.require_env("NEBIUS_API_KEY")
    recs = records()
    manifest = json.loads((GOLDEN_DIR / "manifest.json").read_text())["cases"]
    out = {m: {} for m in CANDIDATE_JUDGES}
    store = GOLDEN_DIR / f"verdicts-{ROUND}.json"
    if store.exists():
        out = json.loads(store.read_text())
    for model in CANDIDATE_JUDGES:
        for case in manifest:
            if case["id"] in out[model]:
                continue
            record = recs[case["record"]]
            started = time.monotonic()
            # the frozen brief and instructions: the judge reads exactly what was labelled
            from pydantic_ai import Agent

            from pipeline.agent_utils import token_factory_model

            agent = Agent(model=token_factory_model(model), name="dish_judge",
                          output_type=Review, instructions=case["instructions"])
            # the Token Factory's 529 windows are ridden out (pipeline/judge.py), never lost
            call = await ride_out_overloads(
                lambda: judge_image(agent, GOLDEN_DIR / "images" / f"{case['id']}.png"))
            run = call.run
            u = run.usage
            out[model][case["id"]] = {
                "verdict": run.output.verdict, "problems": run.output.problems,
                "garnish_notes": run.output.garnish_notes,
                "tokens": [u.input_tokens, u.output_tokens], "seconds": round(time.monotonic() - started, 1)}
            print(f"{model.split('/')[-1]} {case['id']} {record['recipe']}: {run.output.verdict} "
                  f"({out[model][case['id']]['seconds']} s)", flush=True)
            store.write_text(json.dumps(out, indent=1))
    print(f"verdicts in {store}: run `report --round {ROUND}`")


def report() -> None:
    data = labels()
    store = GOLDEN_DIR / f"verdicts-{ROUND}.json"
    if not store.exists():
        raise SystemExit("no verdicts yet: run `judge`")
    verdicts = json.loads(store.read_text())
    manifest = {c["id"]: c for c in json.loads((GOLDEN_DIR / "manifest.json").read_text())["cases"]}
    price = {"zai-org/GLM-5.3-Flash": (0.15, 0.50), "nvidia/Nemotron-3.5-Super-VL": (0.30, 0.90)}
    rows = []
    for model, by_case in verdicts.items():
        judged = [c for c in data if c in by_case]
        if not judged:
            continue
        # the judge says PASS or RETRY; the director says PASS or FAIL. Same two classes.
        agree = sum((by_case[c]["verdict"] == "PASS") == (data[c]["verdict"] == "PASS")
                    for c in judged)
        tok = [sum(by_case[c]["tokens"][i] for c in judged) for i in (0, 1)]
        secs = sum(by_case[c]["seconds"] for c in judged)
        rows.append({
            "model": model, "labelled": len(data), "judged": len(judged), "agree": agree,
            "agreement": round(100 * agree / len(judged), 1),
            "human_pass": sum(data[c]["verdict"] == "PASS" for c in judged),
            "false_pass": sorted(f"{c} ({manifest[c]['record']})" for c in judged
                                 if data[c]["verdict"] == "FAIL" and by_case[c]["verdict"] == "PASS"),
            "false_retry": sorted(f"{c} ({manifest[c]['record']})" for c in judged
                                  if data[c]["verdict"] == "PASS" and by_case[c]["verdict"] == "RETRY"),
            "tokens_in_out": tok, "usd": round(tok[0] * price[model][0] / 1e6 + tok[1] * price[model][1] / 1e6, 4),
            "seconds_per_judgement": round(secs / len(judged), 1),
        })
    (GOLDEN_DIR / f"agreement-{ROUND}.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(f"{r['model']}: agreement {r['agree']}/{r['judged']} = {r['agreement']}% "
              f"(human PASS {r['human_pass']}), false PASS {len(r['false_pass'])}, false RETRY {len(r['false_retry'])}, "
              f"{r['seconds_per_judgement']} s and {r['usd'] / r['judged']:.4f} USD per judgement "
              f"({r['usd']:.4f} USD in all)")
        for c in r["false_pass"]:
            print(f"   judge PASS, human FAIL: {c}")
        for c in r["false_retry"]:
            print(f"   judge RETRY, human PASS: {c}")


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["build", "judge", "report"])
    parser.add_argument("--round", default="v1", help="the rubric round: verdicts-<round>.json")
    parser.add_argument("--dir", default=None, help="the sample folder (default: the tuning set)")
    parser.add_argument("--spec", default=None, help="build only: JSON list of cases instead of cases()")
    args = parser.parse_args(argv)
    global ROUND, GOLDEN_DIR
    ROUND = args.round
    if args.dir:
        GOLDEN_DIR = Path(args.dir) if Path(args.dir).is_absolute() else RUNS_DIR / args.dir
    if args.step == "build":
        build(args.spec)
    elif args.step == "judge":
        asyncio.run(judge())
    else:
        report()


if __name__ == "__main__":
    main()
