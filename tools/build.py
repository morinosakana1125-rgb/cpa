#!/usr/bin/env python3
"""
会計士を目指す人 — サイト生成スクリプト

使い方:  python3 tools/build.py
  content/articles/*.html（先頭にメタ情報コメント付きの本文）から、
  トップ・カテゴリ・記事ページ・sitemap.xml・robots.txt を生成します。
"""
import html
import json
import pathlib
import re
import hashlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content" / "articles"
SITE_NAME = "会計士を目指す魚"
TAGLINE = "公認会計士の勉強方法と就活情報"
SITE_URL = "https://morinosakana1125-rgb.github.io/cpa/"

CATS = {
    "study":  {"label": "勉強方法",       "page": "study.html"},
    "exam":   {"label": "試験情報",       "page": "exam.html"},
    "career": {"label": "就活・キャリア", "page": "career.html"},
}
STAGES = {
    "before": {"label": "目指す前に", "h2": "公認会計士を目指す前に読んでほしい記事"},
    "until":  {"label": "合格まで",   "h2": "公認会計士試験の合格までに読んでほしい記事"},
    "after":  {"label": "合格後",     "h2": "公認会計士試験の合格後に読んでほしい記事"},
}

# 勉強方法の記事枠。content/articles/<slug>.html があれば記事、なければ「準備中」。
STUDY_PLAN = [
    {"group": "総論", "id": "sogo", "stage": "before", "items": [
        ("study-overview", "公認会計士試験の勉強方法【総論】", "勉強方法<br>総論"),
        ("study-compact-summary", "CPA生向け｜コンパクトサマリー（コンサマ）の作り込み方と使い方", "コンサマの<br>使い方"),
    ]},
    {"group": "短答式試験", "id": "tanto", "stage": "until", "items": [
        ("study-tanto-zaimu", "短答式試験｜財務会計論【計算】の勉強方法", "短答式<br>財務計算"),
        ("study-tanto-zaimu-riron", "短答式試験｜財務会計論【理論】の勉強方法", "短答式<br>財務理論"),
        ("study-tanto-kanri", "短答式試験｜管理会計論の勉強方法", "短答式<br>管理会計論"),
        ("study-tanto-kansa", "短答式試験｜監査論の勉強方法", "短答式<br>監査論"),
        ("study-tanto-kigyo", "短答式試験｜企業法の勉強方法", "短答式<br>企業法"),
    ]},
    {"group": "論文式試験", "id": "ronbun", "stage": "until", "items": [
        ("study-ronbun-zaimu", "論文式試験｜財務会計論【計算】の勉強方法", "論文式<br>財務計算"),
        ("study-ronbun-kaikei", "論文式試験｜会計学【管理会計論・財務理論】の勉強方法", "論文式<br>会計学"),
        ("study-ronbun-kansa", "論文式試験｜監査論の勉強方法", "論文式<br>監査論"),
        ("study-ronbun-kigyo", "論文式試験｜企業法の勉強方法", "論文式<br>企業法"),
        ("study-ronbun-sozei", "論文式試験｜租税法【計算】の勉強方法", "論文式<br>租税法計算"),
        ("study-ronbun-sozei-riron", "論文式試験｜租税法【理論】の勉強方法", "論文式<br>租税法理論"),
        ("study-ronbun-sentaku", "論文式試験｜経営学の勉強方法", "論文式<br>経営学"),
    ]},
    {"group": "補習所考査", "id": "hoshu", "stage": "after", "items": [
        ("study-hoshu-overview", "補習所考査の勉強方法", "補習所考査"),
    ]},
]

CSS_VER = hashlib.md5((ROOT / "assets" / "style.css").read_bytes()).hexdigest()[:8]

PROFILE = {
    "name": "森の魚",
    "role": "会計士を目指す人",
    "icon": ('<svg viewBox="0 0 100 60" role="img" aria-label="魚のアイコン">'
             '<path fill="#fff" d="M8 30 C 20 8, 52 4, 70 26 L 94 8 L 88 30 L 94 52 L 70 34 C 52 56, 20 52, 8 30 Z"/>'
             '<circle cx="24" cy="26" r="3.2" fill="#111"/></svg>'),
    "summary": "大学1年春にCPA会計学院で学習開始。2024年12月に短答式試験、2025年8月に論文式試験に合格。",
    "career": [
        ("大学1年 春", "CPA会計学院で勉強をスタート"),
        ("2024年12月", "短答式試験に合格"),
        ("2025年8月", "論文式試験に合格"),
        ("現在", "早稲田大学4年生"),
        ("2027年春", "BIG4のFASに入社予定"),
    ],
}

