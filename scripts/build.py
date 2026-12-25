#!/usr/bin/env python3
"""Собирает сайт: content/ -> готовые html в корне. Запуск: python3 scripts/build.py
Нужны пакеты: pip install markdown beautifulsoup4"""
import datetime, html, json, pathlib, re
import markdown
from bs4 import BeautifulSoup, NavigableString

ROOT = pathlib.Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "content/site.json").read_text())
MONTHS = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()
E = html.escape


def rudate(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def typo(s):
    """Неразрывные пробелы после коротких слов и тире в диапазонах."""
    s = re.sub(r"(?<=\d)-(?=\d)", "\u2060–\u2060", s) if not re.search(r"https?:|BOE-|\d{3} \d{2}|EA00", s) else s
    s = re.sub(r"(?<!\d)(\d{1,3}) (?=\d{3}(?:[ \u00a0]€))", "\\1\u00a0", s).replace(" €", "\u00a0€")
    pat = r"(?i)(^|[\s(«\u00a0])(в|и|с|к|о|у|а|на|по|за|от|до|из|не|ни|но|об|ли|же|для|без|при)\s+(?=\S)"
    for _ in range(2):
        s = re.sub(pat, lambda m: f"{m[1]}{m[2]}\u00a0", s)
    return re.sub(r"(\d)\s+(?=(дн|мес|нед|год|лет|евро|%|час|января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря))", "\\1\u00a0", s)


def load(path):
    raw = path.read_text()
    head, body = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S).groups()
    meta = dict(line.split(": ", 1) for line in head.splitlines())
    return {**meta, "slug": path.stem, "body": body.strip()}


ART = {a["slug"]: a for a in map(load, sorted((ROOT / "content/statyi").glob("*.md")))}


def terms():
    rows = [r for r in (ROOT / "content/slovar.md").read_text().splitlines() if r.startswith("| ")][1:]
    out = []
    for r in rows:
        w, es, what = [c.strip() for c in r.strip("|").split("|")]
        if set(w) <= {"-", " "}:
            continue
        out.append({"w": w, "es": es, "what": what})
    return out


TERMS = terms()
IDS = {"Кейс": "keys", "Дублин": "dublin", "Детеншен": "detenshen", "CIE": "cie", "Сита": "sita", "Ситолов": "sitolov",
       "Манифест": "manifest", "Белый лист": "belyy-list", "Красная карта": "krasnaya-karta", "NIE": "nie", "NUSS": "nuss",
       "TIE": "tie", "SIP": "sip"}
for i, t in enumerate(TERMS):
    t["id"] = IDS.get(t["w"], f"slovo-{i}")
LINKED = [("sita", r"сит(?:а|у|ы|е|ой)\b"), ("manifest", r"манифест\w*"), ("keys", r"кейс\w*"), ("nie", r"NIE\b"),
          ("belyy-list", r"бел\w+ лист\w*"), ("krasnaya-karta", r"красн\w+ карт\w*"), ("sitolov", r"ситолов\w*"),
          ("nuss", r"NUSS\b"), ("dublin", r"Дублин\w*")]

LOGO = ('<svg width="24" height="32" viewBox="0 0 24 32" aria-hidden="true"><path d="M1 1h16l6 6v24H1z" fill="#fff" stroke="#34324A" stroke-width="2"/>'
        '<path d="M17 1v6h6" fill="none" stroke="#34324A" stroke-width="2"/></svg>')


def page(out, title, body, desc="", stage=None, nav=None, cls=""):
    # страница 404 открывается с любого адреса, поэтому ей нужен полный путь
    up = S["base"] if out == "404.html" else "../" * out.count("/")
    tabs = ""
    if stage is not None:
        items = "".join(
            f'<a href="{up}etap/{s["slug"]}.html"{" aria-current=page" if s["slug"] == stage else ""}>{E(s["tab"])}</a>' for s in S["stages"])
        tabs = f'<nav class="tabs wrap" aria-label="Этапы пути">{items}</nav>'
    links = [("index.html#path", "Путь", "path"), ("voprosy.html", "Вопросы", "voprosy"), ("slovar.html", "Словарь", "slovar"),
             ("statyi/kto-pomogaet.html", "Кто поможет", "pomosch")]
    menu = "".join(f'<a href="{up}{h}"{" aria-current=page" if k == nav else ""}>{t}</a>' for h, t, k in links)
    full = S["name"] + ". " + S["tagline"] if out == "index.html" else f'{title} | {S["name"]}'
    doc = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full)}</title>
