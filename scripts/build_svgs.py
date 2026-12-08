#!/usr/bin/env python3
"""Genera los SVG animados del README (assets/*.svg).

GitHub muestra los SVG del README como <img>: no corre JavaScript ni carga recursos externos,
así que las fuentes y la foto van embebidas en base64 y todo se anima con SMIL/CSS.

Uso: python3 scripts/build_svgs.py   (edita los textos en la sección CONTENIDO)
"""
import base64
import re
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / 'scripts'
ASSETS = ROOT / 'assets'

# ------------------------------------------------------------------ CONTENIDO
BRAND = 'Ameth'
FIRST, LAST = 'AMETH', 'TOLEDO'
STATUS = ('Based in', 'Chiapas, México')
NAV_LEFT = ['Inicio', 'Proyectos']
NAV_RIGHT = ['Sobre mí', 'Blog']
CTA = 'Contacto'
ROLES = ['FullStack Developer', 'Angular', 'Go']
HEADLINE = ['Código con', 'propósito, del front', 'al back-end.']
DESCRIPTION = ['Especializado en Angular, con', 'experiencia en React y Vue.', 'Backend en Go, Java,', 'TypeScript y Python.']

# Proyectos (de amethdev.com). image: archivo en scripts/works/. art/cover/spine: la portada del libro del carrusel.
PROJECTS = [
    {'slug': 'ato-core-init', 'title': 'ato-core-init', 'lines': ['ato-', 'core-', 'init'],
     'desc': 'CLI open source para backends rápidos. Hexagonal/MVC, MySQL, JWT, TS/JS.',
     'techs': ['Node.js', 'TypeScript'], 'image': 'ato.jpg', 'art': 'code', 'cover': '#f3e1b5', 'spine': '#e6b94f',
     'github': 'https://github.com/Ameth-Toledo/ato-core-init', 'extra': ('npm', 'https://www.npmjs.com/package/ato-core-init')},
    {'slug': 'nich-ka', 'title': 'Nich-Ká', 'lines': ['Nich-', 'Ká'],
     'desc': 'Sistema automatizado para controlar fermentación de café. Automatizado con Inteligencia Artificial.',
     'techs': ['React', 'IA'], 'image': 'nich-ka.jpg', 'art': 'sunrise', 'cover': '#f8dccb', 'spine': '#ff9f80',
     'github': 'https://github.com/Ameth-Toledo/fermest_web', 'extra': ('web', 'https://www.nich-ka.space/')},
    {'slug': 'freegarden', 'title': 'FreeGarden', 'lines': ['Free', 'Garden'],
     'desc': 'Sistema de monitoreo de jardín, ideal para personas con muy poco tiempo.',
     'techs': ['Angular'], 'image': 'free-garden.jpg', 'art': 'leaf', 'cover': '#e4ecc4', 'spine': '#b9cf5e',
     'github': 'https://github.com/Ameth-Toledo/FreeGardenFront', 'extra': None},
    {'slug': 'fermest', 'title': 'FermEST', 'lines': ['Ferm', 'EST'],
     'desc': 'Algoritmo genético para optimizar parámetros de etanol. Procesamiento de residuos agroindustriales.',
     'techs': ['React', 'Python'], 'image': 'fermest.jpg', 'art': 'path', 'cover': '#e2daf0', 'spine': '#b4a6d8',
     'github': 'https://github.com/Ameth-Toledo/fermest', 'extra': ('web', 'https://fermest-three.vercel.app/')},
    {'slug': 'framearch', 'title': 'framearch', 'lines': ['frame', 'arch'],
     'desc': 'CLI que genera features con Screaming Architecture, MVVM o MVC para React, Vue, Svelte y Angular.',
     'techs': ['TypeScript'], 'image': 'framearch.jpg', 'art': 'days', 'cover': '#d3e6f1', 'spine': '#a3c8de',
     'github': 'https://github.com/Ameth-Toledo/framearch', 'extra': ('npm', 'https://www.npmjs.com/package/framearch')},
    {'slug': 'est-software', 'title': 'EST Software', 'lines': ['EST', 'Soft-', 'ware'],
     'desc': 'Plataforma de cursos de programación gratuitos.',
     'techs': ['Angular'], 'image': 'estsoftware.jpg', 'art': 'lamp', 'cover': '#d3e3d2', 'spine': '#8fb59a',
     'github': 'https://github.com/Ameth-Toledo/Software-EST', 'extra': ('web', 'https://est-software-eta.vercel.app/')},
]

# Certificaciones (datos tomados de cada PDF en amethdev.com), de la más reciente a la más antigua
CERT_PDF = 'https://www.amethdev.com/assets/pdf/'
CERTS = [
    {'slug': 'amenazas', 'issuer': 'Cisco', 'program': 'Networking Academy', 'title': 'Administración de Amenazas Cibernéticas',
     'detail': 'Curso completado', 'date': (2026, 5), 'file': 'Gestion_de_amenazas_ciberneticas.pdf'},
    {'slug': 'ciberseguridad', 'issuer': 'Cisco', 'program': 'Networking Academy', 'title': 'Introducción a Ciberseguridad',
     'detail': 'Curso completado', 'date': (2026, 5), 'file': 'Introducci%C3%B3n%20a%20Ciberseguridad.pdf'},
    {'slug': 'sistemas-operativos', 'issuer': 'Cisco', 'program': 'Networking Academy', 'title': 'Operating Systems Basics',
     'detail': 'Curso completado', 'date': (2025, 9), 'file': 'SistemasOperativos.pdf'},
    {'slug': 'networking', 'issuer': 'Cisco', 'program': 'Networking Academy', 'title': 'Networking Basics',
     'detail': 'Curso completado', 'date': (2025, 3), 'file': 'NetworkingBasics.pdf'},
    {'slug': 'cloud-architecting', 'issuer': 'AWS', 'program': 'Academy Graduate', 'title': 'Cloud Architecting',
     'detail': '60 horas', 'date': (2025, 3), 'file': 'AWS_Academy_Graduate___AWS_Academy_Cloud_Architecting.pdf'},
    {'slug': 'cloud-developing', 'issuer': 'AWS', 'program': 'Academy Graduate', 'title': 'Cloud Developing',
     'detail': '40 horas', 'date': (2024, 12), 'file': 'AWS_Academy_Graduate___AWS_Academy_Cloud_Developing.pdf'},
    {'slug': 'ux', 'issuer': 'Google', 'program': 'Career Certificates', 'title': 'Diseño de Experiencia del Usuario (UX)',
     'detail': '7 cursos', 'date': (2024, 8), 'file': 'UI-UXCertificado.pdf'},
    {'slug': 'cloud-foundations', 'issuer': 'AWS', 'program': 'Academy Graduate', 'title': 'Cloud Foundations',
     'detail': '20 horas', 'date': (2023, 10), 'file': 'AWS_Academy_Graduate___AWS_Academy_Cloud_Foundations.pdf'},
]
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']