NAV = [("index.html", "ホーム"), ("profile.html", "プロフィール"), ("study.html", "勉強方法"), ("exam.html", "試験情報"),
       ("career.html", "就活・キャリア"), ("about.html", "サイト情報")]


def esc(s):
    return html.escape(s, quote=True)


def load_articles():
    arts = []
    for p in sorted(CONTENT.glob("*.html")):
        text = p.read_text(encoding="utf-8")
        m = re.match(r"\s*<!--(.*?)-->\s*", text, re.S)
        if not m:
            raise SystemExit(f"メタ情報がありません: {p.name}")
        meta = {}
        for line in m.group(1).strip().splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
        meta["slug"] = p.stem
        meta["body"] = text[m.end():]
        meta.setdefault("thumb", meta["title"])
        arts.append(meta)
    arts.sort(key=lambda a: a["date"], reverse=True)
    return arts


def head(title, desc, base, canonical, extra=""):
    og_type = "article" if canonical.startswith("articles/") else "website"
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{SITE_URL}{canonical}">
  <meta property="og:site_name" content="{SITE_NAME}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{SITE_URL}{canonical}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:locale" content="ja_JP">
  <link rel="stylesheet" href="{base}assets/style.css?v={CSS_VER}">
{extra}</head>
<body>
'''


def header(current, base, is_top=False):
    links = "\n".join(
        f'      <li><a href="{base}{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a></li>'
        for h, t in NAV)
    tag = "h1" if is_top else "p"
    return f'''  <header class="site-header">
    <div class="wrap header-inner">
      <div>
        <{tag} class="site-title"><a href="{base}index.html">{SITE_NAME}</a></{tag}>
        <p class="site-desc">{TAGLINE}</p>
      </div>
      <button class="hamburger" type="button" aria-label="メニュー" aria-expanded="false" aria-controls="global-nav">
        <span></span><span></span><span></span>
      </button>
    </div>
    <nav class="global-nav" id="global-nav">
      <ul>
{links}
      </ul>
    </nav>
  </header>
'''


def sidebar(arts, base):
    by_slug = {a["slug"]: a for a in arts}
    picks = "\n".join(f'        <li><a href="{base}articles/{a["slug"]}.html">{esc(a["title"])}</a></li>'
                      for a in sorted(arts, key=lambda a: int(a.get("rank", 99)))[:10])
    cats = []
    for k, c in CATS.items():
        n = sum(1 for a in arts if a["category"] == k)
        cats.append(f'        <li><a href="{base}{c["page"]}">{c["label"]}<span class="count">({n})</span></a></li>')
        if k == "study":
            for g in STUDY_PLAN:
                gn = sum(1 for s, _, _ in g["items"] if s in by_slug)
                cats.append(f'        <li class="sub-list"><a href="{base}study.html#{g["id"]}">{g["group"]}<span class="count">({gn})</span></a></li>')
    return f'''    <aside class="side-col">
      <div class="widget profile-widget">
        <p class="widget-title">プロフィール</p>
        <div class="widget-body">
          <div class="avatar">{PROFILE["icon"]}</div>
          <p class="pw-name">{PROFILE["name"]}</p>
          <p class="pw-role">{PROFILE["role"]}</p>
          <p class="pw-text">{PROFILE["summary"]}</p>
          <a class="pw-more" href="{base}profile.html">プロフィールを詳しく見る</a>
        </div>
      </div>
      <div class="widget">
        <p class="widget-title">おすすめ記事</p>
        <ol>
{picks}
        </ol>
      </div>
      <div class="widget">
        <p class="widget-title">記事をカテゴリーで探す</p>
        <ul>
{chr(10).join(cats)}
        </ul>
      </div>
      <div class="widget">
        <p class="widget-title">公式情報</p>
        <ul>
          <li><a href="https://www.fsa.go.jp/cpaaob/kouninkaikeishi-shiken/index.html" target="_blank" rel="noopener">公認会計士・監査審査会</a></li>
          <li><a href="https://jicpa.or.jp/" target="_blank" rel="noopener">日本公認会計士協会</a></li>
        </ul>
      </div>
    </aside>
