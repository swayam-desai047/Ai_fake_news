"""The eight design diagrams of the final report (docs/final_report/diagrams/*.svg), drawn in the style of
a diagram tool (draw.io): sans-serif labels, draw.io default fills, thin strokes, block arrowheads, no
notes inside the diagrams (explanations are in the report text).

College index: 3.2 module hierarchy, 3.3 architecture, 3.4 class, 3.5 use case, 3.6 sequence,
3.7 activity, 3.8 component, 3.9 deployment. Everything shown is taken from the code (backend/,
frontend/src/, backend/db/*.sql).

Print size: each canvas is 640 units wide and is printed about 15 cm wide, so 11-unit text prints at
about 7.4-8 pt and 12-unit text at about 8.5 pt.

Run:  python3 docs/final_report/gen_final_diagrams.py   then  node docs/final_report/render_png.js
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from diagram_kit import Drawing, WHITE, BLUE, YELLOW, GREEN, GREY, INK, text_width  # noqa: E402

OUT = HERE / "diagrams"
OUT.mkdir(exist_ok=True)
W = 640


def save(d, name):
    ok = d.save(OUT / f"{name}.svg")
    print(f"{name}: {d.w}x{d.h}", "ok" if ok else "CHECK")


# ─── 3.2 Module hierarchy ───────────────────────────────────────────────────────────────────

def modules():
    backend = [
        ("Collection Module", ["RSS fetching (19 feeds, 15 s timeout)", "HTML cleaning, story photo", "Duplicate removal (title, URL)",
                               "Scheduling (every 30 minutes)"]),
        ("Analysis Module", ["Eight dimension scores (rules)", "Fake-news classifier (BERT-tiny)",
                             "Sentiment model (DistilBERT SST-2)", "Risk score and risk label",
                             "Needs Verification flag", "Extractive summary"]),
        ("Grouping Module", ["Cross-source event grouping", "TF-IDF cosine similarity"]),
        ("Storage Module", ["Insert into Supabase", "Database duplicate check"]),
        ("API and Report Module", ["REST API (/api, /api/v1)", "Server PDF report (ReportLab)",
                                   "Manual ingestion (token)"]),
    ]
    frontend = [
        ("Data Access Module", ["Read Supabase (anon key)", "Edition cache (60 s)", "Live RSS fallback", "Photo fallback (og:image)"]),
        ("Presentation Module", ["Front page and sections", "Article analysis page", "Coverage comparison"]),
        ("Search Module", ["Keyword search and filters", "External search (Bing, Google News)", "External article enrichment"]),
        ("Analytics Module", ["Edition statistics", "Charts (Recharts)"]),
        ("Report Module", ["Browser PDF report (jsPDF)"]),
        ("Registration Module", ["Reader display name"]),
    ]
    d = Drawing(W, 640)
    root = d.box(185, 8, 270, 36, ["AI-Powered News Aggregator"], BLUE, 13, bold_first=True)
    cols = [(14, "Backend (FastAPI, Python)", backend), (330, "Frontend (Next.js, TypeScript)", frontend)]
    d.line(root.cx, root.bottom, root.cx, 62, end=None)
    heads = []
    for x0, title, mods in cols:
        heads.append(d.box(x0, 78, 296, 32, [title], YELLOW, 12.5, bold_first=True))
    d.line(heads[0].cx, 62, heads[1].cx, 62, end=None)
    for h in heads:
        d.line(h.cx, 62, h.cx, h.top)
    bottom = 0
    for (x0, _, mods), h in zip(cols, heads):
        spine = x0 + 14
        y = 126
        last = None
        bx, bw = x0 + 36, 260
        for name, feats in mods:
            bh = 26 + 15 * len(feats) + 4
            d.rect(bx, y, bw, bh, WHITE, r=4)
            d.text(bx + 10, y + 17, name, 12, anchor="start", bold=True)
            d.line(bx, y + 24, bx + bw, y + 24, end=None, sw=1)
            for i, f in enumerate(feats):
                if text_width(f, 11) > bw - 20:
                    raise ValueError(f)
                d.text(bx + 10, y + 39 + i * 15, f, 11, anchor="start")
            mid = y + 12
            d.line(spine, mid, bx, mid)
            last = mid
            y += bh + 10
        d.line(spine, h.bottom, spine, last, end=None)
        bottom = max(bottom, y)
    d.h = bottom + 4
    save(d, "modules")


# ─── 3.3 Architecture ───────────────────────────────────────────────────────────────────────

def architecture():
    d = Drawing(W, 600)
    br = d.box(14, 10, 296, 48, ["Reader (web browser)", "React UI, charts, browser PDF"], GREEN, 12, bold_first=True)
    ac = d.box(380, 10, 246, 48, ["API client", "Swagger UI, curl"], GREEN, 12, bold_first=True)
    # servers
    nx = d.rect(14, 132, 296, 256, BLUE, r=8)
    d.text(nx.cx, 154, "Next.js Server (Node.js)", 13, bold=True)
    for i, t in enumerate(["Pages (server-side rendering)", "API routes (/api/*)", "Repository (data access)",
                           "Scoring and grouping (TypeScript)", "Live feeds and external search"]):
        d.box(30, 168 + i * 42, 264, 32, [t], WHITE, 12, r=4)
    fx = d.rect(330, 132, 296, 256, BLUE, r=8)
    d.text(fx.cx, 154, "FastAPI Backend (Python)", 13, bold=True)
    for i, t in enumerate(["REST API router", "Scheduler (every 30 min)", "RSS fetcher",
                           "Analysis pipeline and models", "Storage service, PDF service"]):
        d.box(346, 168 + i * 42, 264, 32, [t], WHITE, 12, r=4)
    # external systems
    by = 500
    ext = d.box(14, by, 138, 62, ["External news", "live RSS, Bing News,", "Google News, GNews,", "GDELT, publisher pages"], YELLOW, 10.5, bold_first=True, lh=13)
    db = d.box(168, by, 186, 62, ["Supabase", "PostgreSQL database"], YELLOW, 11.5, bold_first=True)
    rss = d.box(370, by, 124, 62, ["Publisher RSS", "19 feeds (BBC, CNN,", "The Hindu, Guardian,", "NASA, ...)"], YELLOW, 10.5, bold_first=True, lh=13)
    hf = d.box(510, by, 116, 62, ["Hugging Face", "model weights"], YELLOW, 11.5, bold_first=True)
    # connectors (drawn before labels so that labels sit on top)
    d.line(120, br.bottom, 120, nx.top, start="block")
    d.path([(br.right, 34), (350, 34), (350, fx.top)], dash=True)
    d.line(560, ac.bottom, 560, fx.top)
    d.line(83, nx.bottom, 83, ext.top)
    d.line(240, nx.bottom, 240, db.top)
    d.line(346, fx.bottom, 346, db.top)
    d.line(432, fx.bottom, 432, rss.top)
    d.line(568, fx.bottom, 568, hf.top)
    d.label(120, 98, "HTTPS (pages)")
    d.label(358, 98, "PDF report (optional)", anchor="start", italic=True)
    d.label(560, 76, "REST")
    d.label(83, 440, "fallback, search, photos")
    d.label(240, 440, "read (anon key)")
    d.label(346, 470, "write (service-role key)")
    d.label(432, 440, "fetch feeds")
    d.label(568, 470, "download models")
    d.h = 572
    save(d, "architecture")


# ─── 3.4 Class diagram ──────────────────────────────────────────────────────────────────────

def uml_class(d, x, y, w, name, attrs, size=11, lh=14):
    h1 = 34
    h = h1 + 6 + len(attrs) * lh + 4 + 10
    d.rect(x, y, w, h, WHITE, r=0)
    d.rect(x, y, w, h1, BLUE, r=0)
    d.text(x + w / 2, y + 13, "«interface»", 10.5, italic=True)
    d.text(x + w / 2, y + 28, name, 12, bold=True)
    for i, a in enumerate(attrs):
        if text_width(a, size) > w - 12:
            raise ValueError(a)
        d.text(x + 7, y + h1 + 15 + i * lh, a, size, anchor="start")
    ys = y + h1 + 6 + len(attrs) * lh + 4
    d.line(x, ys, x + w, ys, end=None, sw=1.2, color="#6c8ebf")
    from diagram_kit import Box
    return Box(x, y, w, h)


def class_diagram():
    d = Drawing(W, 820)
    A, B = 10, 344
    art = uml_class(d, A, 8, 270, "Article", [
        "+ id : string", "+ title : string", "+ publisher : string", "+ sourceUrl : string | null",
        "+ imageUrl : string | null", "+ excerpt : string", "+ summary : string | null",
        "+ summaryKind : 'ai' | 'extractive' | null", "+ section : SectionSlug", "+ author : string | null",
        "+ publishedAt : string | null", "+ ingestedAt : string | null", "+ sentiment : Sentiment | null",
        "+ credibility : CredibilityAssessment", "+ dimensions : DimensionScores | null",
        "+ groupId : string | null", "+ eventTitle : string | null", "+ origin : ArticleOrigin",
        "+ analysisMethod : AnalysisMethod"])
    cred = uml_class(d, B, 8, 286, "CredibilityAssessment", [
        "+ label : CredibilityLabel", "+ score : number | null", "+ confidence : number | null",
        "+ needsVerification : boolean", "+ reasoning : string | null",
        "+ modelFakeProbability? : number | null", "+ status? : string | null", "+ modelVersion? : string | null"])
    dim = uml_class(d, B, 196, 286, "DimensionScores", [
        "+ sentiment : number | null", "+ bias : number | null", "+ objectivity : number | null",
        "+ readability : number | null", "+ propaganda : number | null", "+ headline_accuracy : number | null",
        "+ source_credibility : number | null", "+ content_quality : number | null",
        "+ explanations : Partial<Record<…>>"])
    grp = uml_class(d, A, 410, 270, "ArticleGroup", ["+ groupId : string", "+ eventTitle : string",
                                                    "+ articles : Article[]", "+ publishers : string[]"])
    page = uml_class(d, B, 410, 286, "ArticlePage", ["+ articles : Article[]", "+ total : number",
                                                    "+ fullMatches : number", "+ page : number",
                                                    "+ limit : number", "+ hasMore : boolean"])
    q = uml_class(d, B, 610, 286, "ArticleQuery", ["+ q? : string", "+ section? : SectionSlug | ''",
                                                  "+ publisher? : string", "+ risk? : CredibilityLabel | ''",
                                                  "+ needsVerification? : boolean",
                                                  "+ sort?, since?, page?, limit?"])
    ed = uml_class(d, A, 548, 270, "EditionInfo", ["+ origin : ArticleOrigin", "+ fetchedAt : string",
                                                  "+ articleCount : number", "+ publisherCount : number",
                                                  "+ failedSources : string[]"])
    an = uml_class(d, A, 702, 270, "AnalyticsSummary", ["+ edition : EditionInfo",
                                                       "+ sections, risk, sentiment : {…}[]",
                                                       "+ dimensionAverages : {…}[]",
                                                       "+ publishers, timeline, coverage, …"])
    # composition Article ◆— CredibilityAssessment (1), DimensionScores (0..1)
    y1 = cred.y + 70
    d.line(art.right, y1, cred.left, y1, start="diamond", end=None)
    d.label(cred.left - 5, y1 - 5, "1", anchor="end", bg=False)
    d.label(cred.left - 5, y1 + 14, "credibility", anchor="end", bg=False)
    y2 = dim.y + 70
    d.line(art.right, y2, dim.left, y2, start="diamond", end=None)
    d.label(dim.left - 5, y2 - 5, "0..1", anchor="end", bg=False)
    d.label(dim.left - 5, y2 + 14, "dimensions", anchor="end", bg=False)
    # aggregation ArticleGroup ◇— Article (2..*), ArticlePage ◇— Article (0..*)
    gx = 90
    d.line(gx, grp.top, gx, art.bottom, start="odiamond", end=None)
    d.label(gx + 6, art.bottom + 15, "2..*", anchor="start", bg=False)
    d.label(gx + 6, grp.top - 22, "articles", anchor="start", bg=False)
    px = 220
    d.path([(page.cx, page.top), (page.cx, 388), (px, 388), (px, art.bottom)], start="odiamond", end=None)
    d.label(px + 6, art.bottom + 15, "0..*", anchor="start", bg=False)
    d.label(page.cx + 6, page.top - 8, "articles", anchor="start", bg=False)
    # ArticleQuery - - > ArticlePage (dependency, repository.queryArticles)
    d.line(q.cx, q.top, q.cx, page.bottom, dash=True, end="open")
    d.label(q.cx + 8, (q.top + page.bottom) / 2 + 4, "«use»", anchor="start", bg=False)
    # AnalyticsSummary -> EditionInfo (association, multiplicity 1)
    d.line(ed.cx, an.top, ed.cx, ed.bottom, end="open")
    d.label(ed.cx + 6, ed.bottom + 14, "1", anchor="start", bg=False)
    d.label(ed.cx + 6, an.top - 6, "edition", anchor="start", bg=False)
    d.h = max(an.bottom, q.bottom) + 6
    save(d, "class")


# ─── 3.5 Use-case diagram ───────────────────────────────────────────────────────────────────

def use_case():
    d = Drawing(W, 612)
    sb = d.rect(118, 8, 412, 596, WHITE, r=0, sw=1.3)
    d.text(sb.cx, 28, "AI-Powered News Aggregator", 13, bold=True)
    base = (320, 72)
    incs = [(168, 160, ["Collect", "RSS feeds"]), (262, 160, ["Remove", "duplicates"]),
            (356, 160, ["Analyse", "articles"]), (450, 160, ["Group", "events"])]
    # Reader use cases
    rx = 238
    reader = ["Register display name", "View front page", "Browse sections", "Search and filter",
              "View article analysis", "Compare coverage", "View analytics", "Download PDF report"]
    ys = [236 + i * 48 for i in range(len(reader))]
    ext = (458, ys[3])
    custom = (446, 240)
    # actors
    rax, ray = d.actor(46, 360, ["Reader"])
    sax, say = d.actor(588, 40, ["Scheduler"])
    oax, oay = d.actor(588, 150, ["Operator /", "API client"])
    # lines first
    for y in ys:
        d.line(rax + 16, ray, rx - 92, y, end=None)
    d.line(sax - 16, say, base[0] + 86, base[1], end=None)
    d.line(oax - 16, oay, base[0] + 70, base[1] + 15, end=None)
    d.line(oax - 16, oay, custom[0] + 76, custom[1] - 6, end=None)
    for cx, cy, _ in incs:
        d.line(base[0] + (cx - base[0]) * 0.18, base[1] + 22, cx, cy - 25, dash=True, end="open")
    d.line(ext[0] - 66, ext[1], rx + 92, ys[3], dash=True, end="open")
    # shapes
    d.ellipse(*base, 88, 24, ["Run ingestion cycle"], YELLOW)
    for cx, cy, t in incs:
        d.ellipse(cx, cy, 44, 25, t, WHITE, 11.5)
    for y, t in zip(ys, reader):
        d.ellipse(rx, y, 92, 19, [t], WHITE, 11.5)
    d.ellipse(*ext, 66, 26, ["Search external", "news"], WHITE, 11.5)
    d.ellipse(*custom, 76, 26, ["Analyse custom", "text"], WHITE, 11.5)
    d.label(320, 122, "«include»", 10.5)
    d.label((ext[0] - 66 + rx + 92) / 2, ext[1] - 7, "«extend»", 10.5, bg=False)
    save(d, "usecase")


# ─── 3.6 Sequence diagram ───────────────────────────────────────────────────────────────────

def sequence():
    d = Drawing(W, 690)
    X = {"reader": 62, "next": 222, "db": 392, "api": 552}
    names = {"reader": ["Reader", "(browser)"], "next": ["Next.js", "server"], "db": ["Supabase", "(PostgreSQL)"],
             "api": ["FastAPI", "backend"]}
    for k, x in X.items():
        d.line(x, 52, x, 684, end=None, dash=True, sw=1)
    for k, x in X.items():
        d.box(x - 58, 10, 116, 42, names[k], BLUE, 12, bold_first=True)

    def act(x, y1, y2):
        d.rect(x - 6, y1, 12, y2 - y1, WHITE, r=0, sw=1.1)

    msgs = []

    def msg(a, b, y, text, ret=False):
        x1, x2 = X[a], X[b]
        off = 6 if x2 > x1 else -6
        d.line(x1 + off, y, x2 - off, y, dash=ret, end="open" if ret else "block")
        msgs.append(((x1 + x2) / 2, y - 6, text))

    def self_msg(a, y, text, h=18, left=False):
        x = X[a]
        d.path([(x + 6, y), (x + 34, y), (x + 34, y + h), (x + 7, y + h)])
        if left:
            msgs.append(("end", x - 12, y + h / 2 + 4, text))
        else:
            msgs.append(("self", x + 40, y + h / 2 + 4, text))

    def frame(x1, y1, x2, y2, guard, sep=None, guard2=None):
        d.rect(x1, y1, x2 - x1, y2 - y1, ("none", INK), r=0, sw=1)
        d.add(f"<polygon points='{x1},{y1} {x1 + 34},{y1} {x1 + 34},{y1 + 11} {x1 + 27},{y1 + 18} {x1},{y1 + 18}' "
              f"fill='white' stroke='{INK}' stroke-width='1'/>")
        d.text(x1 + 15, y1 + 13, "alt", 11, bold=True)
        msgs.append(("start", x1 + 42, y1 + 14, guard))
        if sep:
            d.line(x1, sep, x2, sep, end=None, dash=True, sw=1)
            msgs.append(("start", x1 + 8, sep + 15, guard2))

    act(X["reader"], 70, 660)
    act(X["next"], 82, 300)
    msg("reader", "next", 84, "1: open article page")
    frame(150, 98, 470, 250, "[cached edition older than 60 s]", 208, "[else]")
    act(X["db"], 140, 184)
    msg("next", "db", 142, "2: select newest 500 articles")
    msg("db", "next", 180, "3: article rows", ret=True)
    self_msg("next", 216, "use cached edition")
    self_msg("next", 260, "4: find article")
    msg("next", "reader", 294, "5: article page (HTML)", ret=True)
    frame(14, 318, 626, 676, "[server PDF: backend URL set and article from database]", 596, "[else]")
    act(X["api"], 360, 548)
    msg("reader", "api", 362, "6: GET /api/v1/report/{id}")
    act(X["db"], 400, 444)
    msg("api", "db", 402, "7: get article by id")
    msg("db", "api", 440, "8: article row", ret=True)
    self_msg("api", 468, "9: build PDF (ReportLab)", left=True)
    d.line(X["api"] - 6, 542, X["reader"] + 6, 542, dash=True, end="open")
    msgs.append(((X["api"] + X["reader"]) / 2, 536, "10: PDF file (download)"))
    self_msg("reader", 622, "11: generate PDF in browser (jsPDF)", h=20)
    for m in msgs:
        if m[0] == "self":
            d.label(m[1], m[2], m[3], 11, anchor="start")
        elif m[0] == "end":
            d.label(m[1], m[2], m[3], 11, anchor="end")
        elif m[0] == "start":
            d.label(m[1], m[2], m[3], 11, anchor="start", italic=True)
        else:
            d.label(m[0], m[1], m[2], 11)
    save(d, "sequence")


# ─── 3.7 Activity diagram (one ingestion run) ──────────────────────────────────────────────

def activity():
    d = Drawing(W, 800)
    cx, rx = 262, 506
    texts = []

    def act(x, y, lines, w=250, h=None):
        h = h or 12 + 15 * len(lines)
        return d.box(x - w / 2, y, w, h, lines, WHITE, 12, r=12)

    def arrow(y1, y2, x=cx):
        d.line(x, y1, x, y2)

    def guard(x, y, t, anchor="start"):
        texts.append((x, y, t, anchor))

    def merge(y):
        return d.diamond(cx, y + 9, 18, 18)

    d.circle(cx, 14, 9)
    dl = d.diamond(cx, 50, 176, 36, ["Previous run", "still running?"], size=11)
    arrow(23, dl.top)
    fin_x = rx
    d.line(dl.right, dl.cy, fin_x - 11, dl.cy)
    d.add(f"<circle cx='{fin_x}' cy='{dl.cy}' r='10' fill='white' stroke='{INK}' stroke-width='1.3'/>"
          f"<path d='M{fin_x - 7},{dl.cy - 7} L{fin_x + 7},{dl.cy + 7} M{fin_x - 7},{dl.cy + 7} L{fin_x + 7},{dl.cy - 7}' stroke='{INK}' stroke-width='1.3'/>")
    guard(dl.right + 6, dl.cy - 5, "[yes] skip run")
    guard(cx + 6, dl.bottom + 13, "[no]")
    m1 = merge(dl.bottom + 14); arrow(dl.bottom, m1.top)
    a = act(cx, m1.bottom + 10, ["Download next RSS feed"]); arrow(m1.bottom, a.top)
    d1 = d.diamond(cx, a.bottom + 25, 130, 30, ["Request failed?"], size=11); arrow(a.bottom, d1.top)
    b = act(rx, d1.cy - 13.5, ["Log failure"], 150)
    d.line(d1.right, d1.cy, b.left, d1.cy); guard(d1.right + 4, d1.cy - 5, "[yes]")
    c = act(cx, d1.bottom + 13, ["Parse entries, clean HTML"]); arrow(d1.bottom, c.top)
    guard(cx + 6, d1.bottom + 11, "[no]")
    m2 = merge(c.bottom + 10); arrow(c.bottom, m2.top)
    d.path([(rx, b.bottom), (rx, m2.cy), (m2.right, m2.cy)])
    d2 = d.diamond(cx, m2.bottom + 25, 120, 30, ["More feeds?"], size=11); arrow(m2.bottom, d2.top)
    d.path([(d2.left, d2.cy), (60, d2.cy), (60, m1.cy), (m1.left, m1.cy)])
    guard(d2.left - 4, d2.cy - 5, "[yes]", "end")
    e = act(cx, d2.bottom + 13, ["Remove duplicates within batch"]); arrow(d2.bottom, e.top)
    guard(cx + 6, d2.bottom + 11, "[no]")
    m3 = merge(e.bottom + 10); arrow(e.bottom, m3.top)
    d3 = d.diamond(cx, m3.bottom + 25, 150, 30, ["Already stored?"], size=11); arrow(m3.bottom, d3.top)
    sk = act(rx, d3.cy - 13.5, ["Skip article"], 150)
    d.line(d3.right, d3.cy, sk.left, d3.cy); guard(d3.right + 4, d3.cy - 5, "[yes]")
    f = act(cx, d3.bottom + 13, ["Score 8 dimensions;", "run models if installed"]); arrow(d3.bottom, f.top)
    guard(cx + 6, d3.bottom + 11, "[no]")
    d4 = d.diamond(cx, f.bottom + 33, 220, 46, ["Scored dimensions carry", "≥ 65 % of risk weight?"], size=11)
    arrow(f.bottom, d4.top)
    g1 = act(126, d4.bottom + 10, ["Compute risk score", "and label"], 170)
    g2 = act(398, d4.bottom + 10, ["No risk score", "(not assessed)"], 170)
    d.path([(d4.left, d4.cy), (126, d4.cy), (126, g1.top)]); guard(d4.left - 4, d4.cy - 5, "[yes]", "end")
    d.path([(d4.right, d4.cy), (398, d4.cy), (398, g2.top)]); guard(d4.right + 4, d4.cy - 5, "[no]")
    m4 = merge(g1.bottom + 12)
    d.path([(126, g1.bottom), (126, m4.cy), (m4.left, m4.cy)])
    d.path([(398, g2.bottom), (398, m4.cy), (m4.right, m4.cy)])
    h = act(cx, m4.bottom + 10, ["Set Needs Verification flag"]); arrow(m4.bottom, h.top)
    i = act(cx, h.bottom + 12, ["Insert into Supabase", "(on error: log, count failed)"]); arrow(h.bottom, i.top)
    m5 = merge(i.bottom + 10); arrow(i.bottom, m5.top)
    d.path([(sk.right, sk.cy), (606, sk.cy), (606, m5.cy), (m5.right, m5.cy)])
    d5 = d.diamond(cx, m5.bottom + 25, 130, 30, ["More articles?"], size=11); arrow(m5.bottom, d5.top)
    d.path([(d5.left, d5.cy), (24, d5.cy), (24, m3.cy), (m3.left, m3.cy)])
    guard(d5.left - 4, d5.cy - 5, "[yes]", "end")
    j = act(cx, d5.bottom + 13, ["Re-group articles of last 48 h"]); arrow(d5.bottom, j.top)
    guard(cx + 6, d5.bottom + 11, "[no]")
    fy = j.bottom + 24
    arrow(j.bottom, fy - 11)
    d.add(f"<circle cx='{cx}' cy='{fy}' r='11' fill='white' stroke='{INK}' stroke-width='1.4'/>")
    d.circle(cx, fy, 6.5)
    for x, y, t, anc in texts:
        d.label(x, y, t, 11, anchor=anc, bg=False)
    d.h = fy + 16
    save(d, "activity")


# ─── 3.8 Component diagram ──────────────────────────────────────────────────────────────────

def comp_icon(d, x, y):
    d.add(f"<rect x='{x}' y='{y}' width='12' height='14' fill='white' stroke='{INK}' stroke-width='1'/>"
          f"<rect x='{x - 4}' y='{y + 3}' width='8' height='3' fill='white' stroke='{INK}' stroke-width='1'/>"
          f"<rect x='{x - 4}' y='{y + 8}' width='8' height='3' fill='white' stroke='{INK}' stroke-width='1'/>")


def component(d, x, y, w, h, lines, fill=WHITE):
    b = d.box(x, y, w, h, lines, fill, 12, r=0)
    comp_icon(d, x + w - 17, y + 5)
    return b


def ball(d, x, y, r=7):
    d.add(f"<circle cx='{x}' cy='{y}' r='{r}' fill='white' stroke='{INK}' stroke-width='1.3'/>")


def socket(d, x, y, up=True, r=12):
    if up:   # opening upwards: arc above the ball
        d.add(f"<path d='M{x - r},{y - 2} A{r},{r} 0 0 1 {x + r},{y - 2}' fill='none' stroke='{INK}' stroke-width='1.3'/>")
    else:
        d.add(f"<path d='M{x - r},{y + 2} A{r},{r} 0 0 0 {x + r},{y + 2}' fill='none' stroke='{INK}' stroke-width='1.3'/>")


def component_diagram():
    d = Drawing(W, 800)
    cw, ch = 180, 44
    cols = [24, 230, 436]

    def dep(pts):
        d.path(pts, dash=True, end="open")

    # Next.js subsystem
    nb = d.rect(10, 34, 620, 180, BLUE, r=0)
    d.text(320, 54, "«subsystem» Next.js Web Application", 12.5, bold=True)
    r1, r2 = 70, 146
    pdf = component(d, cols[0], r1, cw, ch, ["Browser PDF (jsPDF)"])
    pages = component(d, cols[1], r1, cw, ch, ["Pages and UI"])
    routes = component(d, cols[2], r1, cw, ch, ["API Routes"])
    live = component(d, cols[0], r2, cw, ch, ["Live and External News"])
    repo = component(d, cols[1], r2, cw, ch, ["Repository"])
    score = component(d, cols[2], r2, cw, ch, ["Scoring and Grouping"])
    dep([(pages.left, pages.cy), (pdf.right, pages.cy)])
    dep([(pages.cx, pages.bottom), (pages.cx, repo.top)])
    dep([(routes.cx, routes.bottom), (routes.cx, 130), (repo.right - 30, 130), (repo.right - 30, repo.top)])
    dep([(repo.left, repo.cy), (live.right, repo.cy)])
    dep([(repo.right, repo.cy), (score.left, repo.cy)])
    # provided interface (pages) on top
    ball(d, 320, 14)
    d.line(320, 21, 320, nb.top, end=None)
    # Supabase between the subsystems
    sb = component(d, 230, 262, 180, 50, ["Supabase PostgreSQL"], YELLOW)
    # Next.js requires PostgREST (read) through its own connector
    bx, by = 140, 287
    ball(d, bx, by)
    d.line(bx + 7, by, sb.left, by, end=None)
    d.line(bx, nb.bottom, bx, by - 13, end=None)
    socket(d, bx, by, up=True)
    # FastAPI requires PostgREST (write) through its own connector below Supabase
    wx, wy = 320, 336
    d.line(wx, sb.bottom, wx, wy - 7, end=None)
    ball(d, wx, wy)
    socket(d, wx, wy, up=False)
    d.line(wx, wy + 13, wx, 362, end=None)
    # FastAPI subsystem
    fb = d.rect(10, 362, 620, 262, BLUE, r=0)
    d.text(320, 382, "«subsystem» FastAPI Backend", 12.5, bold=True)
    q1, q2, q3 = 398, 484, 566
    report = component(d, cols[0], q1, cw, ch, ["PDF Report Service"])
    router = component(d, cols[1], q1, cw, ch, ["REST API Router"])
    sched = component(d, cols[2], q1, cw, ch, ["Scheduler"])
    pipe = component(d, cols[0], q2, cw, ch, ["Analysis Pipeline"])
    dbs = component(d, cols[1], q2, cw, ch, ["Storage Service"])
    rssc = component(d, cols[2], q2, cw, ch, ["RSS Fetcher"])
    dim = component(d, cols[0], q3, cw, ch, ["Dimensions and Models"])
    clu = component(d, cols[1], q3, cw, ch, ["Event Grouping"])
    dep([(router.left, router.cy), (report.right, router.cy)])
    dep([(router.left + 30, router.bottom), (router.left + 30, 462), (pipe.cx, 462), (pipe.cx, pipe.top)])
    dep([(dbs.cx, router.bottom), (dbs.cx, dbs.top)])
    dep([(sched.cx, sched.bottom), (sched.cx, rssc.top)])
    dep([(sched.left + 24, sched.bottom), (sched.left + 24, 462), (dbs.right - 30, 462), (dbs.right - 30, dbs.top)])
    dep([(pipe.cx, pipe.bottom), (pipe.cx, dim.top)])
    dep([(dbs.cx, dbs.bottom), (dbs.cx, clu.top)])
    # external systems
    ext = d.box(436, 262, 194, 50, ["External News", "(RSS, Bing, Google News, GNews, GDELT)"], YELLOW, 9.5, bold_first=True, r=0)
    hf = d.box(24, 664, 180, 44, ["Hugging Face Hub"], YELLOW, 12, bold_first=True, r=0)
    rss = d.box(436, 664, 180, 44, ["Publisher RSS Feeds"], YELLOW, 12, bold_first=True, r=0)
    dep([(560, nb.bottom), (560, ext.top)])
    dep([(dim.cx, dim.bottom), (dim.cx, hf.top)])
    dep([(rssc.cx, rssc.bottom), (rssc.cx, rss.top)])
    # provided REST interface of the FastAPI subsystem
    ball(d, 320, 644)
    d.line(320, fb.bottom, 320, 637, end=None)
    d.label(334, 18, "HTTP pages, /api/*", 11, anchor="start", bg=False)
    d.label(bx - 18, by + 4, "PostgREST (read)", 11, anchor="end", bg=False)
    d.label(wx + 20, wy + 4, "PostgREST (write)", 11, anchor="start", bg=False)
    d.label(334, 660, "REST API", 11, anchor="start", bg=False)
    d.label(568, 246, "«use»", 11, anchor="start", bg=False)
    d.label(dim.cx + 8, 650, "«use»", 11, anchor="start", bg=False)
    d.label(rssc.cx + 8, 650, "«use»", 11, anchor="start", bg=False)
    d.h = 716
    save(d, "component")


# ─── 3.9 Deployment diagram ─────────────────────────────────────────────────────────────────

def node(d, x, y, w, h, title_lines, stereo="«node»", fill=GREY, dd=10):
    f, s = fill
    d.add(f"<polygon points='{x},{y} {x + dd},{y - dd} {x + w + dd},{y - dd} {x + w},{y}' fill='{f}' stroke='{INK}' stroke-width='1.2'/>")
    d.add(f"<polygon points='{x + w},{y} {x + w + dd},{y - dd} {x + w + dd},{y + h - dd} {x + w},{y + h}' fill='{f}' stroke='{INK}' stroke-width='1.2'/>")
    d.add(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{f}' stroke='{INK}' stroke-width='1.2'/>")
    d.text(x + w / 2, y + 16, stereo, 10.5, italic=True)
    for i, t in enumerate(title_lines):
        d.text(x + w / 2, y + 31 + i * 15, t, 12, bold=True)
    from diagram_kit import Box
    return Box(x, y, w, h)


def deployment():
    d = Drawing(W, 620)
    dev = node(d, 160, 20, 300, 100, ["Reader Device"], "«device»")
    d.box(180, 62, 260, 44, ["Web Browser", "(React UI, browser PDF)"], WHITE, 11.5, bold_first=True, r=0)
    nx = node(d, 10, 196, 290, 160, ["Next.js Server"])
    d.box(26, 240, 258, 100, ["«execution environment»", "Node.js 20+", "", "frontend application", "(next start)"],
          WHITE, 11.5, r=0)
    be = node(d, 330, 196, 290, 160, ["Backend Server"])
    d.box(346, 240, 258, 100, ["«execution environment»", "Python 3.10+, Uvicorn", "(optional Docker, port 7860)", "",
                               "backend application"], WHITE, 11.5, r=0)
    yb = 470
    node(d, 10, yb, 180, 110, ["News Sources"], "«external»")
    d.lines(100, yb + 75, ["live RSS, Bing News,", "Google News, GNews,", "GDELT"], 11)
    node(d, 206, yb, 194, 110, ["Supabase Cloud"], "«cloud»")
    d.box(226, yb + 48, 154, 46, ["«database»", "PostgreSQL"], WHITE, 11.5, r=0)
    node(d, 416, yb, 98, 110, ["Publisher", "RSS Servers"], "«external»")
    d.lines(465, yb + 86, ["19 feeds"], 11)
    node(d, 530, yb, 90, 110, ["Hugging", "Face Hub"], "«cloud»")
    d.lines(575, yb + 86, ["models"], 11)
    # communication paths (no arrowheads in a deployment diagram)
    d.line(220, dev.bottom, 220, nx.top - 10, end=None)
    d.line(400, dev.bottom, 400, be.top - 10, end=None, dash=True)
    d.line(80, nx.bottom, 80, yb - 10, end=None)
    d.line(260, nx.bottom, 260, yb - 10, end=None)
    d.line(360, be.bottom, 360, yb - 10, end=None)
    d.line(465, be.bottom, 465, yb - 10, end=None)
    d.line(575, be.bottom, 575, yb - 10, end=None)
    d.label(220, 158, "HTTPS")
    d.label(400, 158, "HTTPS (optional PDF)")
    d.label(80, 412, "HTTPS")
    d.label(260, 400, "HTTPS (anon key)")
    d.label(360, 436, "HTTPS (service key)")
    d.label(465, 400, "HTTP(S)")
    d.label(575, 436, "HTTPS")
    d.h = 590
    save(d, "deployment")


if __name__ == "__main__":
    for old in OUT.glob("*.svg"):
        old.unlink()
    for fn in (modules, architecture, class_diagram, use_case, sequence, activity, component_diagram, deployment):
        fn()