<meta name="description" content="{E(desc or S['description'])}">
{'' if S['index'] else '<meta name="robots" content="noindex, nofollow">'}
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#FBE8A6">
<meta property="og:title" content="{E(full)}">
<meta property="og:description" content="{E(desc or S['description'])}">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{up}assets/fonts/golos-text-cyrillic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/site.css">
</head>
<body class="{cls}">
<a class="skip" href="#main">К тексту</a>
<div class="top{' has-tabs' if tabs else ''}">
<header class="wrap head">
<a class="logo" href="{up}index.html">{LOGO}{E(S['name'])}</a>
<nav class="menu" aria-label="Разделы">{menu}</nav>
<a class="exit" href="{E(S['exit'])}" data-exit rel="noreferrer">Быстро закрыть</a>
</header>
{tabs}
</div>
{'' if S['index'] else '<p class="draft"><span class="wrap">Черновая версия сайта. Тексты сверены с источниками, но юрист их ещё не смотрел.</span></p>'}
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap foot-in">
<div><h2>Новости раньше всего выходят в канале</h2>
<a class="btn" href="{S['channel']}">Открыть канал в Telegram</a></div>
<div class="foot-text"><p>Это опыт сообщества и ссылки на официальные источники, а не юридическая консультация. Нашли ошибку? Напишите Миле: <a href="{S['author']}">@yumila</a></p>
<p>Кнопка «Быстро закрыть» открывает прогноз погоды. Историю браузера она не стирает, для этого откройте сайт в режиме инкогнито.</p></div>
</div></footer>
<script src="{up}assets/site.js" defer></script>
</body>
</html>
"""
    soup = BeautifulSoup(doc, "html.parser")
    for n in list(soup.body.find_all(string=True)):
        if type(n) is NavigableString and n.parent.name not in ("script", "style"):
            t = typo(str(n))
            if t != str(n):
                n.replace_with(NavigableString(t))
    p = ROOT / out
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("<!doctype html>\n" + str(soup).split("\n", 1)[1])


def art_html(a):
    m = re.match(r"\*\*Коротко\.\*\* (.*?)\n\n(.*)", a["body"], re.S)
    md = lambda t: markdown.markdown(t, extensions=["tables", "sane_lists"])
    short, rest = BeautifulSoup(md(m[1]), "html.parser"), BeautifulSoup(md(m[2]), "html.parser")
    toc, src = [], []
    for i, h in enumerate(rest.find_all("h3")):
        h.name = "h2"
        h["id"] = f"r{i + 1}"
        toc.append((h["id"], h.get_text()))
    for soup in (short, rest):
        for l in soup.find_all("a"):
            u = l["href"]
            if u.endswith(".md"):
                l["href"] = u[:-3] + ".html"
            elif u.startswith("http"):
                l["rel"] = "noreferrer"
                name = None if u in S["links"] else next((v for k, v in S["sources"].items() if k in u), None)
                if name and (name, u) not in src:
                    src.append((name, u))
                elif not name and "forms.gle" not in u and not any(k in u for k in S["links"]):
                    print("нет названия источника:", a["slug"], u)
    for t in rest.find_all("table"):
        heads = [th.get_text() for th in t.find_all("th")]
        for tr in t.tbody.find_all("tr"):
            for h, td in zip(heads, tr.find_all("td")):
                if h:
                    td["data-label"] = h
        long = max((len(td.get_text()) for td in t.find_all("td")), default=0)
        t["class"] = "cards" if len(heads) > 3 or (len(heads) == 3 and long > 45) else "plain"
    done = set()
    for n in list(rest.find_all(string=True)):
        if n.find_parent(["a", "h2", "th", "td", "strong"]):
            continue
        hit = None
        for tid, pat in LINKED:
            if tid in done:
                continue
            mm = re.search(r"(?<!\w)" + pat, str(n), re.I)
            if mm and (hit is None or mm.start() < hit[1].start()):
                hit = (tid, mm)
        if hit:
            tid, mm = hit
            done.add(tid)
            s = str(n)
            link = rest.new_tag("a", href=f"../slovar.html#{tid}", attrs={"class": "term"})
            link.string = mm[0]
            n.replace_with(NavigableString(s[:mm.start()]), link, NavigableString(s[mm.end():]))
    return str(short), str(rest), toc, src


def row(slug, up, prefix=""):
    if slug == "slovar":
        return f'<li><a class="row" href="{up}slovar.html"><b>Слова, без которых не понять чат</b><span>Сита, манифест, белый лист и ещё два десятка слов</span></a></li>'
    a = ART[slug]
    return (f'<li><a class="row" href="{up}statyi/{slug}.html"><b>{E(a["title"])}</b><span>{E(a["about"])}</span>'
            f'<small>Проверено {rudate(a["checked"])}</small></a></li>')


def build():
    st = {s["slug"]: s for s in S["stages"]}
    # главная
    stages = "".join(f'<li><a class="pick" href="etap/{s["slug"]}.html"><i aria-hidden="true"></i><span><b>{E(s["title"])}</b><span>{E(s["about"])}</span></span></a></li>' for s in S["stages"])
    ch = "".join(f'<li><p class="date">{c["date"]}</p><h3>{E(c["title"])}</h3><p>{E(c["text"])}</p><a href="statyi/{c["to"]}.html">{E(c["link"])}</a></li>' for c in S["changes"])
    faq = lambda items, up="": "".join(
        f'<details data-find="{E((f["q"] + " " + f["a"] + " " + f["words"]).lower())}"><summary><span>{E(f["q"])}</span><i class="plus" aria-hidden="true"></i></summary><p>{E(f["a"])} <a href="{up}statyi/{f["to"]}.html">Читать подробнее</a></p></details>' for f in items)
    words = "".join(f'<div><dt><a href="slovar.html#{t["id"]}">{E(t["w"])}</a></dt><dd>{E(t["what"])}</dd></div>' for t in TERMS if t["w"] in ("Сита", "Манифест", "Белый лист", "Красная карта", "Кейс", "NIE"))
    page("index.html", S["name"], f"""
