"""The flipbook: the recipe book as a static, clickable HTML — cover, ToC, cards.

Offline and deterministic: no services, no CDN. The cover click plays a CSS
page-turn and opens the ToC; each recipe entry links to its card; the ten
records with an approved clip carry a "(videoclip)" link that opens the clip's
own theatre page (dark, screen-filling, autoplay with sound — the click is the
gesture) and the card links there too. Dish images are recompressed to
~900 px JPEG (the PNG originals stay the production evidence in the run).

    uv run python scripts/flipbook.py                 # build into runs/flipbook/
    uv run python scripts/flipbook.py --out /tmp/book
Publish: runs/flipbook/ is a static site (gh-pages or any static hosting) —
index.html + assets/ are all it needs.
"""

import argparse
import csv
import json
import shutil
from pathlib import Path

from PIL import Image

from pipeline.settings import ROOT, RUNS_DIR

SOURCE_RUN = "20261228T104751Z-batch"
COVER = RUNS_DIR / "cover" / "cover.png"
COURSE_ORDER = ["antipasto", "primo", "contorno", "secondo", "lievitato", "dolce"]
CLIP_RECORDS = ["001", "021", "064", "045", "025", "009", "036", "039", "072", "095"]


def recipes(source: Path) -> tuple[dict[str, dict], dict[str, dict]]:
    """The CSV rows and the run's voiced records, the book's two inputs."""
    state = json.loads((source / "state.json").read_text())
    rows = {r["id"]: r for r in csv.DictReader(open(ROOT / "data" / "recipes_100.csv"))}
    voiced = {rid: rec for rid, rec in state["records"].items() if rec["stage"] == "voiced"}
    return rows, voiced


def build(out: Path) -> Path:
    source = RUNS_DIR / SOURCE_RUN
    rows, voiced = recipes(source)
    assets = out / "assets"
    (assets / "dishes").mkdir(parents=True, exist_ok=True)
    (assets / "clips").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(COVER, assets / "cover.png")

    clips = set(CLIP_RECORDS) & set(voiced)
    book = []
    for rid in sorted(voiced, key=lambda r: (COURSE_ORDER.index(rows[r]["course"]), r)):
        row = rows[rid]
        has_clip = rid in clips
        dish_path = f"assets/dishes/{rid}.jpg"
        im = Image.open(source / voiced[rid]["passed"]["path"]).convert("RGB")
        im.thumbnail((900, 900), Image.LANCZOS)
        im.save(out / dish_path, quality=82)
        clip_path = None
        if has_clip:
            clip_path = f"assets/clips/{rid}.mp4"
            shutil.copyfile(RUNS_DIR / "clip-batch" / rid / f"final-{rid}-v19.mp4",
                            out / clip_path)
        book.append({
            "id": rid, "name": row["recipe"], "region": row["region"],
            "course": row["course"], "ingredients": row["key_ingredients"],
            "voice": row["voice_line"], "dish": dish_path,
            "clip": clip_path, "num": len(book) + 1,
        })

    index = out / "index.html"
    index.write_text(HTML.replace("__DATA__", json.dumps(book, ensure_ascii=False)))
    print(f"{len(book)} cards ({len(clips)} with clips) -> {index}")
    return index


HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Il Cuoco — a regional Italian recipe book</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--paper:#f6f3ee;--ink:#28241e;--red:#aa2a2a}
*{box-sizing:border-box}
body{margin:0;background:#2a2724;color:var(--ink);font-family:Georgia,serif;
  display:flex;justify-content:center;min-height:100vh}
#stage{width:min(880px,96vw);margin:24px 0;perspective:2200px}
.page{background:var(--paper);border-radius:6px;min-height:78vh;
  box-shadow:0 18px 60px rgba(0,0,0,.55);padding:34px 40px;position:relative;
  transform-origin:left center;transition:transform .9s cubic-bezier(.4,.02,.2,1),opacity .9s}
