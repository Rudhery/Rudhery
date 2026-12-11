"""Gera as artes do README (assets/orbit/): preto, branco, laranja #ff7a3d, verde,
fonte Geist e animações em CSS/SMIL dentro dos próprios SVGs.

Uso:  pip install fonttools brotli
      python scripts/gerar_svgs.py

A Geist (OFL, scripts/fonts/) é recortada só com os caracteres de cada SVG e embutida,
porque o GitHub mostra SVG como <img> e não carrega fonte externa.
p-cay.svg mantém o padrão  >N</text><text ...>RELEASES</text>  que o update_readme.py atualiza.
"""
import base64
import io
import math
import re
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTES = Path(__file__).resolve().parent / 'fonts'
SAIDA = ROOT / 'assets' / 'orbit'

CARD, LINHA = '#0a0a0a', '#262626'
BRANCO, CINZA, CINZA2 = '#fff', '#a3a3a3', '#8f8f8f'
LARANJA, VERDE = '#ff7a3d', '#22c55e'
ESTRELA = 'M50 0C52 40 60 48 100 50C60 52 52 60 50 100C48 60 40 52 0 50C40 48 48 40 50 0Z'

_met = {}


def mede(texto, tam, mono=False, ls=0):
    nome = 'GeistMono-Variable.woff2' if mono else 'Geist-Variable.woff2'
    if nome not in _met:
        f = TTFont(FONTES / nome)
        _met[nome] = (f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm)
    cmap, hmtx, upm = _met[nome]
    return sum(hmtx[cmap[ord(c)]][0] for c in texto if ord(c) in cmap) * tam / upm + ls * len(texto)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def fonte(nome, texto):
    f = TTFont(FONTES / nome)
    op = subset.Options()
    op.flavor = 'woff2'
    op.layout_features = ['*']
    s = subset.Subsetter(op)
    s.populate(text=texto + ' ')
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = 'woff2'
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


CSS = """
.g{font-family:'Geist',system-ui,-apple-system,'Segoe UI',sans-serif}
.m{font-family:'Geist Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.f{opacity:0;animation:sobe .9s cubic-bezier(.22,1,.36,1) forwards}
@keyframes sobe{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
.tw{transform-box:fill-box;transform-origin:center;animation:tw 3.2s ease-in-out infinite}
@keyframes tw{0%,100%{transform:scale(.55) rotate(0);opacity:.55}50%{transform:scale(1) rotate(45deg);opacity:1}}
.pisca{animation:pisca 1.6s ease-in-out infinite}
@keyframes pisca{0%,100%{opacity:1}50%{opacity:.25}}
.brilho{animation:brilho 3.6s ease-in-out infinite}
@keyframes brilho{0%,100%{filter:drop-shadow(0 0 8px var(--c))}50%{filter:drop-shadow(0 0 26px var(--c))}}
.gira{animation:gira 60s linear infinite}
@keyframes gira{to{transform:rotate(360deg)}}
.fluxo{animation:fluxo 1.6s linear infinite}
@keyframes fluxo{to{stroke-dashoffset:-24}}
.risco{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:risco 1.6s cubic-bezier(.65,0,.35,1) forwards}
@keyframes risco{to{stroke-dashoffset:0}}
.c{transform-box:fill-box;transform-origin:center}
@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important;stroke-dashoffset:0!important}}
"""