<div class="hero"><div class="wrap hero-in" id="path">
<div class="hero-text"><h1>Убежище в Испании, шаг за шагом</h1>
<p class="big">Гайд для русскоязычных ЛГБТК+ людей. Выберите, где вы сейчас, и увидите только то, что нужно на этом этапе.</p>
<p>Собирает Мила Юма вместе с участниками чата. Всё бесплатно, на каждой статье стоит дата проверки.</p></div>
<div class="sheet"><h2>Где вы сейчас?</h2><ul class="picks">{stages}</ul></div>
</div></div>
<section class="wrap sec"><h2 class="h">Правила изменились</h2><p class="lead">Если вам советуют по опыту прошлых лет, сначала сверьтесь с этими датами.</p><ul class="changes">{ch}</ul></section>
<section class="pale"><div class="wrap sec split"><div><h2 class="h">О чём спрашивают в чате</h2><p>Мы разобрали 8 918 вопросов за четыре с половиной года. Эти повторяются чаще других.</p><p><a href="voprosy.html">Все вопросы и поиск</a></p></div><div class="faq">{faq([f for f in S["faq"] if f.get("home")])}</div></div></section>
<section class="pink"><div class="wrap sec"><h2 class="h">Слова, без которых не понять чат</h2><dl class="words">{words}</dl><p><a href="slovar.html">Весь словарь</a></p></div></section>
""", nav="path")
    # этапы
    for s in S["stages"]:
        steps = ""
        if s.get("steps"):
            li = ""
            for n, x in enumerate(s["steps"], 1):
                a = ART.get(x.get("article"))
                about = a["about"] if a else x["about"]
                inner = f'<em>{n}</em><span><b>{E(x["title"])}</b><span>{E(about)}</span><small>{"Проверено " + rudate(a["checked"]) if a else "Статья в работе. Пока читайте в гайде Notion"}</small></span>'
                li += f'<li><a class="step" href="{"../statyi/" + a["slug"] + ".html" if a else S["guide"]}">{inner}</a></li>'
            steps = f'<ol class="steps">{li}</ol><h2 class="h small">Ещё по теме</h2>'
        lst = "".join(row(x, "../") for x in s["list"])
        groups = "".join(f'<h2 class="h small">{E(g["title"])}</h2><ul class="rows">{"".join(row(x, "../") for x in g["list"])}</ul>' for g in s.get("groups", []))
        lst = f'<ul class="rows">{lst}</ul>' if lst else ""
        aside = ""
        if s.get("bag"):
            bag = "".join(f'<label><input type="checkbox"><span>{E(b)}</span></label>' for b in S["bag"])
            aside = f'<aside class="note bag"><h2>Взять на интервью</h2><p data-count>Отмечайте, что уже собрали. Сайт ничего не запоминает.</p>{bag}</aside>'
        elif s["soon"]:
            aside = f'<aside class="note"><h2>Статьи в работе</h2><ul>{"".join(f"<li>{E(x)}</li>" for x in s["soon"])}</ul><p>Пока эти темы есть <a href="{S["guide"]}">в гайде Notion</a>. Смотрите там на даты: часть страниц старая.</p></aside>'
        page(f'etap/{s["slug"]}.html', s["title"], f'<div class="wrap sec stage"><h1>{E(s["title"])}</h1><p class="big">{E(s["intro"])}</p><div class="cols"><div{' class="groups"' if groups else ''}>{steps}{lst}{groups}</div>{aside}</div></div>', desc=s["about"], stage=s["slug"])
    # статьи
    for a in ART.values():
        short, body, toc, src = art_html(a)
        s = st[a["stage"]]
        group = next((g["list"] for g in s.get("groups", []) if a["slug"] in g["list"]), [])
        more = [x for x in ([y["article"] for y in s.get("steps", []) if y.get("article")] + s["list"] + group) if x != a["slug"]][:3]
        tocs = f'<nav class="toc" aria-label="На этой странице"><h2>На этой странице</h2>{"".join(f"<a href=#{i}>{E(t)}</a>" for i, t in toc)}</nav>' if len(toc) > 2 else ""
        srcs = "".join(f'<li><a rel="noreferrer" href="{E(u)}">{E(n)}</a></li>' for n, u in dict((n, (n, u)) for n, u in src).values())
        lawyer = "Черновик. Сверено с источниками, юрист ещё не смотрел" if a["lawyer"] == "нет" else f'Проверил юрист: {E(a["lawyer"])}'
        page(f'statyi/{a["slug"]}.html', a["title"], f"""<article class="wrap art">
