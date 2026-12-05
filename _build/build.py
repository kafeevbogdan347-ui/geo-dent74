# -*- coding: utf-8 -*-
"""Собирает статический сайт из data.py.  Запуск:  python3 _build/build.py"""
import json, os, re, html
from data import CLINIC, DEPTS, DOCS, DOCTORS, DOC_CATS, SERVICES, GALLERY

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
DEP = {d["id"]: d for d in DEPTS}
DOC = {d["id"]: d for d in DOCTORS}
YEARS = 2026 - CLINIC["since"]


def tel(p):
    return "tel:+" + re.sub(r"\D", "", p)


def rub(v):
    if isinstance(v, int):
        return f"{v:,}".replace(",", " ") + " ₽"
    return v + " ₽"


def initials(n):
    p = n.split()
    return (p[0][0] + p[1][0]) if len(p) > 1 else p[0][0]


LOGO_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>'


def head(title, desc, canonical):
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#0a4a50">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="img/clinic/0P1A9534.jpg">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='9' fill='%230f6b72'/%3E%3Cpath d='M16 8v16M8 16h16' stroke='white' stroke-width='3' stroke-linecap='round'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Unbounded:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
<script type="application/ld+json">{json.dumps({
        "@context": "https://schema.org", "@type": "MedicalClinic", "name": CLINIC["name"] + " (" + CLINIC["org"] + ")",
        "address": {"@type": "PostalAddress", "streetAddress": "ул. Ленина, 29", "addressLocality": "с. Аргаяш", "addressRegion": "Челябинская область", "addressCountry": "RU"},
        "telephone": DEPTS[0]["phone"], "email": CLINIC["email"], "foundingDate": str(CLINIC["since"]),
        "medicalSpecialty": ["Dentistry", "Gynecologic", "Cardiovascular", "Gastroenterologic", "Endocrine", "Neurologic"]}, ensure_ascii=False)}</script>
</head>
<body>"""


NAV = [("index.html#uslugi", "Услуги"), ("index.html#ceny", "Цены"), ("index.html#vrachi", "Врачи"),
       ("index.html#o-klinike", "О клинике"), ("index.html#kontakty", "Контакты")]


def header(active=""):
    links = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)
    dl = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    svc = "".join(f'<a href="{s["slug"]}.html">— {s["title"]}</a>' for s in SERVICES)
    return f"""
<div class="topbar"><div class="wrap">
  <div class="tb-l"><span>📍 {CLINIC['address']}</span><span class="tb-r">✉️ <a href="mailto:{CLINIC['email']}">{CLINIC['email']}</a></span></div>
  <div class="tb-r"><a href="{CLINIC['max']}" target="_blank" rel="noopener">Написать в MAX</a></div>
</div></div>
<header class="site"><div class="wrap nav">
  <a class="logo" href="index.html" aria-label="На главную"><span class="logo-mark">{LOGO_SVG}</span><span><b>Здоровье</b><small>Гео-Дент · с. Аргаяш</small></span></a>
  <nav aria-label="Основное меню"><ul class="menu">{links}</ul></nav>
  <div class="nav-r">
    <a class="nav-tel" href="{tel(DEPTS[0]['phone'])}">{DEPTS[0]['phone']}<small>стоматология</small></a>
    <a class="btn btn-p btn-sm" href="index.html#zapis">Записаться</a>
    <button class="burger" aria-label="Меню" aria-expanded="false"><span></span></button>
  </div>
</div>
<nav class="drawer" aria-label="Мобильное меню">{dl}{svc}<a href="index.html#zapis">Записаться на приём</a></nav>
</header>"""


def footer():
    svc = "".join(f'<li><a href="{s["slug"]}.html">{s["title"]}</a></li>' for s in SERVICES)
    deps = "".join(f'<li>{E(d.get("short", d["name"]))}: <a href="{tel(d["phone"])}">{d["phone"]}</a></li>' for d in DEPTS)
    docs = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{E(t)}</a></li>' for t, u in DOCS)
    return f"""