DEFS = """
<filter id="grao"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0"/></filter>
<radialGradient id="pVerde" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#86efac"/><stop offset=".7" stop-color="#16a34a"/></radialGradient>
<radialGradient id="pLaranja" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ffc29e"/><stop offset=".7" stop-color="#e8571a"/></radialGradient>
<radialGradient id="pBranco" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#fff"/><stop offset=".8" stop-color="#9a9a9a"/></radialGradient>
<radialGradient id="pCinza" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#d4d4d4"/><stop offset=".8" stop-color="#525252"/></radialGradient>
<filter id="luz" x="-3" y="-3" width="7" height="7"><feGaussianBlur stdDeviation="5"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""


class Peca:
    def __init__(self, nome, w, h):
        self.nome, self.w, self.h = nome, w, h
        self.partes, self.defs, self.css, self.textos = [], [], [], []

    def add(self, *s):
        self.partes.extend(s)

    def t(self, x, y, s, tam, cor=BRANCO, peso=400, mono=False, ls=0, anchor=None, extra=''):
        self.textos.append(s)
        a = f' text-anchor="{anchor}"' if anchor else ''
        l = f' letter-spacing="{ls}"' if ls else ''
        return (f'<text x="{x}" y="{y}" class="{"m" if mono else "g"}" font-size="{tam}" font-weight="{peso}"'
                f' fill="{cor}"{l}{a}{extra}>{esc(s)}</text>')

    def fundo(self, raio=18, cor=CARD, borda=True, grao=.12):
        self.defs.append(f'<clipPath id="cl"><rect width="{self.w}" height="{self.h}" rx="{raio}"/></clipPath>')
        self.add(f'<rect width="{self.w}" height="{self.h}" rx="{raio}" fill="{cor}"/>')
        self._grao = (f'<g clip-path="url(#cl)" pointer-events="none"><rect width="{self.w}" height="{self.h}" filter="url(#grao)" '
                      f'opacity="{grao}" style="mix-blend-mode:overlay"/></g>')
        if borda:
            self._grao += f'<rect x=".5" y=".5" width="{self.w-1}" height="{self.h-1}" rx="{raio}" stroke="{LINHA}"/>'

    def salva(self):
        if hasattr(self, '_grao'):
            self.add(self._grao)
        texto = ''.join(self.textos)
        fontes = ''
        if texto:
            fontes = (f"@font-face{{font-family:'Geist';font-weight:100 900;src:url(data:font/woff2;base64,{fonte('Geist-Variable.woff2', texto)}) format('woff2')}}"
                      f"@font-face{{font-family:'Geist Mono';font-weight:100 900;src:url(data:font/woff2;base64,{fonte('GeistMono-Variable.woff2', texto)}) format('woff2')}}")
        doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" fill="none">\n'
               f'<style>{fontes}{CSS}{"".join(self.css)}</style>\n<defs>{DEFS}{"".join(self.defs)}</defs>\n'
               + '\n'.join(self.partes) + '\n</svg>\n')
        SAIDA.mkdir(parents=True, exist_ok=True)
        (SAIDA / self.nome).write_text(doc, encoding='utf-8', newline='\n')
        print(f'{self.nome:18} {len(doc)//1024:4} KB')


def estrela(x, y, tam, cor, atraso=0, dur=3.2):
    return (f'<g transform="translate({x} {y})"><g class="tw" style="animation-delay:{atraso}s;animation-duration:{dur}s">'
            f'<path transform="translate({-tam/2} {-tam/2}) scale({tam/100})" d="{ESTRELA}" fill="{cor}"/></g></g>')


def check(x, y, r=9, fundo='#16a34a', cor='#fff'):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fundo}"/>'
            f'<path d="M{x-r*.45} {y}l{r*.33} {r*.33} {r*.6}-{r*.7}" stroke="{cor}" stroke-width="{r*.24:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')


def elipse_girada(rx, ry, ang, n=90):
    """Caminho de uma elipse inclinada, amostrado em pontos, para o animateMotion não girar o texto."""
    a = math.radians(ang)
    pts = []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append(f'{x*math.cos(a)-y*math.sin(a):.1f} {x*math.sin(a)+y*math.cos(a):.1f}')
    return 'M' + 'L'.join(pts) + 'Z'


def raios(id_, k=1.0, cor='rgba(255,255,255,.26)'):
    linhas = ''.join(f'<line x1="0" y1="{-120*k:.0f}" x2="0" y2="{-340*k:.0f}" transform="rotate({i*5})"/>' for i in range(72))
    defs = (f'<radialGradient id="r{id_}"><stop offset=".33" stop-color="#000"/><stop offset=".45" stop-color="#fff"/>'
            f'<stop offset="1" stop-color="#000"/></radialGradient><mask id="m{id_}"><circle r="{350*k:.0f}" fill="url(#r{id_})"/></mask>')
    return f'<g mask="url(#m{id_})"><g class="gira" stroke="{cor}">{linhas}</g></g>', defs


def faixa(p, y, itens, tam=14, dur=34, ls=1.5):
    x, g = 0, []
    for s in itens:
        g.append(p.t(round(x, 1), 0, s, tam, BRANCO, 500, True, ls))
        x += mede(s, tam, True, ls) + 26
        g.append(f'<path transform="translate({x:.1f} {-tam*.62:.1f}) scale(.11)" d="{ESTRELA}" fill="{LARANJA}"/>')
        x += 37
    grupo = ''.join(g)
    nome = f'corre{len(p.css)}'
    p.css.append(f'.{nome}{{animation:{nome} {dur}s linear infinite}}@keyframes {nome}{{to{{transform:translateX(-{x:.1f}px)}}}}')
    return f'<g transform="translate(0 {y})"><g class="{nome}"><g>{grupo}</g><g transform="translate({x:.1f} 0)">{grupo}</g></g></g>'


def seq(p, nome, ciclo, ini, fim=92, dur=6, y=10):
    """Classe CSS que aparece em `ini`% do ciclo e some no fim (para cenas em loop)."""
    p.css.append(f'.{nome}{{opacity:0;animation:{nome} {ciclo}s cubic-bezier(.22,1,.36,1) infinite}}'
                 f'@keyframes {nome}{{0%,{ini}%{{opacity:0;transform:translateY({y}px)}}{ini+dur}%,{fim}%{{opacity:1;transform:none}}100%{{opacity:0;transform:none}}}}')
    return nome


# ================================================================== peças
def hero():
    p = Peca('hero.svg', 1200, 600)
    p.fundo(22, '#000', borda=False, grao=.14)
    # a arte da landing do Orbit: planeta verde, duas órbitas, raios girando e dois satélites
    cx, cy = 900, 262
    r, d = raios('h', 1.1)
    p.defs.append(d)
    p.add(f'<g transform="translate({cx} {cy})">{r}<g transform="rotate(-16)">'
          f'<ellipse rx="205" ry="69" stroke="rgba(255,255,255,.75)" stroke-width="1.5"/>'
          f'<ellipse rx="292" ry="99" stroke="rgba(255,255,255,.34)" stroke-dasharray="6 7" class="fluxo"/>'
          f'<path id="ha" d="M-205 0a205 69 0 1 0 410 0a205 69 0 1 0 -410 0"/>'
          f'<path id="hb" d="M-292 0a292 99 0 1 0 584 0a292 99 0 1 0 -584 0"/></g>'
          f'<circle r="54" fill="url(#pVerde)" class="brilho" style="--c:rgba(34,197,94,.85)"/>'
          f'<g transform="rotate(-16)"><circle r="7.5" fill="#fff" filter="url(#luz)"><animateMotion dur="10s" repeatCount="indefinite"><mpath href="#ha"/></animateMotion></circle>'
          f'<circle r="6.5" fill="{LARANJA}" filter="url(#luz)"><animateMotion dur="17s" begin="-6s" repeatCount="indefinite"><mpath href="#hb"/></animateMotion></circle></g></g>')
    p.add(estrela(700, 100, 40, BRANCO), estrela(1130, 440, 18, LARANJA, 1.3), estrela(1140, 80, 12, BRANCO, .6, 2.6))
    p.add(f'<g class="f"><circle cx="62" cy="98" r="4" fill="{VERDE}" class="pisca"/>'
          + p.t(76, 103, 'Go · Angular · .NET · Win32 · AI agents', 15, '#d4d4d4', 500, True) + '</g>')
    p.add(f'<g class="f" style="animation-delay:.15s">{p.t(52, 218, "Rudhery", 112, BRANCO, 600, ls=-5.5)}</g>')
    p.add(f'<g class="f" style="animation-delay:.3s">{p.t(52, 324, "Hotz.", 112, BRANCO, 600, ls=-5.5)}</g>')
    p.add(f'<g class="f" style="animation-delay:.5s">{p.t(58, 382, "Full-stack engineer, 17. I build products end to end:", 21, "#c4c4c4")}'
          f'{p.t(58, 412, "backend, web, desktop, and the details in between.", 21, "#c4c4c4")}</g>')
    p.add(f'<rect y="526" width="1200" height="74" fill="#000"/><line x1="0" x2="1200" y1="526.5" y2="526.5" stroke="#1a1a1a"/>')
    p.add(faixa(p, 569, ['GO', 'ANGULAR', 'TYPESCRIPT', '.NET', 'POSTGRESQL', 'REDIS', 'ELECTRON', 'WIN32', 'DOCKER',
                         'RABBITMQ', 'CLAUDE', 'MCP', 'WHATSAPP'], 15, 42))
    p.salva()


def nav(i, total, nome, rotulo, seta, ponto=None, claro=False):
    """Um pedaço da barra de navegação: os 5 lado a lado (20% cada) formam uma barra só."""
    W, H, R = 240, 72, 18
    p = Peca(nome, W, H)
    esq, dir_ = (R if i == 0 else 0), (R if i == total - 1 else 0)
    forma = (f'M{esq} .5H{W-dir_}' + (f'A{R} {R} 0 0 1 {W-.5} {R}' if dir_ else f'H{W}') + f'V{H-dir_-.5}'
             + (f'A{R} {R} 0 0 1 {W-dir_} {H-.5}' if dir_ else f'V{H-.5}') + f'H{esq}'
             + (f'A{R} {R} 0 0 1 .5 {H-esq}' if esq else 'H0') + f'V{esq}' + (f'A{R} {R} 0 0 1 {esq} .5' if esq else 'V.5') + 'Z')
    p.add(f'<path d="{forma}" fill="{BRANCO if claro else "#0a0a0a"}" stroke="{BRANCO if claro else "#262626"}"/>')
    if i and not claro:
        p.add(f'<path d="M.5 16V{H-16}" stroke="#262626"/>')
    cor = '#000' if claro else BRANCO
    x = 28
    if ponto:
        p.add(f'<circle cx="30" cy="36" r="4.5" fill="{ponto}" class="pisca"/>')
        x = 46
    p.add(f'<g class="f" style="animation-delay:{i*.08:.2f}s">' + p.t(x, 42, rotulo, 17, cor, 600, ls=-.3)
          + p.t(W - 26, 42, seta, 17, '#000' if claro else CINZA2, 500, True, anchor='end') + '</g>')
    p.salva()


def whoami():
    p = Peca('whoami.svg', 1200, 500)
    p.fundo(18, CARD)
    p.add(f'<path d="M0 56H1200" stroke="#1f1f1f"/>',
          '<circle cx="30" cy="28" r="6" fill="#3a3a3a"/><circle cx="50" cy="28" r="6" fill="#3a3a3a"/><circle cx="70" cy="28" r="6" fill="#3a3a3a"/>',
          p.t(600, 33, '§ 01 · whoami', 13, CINZA2, 500, True, anchor='middle'))
    # arte de fundo à direita
    r, d = raios('w', .55, 'rgba(255,255,255,.16)')
    p.defs.append(d)
    p.add(f'<g transform="translate(1010 280)">{r}<g transform="rotate(-16)"><ellipse rx="120" ry="40" stroke="rgba(255,255,255,.4)"/>'
          f'<ellipse rx="165" ry="56" stroke="rgba(255,255,255,.2)" stroke-dasharray="5 7" class="fluxo"/></g>'
          f'<circle r="26" fill="url(#pVerde)" class="brilho" style="--c:rgba(34,197,94,.8)"/></g>')
    fs, lh, cw = 19, 33, 19 * .6
    x0, y0 = 44, 104
    # (prompt?, texto, cor, início s)
    linhas = [(True, 'whoami', None, .3),
              (False, 'rudhery hotz · full-stack engineer · 17', BRANCO, 1.2),
              (True, 'cat focus.txt', None, 1.8),
              (False, '→ Go on PostgreSQL', VERDE, 2.9),
              (False, '→ Angular with signals', LARANJA, 3.05),
              (False, '→ Native Windows apps on the system compositor', BRANCO, 3.2),
              (False, '→ AI agents that work alongside people (APIs + MCP)', VERDE, 3.35),
              (True, 'echo $PHILOSOPHY', None, 3.9),
              (False, 'Clean architecture, fast interfaces, and the quiet', '#d4d4d4', 5.3),
              (False, 'polish that separates good products from great ones.', '#d4d4d4', 5.3)]
    for i, (prompt, txt, cor, ini) in enumerate(linhas):
        y = y0 + i * lh
        if prompt:
            p.add(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{ini}s" fill="freeze"/>'
                  + p.t(x0, y, '~', fs, CINZA2, 500, True) + p.t(x0 + 2 * cw, y, '$', fs, LARANJA, 500, True) + '</g>')
            x = x0 + 4 * cw
            vals = ';'.join(f'{k*cw:.1f}' for k in range(len(txt) + 1))
            p.defs.append(f'<clipPath id="d{i}"><rect x="{x}" y="{y-fs}" height="{fs+8}" width="0">'
                          f'<animate attributeName="width" begin="{ini+.3}s" dur="{len(txt)*.06:.2f}s" calcMode="discrete" values="{vals}" fill="freeze"/></rect></clipPath>')
            p.add(f'<g clip-path="url(#d{i})">{p.t(x, y, txt, fs, BRANCO, 500, True)}</g>')
        else:
            p.add(f'<g opacity="0"><set attributeName="opacity" to="1" begin="{ini}s" fill="freeze"/>{p.t(x0, y, txt, fs, cor, 400, True)}</g>')
    y = y0 + len(linhas) * lh
    p.add(f'<g opacity="0"><set attributeName="opacity" to="1" begin="5.8s" fill="freeze"/>'
          + p.t(x0, y, '~', fs, CINZA2, 500, True) + p.t(x0 + 2 * cw, y, '$', fs, LARANJA, 500, True)
          + f'<rect x="{x0+4*cw}" y="{y-fs+3}" width="{cw}" height="{fs+2}" fill="{LARANJA}" class="pisca"/></g>')
    p.salva()


def cabecalho(nome, num, titulo, sub):
    p = Peca(nome, 1200, 120)
    p.add('<rect width="1200" height="120" fill="#000"/>')
    p.add(f'<g class="f">{p.t(22, 44, num, 14, LARANJA, 500, True, 1.5)}</g>')
    wt = mede(titulo, 48, ls=-1.8)
    p.add(f'<g class="f" style="animation-delay:.1s">{p.t(20, 96, titulo, 48, BRANCO, 600, ls=-1.8)}'
          f'{p.t(round(36 + wt), 96, sub, 20, CINZA2)}</g>')
    p.add('<line x1="20" x2="1180" y1="118" y2="118" stroke="#262626" class="risco" style="--l:1160"/>')
    p.add(estrela(1166, 58, 16, LARANJA, .4))
    p.salva()


def texto_projeto(p, x, rotulo, titulo, frase, desc, stats, chips):
    p.add(f'<g class="f">{p.t(x, 70, rotulo, 13, CINZA2, 500, True, 2)}</g>')
    p.add(f'<g class="f" style="animation-delay:.1s">{p.t(x-2, 130, titulo, 60, BRANCO, 600, ls=-2.6)}</g>')
    p.add(f'<g class="f" style="animation-delay:.2s">{p.t(x, 172, frase, 22, "#d4d4d4", 500, ls=-.4)}</g>')
    p.add(f'<g class="f" style="animation-delay:.3s">' + ''.join(p.t(x, 212 + i * 27, s, 17, CINZA) for i, s in enumerate(desc)) + '</g>')
    yl = 212 + len(desc) * 27 + 10
    p.add(f'<line x1="{x}" x2="{x+520}" y1="{yl}" y2="{yl}" stroke="{LINHA}" class="risco" style="--l:520"/>')
    for i, (v, r) in enumerate(stats):
        xx = x + i * 180
        p.add(f'<g class="f" style="animation-delay:{.45+i*.1:.2f}s">{p.t(xx, yl+50, v, 36, BRANCO, 600, ls=-1.3)}'
              f'{p.t(xx+2, yl+76, r, 12, CINZA2, 500, True, 1.8)}</g>')
    xx, yc = x, yl + 104
    for i, c in enumerate(chips):
        w = mede(c, 12, True, 1) + 24
        if xx + w > x + 540:
            xx, yc = x, yc + 36
        p.add(f'<g class="f" style="animation-delay:{.7+i*.05:.2f}s"><rect x="{xx:.1f}" y="{yc}" width="{w:.1f}" height="28" rx="8" stroke="#333"/>'
              f'{p.t(round(xx+12, 1), yc+18, c, 12, BRANCO, 500, True, 1)}</g>')
        xx += w + 8


def nextchat():
    p = Peca('nextchat.svg', 1200, 540)
    p.fundo(20, CARD)
    texto_projeto(p, 48, 'PRIVATE · GO → DESKTOP', 'NextChat', 'One WhatsApp number, the whole team.',
                  ['A multi-user platform with per-agent login, sectors and',
                   'handoff, a built-in Kanban, scheduled messages, automations,',
                   'and an integrations API with webhooks and an MCP server,',
                   'so AI agents can take conversations and hand them back.'],
                  [('60+', 'RELEASES'), ('90+', 'MERGED PRS'), ('90', 'MIGRATIONS')],
                  ['GO', 'POSTGRESQL', 'ANGULAR', 'TAILWIND', 'ELECTRON', 'ASTRO'])
    # janela de mentira
    X, Y, W, H = 640, 44, 516, 452
    p.add(f'<rect x="{X-30}" y="0" width="{1200-X+30}" height="540" fill="url(#fade)"/>')
    p.defs.append('<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#22c55e" stop-opacity="0"/><stop offset="1" stop-color="#22c55e" stop-opacity=".07"/></linearGradient>')
    p.add(f'<g class="f" style="animation-delay:.2s">'
          f'<rect x="{X}" y="{Y}" width="{W}" height="{H}" rx="16" fill="#0f0f0f" stroke="#2a2a2a"/>'
          f'<path d="M{X} {Y+40}H{X+W}" stroke="#222"/>'
          f'<circle cx="{X+20}" cy="{Y+20}" r="5" fill="#3a3a3a"/><circle cx="{X+36}" cy="{Y+20}" r="5" fill="#3a3a3a"/><circle cx="{X+52}" cy="{Y+20}" r="5" fill="#3a3a3a"/>'
          + p.t(X + W / 2, Y + 25, 'NextChat · Support', 12, CINZA2, 500, True, anchor='middle')
          + f'<path d="M{X+168} {Y+40}V{Y+H}" stroke="#222"/>')
    nomes = [('Maria', VERDE, True), ('João', None, False), ('Ana', LARANJA, False), ('Carlos', None, False), ('Bia', None, False), ('Pedro', None, False)]
    for i, (n, ponto, ativo) in enumerate(nomes):
        y = Y + 56 + i * 62
        if ativo:
            p.add(f'<rect x="{X+8}" y="{y-6}" width="152" height="54" rx="10" fill="#1a1a1a"/>')
        p.add(f'<circle cx="{X+30}" cy="{y+20}" r="14" fill="{"url(#pVerde)" if ativo else "#262626"}"/>'
              + p.t(X + 52, y + 15, n, 13, BRANCO if ativo else '#d4d4d4', 500)
              + f'<rect x="{X+52}" y="{y+24}" width="{70 - i*5}" height="6" rx="3" fill="#2a2a2a"/>')
        if ponto:
            p.add(f'<circle cx="{X+148}" cy="{y+20}" r="4" fill="{ponto}" class="pisca"/>')
    p.add('</g>')
    # conversa em loop
    mx, cic = X + 184, 14
    bal = [('in', 'Hi! Is my order on the way?', 6),
           ('pill', 'Assigned to Sales · Ana', 16),
           ('out', 'Yes! It left 10 minutes ago.', 26),
           ('dots', '', 38),
           ('ai', 'Tracking link sent.', 50)]
    y = Y + 72
    for k, (tipo, txt, ini) in enumerate(bal):
        cls = seq(p, f'b{k}', cic, ini)
        if tipo == 'dots':
            p.css.append(f'.d{k}{{opacity:0;animation:d{k} {cic}s infinite}}@keyframes d{k}{{0%,{ini}%{{opacity:0}}{ini+3}%,{ini+11}%{{opacity:1}}{ini+12}%,100%{{opacity:0}}}}')
            p.add(f'<g class="d{k}"><rect x="{mx}" y="{y}" width="64" height="34" rx="14" fill="#1f1f1f"/>'
                  + ''.join(f'<circle cx="{mx+20+j*12}" cy="{y+17}" r="3.5" fill="{CINZA}" class="pisca" style="animation-duration:1s;animation-delay:{j*.18}s"/>' for j in range(3))
                  + '</g>')
            continue
        if tipo == 'pill':
            w = mede(txt, 11, True, .5) + 28
            cxp = mx + (W - 200) / 2
            p.add(f'<g class="{cls}"><rect x="{cxp - w/2:.1f}" y="{y}" width="{w:.1f}" height="26" rx="13" stroke="#333"/>'
                  + p.t(cxp, y + 17, txt, 11, CINZA, 500, True, .5, 'middle') + '</g>')
            y += 42
            continue
        w = mede(txt, 14) + 30
        if tipo == 'in':
            bx, fill, cor = mx, '#1f1f1f', BRANCO
        else:
            bx, fill, cor = X + W - 16 - w, '#14532d', BRANCO
        extra = ''
        if tipo == 'ai':
            y += 26
            extra = (f'<rect x="{X+W-16-118}" y="{y-26}" width="118" height="20" rx="10" fill="{LARANJA}"/>'
                     + p.t(X + W - 16 - 59, y - 12, 'AI AGENT · MCP', 10, '#000', 600, True, .8, 'middle'))
        p.add(f'<g class="{cls}">{extra}<rect x="{bx:.1f}" y="{y}" width="{w:.1f}" height="40" rx="14" fill="{fill}"/>'
              + p.t(round(bx + 15, 1), y + 25, txt, 14, cor) + '</g>')
        y += 56
    # caixa de digitar
    p.add(f'<rect x="{mx}" y="{Y+H-56}" width="{W-200}" height="40" rx="12" fill="#151515" stroke="#262626"/>'
          + p.t(mx + 16, Y + H - 31, 'Type a message', 13, '#5a5a5a')
          + f'<circle cx="{X+W-36}" cy="{Y+H-36}" r="13" fill="{VERDE}"/><path d="M{X+W-41} {Y+H-36}h9m-4-4 4 4-4 4" stroke="#000" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    p.salva()


def delivery():
    p = Peca('delivery.svg', 1200, 540)
    p.fundo(20, CARD)
    p.defs.append('<linearGradient id="fade2" x1="1" x2="0"><stop offset="0" stop-color="#ff7a3d" stop-opacity="0"/><stop offset="1" stop-color="#ff7a3d" stop-opacity=".08"/></linearGradient>')
    p.add('<rect width="560" height="540" fill="url(#fade2)"/>')
    # órbita grande atrás do celular
    p.add(f'<g transform="translate(290 270) rotate(-16)"><ellipse rx="250" ry="84" stroke="rgba(255,255,255,.18)" stroke-dasharray="5 7" class="fluxo"/>'
          f'<path id="dv" d="M-250 0a250 84 0 1 0 500 0a250 84 0 1 0 -500 0"/>'
          f'<circle r="6" fill="{LARANJA}" filter="url(#luz)"><animateMotion dur="12s" repeatCount="indefinite"><mpath href="#dv"/></animateMotion></circle></g>')
    PX, PY, PW, PH = 170, 36, 240, 468
    p.add(f'<g class="f" style="animation-delay:.15s">'
          f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="36" fill="#0d0d0d" stroke="#333" stroke-width="2"/>'
          f'<rect x="{PX+PW/2-40}" y="{PY+12}" width="80" height="22" rx="11" fill="#000"/>'
          + p.t(PX + 22, PY + 66, 'ORDER #2481', 11, CINZA2, 500, True, 1.2)
          + p.t(PX + 22, PY + 94, 'On its way', 22, BRANCO, 600, ls=-.6)
          + p.t(PX + 22, PY + 116, 'Arrives in ~12 min', 13, CINZA))
    # mapa
    MX, MY = PX + 14, PY + 134
    p.add(f'<rect x="{MX}" y="{MY}" width="{PW-28}" height="128" rx="16" fill="#141414"/>'
          + ''.join(f'<path d="M{MX} {MY+20+j*30}H{MX+PW-28}" stroke="#1c1c1c"/>' for j in range(4))
          + ''.join(f'<path d="M{MX+26+j*44} {MY}V{MY+128}" stroke="#1c1c1c"/>' for j in range(5)))
    rota = f'M{MX+24} {MY+104} C{MX+70} {MY+104} {MX+60} {MY+40} {MX+110} {MY+52} S{MX+170} {MY+30} {MX+188} {MY+26}'
    p.add(f'<path d="{rota}" stroke="#333" stroke-width="4" stroke-linecap="round"/>'
          f'<path d="{rota}" stroke="{LARANJA}" stroke-width="4" stroke-linecap="round" stroke-dasharray="260" stroke-dashoffset="260">'
          f'<animate attributeName="stroke-dashoffset" values="260;0;0" keyTimes="0;.75;1" dur="10s" repeatCount="indefinite"/></path>'
          f'<circle r="7" fill="#fff" stroke="{LARANJA}" stroke-width="3"><animateMotion dur="10s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.75;1" calcMode="linear" path="{rota}"/></circle>'
          f'<circle cx="{MX+188}" cy="{MY+26}" r="9" fill="{VERDE}" opacity=".25" class="c pisca"/><circle cx="{MX+188}" cy="{MY+26}" r="4" fill="{VERDE}"/>')
    # etapas
    etapas = ['Order received', 'Preparing', 'Out for delivery', 'Delivered']
    y0 = MY + 160
    p.add(f'<path d="M{PX+31} {y0}V{y0+3*42}" stroke="#2a2a2a" stroke-width="2"/>')
    p.add(f'<path d="M{PX+31} {y0}V{y0+3*42}" stroke="{LARANJA}" stroke-width="2" stroke-dasharray="126" stroke-dashoffset="126">'
          f'<animate attributeName="stroke-dashoffset" values="126;84;84;42;42;0;0" keyTimes="0;.12;.3;.42;.62;.74;1" dur="10s" repeatCount="indefinite"/></path>')
    for i, e in enumerate(etapas):
        y = y0 + i * 42
        ini = [0, 12, 42, 74][i]
        nome = seq(p, f'e{i}', 10, ini, 94, 3, 0)
        p.add(f'<circle cx="{PX+31}" cy="{y}" r="9" fill="#0d0d0d" stroke="#333" stroke-width="2"/>'
              f'<g class="{nome}">{check(PX+31, y, 9, LARANJA if i < 3 else VERDE, "#000")}</g>'
              + p.t(PX + 52, y + 5, e, 14, '#d4d4d4', 500))
    p.add(f'<rect x="{PX+14}" y="{PY+PH-58}" width="{PW-28}" height="40" rx="12" fill="#151515" stroke="#262626"/>'
          + check(PX + 36, PY + PH - 38, 8, VERDE, '#000')
          + p.t(PX + 52, PY + PH - 33, 'Paid with Pix', 13, BRANCO, 500)
          + p.t(PX + PW - 26, PY + PH - 33, 'R$ 48,90', 13, CINZA, 500, True, anchor='end'))
    p.add('</g>')
    texto_projeto(p, 620, 'PRIVATE · V2', 'Delivery Fácil', 'Online ordering, rebuilt from scratch.',
                  ['Each restaurant gets its own store: a step-by-step product',
                   'builder, Pix checkout, coupons, loyalty, favorites, and live',
                   'order tracking, synced in real time with the restaurant’s',
                   'own system and a WhatsApp bot.'],
                  [('400+', 'COMMITS ON V2'), ('100+', 'MERGED PRS'), ('14 → 22', 'ANGULAR')],
                  ['ANGULAR 22', 'TAILWIND', '.NET 8', 'MYSQL', 'REDIS', 'RABBITMQ', 'SIGNALR', 'PIX'])
    p.salva()


def lateral(nome, num, titulo, desc, tag, arte, stats=None):
    H = 180
    p = Peca(nome, 1200, H)
    p.fundo(18, CARD)
    p.defs.append(f'<clipPath id="art"><rect x="20" y="20" width="250" height="{H-40}" rx="12"/></clipPath>')
    p.add(f'<rect x="20" y="20" width="250" height="{H-40}" rx="12" fill="#000" stroke="#1f1f1f"/>')
    p.add(f'<g clip-path="url(#art)">{arte(p, 20, 20, 250, H - 40)}</g>')
    p.add(f'<g class="f">{p.t(304, 56, num, 13, LARANJA, 500, True, 1.5)}</g>')
    p.add(f'<g class="f" style="animation-delay:.1s">{p.t(302, 98, titulo, 34, BRANCO, 600, ls=-1.3)}</g>')
    p.add(f'<g class="f" style="animation-delay:.2s">' + ''.join(p.t(304, 128 + i * 23, s, 16, CINZA) for i, s in enumerate(desc)) + '</g>')
    tw = mede(tag, 12, True, 1.5) + 26
    xt = 1176 - tw
    p.add(f'<g class="f" style="animation-delay:.3s"><rect x="{xt:.1f}" y="32" width="{tw:.1f}" height="28" rx="8" stroke="#333"/>'
          f'{p.t(round(xt+13, 1), 50, tag, 12, BRANCO, 500, True, 1.5)}</g>')
    if stats:
        for i, (v, r) in enumerate(stats):
            x = 1176 - (len(stats) - i) * 150 + 20
            # padrão lido pelo update_readme.py: >N</text><text ...>RÓTULO</text>
            p.add(f'<g class="f" style="animation-delay:{.35+i*.1:.2f}s">{p.t(x, 124, v, 34, BRANCO, 600, ls=-1.2)}'
                  f'{p.t(x+2, 148, r, 12, CINZA2, 500, True, 1.8)}</g>')
    p.salva()


def arte_cay(p, x, y, w, h):
    cx = x + w / 2
    s = [f'<rect x="{x+20}" y="{y+16}" width="{w-40}" height="{h}" rx="14" fill="#0f0f0f" stroke="#262626"/>']
    for j in range(3):
        s.append(f'<rect x="{x+44}" y="{y+70+j*16}" width="{[120, 90, 140][j]}" height="6" rx="3" fill="#1f1f1f"/>')
    # ilha que cresce e encolhe
    s.append(f'<rect y="{y+28}" height="26" rx="13" fill="#000" stroke="#333">'
             f'<animate attributeName="width" values="64;64;176;176;64" keyTimes="0;.2;.32;.8;1" dur="6s" repeatCount="indefinite" calcMode="spline" keySplines=".65 0 .35 1;.65 0 .35 1;.65 0 .35 1;.65 0 .35 1"/>'
             f'<animate attributeName="x" values="{cx-32};{cx-32};{cx-88};{cx-88};{cx-32}" keyTimes="0;.2;.32;.8;1" dur="6s" repeatCount="indefinite" calcMode="spline" keySplines=".65 0 .35 1;.65 0 .35 1;.65 0 .35 1;.65 0 .35 1"/></rect>')
    p.css.append('.ilha{opacity:0;animation:ilha 6s infinite}@keyframes ilha{0%,30%{opacity:0}36%,76%{opacity:1}80%,100%{opacity:0}}')
    s.append(f'<g class="ilha"><circle cx="{cx-70}" cy="{y+41}" r="4" fill="{LARANJA}" class="pisca"/>'
             + p.t(cx - 60, y + 45, 'Now playing', 11, BRANCO, 500)
             + ''.join(f'<rect x="{cx+46+k*6}" y="{y+34}" width="3" height="14" rx="1.5" fill="{VERDE}" class="c eq" style="animation-delay:{k*.12}s"/>' for k in range(5))
             + '</g>')
    p.css.append('.eq{animation:eq .9s ease-in-out infinite alternate}@keyframes eq{from{transform:scaleY(.25)}to{transform:scaleY(1)}}')
    return ''.join(s)


def arte_folder(p, x, y, w, h):
    s = [f'<path d="M{x+26} {y+42}h30l8 8h40v56h-78z" fill="#1f1f1f" stroke="#333"/>',
         f'<path d="M{x+112} {y+78}h18m-6-6 6 6-6 6" stroke="{LARANJA}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>']
    cores = ['#2a2a2a', LARANJA, '#3a3a3a', VERDE, '#2a2a2a', '#fff']
    for i, c in enumerate(cores):
        gx, gy = x + 144 + (i % 3) * 30, y + 46 + (i // 3) * 32
        nome = seq(p, f'fh{i}', 5, 4 + i * 8, 88, 6, 0)
        p.css.append(f'.{nome}{{transform-box:fill-box;transform-origin:center}}')
        s.append(f'<rect class="{nome}" x="{gx}" y="{gy}" width="22" height="22" rx="6" fill="{c}" fill-opacity="{.9 if c not in ("#fff",) else .85}"/>')
    return ''.join(s)


def arte_nudge(p, x, y, w, h):
    s = [f'<g transform="translate({x+62} {y+70})"><g class="c sino">'
         f'<path d="M-16 10V-4a16 16 0 0 1 32 0v14l5 6h-42z" fill="#1f1f1f" stroke="#444" stroke-width="1.5"/>'
         f'<circle cy="22" r="4" fill="#444"/></g>'
         f'<circle cx="15" cy="-16" r="7" fill="{LARANJA}" class="c pop"/></g>']
    p.css.append('.sino{transform-origin:50% 0;animation:sino 3s ease-in-out infinite}'
                 '@keyframes sino{0%,60%,100%{transform:rotate(0)}66%{transform:rotate(16deg)}72%{transform:rotate(-14deg)}78%{transform:rotate(8deg)}84%{transform:rotate(-4deg)}}'
                 '.pop{animation:pop 3s ease infinite}@keyframes pop{0%,58%{transform:scale(0)}66%,100%{transform:scale(1)}}')
    msgs = [('Pay rent tomorrow', 10), ('3 tasks due today', 40)]
    for k, (m, ini) in enumerate(msgs):
        nome = seq(p, f'nd{k}', 6, ini, 90, 6, 0)
        mw = mede(m, 12) + 24
        s.append(f'<g class="{nome}"><rect x="{x+108}" y="{y+38+k*40}" width="{mw:.0f}" height="30" rx="12" fill="#14532d"/>'
                 + p.t(x + 120, y + 57 + k * 40, m, 12, BRANCO, 500) + '</g>')
    return ''.join(s)


def arte_legacy(p, x, y, w, h):
    s = [f'<rect x="{x+18}" y="{y+30}" width="96" height="80" fill="#3a3a3a"/>',
         f'<rect x="{x+18}" y="{y+30}" width="96" height="16" fill="#525252"/>',
         p.t(x + 24, y + 42, 'TForm1', 10, '#d4d4d4', 500, True),
         f'<rect x="{x+28}" y="{y+56}" width="76" height="12" fill="#262626" stroke="#6b6b6b"/>',
         f'<rect x="{x+60}" y="{y+82}" width="44" height="18" fill="#525252" stroke="#8f8f8f"/>',
         f'<path d="M{x+122} {y+70}H{x+142}" stroke="{LARANJA}" stroke-width="2" stroke-dasharray="4 4" class="fluxo"/>',
         f'<path d="M{x+138} {y+64}l6 6-6 6" stroke="{LARANJA}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
         f'<g class="f" style="animation-delay:.4s"><rect x="{x+152}" y="{y+30}" width="82" height="80" rx="12" fill="#111" stroke="#333"/>'
         f'<rect x="{x+162}" y="{y+42}" width="40" height="6" rx="3" fill="{LARANJA}"/>'
         f'<rect x="{x+162}" y="{y+56}" width="62" height="14" rx="5" fill="#1f1f1f"/>'
         f'<rect x="{x+162}" y="{y+78}" width="62" height="20" rx="7" fill="#fff"/></g>']
    return ''.join(s)


def arte_erp(p, x, y, w, h):
    s = []
    alt = [40, 62, 50, 78, 66, 92]
    for i, a in enumerate(alt):
        bx = x + 34 + i * 32
        cor = LARANJA if i == len(alt) - 1 else '#2f2f2f'
        s.append(f'<rect x="{bx}" y="{y+118-a}" width="20" height="{a}" rx="4" fill="{cor}" class="c barra" style="animation-delay:{i*.12}s"/>')
    p.css.append('.barra{transform-origin:50% 100%;animation:barra 5s cubic-bezier(.22,1,.36,1) infinite}'
                 '@keyframes barra{0%{transform:scaleY(0)}18%,88%{transform:scaleY(1)}100%{transform:scaleY(0)}}')
    s.append(f'<path d="M{x+44} {y+70}L{x+76} {y+52}L{x+108} {y+60}L{x+140} {y+36}L{x+172} {y+44}L{x+204} {y+20}" stroke="{VERDE}" stroke-width="2" class="risco" style="--l:240"/>')
    return ''.join(s)


def stack():
    W, H = 1200, 620
    p = Peca('stack.svg', W, H)
    p.fundo(20, '#000', borda=True)
    import random
    rnd = random.Random(7)
    for _ in range(70):
        p.add(f'<circle cx="{rnd.uniform(10, W-10):.0f}" cy="{rnd.uniform(110, H-10):.0f}" r="{rnd.choice([.8, 1, 1.3])}" fill="#fff" opacity="{rnd.uniform(.15, .5):.2f}"/>')
    p.add(f'<g class="f">{p.t(40, 54, "§ 04", 14, LARANJA, 500, True, 1.5)}</g>')
    p.add(f'<g class="f" style="animation-delay:.08s">{p.t(38, 102, "Stack", 48, BRANCO, 600, ls=-1.8)}{p.t(186, 102, "a constellation of the tools I ship with", 20, CINZA2)}</g>')
    grupos = [('Frontend', ['ANGULAR', 'TYPESCRIPT', 'TAILWIND CSS', 'VITEST', 'ASTRO'], BRANCO, 50, 160),
              ('Backend', ['GO', 'C# / .NET', 'NODE.JS'], LARANJA, 440, 170),
              ('Database', ['POSTGRESQL', 'MYSQL', 'REDIS', 'SQLITE'], BRANCO, 840, 160),
              ('Desktop & Mobile', ['ELECTRON', 'WIN32', 'FLUTTER', 'DART'], BRANCO, 50, 400),
              ('Infra & DevOps', ['DOCKER', 'NGINX', 'RABBITMQ', 'GITHUB ACTIONS', 'SENTRY', 'GRAFANA'], BRANCO, 440, 380),
              ('AI & Messaging', ['CLAUDE', 'MCP', 'WHATSAPP'], VERDE, 840, 410)]
    atraso = .2
    for gi, (nome, itens, cor, gx, gy) in enumerate(grupos):
        p.add(f'<g class="f" style="animation-delay:{atraso:.2f}s"><circle cx="{gx+6}" cy="{gy-6}" r="4" fill="{cor}"' + (' class="pisca"' if cor != BRANCO else '') + '/>'
              + p.t(gx + 18, gy, nome, 20, BRANCO, 600, ls=-.4) + p.t(gx + 310, gy, f'0{gi+1}', 12, CINZA2, 500, True, anchor='end') + '</g>')
        pts = []
        for i, it in enumerate(itens):
            col = i % 2
            px = gx + 14 + col * 150 + rnd.uniform(-6, 6)
            py = gy + 36 + i * (150 / max(len(itens), 4)) + rnd.uniform(-4, 4)
            pts.append((px, py, it))
        caminho = 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b, _ in pts)
        comp = sum(math.dist(pts[i][:2], pts[i+1][:2]) for i in range(len(pts) - 1))
        p.add(f'<path d="{caminho}" stroke="{cor}" stroke-opacity=".35" class="risco" style="--l:{comp:.0f};animation-delay:{atraso+.2:.2f}s"/>')
        for i, (px, py, it) in enumerate(pts):
            tam = 16 if i == 0 else 12
            p.add(estrela(round(px, 1), round(py, 1), tam, cor if (i == 0 or cor != BRANCO) else '#d4d4d4', (gi + i) * .37 % 3))
            p.add(f'<g class="f" style="animation-delay:{atraso+.25+i*.08:.2f}s">{p.t(round(px+14, 1), round(py+5, 1), it, 14, "#e5e5e5", 500, True, 1)}</g>')
        atraso += .15
    p.salva()


def contato():
    p = Peca('contact.svg', 1200, 380)
    p.fundo(20, '#000', borda=False, grao=.14)
    r, d = raios('ct', .6)
    p.defs.append(d)
    p.add(f'<g transform="translate(1000 150)">{r}<g transform="rotate(-16)"><ellipse rx="114" ry="38" stroke="rgba(255,255,255,.7)"/>'
          f'<ellipse rx="162" ry="55" stroke="rgba(255,255,255,.3)" stroke-dasharray="5 7" class="fluxo"/>'
          f'<path id="ca" d="M-114 0a114 38 0 1 0 228 0a114 38 0 1 0 -228 0"/>'
          f'<circle r="5" fill="#fff" filter="url(#luz)"><animateMotion dur="8s" repeatCount="indefinite"><mpath href="#ca"/></animateMotion></circle></g>'
          f'<circle r="34" fill="url(#pLaranja)" class="brilho" style="--c:rgba(255,122,61,.8)"/></g>')
    p.add(estrela(760, 80, 28, BRANCO), estrela(1160, 280, 14, LARANJA, 1))
    p.add(f'<g class="f">{p.t(44, 66, "§ 05 / CONTACT", 14, LARANJA, 500, True, 1.5)}</g>')
    p.add(f'<g class="f" style="animation-delay:.15s">{p.t(40, 148, "Let’s build something.", 68, BRANCO, 600, ls=-3)}</g>')
    p.add(f'<g class="f" style="animation-delay:.3s">{p.t(44, 194, "Open to collaborations, opportunities, and tech conversations.", 21, CINZA)}</g>')
    p.add(f'<g class="f" style="animation-delay:.45s"><rect x="44" y="222" width="312" height="48" rx="12" fill="#fff"/>'
          + p.t(200, 251, 'rudhery.hotz@outlook.com', 15, '#000', 600, True, anchor='middle') + '</g>')
    p.add(f'<rect y="312" width="1200" height="68" fill="#000"/><line x1="0" x2="1200" y1="312.5" y2="312.5" stroke="#1a1a1a"/>')
    p.add(faixa(p, 352, ['OPEN TO COLLABORATIONS', 'OPPORTUNITIES', 'TECH CONVERSATIONS', 'SAY HI'], 14, 26))
    p.salva()


def numeros_cay():
    """Mantém os números atuais do Cay (o update_readme.py os atualiza depois)."""
    for arq in [SAIDA / 'p-cay.svg', *sorted((ROOT / 'assets' / 'themes').glob('*/p-cay.svg'))]:
        if arq.exists():
            txt = arq.read_text(encoding='utf-8')
            rel = re.search(r'>([^<]*)</text><text[^>]*>RELEASES<', txt)
            dl = re.search(r'>([^<]*)</text><text[^>]*>DOWNLOADS<', txt)
            if rel and dl:
                return rel.group(1), dl.group(1)
    return '0', '0'


if __name__ == '__main__':
    rel, dl = numeros_cay()
    hero()
    nav(0, 5, 'nav-nextchat.svg', 'NextChat', '↗', VERDE)
    nav(1, 5, 'nav-delivery.svg', 'Delivery Fácil', '↗', LARANJA)
    nav(2, 5, 'nav-projects.svg', 'Projects', '↓')
    nav(3, 5, 'nav-stack.svg', 'Stack', '↓')
    nav(4, 5, 'nav-email.svg', 'Email', '→', claro=True)
    whoami()
    cabecalho('h-work.svg', '§ 02', 'Selected work', 'shipped and in production')
    nextchat()
    delivery()
    cabecalho('h-more.svg', '§ 03', 'More projects', 'built on the side')
    lateral('p-cay.svg', '03', 'Cay', ['A native Dynamic Island for Windows,', 'on raw Win32 and Windows.UI.Composition.'],
            'WIN32 · OPEN SOURCE', arte_cay, [(rel, 'RELEASES'), (dl, 'DOWNLOADS')])
    lateral('p-folderhub.svg', '04', 'FolderHub', ['A folder is the configuration. A Windows 11 launcher', 'that turns any folder of shortcuts into a visual hub.'],
            'WINDOWS 11', arte_folder)
    lateral('p-nudge.svg', '05', 'nudge', ['A self-hosted life hub that nudges you on WhatsApp', 'about tasks, finances, and notes.'],
            'SELF-HOSTED', arte_nudge)
    lateral('p-legacy.svg', '06', 'Legacy modernization', ['Moving a 10-year-old Pascal / Delphi system', 'to the web with C# and Angular.'],
            'DELPHI → WEB', arte_legacy)
    lateral('p-erp.svg', '07', 'ERP', ['A business management system.'], 'BUSINESS', arte_erp)
    stack()
    contato()