<div class="art-head"><h1>{E(a['title'])}</h1><div class="stamp"><b>{rudate(a['checked'])}</b><span>{lawyer}</span></div></div>
<div class="short"><h2>Коротко</h2>{short}</div>
<div class="art-cols"><div class="text">{body}
<section class="src"><h2>Источники</h2><ul>{srcs}</ul><p>Что-то уже не так? <a href="{S['author']}">Напишите Миле</a>, и статью поправят.</p></section></div>{tocs}</div>
<section class="more"><h2 class="h small">Читайте дальше</h2><ul class="rows">{''.join(row(x, '../') for x in more)}</ul></section>
</article>""", desc=a["about"], stage=a["stage"], nav="pomosch" if a["slug"] == "kto-pomogaet" else None)
    # вопросы
    arts = "".join(row(a["slug"], "").replace("<li>", f'<li data-find="{E((a["title"] + " " + a["about"]).lower())}">', 1) for a in sorted(ART.values(), key=lambda x: int(x["order"])))
    page("voprosy.html", "Вопросы", f"""<div class="wrap sec"><h1>Вопросы из чата</h1>
<p class="big">Короткий ответ и ссылка на статью. Слова можно писать так, как говорят в чате.</p>
<label class="find"><span>Найти</span><input type="search" data-search placeholder="Например: сита, прописка, дублин" autocomplete="off"></label>
<p class="none" data-none hidden>Ничего не нашлось. Попробуйте другое слово или спросите в <a href="{S['channel']}">чате канала</a>.</p>
<div class="faq wide">{faq(S['faq'])}</div>
<h2 class="h small">Все статьи</h2><ul class="rows">{arts}</ul></div>""", nav="voprosy")
    # словарь
    dl = "".join(f'<div id="{t["id"]}"><dt>{E(t["w"])}<span lang="es">{E(t["es"])}</span></dt><dd>{E(t["what"])}</dd></div>' for t in TERMS)
    page("slovar.html", "Словарь чата", f'<div class="wrap sec"><h1>Словарь чата</h1><p class="big">Слова идут в том порядке, в каком встретятся в пути. Рядом испанский вариант: его поймут в полиции и у соцработника.</p><dl class="gloss">{dl}</dl></div>', nav="slovar")
    page("404.html", "Страница не найдена", '<div class="wrap sec"><h1>Такой страницы нет</h1><p class="big">Возможно, адрес изменился. Начните с <a href="' + S["base"] + 'index.html">главной</a> или найдите тему в <a href="' + S["base"] + 'voprosy.html">вопросах</a>.</p></div>')
    print(f"Готово: {len(ART)} статей, {len(S['stages'])} этапов, {len(TERMS)} слов")


build()
