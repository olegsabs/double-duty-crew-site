"""The leaf wall: an interactive 3D scene for the wallpaper guide. A corner where the pattern does not meet, a knife, five leaves to lay over the joints.

section(b, lang, guide) returns the finished <section>; guides.py puts it right after the trick (SCENES).
The pattern is our own drawing, not the client's wallpaper. Sources and the order of work: leaf_wall_3d/README.md."""
import hashlib
import json
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, "static", "leaf-wall")
with open(os.path.join(HERE, "static", "leaf-wall.css"), encoding="utf-8") as _f:
    CSS = _f.read()

WORDS = {
    "en": {"h": "Try it: a leaf over the joint", "p": "The pattern misses in five places here. Take a leaf from the table and lay it over a joint. The knife will cut out the ones still in the sheet.",
           "cap": "This is our own 3D scene with our own pattern, not the client's home.", "alt": "A corner with tropical wallpaper, a table with a glass top, a utility knife and cut-out leaves",
           "off": "3D did not open on this device.", "start": "Open in 3D",
           "leaf": "Drag the leaf to the joint", "joint": "Pattern doesn't meet", "count": "Joints covered: {n} of {m}", "next": "Place the next one", "all": "The joints are hidden, the pattern is whole",
           "apart": "This is what the leaves hide", "open": "Show the joints", "close": "Hide the joints", "again": "Start over"},
    "ru": {"h": "Попробуйте: лист поверх стыка", "p": "Узор здесь не сошёлся в пяти местах. Возьмите лист со стола и положите на стык. Те, что ещё в полотне, вырежет нож.",
           "cap": "Это наша 3D-сцена с нашим собственным узором, а не дом клиента.", "alt": "Угол комнаты с тропическими обоями, стол со стеклом, канцелярский нож и вырезанные листья",
           "off": "На этом устройстве 3D не открылось.", "start": "Открыть в 3D",
           "leaf": "Тащите лист на стык", "joint": "Узор не сошёлся", "count": "Закрыто стыков: {n} из {m}", "next": "Наклеить следующий", "all": "Стыки спрятаны, узор цельный",
           "apart": "Вот что под листьями", "open": "Показать стыки", "close": "Спрятать стыки", "again": "Начать заново"},
    "uk": {"h": "Спробуйте: листок поверх стику", "p": "Візерунок тут не зійшовся у п'яти місцях. Візьміть листок зі столу й покладіть на стик. Ті, що ще в полотні, виріже ніж.",
           "cap": "Це наша 3D-сцена з нашим власним візерунком, а не дім клієнта.", "alt": "Кут кімнати з тропічними шпалерами, стіл зі склом, канцелярський ніж і вирізані листки",
           "off": "На цьому пристрої 3D не відкрилося.", "start": "Відкрити в 3D",
           "leaf": "Тягніть листок на стик", "joint": "Візерунок не зійшовся", "count": "Закрито стиків: {n} з {m}", "next": "Наклеїти наступний", "all": "Стики сховані, візерунок цілий",
           "apart": "Ось що під листками", "open": "Показати стики", "close": "Сховати стики", "again": "Почати знову"},
    "es": {"h": "Pruébelo: una hoja sobre la unión", "p": "Aquí el dibujo no coincide en cinco lugares. Tome una hoja de la mesa y póngala sobre la unión. Las que siguen en el papel las recorta el cúter.",
           "cap": "Es nuestra propia escena 3D con nuestro propio dibujo, no la casa del cliente.", "alt": "Una esquina con papel tapiz tropical, una mesa con vidrio, un cúter y hojas recortadas",
           "off": "El 3D no se abrió en este dispositivo.", "start": "Abrir en 3D",
           "leaf": "Lleve la hoja a la unión", "joint": "El dibujo no coincide", "count": "Uniones cubiertas: {n} de {m}", "next": "Poner la siguiente", "all": "Las uniones no se ven, el dibujo está entero",
           "apart": "Esto es lo que tapan las hojas", "open": "Mostrar las uniones", "close": "Tapar las uniones", "again": "Empezar de nuevo"},
}
LIVE = ("leaf", "joint", "count", "next", "all", "apart", "open", "close", "again")
assert all(set(w) == set(WORDS["en"]) for w in WORDS.values()), "every language needs every line"


def version():
    h = hashlib.sha256()
    for n in sorted(os.listdir(FILES)):
        with open(os.path.join(FILES, n), "rb") as f:
            h.update(n.encode() + f.read())
    return h.hexdigest()[:10]


def section(b, lang, guide):
    w, v = WORDS[lang], version()
    text = escape(json.dumps({k: w[k] for k in LIVE}, ensure_ascii=False))
    pic = lambda n: f"/leaf-wall/poster-{n}.webp?v={v}"
    return f"""<section class="sec" id="leaf-wall"><style>{CSS}</style><div class="wrap"><h2>{escape(w['h'])}</h2><p class="lw-lead">{escape(w['p'])}</p>
<div class="lw lw-in" data-v="{v}" data-text="{text}">
<picture><source media="(max-width:699px)" srcset="{pic('tall')}" width="780" height="1240"><img src="{pic('wide')}" width="1600" height="1000" loading="lazy" decoding="async" alt="{escape(w['alt'])}"></picture>
<canvas role="img" aria-label="{escape(w['alt'])}"></canvas><div class="lw-load"></div>
<div class="lw-tag" data-lw="joint"><b></b><i></i></div><div class="lw-tag" data-lw="leaf"><b></b><i></i></div>
<div class="lw-bar"><p data-lw="say" role="status"></p><button type="button" class="lw-btn lw-main" data-lw="next"></button><button type="button" class="lw-btn lw-main" data-lw="flip" hidden></button><button type="button" class="lw-btn lw-more" data-lw="again" hidden></button></div>
<button type="button" class="lw-btn lw-main lw-start" hidden>{escape(w['start'])}</button><p class="lw-off">{escape(w['off'])}</p></div>
<p class="fr-cap">{escape(w['cap'])}</p></div><script type="module" src="/leaf-wall/page.js?v={v}"></script></section>"""