.page.turn{transform:rotateY(-104deg);opacity:.15;pointer-events:none}
.hidden{display:none}
.gone{display:none}
h1{font-size:64px;margin:8px 0 4px;text-align:center;font-weight:normal}
h2{font-size:30px;margin:0 0 12px}
.center{text-align:center}
.hint{color:var(--red);font-size:15px;margin-top:18px;text-align:center}
.cover img{width:100%;border-radius:4px;display:block;cursor:pointer}
#toc ol{columns:2;column-gap:44px;margin:6px 0 0;padding-left:26px;font-size:17px}
#toc li{margin:5px 0;break-inside:avoid}
#toc a{color:var(--ink);text-decoration:none;border-bottom:1px dotted #a89}
#toc a:hover{color:var(--red)}
.tocclip{color:var(--red);cursor:pointer;border-bottom:1px solid var(--red)}
.small{color:#6b6257;font-size:13px;margin-top:22px}
.card .dish{width:100%;border-radius:4px}
.card .meta{font-size:14px;color:#6b6257;margin:2px 0 10px}
.card blockquote{font-size:20px;font-style:italic;margin:10px 0;color:#4a443c}
.back{position:absolute;top:16px;right:22px;font-family:Helvetica,sans-serif;
  font-size:14px;color:var(--red);cursor:pointer;text-decoration:none}
.theatre{background:#141210;color:var(--paper)}
.theatre h2{font-size:26px}
.theatre .meta{color:#a89a8c}
.theatre blockquote{color:#d8cfc2}
.theatre .back{color:#e4a}
.ai{color:var(--red);font-size:14px;text-align:center;margin-top:26px}
.theatre .ai{color:#e4a}
</style>
</head>
<body>
<div id="stage">
  <div class="page cover" id="cover">
    <img id="coverimg" src="assets/cover.png" alt="Il Cuoco — the recipe-book cover">
    <p class="hint">Click the cover to open the book</p>
  </div>

  <div class="page hidden" id="toc">
    <h2>Contents</h2>
    <p class="small">A hundred regional Italian recipes — each card: the dish,
    the canon it was judged against, and the cook's spoken line.
    <span style="color:var(--red)">(videoclip)</span> entries open the record's
    own screening page and play the clip.</p>
    <div id="toclist"></div>
    <p class="ai">Every dish, voice and motion in this book is AI-generated.</p>
  </div>

  <div class="page card hidden" id="card">
    <a class="back" onclick="show('toc')">&larr; contents</a>
    <h2 id="c-name"></h2>
    <p class="meta" id="c-meta"></p>
    <img class="dish" id="c-dish" alt="The judged dish">
    <blockquote id="c-voice"></blockquote>
    <p class="small" id="c-canon"></p>
    <p id="c-watch" class="gone"><a class="tocclip" onclick="watch(false)">&#9654; watch the animated clip</a></p>
  </div>

  <div class="page theatre hidden" id="video">
    <a class="back" onclick="show('toc')">&larr; contents</a>
    <a class="back" style="right:110px" onclick="card(current)">&larr; the recipe card</a>
    <h2 id="v-name" style="text-align:center"></h2>
    <p class="meta" id="v-meta" style="text-align:center"></p>
    <video id="v-clip" controls style="width:100%;border-radius:6px;background:#000"></video>
    <blockquote id="v-voice" style="text-align:center"></blockquote>
    <p class="ai">AI-generated media — dish, voice and motion are synthetic.</p>
  </div>
</div>

<script>
const BOOK=__DATA__;
const byId=Object.fromEntries(BOOK.map(r=>[r.id,r]));
let current=null;

function show(id){
  for(const p of document.querySelectorAll('.page')) p.classList.add('hidden');
  const p=document.getElementById(id);
  p.classList.remove('hidden','turn');
  window.scrollTo(0,0);
}
function turnTo(id){
  const cover=document.getElementById('cover');
  cover.classList.add('turn');
  setTimeout(()=>{show(id);cover.classList.remove('turn');},950);
}
function card(id){
  current=id;
  const r=byId[id];
  document.getElementById('c-name').textContent=r.name;
  document.getElementById('c-meta').textContent=
    'card '+r.num+' of 100 · '+r.region+' · '+r.course;
  document.getElementById('c-dish').src=r.dish;
  document.getElementById('c-voice').textContent='“'+r.voice+'”';
  document.getElementById('c-canon').textContent='Judged against the canon: '+r.ingredients;
  const w=document.getElementById('c-watch');
  if(r.clip){w.classList.remove('gone');} else {w.classList.add('gone');}
  show('card');
}
function watch(autoplay,id){
  current=id||current;
  const r=byId[current], v=document.getElementById('v-clip');
  document.getElementById('v-name').textContent=r.name;
  document.getElementById('v-meta').textContent=
    'the animated clip · card '+r.num+' of 100 · '+r.region;
  document.getElementById('v-voice').textContent='“'+r.voice+'”';
  v.src=r.clip;
  show('video');
  if(autoplay){v.currentTime=0;v.play();} else {v.pause();}
}
const courses={};
for(const r of BOOK){(courses[r.course]??=[]).push(r);}
function toc(){
  let html='';
  for(const c of ["antipasto","primo","contorno","secondo","lievitato","dolce"]){
    html+='<h2 style="font-size:20px;margin:16px 0 2px">'+c+'</h2><ol>';
    for(const r of courses[c]||[]){
      html+='<li><a onclick="card(\\''+r.id+'\\')" href="#'+r.id+'">'+r.name+'</a>';
      if(r.clip) html+=' <span class="tocclip" onclick="watch(true,\\''+r.id+'\\')">(videoclip)</span>';
      html+='</li>';
    }
    html+='</ol>';
  }
  document.getElementById('toclist').innerHTML=html;
  show('toc');
}
document.getElementById('coverimg').onclick=()=>turnTo('toc');
toc();
show('cover');
</script>
</body>
</html>
"""


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(RUNS_DIR / "flipbook"))
    args = parser.parse_args(argv)
    build(Path(args.out))


if __name__ == "__main__":
    main()