'''


def footer(base):
    return f'''  <footer class="site-footer">
    <div class="wrap">
      <ul>
        <li><a href="{base}about.html">サイト情報</a></li>
        <li><a href="{base}about.html#policy">編集方針</a></li>
        <li><a href="{base}about.html#disclaimer">免責事項</a></li>
      </ul>
    </div>
    <div class="copy">© 2026 {SITE_NAME}</div>
  </footer>
  <script>
    (function () {{
      var b = document.querySelector(".hamburger"), n = document.getElementById("global-nav");
      b.addEventListener("click", function () {{
        var o = n.classList.toggle("open");
        b.classList.toggle("open", o);
        b.setAttribute("aria-expanded", o ? "true" : "false");
      }});
    }})();
  </script>
</body>
</html>
'''


def post_item(a, base):
    return (f'        <li><a href="{base}articles/{a["slug"]}.html">'
            f'<span class="post-thumb">{a["thumb"]}</span>'
            f'<span class="post-text"><span class="post-title">{esc(a["title"])}</span>'
            f'<span class="post-date">{a.get("updated", a["date"]).replace("-", ".")}</span></span></a></li>')


def soon_item(title, thumb):
    return (f'        <li><div class="soon"><span class="post-thumb">{thumb}</span>'
            f'<span class="post-text"><span class="post-title">{esc(title)}</span>'
            f'<span class="post-date">準備中</span></span></div></li>')


def post_list(items):
    return '      <ul class="post-list">\n' + "\n".join(items) + "\n      </ul>\n"


def page(fn, title, desc, current, base, main_html, arts, extra="", is_top=False, canonical=None):
    out = head(title, desc, base, fn if canonical is None else canonical, extra)
    out += header(current, base, is_top)
    out += f'  <div class="layout">\n    <main class="main-col">\n{main_html}    </main>\n'
    out += sidebar(arts, base) + "  </div>\n" + footer(base)
    path = ROOT / fn
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(out, encoding="utf-8")


def build():
    arts = load_articles()
    by_slug = {a["slug"]: a for a in arts}

    # ---------- top ----------
    stage_items = {k: [] for k in STAGES}
    for a in sorted(arts, key=lambda a: a["date"]):
        stage_items[a.get("stage", "before")].append(post_item(a, ""))
    for g in STUDY_PLAN:
        for s, t, th in g["items"]:
            if s not in by_slug:
                stage_items[g["stage"]].append(soon_item(t, th))

    cat_boxes = "\n".join(f'        <a class="link-box" href="{c["page"]}">{c["label"]}</a>' for c in CATS.values())
    stage_secs = "".join(f'      <h2 id="{k}">{v["h2"]}</h2>\n' + post_list(stage_items[k]) for k, v in STAGES.items())

    main = f'''      <div class="banner">
        <p class="name">{SITE_NAME}</p>
        <p class="sub">{TAGLINE}</p>
      </div>
      <p>「{SITE_NAME}」では、<strong>公認会計士試験の勉強方法、試験の仕組みと日程、合格後の就職活動</strong>についてまとめています。</p>
      <p>これから会計士を目指す人も、いま勉強している人も、合格して就活を控えている人も、ぜひ参考にしてください。</p>
      <div class="toc">
        <div class="toc-title">目次（見たい項目へ）</div>
        <ol>
          <li><a href="#find">「{SITE_NAME}」で見つかる会計士情報</a></li>
          <li><a href="#before">{STAGES["before"]["h2"]}</a></li>
          <li><a href="#until">{STAGES["until"]["h2"]}</a></li>
          <li><a href="#after">{STAGES["after"]["h2"]}</a></li>
          <li><a href="#schedule">令和9年公認会計士試験のスケジュール</a></li>
        </ol>
      </div>

      <h2 id="find">「{SITE_NAME}」で見つかる会計士情報</h2>
      <div class="link-grid">
{cat_boxes}
      </div>