<footer class="site"><div class="wrap">
  <div class="fgrid">
    <div>
      <a class="logo" href="index.html"><span class="logo-mark">{LOGO_SVG}</span><span><b>Здоровье</b><small style="color:#8aa">Гео-Дент · с. Аргаяш</small></span></a>
      <p style="margin-top:16px">{CLINIC['org']}, медицинский центр «Здоровье». Оказываем платные медицинские услуги с {CLINIC['since']} года.</p>
      <p style="margin-top:12px">📍 {CLINIC['address']}<br>✉️ <a href="mailto:{CLINIC['email']}">{CLINIC['email']}</a></p>
    </div>
    <div><h4>Услуги</h4><ul>{svc}</ul></div>
    <div><h4>Телефоны</h4><ul>{deps}</ul></div>
    <div><h4>Документы</h4><ul>{docs}</ul></div>
  </div>
  <p class="warn">Имеются противопоказания. Необходима консультация специалиста</p>
  <div class="legal"><span>© {CLINIC['org']}, МЦ «Здоровье», с. Аргаяш, {CLINIC['since']}–2026</span><span>Цены носят информационный характер и не являются публичной офертой</span></div>
</div></footer>
<div class="mbar"><a class="btn btn-t" href="{tel(DEPTS[0]['phone'])}">📞 Позвонить</a><a class="btn btn-p" href="index.html#zapis">Записаться</a></div>
<div class="modal" id="docModal" role="dialog" aria-modal="true" aria-label="Карточка врача"><div class="mbox"><button class="close" aria-label="Закрыть">✕</button><div class="ph"></div><div class="bd"></div></div></div>
<div class="modal lb" id="lightbox" role="dialog" aria-modal="true" aria-label="Фото"><button class="close" aria-label="Закрыть">✕</button><button class="lbn prev" aria-label="Предыдущее">‹</button><img alt=""><button class="lbn next" aria-label="Следующее">›</button></div>
<script src="assets/data.js"></script>
<script src="assets/app.js"></script>
</body></html>"""


def doc_card(d):
    ph = (f'<img src="img/doctors/{d["photo"]}" alt="{E(d["name"])}" loading="lazy">' if d["photo"]
          else f'<span class="ini">{initials(d["name"])}</span>')
    exp = f'<span class="exp">Стаж {d["exp"]}</span>' if d["exp"] else ""
    return f"""<button class="doc" data-doc="{d['id']}" data-cat="{d['cat']}"><div class="ph">{ph}{exp}</div>
<div class="bd"><b>{E(d['name'])}</b><span>{E(d['role'])}</span><div class="lnk">Образование и график →</div></div></button>"""


def price_rows(groups):
    out = []
    for g, rows in groups:
        out.append(f'<div class="pgroup">{E(g)}</div>')
        for n, v in rows:
            out.append(f'<div class="prow"><span>{E(n)}</span><b>{rub(v)}</b></div>')
    return "".join(out)


def min_price(s):
    if s.get("from"):
        return s["from"]
    vals = [v for _, rows in s["prices"] for _, v in rows if isinstance(v, int) and v >= 300]
    return min(vals) if vals else None


# ---------------- index ----------------
def build_index():
    quick = "".join(f"""<div class="q"><span class="status" data-dept="{d['id']}">—</span><h3>{E(d['name'])}</h3>
<a class="ph" href="{tel(d['phone'])}">{d['phone']}</a><span class="hrs">{E(d['hours_text'])}</span></div>""" for d in DEPTS)

    cards = []
    for i, s in enumerate(SERVICES):
        mp = min_price(s)
        frm = f'<span class="from">от {rub(mp)}</span>' if mp else ""
        if i == 0:
            cards.append(f"""<a class="svc feature" href="{s['slug']}.html"><div class="ph"><img src="{s['card']}" alt="Стоматологический кабинет" loading="lazy"></div>