# Sobre mí: **texto** sale resaltado. La primera frase va grande a la izquierda.
ABOUT_LEAD = 'Me apasiona construir aplicaciones web atractivas y escalables.'
ABOUT = [
    'Me especializo en desarrollo Front-End utilizando frameworks modernos como **React**, **Angular**, **Vue** y '
    '**Astro**, aunque también disfruto y comprendo el mundo del Back-End. Me considero un '
    '**Desarrollador Full Stack Junior** que ama aprender y explorar nuevas tecnologías.',
    'Actualmente estudio **Ingeniería en Software** en la **Universidad Politécnica de Chiapas** y siempre estoy en '
    'busca de oportunidades para crecer profesionalmente y colaborar en proyectos emocionantes. Disfruto convertir '
    'ideas en experiencias digitales reales y siempre busco escribir código limpio, eficiente y mantenible. ✨',
]
ABOUT_CLOSE = 'Ya sea magia en el Front-End o lógica en el Back-End, ¡me entrego al 100%! — y siempre programando con 💙 desde Chiapas 🇲🇽'
ABOUT_H = 430

# Portada: True pone tu foto (scripts/portrait.webp) delante del nombre y la carta vuelve a la esquina derecha
SHOW_PORTRAIT = False

LETTER = {
    'eyebrow': 'Una carta al mañana',
    'greeting': 'Querido mañana,',
    'stamp': ['Sellar', 'y enviar'],
    'counter': 'Carta',
    'messages': [
        ['Voy a escribir código limpio, de ese', 'que mañana todavía entienda.'],
        ['Voy a aprender algo nuevo sin miedo', 'a romper nada en el intento.'],
        ['Voy a terminar ese proyecto antes', 'de empezar el siguiente.'],
        ['Voy a hacer commit seguido y push', 'con la frente en alto.'],
    ],
}

SOCIALS = ['Portafolio', 'CV', 'LinkedIn', 'WhatsApp', 'Email', 'Instagram', 'Facebook']
LABELS = {'sobre-mi': ('01', 'Sobre mí'), 'proyectos': ('02', 'Proyectos'), 'stack': ('03', 'Stack'),
          'certificaciones': ('04', 'Certificaciones'), 'estadisticas': ('05', 'Estadísticas'),
          'conecta': ('06', 'Conecta conmigo')}

# ------------------------------------------------------------------ TEMA
PAGE, ACCENT, INK, MUTED, PAPER = '#f6f4f0', '#ff4829', '#171412', '#77716e', '#efe9df'


def b64(path):
    return base64.b64encode(path.read_bytes()).decode()


FONT_FILES = {'Inter': [('Inter.woff2', '900')],
              'Poppins': [(f'Poppins-{w}.woff2', w) for w in ('300', '400', '500', '600')],
              'Plex': [('IBMPlexMono.woff2', '400')]}


def fonts(*names):
    out = []
    for n in names:
      for f, wt in FONT_FILES[n]:
        out.append(f"@font-face{{font-family:'{n}';font-weight:{wt};src:url(data:font/woff2;base64,{b64(SCRIPTS / 'fonts' / f)}) format('woff2')}}")
    return '\n'.join(out)


BASE_CSS = f"""
.d{{font-family:'Inter',system-ui,sans-serif;font-weight:900}}
.s{{font-family:'Poppins',system-ui,sans-serif}}
.m{{font-family:'Plex',ui-monospace,monospace}}
.up{{text-transform:uppercase}}
"""

EASE = 'keySplines="0.16 1 0.3 1" calcMode="spline"'
E = escape


def anim(attr, frm, to, begin, dur, extra=''):
    return (f'<animate attributeName="{attr}" from="{frm}" to="{to}" begin="{begin}s" dur="{dur}s" '
            f'fill="freeze" {EASE} keyTimes="0;1" {extra}/>')


def rise(begin, dur=0.9, dy=14):
    """Fade + subida de entrada para un <g>."""
    return (f'<animate attributeName="opacity" from="0" to="1" begin="{begin}s" dur="{dur}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" '
            f'begin="{begin}s" dur="{dur}s" fill="freeze" {EASE} keyTimes="0;1"/>')