{stage_secs}
      <h2 id="schedule">令和9年公認会計士試験のスケジュール</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>試験</th><th>出願期間</th><th>試験日</th><th>合格発表</th></tr></thead>
          <tbody>
            <tr><th>第Ⅰ回短答式</th><td>終了</td><td>2026年12月13日（日）</td><td>2027年1月22日（金）予定</td></tr>
            <tr><th>第Ⅱ回短答式</th><td>2027年2月1日〜2月24日</td><td>2027年5月23日（日）</td><td>2027年6月18日（金）予定</td></tr>
            <tr><th>論文式</th><td>短答式の出願時</td><td>2027年8月20日〜22日</td><td>2027年11月19日（金）予定</td></tr>
          </tbody>
        </table>
      </div>
      <p>最新情報は<a href="https://www.fsa.go.jp/cpaaob/kouninkaikeishi-shiken/information.html" target="_blank" rel="noopener">公認会計士・監査審査会</a>で確認しましょう。</p>
'''
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME,
                     "url": SITE_URL, "description": TAGLINE, "inLanguage": "ja"}, ensure_ascii=False)
    page("index.html", f"{SITE_NAME}｜{TAGLINE}",
         "公認会計士を目指す人のための情報サイト。勉強方法、試験の仕組みと日程、合格後の就活スケジュールをまとめています。",
         "index.html", "", main, arts, f'  <script type="application/ld+json">{ld}</script>\n', is_top=True, canonical="")

    # ---------- category pages ----------
    for key, c in CATS.items():
        main = f'      <div class="breadcrumb"><a href="index.html">ホーム</a> ＞ {c["label"]}</div>\n      <h1>{c["label"]}</h1>\n'
        if key == "study":
            planned = set()
            for g in STUDY_PLAN:
                items = []
                for s, t, th in g["items"]:
                    planned.add(s)
                    items.append(post_item(by_slug[s], "") if s in by_slug else soon_item(t, th))
                main += f'      <h2 id="{g["id"]}">{g["group"]}</h2>\n' + post_list(items)
            others = [a for a in arts if a["category"] == "study" and a["slug"] not in planned]
            if others:
                main += '      <h2>その他</h2>\n' + post_list([post_item(a, "") for a in others])
        else:
            items = [post_item(a, "") for a in arts if a["category"] == key]
            main += post_list(items) if items else "      <p>準備中です。</p>\n"
        page(c["page"], f'{c["label"]}｜{SITE_NAME}', f'{c["label"]}に関する記事の一覧。', c["page"], "", main, arts)

    # ---------- articles ----------
    base = "../"
    for a in arts:
        c = a["category"]
        updated = a.get("updated", a["date"])
        ld = json.dumps({
            "@context": "https://schema.org", "@type": "Article", "headline": a["title"],
            "description": a["summary"], "datePublished": a["date"], "dateModified": updated,
            "inLanguage": "ja", "mainEntityOfPage": f'{SITE_URL}articles/{a["slug"]}.html',
            "author": {"@type": "Person", "name": PROFILE["name"], "url": SITE_URL + "profile.html"},
            "publisher": {"@type": "Organization", "name": SITE_NAME, "url": SITE_URL},
        }, ensure_ascii=False)
        crumb = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ホーム", "item": SITE_URL},
            {"@type": "ListItem", "position": 2, "name": CATS[c]["label"], "item": SITE_URL + CATS[c]["page"]},
            {"@type": "ListItem", "position": 3, "name": a["title"]}]}, ensure_ascii=False)
        related = [post_item(r, base) for r in arts if r["slug"] != a["slug"]][:5]
        main = (f'      <div class="breadcrumb"><a href="{base}index.html">ホーム</a> ＞ '
                f'<a href="{base}{CATS[c]["page"]}">{CATS[c]["label"]}</a> ＞ {esc(a["title"])}</div>\n'
                f'      <h1>{esc(a["title"])}</h1>\n'
                f'      <div class="meta"><span class="cat-label">{CATS[c]["label"]}</span>更新日：{updated.replace("-", ".")}</div>\n'
                f'{a["body"].rstrip()}\n')
        if related:
            main += '      <h2>関連記事</h2>\n' + post_list(related)
        page(f'articles/{a["slug"]}.html', f'{a["title"]}｜{SITE_NAME}', a["summary"], CATS[c]["page"], base, main, arts,
             f'  <script type="application/ld+json">{ld}</script>\n  <script type="application/ld+json">{crumb}</script>\n')

    # ---------- about ----------
    main = f'''      <div class="breadcrumb"><a href="index.html">ホーム</a> ＞ サイト情報</div>
      <h1>「{SITE_NAME}」サイト情報</h1>
      <p>「{SITE_NAME}」は、公認会計士を目指す人に向けて、勉強方法・試験情報・就職活動の情報をまとめるサイトです。</p>
      <h2 id="policy">編集方針</h2>
      <ul>
        <li>試験日程や制度は、公認会計士・監査審査会や日本公認会計士協会などの公表資料をもとに書いています。</li>
        <li>記事の最後に、参考にした資料を載せています。</li>
        <li>制度や日程が変わったときは、記事を見直して更新日を書き換えます。</li>
      </ul>
      <h2 id="disclaimer">免責事項</h2>
      <ul>
        <li>内容には注意していますが、正確性・最新性を保証するものではありません。</li>
        <li>出願などの前には、必ず公式サイトで最新情報を確認してください。</li>
      </ul>