<div class="bd"><span class="eyebrow" style="color:#ffc7a8">Главное направление</span><h3 style="font-size:26px">{s['title']}</h3><p>{E(s['short'])}</p>
<ul><li>Лечение кариеса и пульпита</li><li>Удаление зубов</li><li>Протезирование и коронки</li><li>Профессиональная гигиена</li></ul>
<span class="from">Осмотр зубного врача — 100 ₽</span><span class="more" style="color:#fff">Подробнее и цены →</span></div></a>""")
        elif i == len(SERVICES) - 1:
            cards.append(f"""<a class="svc wide" href="{s['slug']}.html"><div class="ph"><img src="{s['card']}" alt="{E(s['title'])}" loading="lazy"></div>
<div class="bd"><h3 style="font-size:24px">{s['title']}</h3><p>{E(s['short'])}</p><span class="more">Расписание специалистов →</span></div></a>""")
        else:
            cards.append(f"""<a class="svc" href="{s['slug']}.html"><div class="ph"><img src="{s['card']}" alt="{E(s['title'])}" loading="lazy"></div>
<div class="bd"><h3>{s['title']}</h3><p>{E(s['short'])}</p>{frm}<span class="more">Подробнее →</span></div></a>""")

    gal = "".join(f'<button data-i="{i}" aria-label="Открыть фото {i+1}"><img src="img/clinic/{g}.jpg" alt="Фото клиники" loading="lazy"></button>' for i, g in enumerate(GALLERY))
    filt = "".join(f'<button data-f="{k}" class="{"on" if k=="all" else ""}">{t}</button>' for k, t in DOC_CATS)
    docs = "".join(doc_card(d) for d in DOCTORS)
    tabs = '<button data-t="all" class="on">Все</button>' + "".join(f'<button data-t="{s["slug"]}">{s["title"]}</button>' for s in SERVICES if s["prices"])
    dept_opts = "".join(f'<option value="{d["id"]}">{E(d["name"])}</option>' for d in DEPTS)
    contacts = "".join(f"""<div class="dep"><b>{E(d['name'])} <span class="status" data-dept="{d['id']}"></span></b>
<a href="{tel(d['phone'])}">{d['phone']}</a><small>{E(d['hours_text'])}</small></div>""" for d in DEPTS)

    body = f"""{head("Медицинский центр «Здоровье» и стоматология в Аргаяше — Гео-Дент",
        "Стоматология, УЗИ на аппарате экспертного класса, эндоскопия, анализы ИНВИТРО и узкие специалисты в с. Аргаяш, ул. Ленина, 29. Цены, врачи, запись. Работаем с 2013 года.", "index.html")}
{header()}
<main>
<section class="hero" style="padding:0"><div class="hero-bg" style="background-image:url(img/clinic/0P1A9534.jpg)"></div><div class="wrap">
  <span class="chip">🏥 {CLINIC['org']} · работаем с {CLINIC['since']} года</span>
  <h1>Медицинский центр и&nbsp;стоматология <em>в&nbsp;Аргаяше</em></h1>
  <p class="sub">Лечим зубы, делаем УЗИ и эндоскопию, принимаем анализы и ведём приём узких специалистов — без поездок в Челябинск.</p>
  <div class="cta"><a class="btn btn-p" href="#zapis">Записаться на приём</a><a class="btn btn-w" href="#ceny">Цены на услуги</a></div>
  <div class="hero-facts">
    <div><b>{YEARS} лет</b><span>заботимся о здоровье</span></div>
    <div><b>{len([d for d in DOCTORS if d['cat']!='adm'])} врачей</b><span>разных специальностей</span></div>
    <div><b>Resona I9</b><span>УЗИ экспертного класса</span></div>
    <div><b>ИНВИТРО</b><span>партнёр с 2018 года</span></div>
  </div>
</div></section>

<div class="wrap quick"><div class="qgrid">{quick}</div></div>

<section id="uslugi"><div class="wrap">
  <span class="eyebrow">Наши услуги</span>
  <h2>Всё для здоровья семьи — в одном месте</h2>
  <p class="lead">От первичной консультации до комплексного лечения: диагностика на современном оборудовании и индивидуальный план лечения.</p>
  <div class="sgrid">{''.join(cards)}</div>
</div></section>