# ------------------------------------------------------------------ PORTADAS
def cover_art(kind):
    if kind == 'code':
        return ('<rect width="100" height="139" fill="#f3e1b5"/><rect x="14" y="70" width="72" height="50" rx="4" fill="#171412" opacity=".88"/>'
                '<circle cx="21" cy="76" r="1.6" fill="#ff9f80"/><circle cx="26" cy="76" r="1.6" fill="#e6b94f"/><circle cx="31" cy="76" r="1.6" fill="#b9cf5e"/>'
                '<path d="M21 88l5 4-5 4" fill="none" stroke="#e6b94f" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
                '<rect x="30" y="94" width="22" height="2.4" rx="1.2" fill="#f3e1b5"/><rect x="21" y="104" width="40" height="2.4" rx="1.2" fill="#f3e1b5" opacity=".5"/>'
                '<rect x="21" y="111" width="28" height="2.4" rx="1.2" fill="#f3e1b5" opacity=".5"/>')
    if kind == 'leaf':
        return ('<rect width="100" height="139" fill="#e4ecc4"/><circle cx="78" cy="34" r="9" fill="#f6f7e6"/>'
                '<rect y="118" width="100" height="21" fill="#c9d98a"/>'
                '<path d="M50 118V78" stroke="#8fa63a" stroke-width="2.4" stroke-linecap="round"/>'
                '<path d="M50 96c-16 0-24-10-24-22 14 0 24 8 24 22Z" fill="#b9cf5e"/>'
                '<path d="M50 88c14 0 22-9 22-20-13 0-22 7-22 20Z" fill="#a3bd45"/>'
                '<path d="M28 118c0-8 6-12 12-12s12 4 12 12Z" fill="#d6e2a0"/>')
    if kind == 'days':
        dots = ''.join(
            f'<circle cx="{20 + (i % 5) * 15}" cy="{84 + (i // 5) * 11}" r="{5 if i == 12 else 3.4}" '
            f'fill="{"#ff9f80" if i == 12 else "#a3c8de"}"/>' for i in range(20))
        return f'<rect width="100" height="139" fill="#d3e6f1"/>{dots}'
    if kind == 'lamp':
        return ('<rect width="100" height="139" fill="#d3e3d2"/><circle cx="70" cy="86" r="30" fill="#e6efdf"/>'
                '<circle cx="70" cy="86" r="14" fill="#f6efd9"/><rect x="12" y="112" width="56" height="10" rx="1.5" fill="#8fb59a"/>'
                '<rect x="18" y="102" width="46" height="10" rx="1.5" fill="#a9c8b1"/><rect x="14" y="92" width="40" height="10" rx="1.5" fill="#f2e9d6"/>'
                '<rect x="0" y="122" width="100" height="17" fill="#bcd4bd"/>')
    if kind == 'path':
        return ('<rect width="100" height="139" fill="#e2daf0"/><circle cx="84" cy="30" r="7" fill="#f6f1fb"/>'
                '<path d="M92 139c-10-14-34-14-30-28s24-12 14-26-46-6-50-18" fill="none" stroke="#b4a6d8" stroke-width="8" stroke-linecap="round"/>'
                '<g fill="#f6f1fb"><circle cx="79" cy="128" r="1.6"/><circle cx="65" cy="116" r="1.6"/><circle cx="73" cy="100" r="1.6"/>'
                '<circle cx="60" cy="88" r="1.6"/><circle cx="42" cy="82" r="1.6"/></g>')
    return ('<rect width="100" height="139" fill="#f8dccb"/><circle cx="50" cy="96" r="38" fill="#fbe7da"/>'
            '<path d="M20 96a30 30 0 0 1 60 0Z" fill="#ff9f80"/><rect y="96" width="100" height="43" fill="#f3c7ae"/>'
            '<rect x="14" y="104" width="72" height="2.4" rx="1.2" fill="#eab295"/><rect x="24" y="112" width="52" height="2.4" rx="1.2" fill="#eab295"/>'
            '<rect x="34" y="120" width="32" height="2.4" rx="1.2" fill="#eab295"/>')


def book(p, uid):
    """Tapa dura de 100x139: lomo naranja, cantos de hojas, portada con arte y título."""
    lines = ''.join(f'<text x="10" y="{24 + i * 14}" class="d" font-size="14" letter-spacing="0.2" fill="{INK}">{E(l)}</text>'
                    for i, l in enumerate(p['lines']))
    return (f'<clipPath id="cv{uid}"><rect width="100" height="139" rx="2"/></clipPath>'
            f'<rect x="4" y="3" width="100" height="139" rx="3" fill="{INK}" opacity=".18"/>'
            f'<rect x="2" y="2" width="100" height="139" rx="2" fill="#fbf9f5"/>'
            f'<rect x="3" y="2.6" width="98" height="0.6" fill="#e3d7c4"/><rect x="3" y="140" width="98" height="0.6" fill="#e3d7c4"/>'
            f'<g clip-path="url(#cv{uid})">{cover_art(p["art"])}'
            f'<rect width="7" height="139" fill="{p["spine"]}"/><rect x="7" width="1.2" height="139" fill="{INK}" opacity=".12"/>'
            f'{lines}<text x="10" y="132" class="m" font-size="5.5" letter-spacing="0.8" fill="{INK}" opacity=".7">AMETH TOLEDO</text></g>')


# ------------------------------------------------------------------ HERO
W, H = 1280, 800
TOP = 64              # la portada se recorta desde aquí (sin barra de navegación)
SPLASH_END = 3.0      # la tinta se abre
ENTER = 3.0           # entra la composición
SPOT_AT = 5.2         # aparece el reflector de tinta


