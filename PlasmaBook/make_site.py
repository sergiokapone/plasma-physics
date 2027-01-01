#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Генерує ../index.html (сторінка навчального посібника для GitHub Pages) зі змісту main.toc.

Запуск (після збірки книги):  python -I make_site.py

Посилання у змісті ведуть в іменовані точки призначення PDF (\\hypertarget у ConspectBook.cls):
  розділ N        -> ch<N>
  підрозділ N.M   -> s<N>.<M>
  решта (Передмова, Підсумки, Відповіді, Додатки, Словник, Література) -> фіксовані імена нижче.
Тому зміст сайту завжди збігається з книгою: нумерація й назви беруться з main.toc.
"""
import re
import sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOC = HERE / "main.toc"
OUT = HERE.parent / "index.html"
PDF = "PlasmaBook/main.pdf"
SITE = "https://sergiokapone.github.io/plasma-physics/"

# Ненумеровані записи змісту -> ім'я точки призначення (див. \hypertarget у .tex/.cls)
NAMED = {
    "Передмова": "preface",
    "Підсумки": "summary",
    "Відповіді": "answers",
    "Словник термінів": "glossary",
    "Література": "bibliography",
}
# Додатки (нумерація літерами) -> ім'я
APPENDIX = {
    "А": "app-notation",
    "Б": "app-sgs-si",
    "В": "app-cheatsheet",
}
SKIP = {"Зміст", "Додатки", "Задачі", "Контрольні питання"}

ENTRY = re.compile(r"\\contentsline \{(\w+)\}\{(.*)\}\{(\d+)\}\{[^}]*\}%?\s*$")


def tex2html(s: str) -> str:
    """Мінімальне перетворення назв із main.toc у HTML."""
    s = s.replace("---", "—").replace("--", "–").replace("~", " ")
    s = s.replace("\\mittheta ", "θ").replace("\\mitomega ", "ω")
    s = re.sub(r"\$([^$]*)\$", lambda m: "<i>%s</i>" % m.group(1).strip(), s)
    return s


def link(dest: str) -> str:
    return "%s#nameddest=%s" % (PDF, dest)


def parse():
    chapters = []   # [{num, title, dest, subs:[(label, title, dest)]}]
    extra = {"front": [], "appendix": [], "back": []}
    cur = None
    for line in TOC.read_text(encoding="utf-8").splitlines():
        m = ENTRY.match(line)
        if not m:
            continue
        kind, body, _page = m.groups()
        nm = re.match(r"\\numberline \{([^}]*)\}(.*)$", body)
        num, title = (nm.group(1), nm.group(2)) if nm else ("", body)
        title = title.strip()
        if title in SKIP:
            continue
        if kind == "chapter" and num:
            cur = {"num": num, "title": title, "dest": "ch%s" % num, "subs": []}
            chapters.append(cur)
        elif kind == "section" and num and re.fullmatch(r"\d+\.\d+", num):
            cur["subs"].append((num, title, "s%s" % num))
        elif kind == "section" and num in APPENDIX:
            extra["appendix"].append((num, title, APPENDIX[num]))
        elif title in NAMED:
            bucket = "front" if title == "Передмова" else "back"
            if title == "Словник термінів" or title == "Література":
                bucket = "back2"
            extra.setdefault(bucket, []).append(("", title, NAMED[title]))
    return chapters, extra


def render_toc(chapters, extra) -> str:
    out = []
    a = out.append
    a('        <div class="section" id="toc-section">')
    a('            <h2 class="section-heading">Зміст</h2>')
    a('            <div class="toc-controls">')
    a('                <button type="button" id="toc-expand-all" class="toc-ctrl-btn">Розгорнути все</button>')
    a('                <button type="button" id="toc-collapse-all" class="toc-ctrl-btn">Згорнути все</button>')
    a("            </div>")
    a('            <ul class="toc-list toc-preamble">')
    for _l, t, d in extra["front"]:
        a('                <li><a href="%s" class="toc-title">%s</a></li>' % (link(d), escape(t)))
    a("            </ul>")
    a("        </div>")
    a("")
    a('        <div class="section">')
    a('            <ul class="toc-list">')
    for ch in chapters:
        a("                <li>")
        a('                    <span class="toc-num">%s</span>' % ch["num"])
        a('                    <a href="%s" class="toc-title">%s</a>' % (link(ch["dest"]), tex2html(ch["title"])))
        if ch["subs"]:
            a('                    <ul class="sub-list">')
            for lab, t, d in ch["subs"]:
                a('                        <li><a href="%s">%s %s</a></li>' % (link(d), lab, tex2html(t)))
            a("                    </ul>")
        a("                </li>")
    a("            </ul>")
    a("        </div>")
    a("")
    tail = extra["back"] + extra["appendix"] + extra.get("back2", [])
    if tail:
        a('        <div class="section section-appendix">')
        a('            <h2 class="section-heading">Підсумки, додатки, словник</h2>')
        a('            <ul class="toc-list">')
        for lab, t, d in tail:
            num = '                    <span class="toc-num">%s</span>\n' % lab if lab else ""
            a("                <li>\n%s                    <a href=\"%s\" class=\"toc-title\">%s</a>\n                </li>"
              % (num, link(d), tex2html(t)))
        a("            </ul>")
        a("        </div>")
    return "\n".join(out)


TEMPLATE = """<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">

    <title>Фізика плазми | Навчальний посібник</title>
    <meta name="description" content="Навчальний посібник з фізики плазми для студентів-прикладних фізиків: від іонізації та дебаївського екранування до хвиль, нестійкостей, магнітного утримання й термоядерного синтезу.">
    <meta name="robots" content="index, follow">
    <link rel="canonical" href="@SITE@">

    <meta property="og:title" content="Фізика плазми | Навчальний посібник">
    <meta property="og:description" content="Навчальний посібник з фізики плазми: 12 розділів, задачі з відповідями, інтерактивні симуляції.">
    <meta property="og:type" content="website">
    <meta property="og:url" content="@SITE@">

    <!-- Дизайн і тема застосовуються до першого малювання, щоб не мигало -->
    <script>(function(){var r=document.documentElement;try{var d=localStorage.getItem('plasma-design');r.setAttribute('data-design',['field','blueprint','book'].indexOf(d)>-1?d:'field');var t=localStorage.getItem('plasma-theme');if(t==='dark'||(!t&&window.matchMedia('(prefers-color-scheme: dark)').matches)){r.classList.add('dark');}}catch(e){r.setAttribute('data-design','field');}})();</script>

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Onest:wght@400;500;600;700&family=Literata:ital,opsz,wght@0,7..72,400..600;1,7..72,400..600&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap">

    <link rel="stylesheet" href="assets/styles.css">
    <link rel="stylesheet" href="assets/designs.css">
    <style>
        .hero-actions{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:.6rem .5rem;position:relative;z-index:1}
        .hero-actions .pdf-button.pdf-sm{background:transparent;color:inherit;border:1px solid currentColor;border-radius:999px;padding:.28rem .8rem;font-size:.78rem;gap:.4rem;opacity:.78;filter:none}
        .hero-actions .pdf-button.pdf-sm:hover,.hero-actions .pdf-button.pdf-sm:focus-visible{opacity:1;color:inherit;border-color:currentColor;background:rgba(127,127,127,.2);filter:none}
        .hero-actions .pdf-button.pdf-sm .btn-icon{font-size:.78rem}
        .hero-toggle{display:none}
        @media (max-width:560px){
            .hero-actions{flex-direction:column;align-items:center;gap:0;width:100%;max-width:260px;margin:0 auto}
            .hero-toggle{display:flex;width:100%;align-items:center;justify-content:space-between;background:var(--paper,#080b1c);color:inherit;border:1px solid currentColor;border-radius:10px;padding:.55rem .9rem;font:500 .88rem var(--font-ui,inherit);cursor:pointer}
            .hero-toggle::after{content:'▾';opacity:.7;transition:transform .2s}
            .hero-actions.open .hero-toggle{border-radius:10px 10px 0 0}
            .hero-actions.open .hero-toggle::after{transform:rotate(180deg)}
            .hero-actions .pdf-button.pdf-sm{display:none;width:100%;box-sizing:border-box;justify-content:flex-start;background:var(--paper,#080b1c);border:1px solid currentColor;border-top:0;border-radius:0;padding:.6rem .9rem;font-size:.85rem;opacity:1}
            .hero-actions.open .pdf-button.pdf-sm{display:flex}
            .hero-actions.open .pdf-button.pdf-sm:last-child{border-radius:0 0 10px 10px}
            .hero-actions .pdf-button.pdf-sm:hover{background:rgba(127,127,127,.18)}
        }
        .about .about-lead{font-size:1.12rem;line-height:1.6;color:var(--text);text-align:left;font-family:var(--font-display)}
        .about .about-lead strong{color:var(--gold)}
        .about .about-sub{font-size:1rem;text-align:left}
        .about-grid{list-style:none;margin:1.3rem 0 1.1rem;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.8rem}
        .about-grid li{background:var(--page);border:1px solid var(--border);border-top:2px solid var(--gold);padding:.9rem 1rem 1rem;position:relative}
        .about-grid h3{font-family:var(--font-display);font-size:1rem;font-weight:600;color:var(--heading);margin:0 0 .35rem;padding-right:1.8rem}
        .about .about-grid p{font-size:.88rem;line-height:1.5;text-align:left;margin:0}
        .about-ico{position:absolute;top:.7rem;right:.85rem;font-size:1.25rem;color:var(--gold);opacity:.85}
        .pdf-button-primary{background:var(--gold);border-color:var(--gold);color:#1b0e0c}
        .pdf-button-primary .btn-icon{color:inherit}
        .pdf-button-primary:hover{background:var(--gold-bright);border-color:var(--gold-bright);color:#1b0e0c}
    </style>
</head>
<body>
<div class="container">

    <div class="pdf-hero">
        <div class="hero-tools">
            <div class="design-switch" role="group" aria-label="Дизайн сторінки">
                <button type="button" data-design="field" aria-pressed="true">Поле</button>
                <button type="button" data-design="blueprint" aria-pressed="false">Креслення</button>
                <button type="button" data-design="book" aria-pressed="false">Книга</button>
            </div>
            <button class="theme-toggle" id="theme-toggle" type="button" title="Перемкнути тему" aria-label="Перемкнути тему">🌙</button>
        </div>
        <h1>Фізика плазми</h1>
        <div class="subtitle">Навчальний посібник</div>
        <div class="hero-rule"></div>
        <div class="hero-actions" id="hero-links">
            <button type="button" class="hero-toggle" aria-expanded="false" aria-controls="hero-links" onclick="var b=this.parentNode;var o=b.classList.toggle('open');this.setAttribute('aria-expanded',o);">&#9776; Матеріали</button>
            <a href="@PDF@" class="pdf-button pdf-sm">
                <span class="btn-icon">&#8595;</span> Завантажити посібник (PDF)
            </a>
            <a href="online/" class="pdf-button pdf-sm">
                <span class="btn-icon">&#128214;</span> Читати онлайн
            </a>
            <a href="simulations.html" class="pdf-button pdf-sm">
                <span class="btn-icon">&#9657;</span> Інтерактивні симуляції
            </a>
            <a href="Syllabus/Syllabus_plasma_E6.pdf" class="pdf-button pdf-sm">
                <span class="btn-icon">&#9998;</span> Силабус дисципліни (PDF)
            </a>
        </div>
        <p class="pdf-note">Повна версія у форматі PDF; ту саму книгу можна читати онлайн. Пункти змісту нижче відкривають PDF на потрібному місці.</p>
    </div>

    <div class="content">

        <!-- Автор -->
        <div class="section">
            <h2 class="section-heading">Автор</h2>
            <div class="authors">
                <div class="author-card">
                    <img class="author-photo"
                         src="https://apd.ipt.kpi.ua/wp-content/uploads/2025/01/MyPhoto2.jpg"
                         alt="Сергій Пономаренко" loading="lazy"
                         onerror="this.onerror=null; this.src='https://via.placeholder.com/110x110?text=С.М.+Пономаренко';">
                    <strong>
                        <a href="https://apd.ipt.kpi.ua/kafedra/stuff/ponomarenko/" target="_blank">
                            Пономаренко Сергій Миколайович
                        </a>
                    </strong>
                    <p>Кандидат фізико-математичних наук, доцент кафедри прикладної фізики КПІ ім. Ігоря Сікорського.</p>
                </div>
            </div>
        </div>

        <!-- Про посібник -->
        <div class="preface about">
            <h2>Про посібник</h2>
            <p class="about-lead">Плазма — це полярне сяйво й блискавка, сонячний вітер і зірки, неонова реклама і плазмове травлення мікросхем. Це переважна частина видимої речовини Всесвіту — і, цілком можливо, <strong>джерело енергії майбутнього</strong>. Цей посібник пояснює, <strong>як вона влаштована і чому поводиться саме так</strong>.</p>
            <p class="about-sub">Для студентів-прикладних фізиків: від першого питання «що таке плазма?» до токамака, критерію Лоусона та газового розряду — без стрибків і «неважко показати».</p>

            <ul class="about-grid">
                <li>
                    <span class="about-ico" aria-hidden="true">≈</span>
                    <h3>Спершу оцінка, потім формула</h3>
                    <p>Рамки <em>Estimate</em> з реальними числами: скільки це в тесла, електрон-вольтах і метрах — і чи взагалі розумно.</p>
                </li>
                <li>
                    <span class="about-ico" aria-hidden="true">◎</span>
                    <h3>«Як це вимірюють»</h3>
                    <p>Теорія не висить у повітрі: зонд Ленгмюра, томсонівське розсіяння, котушки Мірнова, нейтронна діагностика — що саме бачить прилад.</p>
                </li>
                <li>
                    <span class="about-ico" aria-hidden="true">∿</span>
                    <h3>Симуляції, які можна крутити</h3>
                    <p>Дрейфи, дзеркала, хвилі, нестійкості — змініть параметр і подивіться, що станеться.</p>
                </li>
                <li>
                    <span class="about-ico" aria-hidden="true">✓</span>
                    <h3>Задачі з розв'язками</h3>
                    <p>Задачі різної складності, контрольні питання, а в кінці — відповіді, щоб перевірити себе.</p>
                </li>
                <li>
                    <span class="about-ico" aria-hidden="true">⌖</span>
                    <h3>Карта масштабів і моделей</h3>
                    <p>Окремий розділ про те, коли яку модель брати: кінетику, МГД чи дворідинний опис. А ще шпаргалка, словник і покажчик.</p>
                </li>
                <li>
                    <span class="about-ico" aria-hidden="true">⇄</span>
                    <h3>Читайте як зручно</h3>
                    <p>PDF для друку, онлайн-версія з навігацією для екрана й телефона, світла й темна теми.</p>
                </li>
            </ul>
        </div>

        <!-- ── Зміст ─────────────────────────────────────────────────── -->
@TOC@
        <!-- ── /Зміст ──────────────────────────────────────────────────── -->

        <hr>
        <p class="ref-links">
            <a href="https://apd.ipt.kpi.ua/kafedra/stuff/ponomarenko/" target="_blank">Пономаренко С.М.</a>
        </p>

    </div><!-- /content -->

    <footer>
        Фізика плазми &nbsp;|&nbsp; Навчальний посібник<br>
        Кафедра прикладної фізики, КПІ ім. Ігоря Сікорського
    </footer>

</div><!-- /container -->

<button class="back-to-top" id="back-to-top" type="button" title="Нагору" aria-label="Прогорнути нагору">↑</button>

<script src="assets/script.js"></script>
</body>
</html>
"""


def main() -> int:
    if not TOC.exists():
        print("Немає main.toc — спершу зберіть книгу (build.ps1).")
        return 1
    chapters, extra = parse()
    if not chapters:
        print("У main.toc не знайдено розділів.")
        return 1
    html = (TEMPLATE.replace("@TOC@", render_toc(chapters, extra))
            .replace("@PDF@", PDF).replace("@SITE@", SITE))
    OUT.write_text(html, encoding="utf-8", newline="\n")
    nsub = sum(len(c["subs"]) for c in chapters)
    print("index.html: %d розділів, %d підрозділів -> %s" % (len(chapters), nsub, OUT))
    sys.path.insert(0, str(HERE))   # python -I не додає теку скрипта до шляху імпорту
    import make_sims_page   # сторінка симуляцій (../simulations.html)
    return make_sims_page.main()


if __name__ == "__main__":
    sys.exit(main())