<section id="o-klinike" class="alt"><div class="wrap">
  <div class="about">
    <div class="about-ph"><img src="img/clinic/0P1A9447.jpg" alt="Вход в медицинский центр" loading="lazy"><img src="img/clinic/0P1A9271.jpg" alt="Холл клиники" loading="lazy"><img src="img/clinic/0P1A9340.jpg" alt="Стоматологическое кресло" loading="lazy"></div>
    <div>
      <span class="eyebrow">О клинике</span>
      <h2>Здоровье — самое ценное</h2>
      <p class="lead" style="margin-bottom:0">Наша цель — помочь вам сохранить его на долгие годы. Мы стремимся обеспечить комфорт, профессионализм и индивидуальный подход на каждом этапе — от консультации до выздоровления.</p>
      <div class="mission">
        <div><i>01</i><p><b>Наша миссия</b><span>Доступ к современной и эффективной медицинской помощи, основанной на принципах доказательной медицины и ориентированной на ваши потребности.</span></p></div>
        <div><i>02</i><p><b>Наши услуги</b><span>Консультации специалистов разных профилей, диагностика на современном оборудовании, комплексные программы обследования и индивидуальные планы лечения.</span></p></div>
        <div><i>03</i><p><b>Наша команда</b><span>Опытные врачи, медицинские сёстры и администраторы, которые преданы своему делу и стремятся предоставить вам лучшее обслуживание.</span></p></div>
      </div>
    </div>
  </div>
  <div class="gallery" id="gallery">{gal}</div>
  <div class="gal-nav"><button data-g="-1" aria-label="Назад">←</button><button data-g="1" aria-label="Вперёд">→</button></div>
</div></section>

<section id="vrachi"><div class="wrap">
  <span class="eyebrow">Наши врачи</span>
  <h2>Специалисты, которым доверяют</h2>
  <p class="lead">Мы постоянно совершенствуем знания и навыки. Нажмите на врача, чтобы увидеть образование, стаж и часы приёма.</p>
  <div class="filters" id="docFilter">{filt}</div>
  <div class="dgrid" id="docGrid">{docs}</div>
</div></section>

<section id="ceny" class="lav"><div class="wrap">
  <span class="eyebrow">Цены</span>
  <h2>Прайс-лист</h2>
  <p class="lead">Найдите услугу по названию — например, «пломба», «щитовидная» или «колоноскопия».</p>
  <div class="pbox">
    <div class="psearch"><label class="sr" for="pq">Поиск услуги</label><input id="pq" type="search" placeholder="🔍  Поиск по услугам и ценам" autocomplete="off"></div>
    <div class="ptabs" id="ptabs">{tabs}</div>
    <div class="plist" id="plist"></div>
    <p class="pnote">Цены указаны в рублях и носят информационный характер. Точную стоимость лечения врач назовёт после осмотра.</p>
  </div>
</div></section>

<section id="zapis"><div class="wrap">
  <div class="book">
    <div class="book-info">
      <h2>Запись на приём</h2>
      <p>Заполните форму — мы подготовим заявку и подскажем, куда её отправить. Или сразу позвоните в нужное отделение.</p>
      <ul>
        <li><i>📞</i><span>Стоматология: <a href="{tel(DEPTS[0]['phone'])}"><b>{DEPTS[0]['phone']}</b></a></span></li>
        <li><i>🩺</i><span>УЗИ, эндоскопия, специалисты: <a href="{tel(DEPTS[1]['phone'])}"><b>{DEPTS[1]['phone']}</b></a></span></li>
        <li><i>💬</i><span>Напишите нам в <a href="{CLINIC['max']}" target="_blank" rel="noopener"><b>MAX</b></a> или на <a href="mailto:{CLINIC['email']}"><b>{CLINIC['email']}</b></a></span></li>
      </ul>
      <a class="btn btn-w" href="{CLINIC['max']}" target="_blank" rel="noopener">Написать в MAX</a>
    </div>
    <form class="form" id="bookForm" novalidate>
      <label>Ваше имя<input name="name" required autocomplete="name" placeholder="Иван Иванов"></label>
      <label>Телефон<input name="phone" required type="tel" autocomplete="tel" placeholder="+7 ___ ___-__-__"></label>
      <label class="full">Отделение<select name="dept" id="fDept">{dept_opts}</select></label>
      <label>Врач<select name="doctor" id="fDoc"><option value="">Любой</option></select></label>
      <label>Желаемая дата<input name="date" type="date"></label>
      <label class="full">Комментарий<textarea name="msg" placeholder="Например: болит зуб, хочу на осмотр"></textarea></label>
      <label class="agree full"><input type="checkbox" name="agree" required> <span>Я согласен на <a href="{DOCS[3][1]}" target="_blank" rel="noopener">обработку персональных данных</a></span></label>
      <button class="btn btn-p full" type="submit">Подготовить заявку</button>
      <div class="form-out" id="formOut" aria-live="polite"></div>
    </form>
  </div>