def hero():
    portrait = b64(SCRIPTS / 'portrait.webp')
    # Geometría (sobre una retícula de 1280)
    first_size, last_size = 240, 245
    first_top, last_top = 112, 318
    cap = 0.727
    first_base = first_top + first_size * cap
    last_base = last_top + last_size * cap
    # Retrato recortado (sin fondo) como busto: la fila 430 de 720 de la foto cae justo en el borde inferior
    scale = (H - 250) / 432
    pw, ph = 528 * scale, 720 * scale
    px, py = 626 - pw / 2, 250

    def name(fill, stroke=None):
        st = f' stroke="{stroke}" stroke-width="2.2" stroke-linejoin="round"' if stroke else ''
        return (f'<text x="36" y="{first_base:.1f}" class="d" font-size="{first_size}" letter-spacing="4.8" fill="{fill}"{st}>{FIRST}</text>'
                f'<text x="1249" y="{last_base:.1f}" text-anchor="end" class="d" font-size="{last_size}" letter-spacing="4.9" fill="{fill}"{st}>{LAST}</text>')

    # --- navbar
    nav_items = []
    x = 640 - 150
    for i, label in enumerate(reversed(NAV_LEFT)):
        nav_items.append((label, x, 'end', label == 'Inicio'))
        x -= 120
    x = 640 + 150
    for label in NAV_RIGHT:
        nav_items.append((label, x, 'start', False))
        x += 120
    nav = ''.join(
        f'<text x="{x}" y="52" text-anchor="{a}" class="s" font-size="15" font-weight="500" fill="{INK}">{E(l)}</text>'
        + (f'<circle cx="{x - 22}" cy="64" r="3" fill="{ACCENT}"/>' if active else '')
        for l, x, a, active in nav_items)
    nav += (f'<text x="640" y="58" text-anchor="middle" class="d" font-size="30" fill="{INK}">{BRAND}<tspan fill="{ACCENT}">.</tspan></text>'
            f'<circle cx="46" cy="47" r="4" fill="{ACCENT}"><animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>'
            f'<text x="60" y="51" class="m up" font-size="11" letter-spacing="1.6" fill="{INK}">{E(STATUS[0])}'
            f'<tspan fill="{MUTED}"> / {E(STATUS[1])}</tspan></text>'
            f'<rect x="1096" y="27" width="148" height="42" rx="21" fill="{INK}"/>'
            f'<text x="1122" y="53" class="s" font-size="15" font-weight="500" fill="{PAGE}">{CTA}</text>'
            f'<circle cx="1222" cy="48" r="16" fill="{ACCENT}"/>'
            f'<path d="M1216 54 L1228 42 M1219 42 H1228 V51" stroke="{PAGE}" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<rect x="36" y="88" width="1208" height="1" fill="{INK}" opacity=".1"/>')

    # --- nombre: cada línea sube desde su máscara
    name_in = (
        f'<clipPath id="mf"><rect x="0" y="{first_top - 4}" width="{W}" height="{first_size * cap + 8:.0f}"/></clipPath>'
        f'<clipPath id="ml"><rect x="0" y="{last_top - 4}" width="{W}" height="{last_size * cap + 8:.0f}"/></clipPath>'
        f'<g clip-path="url(#mf)"><g transform="translate(0 200)">'
        f'<animateTransform attributeName="transform" type="translate" from="0 200" to="0 0" begin="{ENTER}s" dur="1.1s" fill="freeze" {EASE} keyTimes="0;1"/>'
        f'<text x="36" y="{first_base:.1f}" class="d" font-size="{first_size}" letter-spacing="4.8" fill="{INK}">{FIRST}</text></g></g>'
        f'<g clip-path="url(#ml)"><g transform="translate(0 200)">'
        f'<animateTransform attributeName="transform" type="translate" from="0 200" to="0 0" begin="{ENTER + 0.12}s" dur="1.1s" fill="freeze" {EASE} keyTimes="0;1"/>'
        f'<text x="1249" y="{last_base:.1f}" text-anchor="end" class="d" font-size="{last_size}" letter-spacing="4.9" fill="{INK}">{LAST}</text></g></g>')

    # --- retrato en arco con duotono de tinta
    filters = (
        '<filter id="duo" color-interpolation-filters="sRGB">'
        '<feColorMatrix type="saturate" values="0"/>'
        '<feComponentTransfer><feFuncR type="table" tableValues="0.09 0.94"/><feFuncG type="table" tableValues="0.08 0.91"/>'
        '<feFuncB type="table" tableValues="0.07 0.87"/></feComponentTransfer></filter>'
        '<filter id="duoInk" color-interpolation-filters="sRGB">'
        '<feColorMatrix type="saturate" values="0"/>'
        '<feComponentTransfer><feFuncR type="table" tableValues="1 0.97"/><feFuncG type="table" tableValues="0.28 0.94"/>'
        '<feFuncB type="table" tableValues="0.16 0.9"/></feComponentTransfer></filter>')
    photo = lambda f: (f'<image href="data:image/webp;base64,{portrait}" x="{px}" y="{py}" width="{pw}" height="{ph}" '
                       f'preserveAspectRatio="none" filter="url(#{f})"/>')
    # La foto original toca los bordes a partir de los hombros (61% de su altura): se acerca como busto para que
    # esa parte quede por debajo del borde inferior y no se vea el corte
    portrait_g = f'<g opacity="0">{rise(ENTER + 0.25, 1.2, 40)}{photo("duo")}</g>'

    # --- reflector de tinta: dentro del círculo el nombre queda en contorno naranja y la foto en tinta naranja
    wander = 'M300,250 C520,140 760,180 690,420 S330,520 420,330 S980,160 1040,420 S700,640 560,430 S240,140 300,250 Z'
    motion = f'<animateMotion path="{wander}" begin="{SPOT_AT}s" dur="16s" repeatCount="indefinite"/>'
    spot_name = (f'<clipPath id="spot"><circle r="0">'
                 f'<animate attributeName="r" values="0;118;118;96;118" keyTimes="0;.06;.5;.75;1" begin="{SPOT_AT}s" dur="16s" repeatCount="indefinite"/>'
                 f'{motion}</circle></clipPath>'
                 f'<g clip-path="url(#spot)"><rect width="{W}" height="{H}" fill="{PAGE}"/>{name("none", ACCENT)}</g>')
    spot_photo = (f'<g clip-path="url(#spot)">{photo("duoInk")}</g>'
                  f'<circle r="0" fill="{ACCENT}"><animate attributeName="r" values="0;5" begin="{SPOT_AT}s" dur=".4s" fill="freeze"/>{motion}</circle>')

    # --- intro (abajo a la izquierda)
    roles = ''
    for i, r in enumerate(ROLES):
        if i:
            roles += f'<tspan fill="{ACCENT}">  /  </tspan>'
        roles += E(r)
    intro = (f'<g opacity="0">{rise(ENTER + 0.5)}<text x="40" y="552" class="s up" font-size="11.5" font-weight="500" letter-spacing="1.8" fill="{INK}">{roles}</text></g>')
    for i, line in enumerate(HEADLINE):
        intro += (f'<g opacity="0">{rise(ENTER + 0.6 + i * 0.09)}<text x="40" y="{592 + i * 30}" class="s" font-size="26" '
                  f'font-weight="500" letter-spacing="-0.3" fill="{INK}">{E(line)}</text></g>')
    intro += (f'<rect x="40" y="680" width="0" height="2" fill="{ACCENT}">'
              f'<animate attributeName="width" from="0" to="52" begin="{ENTER + 0.95}s" dur=".9s" fill="freeze" {EASE} keyTimes="0;1"/></rect>')
    intro += (f'<g opacity="0">{rise(ENTER + 1.05)}' + ''.join(
        f'<text x="40" y="{712 + i * 23}" class="s" font-size="15" font-weight="300" fill="{MUTED}">{E(l)}</text>'
        for i, l in enumerate(DESCRIPTION)) + '</g>')

    # --- carrusel de proyectos (arriba a la derecha)
    n = len(PROJECTS)
    slot = 4.0
    cyc = n * slot
    fx, fy, fw, fh = 964, 110, 280, 160
    carousel = f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="12" fill="{PAPER}"/>'
    books_g, captions = '', ''
    for i, p in enumerate(PROJECTS):
        a, b = i / n, (i + 1) / n
        eps = 0.012
        # opacidad: aparece en su turno y se va al final
        keys = [0, a, a + 2 * eps, b - 2 * eps, b, 1] if a > 0 else [0, 2 * eps, b - 2 * eps, b, 1]
        vals = [0, 0, 1, 1, 0, 0] if a > 0 else [0, 1, 1, 0, 0]
        if b >= 1:
            keys, vals = [0, a, a + 2 * eps, 1 - 2 * eps, 1], [0, 0, 1, 1, 0]
        kts = ';'.join(f'{k:.4f}' for k in keys)
        vs = ';'.join(map(str, vals))
        op = f'<animate attributeName="opacity" values="{vs}" keyTimes="{kts}" dur="{cyc}s" begin="{ENTER + 0.6}s" repeatCount="indefinite"/>'
        tilt = [-4, 3, -2, 4, -3, 2][i % 6]
        books_g += (f'<g opacity="0">{op}<g transform="translate({fx + 30} {fy + 12}) rotate({tilt} 50 70) scale(.98)">{book(p, i)}</g>'
                    f'<g class="m up" font-size="10" letter-spacing="1.2" fill="{INK}">'
                    + ''.join(f'<text x="{fx + 150}" y="{fy + 62 + k * 18}">{E(t)}</text>' for k, t in enumerate(p['techs']))
                    + f'</g><text x="{fx + 150}" y="{fy + 40}" class="m" font-size="10" letter-spacing="1" fill="{MUTED}">0{i + 1} / 0{n}</text>'
                    f'<rect x="{fx + 150}" y="{fy + 104}" width="26" height="2" fill="{ACCENT}"/></g>')
        captions += (f'<g opacity="0">{op}<text x="{fx}" y="{fy + fh + 26}" class="s" font-size="17" font-weight="500" fill="{INK}">{E(p["title"])}'
                     f'<tspan class="m" font-size="10" letter-spacing="1.2" fill="{MUTED}" dx="10">/ {E(p["github"].rsplit("/", 1)[-1].lower())}</tspan></text></g>')
    carousel = (f'<g opacity="0">{rise(ENTER + 0.4)}{carousel}{books_g}'
                f'{captions}</g>')
    label = (f'<g opacity="0">{rise(ENTER + 0.4)}<text x="{fx}" y="{fy - 8}" class="s up" font-size="10.5" font-weight="600" '
             f'letter-spacing="2.4" fill="{MUTED}">Proyectos recientes</text></g>')

    # --- carta al mañana: abajo a la derecha con foto; sin foto ocupa todo el ancho junto a la intro
    L = LETTER
    if SHOW_PORTRAIT:
        lx, ly, sw, fs, l1y, l2y, tilt = 862, 536, 380, 17, 127, 157, -1.4
    else:
        lx, ly, sw, fs, l1y, l2y, tilt = 400, 520, 840, 31, 140, 186, -0.8
    msgs = L['messages']
    m_slot = 6.0
    m_cyc = m_slot * len(msgs)
    rule_w = sw - 50
    line_w = lambda t: min(rule_w, len(t) * fs * 0.56 + 6)   # ancho aproximado de la línea escrita (Poppins)
    letter = (f'<g transform="rotate({tilt} {lx + sw / 2} {ly + 140})">'
              f'<rect x="{lx + 4}" y="{ly + 12}" width="{sw}" height="300" rx="4" fill="{INK}" opacity=".10"/>'
              f'<rect x="{lx}" y="{ly}" width="{sw}" height="300" rx="4" fill="#fbf9f5"/>'
              + ''.join(f'<rect x="{lx + 24}" y="{ly + l1y + 6 + k * (l2y - l1y)}" width="{rule_w}" height="1" fill="{INK}" opacity=".07"/>' for k in range(5))
              + f'<text x="{lx + 24}" y="{ly + 34}" class="s up" font-size="10.5" font-weight="600" letter-spacing="2.4" fill="{MUTED}">{E(L["eyebrow"])}</text>'
              f'<text x="{lx + 24}" y="{ly + 82}" class="s" font-size="19" font-weight="500" fill="{INK}">{E(L["greeting"])}</text>')
    stamp_cx, stamp_cy = lx + sw - 50, ly + 52
    stamp_op = []
    typing = ''
    for i, (l1, l2) in enumerate(msgs):
        a = i / len(msgs)
        s = 1 / len(msgs)
        t = lambda f: a + s * f
        # línea 1 escribe de 5% a 35% del turno, línea 2 de 37% a 62%, se sostiene y se borra al 92%
        k1 = [0, t(.05), t(.35), t(.92), t(.95), 1]
        k2 = [0, t(.37), t(.62), t(.92), t(.95), 1]
        w1, w2 = line_w(l1), line_w(l2)
        v1, v2 = f'0;0;{w1:.0f};{w1:.0f};0;0', f'0;0;{w2:.0f};{w2:.0f};0;0'
        kt = lambda ks: ';'.join(f'{k:.4f}' for k in ks)
        op = f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt([0, t(.02), t(.05), t(.92), t(.95), 1])}" dur="{m_cyc}s" begin="{ENTER + 1.2}s" repeatCount="indefinite"/>'
        typing += (f'<clipPath id="t{i}a"><rect x="{lx + 24}" y="{ly + l1y - fs - 8}" height="{fs + 16}" width="0">'
                   f'<animate attributeName="width" values="{v1}" keyTimes="{kt(k1)}" dur="{m_cyc}s" begin="{ENTER + 1.2}s" repeatCount="indefinite"/></rect></clipPath>'
                   f'<clipPath id="t{i}b"><rect x="{lx + 24}" y="{ly + l2y - fs - 8}" height="{fs + 16}" width="0">'
                   f'<animate attributeName="width" values="{v2}" keyTimes="{kt(k2)}" dur="{m_cyc}s" begin="{ENTER + 1.2}s" repeatCount="indefinite"/></rect></clipPath>'
                   f'<g opacity="0">{op}'
                   f'<text x="{lx + 24}" y="{ly + l1y}" class="s" font-size="{fs}" fill="{INK}" clip-path="url(#t{i}a)">{E(l1)}</text>'
                   f'<text x="{lx + 24}" y="{ly + l2y}" class="s" font-size="{fs}" fill="{INK}" clip-path="url(#t{i}b)">{E(l2)}</text>'
                   f'<text x="{lx + 24}" y="{ly + (280 if SHOW_PORTRAIT else 256)}" class="m up" font-size="10" letter-spacing="1.4" fill="{MUTED}">{E(L["counter"])} {i + 1} / {len(msgs)}</text></g>')
        stamp_op += [(t(.62), .35), (t(.66), 1), (t(.92), 1), (t(.95), .35)]
    # caret que sigue la escritura
    caret_x, caret_k, caret_y, caret_yk = [], [], [], []
    cy1, cy2 = l1y - fs + 2, l2y - fs + 2
    for i, (l1, l2) in enumerate(msgs):
        a, s = i / len(msgs), 1 / len(msgs)
        w1, w2 = round(line_w(l1)), round(line_w(l2))
        for f, x, y in [(.05, 0, cy1), (.35, w1, cy1), (.37, 0, cy2), (.62, w2, cy2), (.92, w2, cy2), (.95, 0, cy1)]:
            caret_k.append(a + s * f)
            caret_x.append(x)
            caret_y.append(y)
    caret_k = [0] + caret_k + [1]
    caret_x = [0] + caret_x + [0]
    caret_y = [cy1] + caret_y + [cy1]
    kt = ';'.join(f'{k:.4f}' for k in caret_k)
    typing += (f'<rect x="{lx + 26}" y="{ly}" width="2" height="{fs + 4}" fill="{ACCENT}">'
               f'<animate attributeName="x" values="{";".join(str(lx + 26 + v) for v in caret_x)}" keyTimes="{kt}" dur="{m_cyc}s" begin="{ENTER + 1.2}s" repeatCount="indefinite"/>'
               f'<animate attributeName="y" values="{";".join(str(ly + v) for v in caret_y)}" keyTimes="{kt}" dur="{m_cyc}s" begin="{ENTER + 1.2}s" repeatCount="indefinite" calcMode="discrete"/>'
               f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
    sk = [0] + [k for k, _ in stamp_op] + [1]
    sv = [.35] + [v for _, v in stamp_op] + [.35]
    stamp = (f'<g transform="rotate(12 {stamp_cx} {stamp_cy})" opacity=".35">'
             f'<animate attributeName="opacity" values="{";".join(map(str, sv))}" keyTimes="{";".join(f"{k:.4f}" for k in sk)}" dur="{m_cyc}s" begin="{ENTER + 1.2}s" repeatCount="indefinite"/>'
             f'<circle cx="{stamp_cx}" cy="{stamp_cy}" r="36" fill="none" stroke="{ACCENT}" stroke-width="2"/>'
             f'<circle cx="{stamp_cx}" cy="{stamp_cy}" r="30" fill="none" stroke="{ACCENT}" stroke-width=".8" stroke-dasharray="2 3"/>'
             + ''.join(f'<text x="{stamp_cx}" y="{stamp_cy - 2 + k * 13}" text-anchor="middle" class="s up" font-size="9.5" font-weight="600" letter-spacing="1.4" fill="{ACCENT}">{E(t)}</text>'
                       for k, t in enumerate(L['stamp'])) + '</g>')
    letter = f'<g opacity="0">{rise(ENTER + 0.8, 1.0, 30)}{letter}{typing}{stamp}</g></g>'

    # --- splash de tinta: el nombre se traza, se inunda de naranja y la tinta se abre en círculo
    splash = (
        f'<mask id="hole"><rect width="{W}" height="{H}" fill="#fff"/><circle cx="640" cy="{TOP + (H - TOP) / 2:.0f}" r="0" fill="#000">'
        f'<animate attributeName="r" from="0" to="900" begin="{SPLASH_END - 0.7}s" dur="1s" fill="freeze" {EASE} keyTimes="0;1"/></circle></mask>'
        f'<clipPath id="wipe"><rect width="0" height="{H}">{anim("width", 0, W, 0.3, 1.3)}</rect></clipPath>'
        f'<clipPath id="flood"><circle cx="-200" cy="{TOP + (H - TOP) / 2:.0f}" r="120">{anim("cx", -200, 640, 1.2, 1.1)}{anim("r", 120, 760, 1.2, 1.1)}</circle></clipPath>'
        f'<g mask="url(#hole)"><rect y="{TOP}" width="{W}" height="{H - TOP}" rx="18" fill="{INK}"/>'
        f'<text x="40" y="{TOP + 40}" class="s up" font-size="11" font-weight="500" letter-spacing="2.2" fill="{PAGE}" opacity="0">'
        f'{anim("opacity", 0, .7, 0.1, 0.6)}' + f'<tspan fill="{ACCENT}">  /  </tspan>'.join(E(r) for r in ROLES) + '</text>'
        f'<g clip-path="url(#wipe)"><text x="640" y="{TOP + (H - TOP) / 2 + 90:.0f}" text-anchor="middle" class="d" font-size="270" letter-spacing="5" fill="none" stroke="{ACCENT}" stroke-width="2.4">{FIRST}</text></g>'
        f'<g clip-path="url(#flood)"><text x="640" y="{TOP + (H - TOP) / 2 + 90:.0f}" text-anchor="middle" class="d" font-size="270" letter-spacing="5" fill="{ACCENT}">{FIRST}</text></g>'
        f'</g>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H - TOP}" viewBox="0 {TOP} {W} {H - TOP}" role="img" aria-label="{BRAND} {LAST.title()}: {", ".join(ROLES)}">
<title>{FIRST} {LAST} | {" / ".join(ROLES)}</title>
<style>
{fonts("Inter", "Poppins", "Plex")}
{BASE_CSS}
</style>
<defs>{filters}<clipPath id="page"><rect y="{TOP}" width="{W}" height="{H - TOP}" rx="18"/></clipPath></defs>
<g clip-path="url(#page)">
<rect width="{W}" height="{H}" fill="{PAGE}"/>
{name_in}
{spot_name}
{portrait_g if SHOW_PORTRAIT else ''}
{spot_photo if SHOW_PORTRAIT else ''}
{label}{carousel}
{intro}
{letter}
{splash}
</g>
</svg>'''
    return svg


# ------------------------------------------------------------------ PIEZAS PEQUEÑAS
def project_card(p, i):
    """Tarjeta de proyecto: captura del proyecto, su libro flotando encima, descripción, stack y enlaces."""
    w, h = 420, 430
    n = len(PROJECTS)
    shot = b64(SCRIPTS / 'works' / p['image'])
    desc = textwrap.wrap(p['desc'], 46)
    techs = f'<tspan fill="{ACCENT}"> / </tspan>'.join(E(t) for t in p['techs'])
    links = ['GitHub'] + ([p['extra'][0].upper() if p['extra'][0] == 'npm' else 'Demo'] if p['extra'] else [])
    links_svg = ''.join(f'<tspan dx="{0 if k == 0 else 18}">{E(l)} ↗</tspan>' for k, l in enumerate(links))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{E(p['title'])}: {E(p['desc'])}">
<title>{E(p['title'])}</title>
<style>{fonts("Inter", "Poppins", "Plex")}{BASE_CSS}</style>
<defs><clipPath id="shot"><rect x="20" y="46" width="380" height="214" rx="8"/></clipPath></defs>
<rect width="{w}" height="{h}" rx="16" fill="{PAPER}"/>
<text x="20" y="30" class="m" font-size="10.5" letter-spacing="1.2" fill="{MUTED}">0{i + 1} / 0{n}</text>
<text x="400" y="30" text-anchor="end" class="m up" font-size="10.5" letter-spacing="1.2" fill="{INK}">{techs}</text>
<g clip-path="url(#shot)"><image href="data:image/jpeg;base64,{shot}" x="20" y="46" width="380" height="214" preserveAspectRatio="xMidYMin slice"/></g>
<rect x="20" y="46" width="380" height="214" rx="8" fill="none" stroke="{INK}" stroke-opacity=".12"/>
<g transform="translate(332 196)"><g>
<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="5s" begin="{i * 0.6}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" keyTimes="0;.5;1"/>
<g transform="rotate({[-6, 5, -4, 6, -5, 4][i % 6]} 34 47) scale(.66)">{book(p, i)}</g></g></g>
<text x="20" y="304" class="d" font-size="26" letter-spacing="0.2" fill="{INK}">{E(p['title'])}</text>
{''.join(f'<text x="20" y="{330 + k * 20}" class="s" font-size="14.5" font-weight="300" fill="{MUTED}">{E(l)}</text>' for k, l in enumerate(desc))}
<rect x="20" y="384" width="380" height="1" fill="{INK}" opacity=".1"/>
<text x="20" y="410" class="m up" font-size="11" letter-spacing="1.3" fill="{INK}">{links_svg}</text>
<circle cx="386" cy="406" r="14" fill="{INK}"/>
<path d="M381 411 L391 401 M384 401 H391 V408" stroke="{PAGE}" stroke-width="1.8" fill="none" stroke-linecap="round"/>
</svg>'''


def about_svg(dark):
    """Sobre mí en Poppins, sin fondo: una versión para el modo oscuro de GitHub y otra para el claro.
    El texto va en un foreignObject para que el navegador lo acomode en líneas."""
    head, body, strong, muted = (('#f2f0ea', '#b5b0a9', '#ffffff', '#8b8580') if dark
                                 else (INK, '#4a4542', INK, MUTED))
    line = 'rgba(255,255,255,.14)' if dark else 'rgba(23,20,18,.12)'
    import re
    w, h = 1280, ABOUT_H
    rich = lambda t: re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', E(t))
    paras = ''.join(f'<p>{rich(t)}</p>' for t in ABOUT)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Sobre mí: {E(ABOUT_LEAD)}">
<title>Sobre mí</title>
<style>{fonts("Poppins", "Plex")}
.wrap{{font-family:'Poppins',system-ui,sans-serif;color:{head};display:flex;gap:64px;padding:24px 4px 0;box-sizing:border-box;width:{w}px;height:{h}px}}
.lead{{flex:0 0 400px}}
.lead h2{{margin:0;font-size:33px;line-height:1.22;font-weight:500;letter-spacing:-0.5px}}
.lead .rule{{width:52px;height:2px;background:{ACCENT};margin:28px 0 18px}}
.lead .where{{font-family:'Plex',ui-monospace,monospace;font-size:11px;letter-spacing:1.6px;text-transform:uppercase;color:{muted}}}
.lead .where i{{font-style:normal;color:{ACCENT}}}
.body{{flex:1}}
.body p{{margin:0 0 18px;font-size:16.5px;line-height:1.75;font-weight:300;color:{body}}}
.body b{{font-weight:500;color:{strong}}}
.body .close{{margin-top:26px;padding-top:20px;border-top:1px solid {line};font-weight:500;color:{strong};font-size:17px}}
.emoji{{font-family:'Apple Color Emoji','Segoe UI Emoji','Noto Color Emoji',sans-serif}}
</style>
<foreignObject x="0" y="0" width="{w}" height="{h}">
<div xmlns="http://www.w3.org/1999/xhtml" class="wrap">
<div class="lead"><h2>{E(ABOUT_LEAD)}</h2><div class="rule"></div><div class="where">Based in <i>/</i> Chiapas, México</div></div>
<div class="body">{paras}<p class="close">{E(ABOUT_CLOSE)}</p></div>
</div>
</foreignObject>
</svg>'''


def cert_svg(c, i):
    """Tarjeta tipo diploma: emisor, sello con el año que gira lento, título, detalle y fecha."""
    w, h = 300, 230
    year, month = c['date']
    title = textwrap.wrap(c['title'], 22)
    stamp_cx, stamp_cy = 252, 50
    # Logo del emisor (scripts/logos/<emisor>.svg) a la izquierda de su nombre
    logo_src = (SCRIPTS / 'logos' / f"{c['issuer'].lower()}.svg").read_text()
    vb = re.search(r'viewBox="([^"]+)"', logo_src).group(1)
    inner = re.search(r'<svg[^>]*>(.*)</svg>', logo_src, re.S).group(1)
    logo = f'<svg x="24" y="25" width="32" height="32" viewBox="{vb}">{inner}</svg>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{E(c['title'])}, {E(c['issuer'])} {E(c['program'])}, {MESES[month - 1]} {year}">
<title>{E(c['title'])}</title>
<style>{fonts("Inter", "Poppins", "Plex")}{BASE_CSS}</style>
<rect width="{w}" height="{h}" rx="14" fill="{PAPER}"/>
<rect x="8" y="8" width="{w - 16}" height="{h - 16}" rx="9" fill="none" stroke="{INK}" stroke-opacity=".12" stroke-dasharray="3 4"/>
{logo}
<text x="66" y="40" class="d up" font-size="15" letter-spacing="0.6" fill="{INK}">{E(c['issuer'])}</text>
<text x="66" y="56" class="m up" font-size="9.5" letter-spacing="1.3" fill="{MUTED}">{E(c['program'])}</text>
<g transform="rotate(12 {stamp_cx} {stamp_cy})">
<g><animateTransform attributeName="transform" type="rotate" from="0 {stamp_cx} {stamp_cy}" to="360 {stamp_cx} {stamp_cy}" dur="{24 + i * 2}s" repeatCount="indefinite"/>
<circle cx="{stamp_cx}" cy="{stamp_cy}" r="27" fill="none" stroke="{ACCENT}" stroke-width=".9" stroke-dasharray="2 3"/></g>
<circle cx="{stamp_cx}" cy="{stamp_cy}" r="22" fill="none" stroke="{ACCENT}" stroke-width="1.6"/>
<text x="{stamp_cx}" y="{stamp_cy + 5}" text-anchor="middle" class="d" font-size="13" letter-spacing="0.4" fill="{ACCENT}">{year}</text></g>
{''.join(f'<text x="24" y="{112 + k * 25}" class="s" font-size="19" font-weight="600" letter-spacing="-0.2" fill="{INK}">{E(l)}</text>' for k, l in enumerate(title))}
<rect x="24" y="176" width="252" height="1" fill="{INK}" opacity=".1"/>
<text x="24" y="203" class="m up" font-size="10.5" letter-spacing="1.2" fill="{INK}">{E(c['detail'])}<tspan fill="{ACCENT}"> / </tspan><tspan fill="{MUTED}">{MESES[month - 1]} {year}</tspan></text>
<circle cx="264" cy="199" r="13" fill="{INK}"/>
<path d="M259.5 203.5 L268.5 194.5 M262 194.5 H268.5 V201" stroke="{PAGE}" stroke-width="1.7" fill="none" stroke-linecap="round"/>
</svg>'''


def label_svg(num, text):
    w, h = 1280, 64
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{E(text)}">
<title>{E(text)}</title>
<style>{fonts("Inter", "Plex")}{BASE_CSS}</style>
<rect width="{w}" height="{h}" rx="12" fill="{PAGE}"/>
<text x="26" y="42" class="d up" font-size="26" letter-spacing="0.6" fill="{INK}">{E(text)}</text>
<rect x="26" y="52" width="0" height="2" fill="{ACCENT}">{anim("width", 0, 48, 0.2, 1.2)}</rect>
<circle cx="{w - 30}" cy="32" r="4" fill="{ACCENT}"><animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>
</svg>'''


def social_svg(label):
    w = 46 + int(len(label) * 9.4) + 30
    h = 40
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{E(label)}">
<title>{E(label)}</title>
<style>{fonts("Plex")}{BASE_CSS}</style>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="{PAGE}" stroke="{INK}" stroke-width="1.5"/>
<text x="18" y="25" class="m up" font-size="12.5" letter-spacing="1.4" fill="{INK}">{E(label)}</text>
<circle cx="{w - 21}" cy="20" r="11" fill="{ACCENT}"/>
<path d="M{w - 25} 24 L{w - 17} 16 M{w - 23} 16 H{w - 17} V22" stroke="{PAGE}" stroke-width="1.6" fill="none" stroke-linecap="round"/>
</svg>'''


def main():
    ASSETS.mkdir(exist_ok=True)
    out = {'hero.svg': hero(), 'about-dark.svg': about_svg(True), 'about-light.svg': about_svg(False)}
    for i, p in enumerate(PROJECTS):
        out[f'project-{p["slug"]}.svg'] = project_card(p, i)
    for i, c in enumerate(CERTS):
        out[f'cert-{c["slug"]}.svg'] = cert_svg(c, i)
    for key, (num, text) in LABELS.items():
        out[f'label-{key}.svg'] = label_svg(num, text)
    for s in SOCIALS:
        out[f'social-{s.lower()}.svg'] = social_svg(s)
    for name, svg in out.items():
        (ASSETS / name).write_text(svg, encoding='utf-8')
        print(f'{name:32} {len(svg) / 1024:7.1f} KB')


if __name__ == '__main__':
    main()
