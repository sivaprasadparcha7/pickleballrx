# "A vs B" comparison pages, filled from our own lab data. Pairs and wording live in data/comparisons.json.
_LB_RANK = {row[2]: i + 1 for i, row in enumerate(LEADERBOARD)}


def _cmp_spec(slug):
    return next((c for c in SPECS if SPEC_LINKS.get(c["id"], (None,))[0] == slug), None)


def _cmp_rows(p):
    """(label, value A, value B) for every row where at least one paddle has a value."""
    cols = []
    for slug in (p["a"], p["b"]):
        x, c, si, arm = _XBY[slug], _cmp_spec(slug), _spin_for(slug), _arm_for(slug)
        m, d = c["measured"], c["dimensions"]
        cn = _cannon_for(slug)
        cols.append({
            "Leader Board": f"#{_LB_RANK[slug]}" if slug in _LB_RANK else "",
            "Swing weight": m["swingWeight"], "Twist weight": f'{m["twistWeight"]:.2f}', "Static weight": f'{m["staticWeightOz"]:.2f} oz',
            "Average spin": f'{si["avg"]:,} RPM ({si["condition"][:1].lower() + si["condition"][1:]})' if si else f'about {cn["adj_avg"]:,} RPM (ball cannon, adjusted to 40 mph and 30°)' if cn else "",
            "Arm Score": arm["score"] if arm else "",
            "Core": x["core"], "Edge ring": x["ring"], "Face": x["face"], "Shape": c["shape"],
            "Size": f'{d["lengthIn"]} x {d["widthIn"]} in', "Core thickness": f'{d["thicknessMm"]} mm', "Handle": f'{d["handleIn"]} in'})
    rows = [(k, cols[0][k], cols[1][k]) for k in cols[0]]
    if p.get("arm"):
        rows = [(p["arm"][2], p["arm"][0], p["arm"][1]) if k == "Arm Score" else (k, a, b) for k, a, b in rows]
    return [r for r in rows if r[1] != "" or r[2] != ""]


def _cmp_video(v):
    url = f"https://www.youtube.com/{'shorts/' if v.get('short') else 'watch?v='}{v['id']}"
    return (f'<h2>Watch us compare them</h2><div style="max-width:720px"><a class="video yt" href="{e(url)}" data-yt="{e(v["id"])}" rel="noopener" aria-label="Play {e(v["title"])}">'
            f'<img src="https://i.ytimg.com/vi/{e(v["id"])}/hqdefault.jpg" alt="{e(v["title"])} video" loading="lazy"><span class="play" aria-hidden="true"></span></a></div>')


def _cmp_xray(slug, name):
    img = xray_img(slug, "labeled") or xray_img(slug, "clean")
    return (f'<figure class="lab-item"><a href="xray/{slug}.html"><img src="{img}" alt="{e(name)} labeled X-ray" loading="lazy" style="aspect-ratio:auto;object-fit:contain;background:#fff"></a>'
            f'<figcaption><strong>{e(name)}</strong> &middot; <a href="xray/{slug}.html">full X-ray page</a></figcaption></figure>')