</div></section>

<section id="kontakty" class="alt"><div class="wrap">
  <span class="eyebrow">Контакты</span>
  <h2>Как нас найти</h2>
  <p class="lead">{CLINIC['address']}. У каждого отделения свой телефон и график — статус «открыто» обновляется автоматически.</p>
  <div class="cgrid">
    <div class="cbox"><h3>Отделения</h3>{contacts}</div>
    <div class="cbox"><h3>Связаться</h3>
      <div class="dep"><b>Адрес</b><small>{CLINIC['address']}</small></div>
      <div class="dep"><b>E-mail</b><a href="mailto:{CLINIC['email']}">{CLINIC['email']}</a></div>
      <div class="dep"><b>Мессенджер</b><a href="{CLINIC['max']}" target="_blank" rel="noopener">Написать в MAX</a></div>
      <div class="dep"><b>Директор</b><small>Гапова Гульнара Фаритовна. Приём по пятницам 13:00–15:00 по записи. E-mail: <a href="mailto:{CLINIC['director_email']}">{CLINIC['director_email']}</a></small></div>
      <a class="btn btn-o btn-sm" style="margin-top:14px" href="https://yandex.ru/maps/?text=%D0%90%D1%80%D0%B3%D0%B0%D1%8F%D1%88%2C%20%D1%83%D0%BB%D0%B8%D1%86%D0%B0%20%D0%9B%D0%B5%D0%BD%D0%B8%D0%BD%D0%B0%2C%2029" target="_blank" rel="noopener">Маршрут в Яндекс Картах</a>
    </div>
    <div class="map"><iframe loading="lazy" title="Карта: Аргаяш, ул. Ленина, 29" src="https://yandex.ru/map-widget/v1/?text=%D0%90%D1%80%D0%B3%D0%B0%D1%8F%D1%88%2C%20%D1%83%D0%BB%D0%B8%D1%86%D0%B0%20%D0%9B%D0%B5%D0%BD%D0%B8%D0%BD%D0%B0%2C%2029&amp;z=16"></iframe></div>
  </div>
</div></section>

<section style="padding-top:0" class="alt"><div class="wrap">
  <div class="band"><div><h2>Ваше здоровье — наш приоритет!</h2><p>Запишитесь на консультацию сегодня и доверьте заботу о здоровье профессионалам.</p></div><a class="btn" href="#zapis">Записаться</a></div>