'''
    page("about.html", f"サイト情報｜{SITE_NAME}", f"{SITE_NAME}の編集方針・免責事項。", "about.html", "", main, arts)

    # ---------- profile ----------
    tl = "\n".join(f'        <li><span class="when">{w}</span>{t}</li>' for w, t in PROFILE["career"])
    main = f'''      <div class="breadcrumb"><a href="index.html">ホーム</a> ＞ プロフィール</div>
      <h1>{PROFILE["name"]}のプロフィール</h1>
      <div class="profile-head">
        <div class="avatar avatar-lg">{PROFILE["icon"]}</div>
        <div>
          <p class="pw-name">{PROFILE["name"]}</p>
          <p class="pw-role">{PROFILE["role"]}／「{SITE_NAME}」管理人</p>
        </div>
      </div>
      <div class="toc">
        <div class="toc-title">目次（見たい項目へ）</div>
        <ol>
          <li><a href="#intro">はじめに</a></li>
          <li><a href="#career">{PROFILE["name"]}の経歴</a></li>
          <li><a href="#site">「{SITE_NAME}」について</a></li>
        </ol>
      </div>
      <h2 id="intro">はじめに</h2>
      <p>はじめまして。「{SITE_NAME}」を運営している<strong>{PROFILE["name"]}</strong>です。</p>
      <p>早稲田大学の4年生です。大学1年の春にCPA会計学院で勉強を始め、<strong>2024年12月に短答式試験、2025年8月に論文式試験に合格</strong>しました。2027年春からは、BIG4のFASで働く予定です。</p>
      <h2 id="career">{PROFILE["name"]}の経歴</h2>
      <ul class="timeline">
{tl}
      </ul>
      <h2 id="site">「{SITE_NAME}」について</h2>
      <p>このサイトでは、公認会計士試験の勉強方法、試験の仕組みと日程、合格後の就職活動についてまとめています。</p>
      <p>勉強方法は、短答式試験・論文式試験・補習所考査に分けて、科目ごとに書いていく予定です。</p>
      <ul>
        <li><a href="study.html">勉強方法の記事を見る</a></li>
        <li><a href="exam.html">試験情報の記事を見る</a></li>
        <li><a href="career.html">就活・キャリアの記事を見る</a></li>
      </ul>
'''
    person = json.dumps({"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": {
        "@type": "Person", "name": PROFILE["name"], "jobTitle": PROFILE["role"], "description": PROFILE["summary"],
        "url": SITE_URL + "profile.html"}}, ensure_ascii=False)
    page("profile.html", f'{PROFILE["name"]}のプロフィール｜{SITE_NAME}', PROFILE["summary"], "profile.html", "", main, arts,
         f'  <script type="application/ld+json">{person}</script>\n')

    # ---------- sitemap / robots ----------
    urls = [("", None)] + [(c["page"], None) for c in CATS.values()] + [("about.html", None), ("profile.html", None)] + \
           [(f'articles/{a["slug"]}.html', a.get("updated", a["date"])) for a in arts]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{SITE_URL}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>" for u, d in urls]
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8")
    print(f"built: {len(arts)} articles")


if __name__ == "__main__":
    build()