for p in COMPARISONS:
    A, B = CMP_NAMES[p["a"]], CMP_NAMES[p["b"]]
    xa, xb = _XBY[p["a"]], _XBY[p["b"]]
    _trs = "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(str(a)) if a != "" else "&ndash;"}</td><td>{e(str(b)) if b != "" else "&ndash;"}</td></tr>' for k, a, b in _cmp_rows(p))
    _notes = [f"{CMP_NAMES[s]}: {n}" for s in (p["a"], p["b"]) for n in _cmp_spec(s)["notes"]] + p.get("notes", [])
    _codes = "".join(code_box(b) for b in dict.fromkeys((xa["brand"], xb["brand"])))
    _others = [q for q in COMPARISONS if q is not p and {q["a"], q["b"]} & {p["a"], p["b"]}]
    _verdict = (f'<h2>How they played</h2><p>Our take after playing with both.</p><div style="overflow-x:auto"><table class="specs"><tbody>'
                + "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in p["verdict"]) + '</tbody></table></div>') if p.get("verdict") else ""
    write(cmp_path(p), page(f"{A} vs {B}: X-Rays and Lab Results | Pickleball Rx", f'''
<div class="wrap"><section class="cmp-page">
  <div class="crumbs"><a href="paddle-comparisons.html">Paddle comparisons</a></div>
  <h1 class="page-title">{e(A)} vs {e(B)}</h1>
  <p class="section-lead"><strong>Quick answer:</strong> {e(p["answer"])}</p>
  <div class="lab-grid cmp-two">
    <div class="tool"><h3>Pick the {e(A)} if</h3><ul>{"".join(f"<li>{e(t)}</li>" for t in p["pick_a"])}</ul></div>
    <div class="tool"><h3>Pick the {e(B)} if</h3><ul>{"".join(f"<li>{e(t)}</li>" for t in p["pick_b"])}</ul></div>
  </div>
  <h2>Side by side</h2>
  <div style="overflow-x:auto"><table class="specs cmp-table"><thead><tr><th></th><th scope="col">{e(A)}</th><th scope="col">{e(B)}</th></tr></thead><tbody>{_trs}</tbody></table></div>
  <p class="muted" style="font-size:.88rem;margin-top:10px">We measured swing weight, twist weight, static weight, spin and Arm Score ourselves. Lower swing weight feels quicker, higher twist weight resists twisting on off-center hits, and a higher Arm Score is easier on the arm. A dash means we have no result listed. Sizes come from the sources on our <a href="specs.html">Spec Lab</a> cards. <a href="disclaimers.html">Disclaimers</a>.</p>
  {('<ul class="muted" style="font-size:.88rem">' + "".join(f"<li>{e(n)}</li>" for n in _notes) + '</ul>') if _notes else ""}
  {_verdict}
  {_cmp_video(p["video"]) if p.get("video") else ""}
  <h2>Inside each paddle</h2>
  <p>{XRAY_DISCLAIMER} Tap an X-ray for the full page.</p>
  <div class="lab-grid cmp-two">{_cmp_xray(p["a"], A)}{_cmp_xray(p["b"], B)}</div>
  {('<h2>Discount codes</h2>' + _codes) if _codes else ""}
  <h2>Keep exploring</h2>
  <ul>{"".join(f'<li><a href="{cmp_path(q)}">{e(cmp_title(q))}</a></li>' for q in _others)}<li><a href="paddle-comparisons.html">All paddle comparisons</a></li><li><a href="finder.html">Get your paddle Rx (paddle finder)</a></li></ul>
</section></div>''', 0, "", desc=f"{A} vs {B}, compared with our own X-rays, swing weight, twist weight and lab results.", og_type="article", image=xray_img(p["a"], "labeled") or None, image_alt=f"{A} X-ray",
        crumbs=[("Paddle comparisons", "paddle-comparisons.html"), (f"{A} vs {B}", None)],
        schema=[{"@type": "Article", "headline": f"{A} vs {B}", "about": [{"@type": "Product", "name": x["name"], "brand": {"@type": "Brand", "name": x["brand"]}, "category": "Pickleball paddle"} for x in (xa, xb)],
                 "author": {"@id": f"{SITE_URL}/#organization"}, "publisher": {"@id": f"{SITE_URL}/#organization"}, "mainEntityOfPage": {"@id": "__PAGE_URL__#webpage"}}]))

write("paddle-comparisons.html", page("Pickleball Paddle Comparisons: Side-by-Side Lab Results | Pickleball Rx", f'''
<div class="wrap"><section>
  <h1 class="page-title">Pickleball paddle comparisons</h1>
  <p class="section-lead">Two paddles at a time, compared with our own X-rays and measurements.</p>
  <div class="tools">{"".join(f'<a class="tool" href="{cmp_path(p)}"><div class="ico">VS</div><h3>{e(cmp_title(p))}</h3><p>{e(p["answer"])}</p><span class="go">Compare &rarr;</span></a>' for p in COMPARISONS)}</div>
</section></div>''', 0, "", desc="Pickleball paddles compared side by side with our own X-rays, swing weight, twist weight, spin and Arm Score results.", crumbs=[("Paddle comparisons", None)]))