</div></section>
</main>
{footer()}"""
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(body)


# ---------------- service pages ----------------
def render_body(blocks):
    out = []
    for kind, val in blocks:
        if kind == "h":
            out.append(f"<h2>{E(val)}</h2>")
        elif kind == "p":
            out.append(f"<p>{E(val)}</p>")
        elif kind == "callout":
            out.append(f'<div class="callout">💡 {E(val)}</div>')
        elif kind == "ul":
            out.append("<ul>" + "".join(f"<li>{E(x)}</li>" for x in val) + "</ul>")
        elif kind == "prep":
            out.append("<h2>Подготовка к исследованию</h2><div class=\"acc\">" + "".join(
                f'<details{" open" if i == 0 else ""}><summary>{E(t)}</summary><div><p>{E(x)}</p></div></details>' for i, (t, x) in enumerate(val)) + "</div>")
    return "".join(out)


def build_service(s):
    d = DEP[s["dept"]]
    docs = ""
    if s["doctors"]:
        items = []
        for did in s["doctors"]:
            x = DOC[did]
            ph = f'<img src="img/doctors/{x["photo"]}" alt="">' if x["photo"] else f'<span class="ini">{initials(x["name"])}</span>'
            items.append(f'<button class="mini-doc" data-doc="{did}">{ph}<span><b>{E(x["name"])}</b><span>{E(x["role"])}<br>🕒 {E(x["schedule"])}</span></span></button>')
        docs = f'<div class="cbox"><h3>Врачи</h3><div class="mini-docs">{"".join(items)}</div></div>'
    prices = ""
    if s["prices"]:
        prices = f'<h2 id="ceny">Стоимость</h2><div class="pbox" style="padding:10px 24px 20px">{price_rows(s["prices"])}</div><p class="pnote">Цены в рублях, носят информационный характер.</p>'
    other = "".join(f'<a class="svc" href="{o["slug"]}.html"><div class="ph"><img src="{o["card"]}" alt="" loading="lazy"></div><div class="bd"><h3>{o["title"]}</h3><span class="more">Подробнее →</span></div></a>'
                    for o in SERVICES if o["slug"] != s["slug"])[:]
    page = f"""{head(f"{s['title']} в Аргаяше — МЦ «Здоровье» (Гео-Дент)", s['seo'], s['slug'] + '.html')}
{header()}
<main>
<section class="phero" style="padding:0"><div class="wrap">
  <div>
    <div class="crumbs"><a href="index.html">Главная</a> / <a href="index.html#uslugi">Услуги</a> / {s['title']}</div>
    <h1>{s['title']}</h1>
    <p>{E(s['lead'])}</p>
    <div class="cta"><a class="btn btn-p" href="{tel(d['phone'])}">📞 {d['phone']}</a><a class="btn btn-w" href="index.html#zapis" data-book="{d['id']}">Записаться онлайн</a></div>
  </div>
  <img src="{s['img']}" alt="{E(s['title'])}">
</div></section>
<section><div class="wrap pcols">
  <article class="prose">{render_body(s['body'])}{prices}</article>
  <aside class="side">
    <div class="cbox"><h3>Запись и часы работы</h3>
      <div class="dep"><b>{E(d['name'])} <span class="status" data-dept="{d['id']}"></span></b><a href="{tel(d['phone'])}">{d['phone']}</a><small>{E(d['hours_text'])}</small></div>
      <a class="btn btn-p" style="width:100%;margin-top:12px" href="index.html#zapis" data-book="{d['id']}">Записаться</a>
    </div>
    {docs}
  </aside>
</div></section>
<section class="alt"><div class="wrap"><h2>Другие направления</h2><p class="lead">Всё, что нужно для здоровья семьи, — в одном центре.</p><div class="sgrid">{other}</div></div></section>
</main>
{footer()}"""
    open(os.path.join(ROOT, s["slug"] + ".html"), "w", encoding="utf-8").write(page)


def build_data_js():
    data = {
        "depts": [{"id": d["id"], "name": d["name"], "phone": d["phone"], "hours": {str(k): v for k, v in d["hours"].items()}} for d in DEPTS],
        "doctors": DOCTORS,
        "prices": [{"slug": s["slug"], "title": s["title"], "groups": [{"g": g, "rows": [[n, rub(v)] for n, v in rows]} for g, rows in s["prices"]]} for s in SERVICES if s["prices"]],
        "gallery": [f"img/clinic/{g}.jpg" for g in GALLERY],
        "email": CLINIC["email"], "max": CLINIC["max"],
    }
    open(os.path.join(ROOT, "assets", "data.js"), "w", encoding="utf-8").write("window.SITE=" + json.dumps(data, ensure_ascii=False) + ";")


if __name__ == "__main__":
    build_data_js()
    build_index()
    for s in SERVICES:
        build_service(s)
    print("ok:", ["index.html"] + [s["slug"] + ".html" for s in SERVICES])
