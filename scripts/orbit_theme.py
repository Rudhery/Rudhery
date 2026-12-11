"""Gera o tema "orbit" (assets/themes/orbit/): preto, branco, laranja #ff7a3d,
planeta verde, fonte Geist e animações em CSS/SMIL dentro dos próprios SVGs.

Uso:  pip install fonttools brotli
      python scripts/orbit_theme.py
      python scripts/set_theme.py orbit

A Geist (OFL, scripts/fonts/) é recortada só com os caracteres de cada SVG e embutida,
porque o GitHub mostra SVG como <img> e não carrega fonte externa.
p-cay.svg mantém o padrão  >N</text><text ...>RELEASES</text>  usado por update_readme.py.
"""
import base64
import io
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTES = Path(__file__).resolve().parent / 'fonts'
SAIDA = ROOT / 'assets' / 'themes' / 'orbit'

BG, CARD, LINHA = '#000', '#0a0a0a', '#262626'
BRANCO, CINZA, CINZA2 = '#fff', '#a3a3a3', '#8f8f8f'
LARANJA, VERDE = '#ff7a3d', '#22c55e'
ESTRELA = 'M50 0C52 40 60 48 100 50C60 52 52 60 50 100C48 60 40 52 0 50C40 48 48 40 50 0Z'

_metricas = {}


def mede(texto, tam, mono=False, ls=0):
    nome = 'GeistMono-Variable.woff2' if mono else 'Geist-Variable.woff2'
    if nome not in _metricas:
        f = TTFont(FONTES / nome)
        _metricas[nome] = (f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm)
    cmap, hmtx, upm = _metricas[nome]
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


CSS = f"""
.g{{font-family:'Geist',system-ui,-apple-system,'Segoe UI',sans-serif}}
.m{{font-family:'Geist Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.f{{opacity:0;animation:sobe .9s cubic-bezier(.22,1,.36,1) forwards}}
@keyframes sobe{{from{{opacity:0;transform:translateY(16px)}}to{{opacity:1;transform:none}}}}
.tw{{transform-box:fill-box;transform-origin:center;animation:tw 3.2s ease-in-out infinite}}
@keyframes tw{{0%,100%{{transform:scale(.55) rotate(0);opacity:.55}}50%{{transform:scale(1) rotate(45deg);opacity:1}}}}
.pisca{{animation:pisca 1.6s ease-in-out infinite}}
@keyframes pisca{{0%,100%{{opacity:1}}50%{{opacity:.25}}}}
.brilho{{animation:brilho 3.6s ease-in-out infinite}}
@keyframes brilho{{0%,100%{{filter:drop-shadow(0 0 8px var(--c))}}50%{{filter:drop-shadow(0 0 24px var(--c))}}}}
.gira{{animation:gira 60s linear infinite}}
@keyframes gira{{to{{transform:rotate(360deg)}}}}
.fluxo{{animation:fluxo 1.6s linear infinite}}
@keyframes fluxo{{to{{stroke-dashoffset:-24}}}}
.risco{{animation:risco 1.4s cubic-bezier(.65,0,.35,1) forwards}}
@keyframes risco{{from{{stroke-dashoffset:var(--l)}}to{{stroke-dashoffset:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}}}
"""

DEFS_BASE = f'''
<filter id="grao"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0"/></filter>
<radialGradient id="pVerde" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#86efac"/><stop offset=".7" stop-color="#16a34a"/></radialGradient>
<radialGradient id="pLaranja" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ffc29e"/><stop offset=".7" stop-color="#e8571a"/></radialGradient>
<radialGradient id="pBranco" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#fff"/><stop offset=".8" stop-color="#9a9a9a"/></radialGradient>
<filter id="luz" x="-3" y="-3" width="7" height="7"><feGaussianBlur stdDeviation="5"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
'''


class Peca:
    def __init__(self, nome, w, h):
        self.nome, self.w, self.h = nome, w, h
        self.partes, self.defs, self.css, self.textos = [], [], [], []

    def add(self, s):
        self.partes.append(s)

    def txt(self, x, y, s, tam, cor=BRANCO, peso=400, mono=False, ls=0, anchor=None, extra=''):
        self.textos.append(s)
        a = f' text-anchor="{anchor}"' if anchor else ''
        l = f' letter-spacing="{ls}"' if ls else ''
        return (f'<text x="{x}" y="{y}" class="{"m" if mono else "g"}" font-size="{tam}" font-weight="{peso}"'
                f' fill="{cor}"{l}{a}{extra}>{esc(s)}</text>')

    def salva(self):
        texto = ''.join(self.textos)
        fontes = ''
        if texto:
            fontes = (f"@font-face{{font-family:'Geist';font-weight:100 900;src:url(data:font/woff2;base64,{fonte('Geist-Variable.woff2', texto)}) format('woff2')}}"
                      f"@font-face{{font-family:'Geist Mono';font-weight:100 900;src:url(data:font/woff2;base64,{fonte('GeistMono-Variable.woff2', texto)}) format('woff2')}}")
        doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" fill="none">\n'
               f'<style>{fontes}{CSS}{"".join(self.css)}</style>\n<defs>{DEFS_BASE}{"".join(self.defs)}</defs>\n'
               + '\n'.join(self.partes) + '\n</svg>\n')
        SAIDA.mkdir(parents=True, exist_ok=True)
        (SAIDA / self.nome).write_text(doc, encoding='utf-8', newline='\n')
        print(f'{self.nome:18} {len(doc)//1024:4} KB')


def fundo(p, raio=0, cor=BG, grao=.12):
    p.defs.append(f'<clipPath id="cl"><rect width="{p.w}" height="{p.h}" rx="{raio}"/></clipPath>')
    p.add(f'<rect width="{p.w}" height="{p.h}" rx="{raio}" fill="{cor}"/>')
    return f'<g clip-path="url(#cl)"><rect width="{p.w}" height="{p.h}" filter="url(#grao)" opacity="{grao}" style="mix-blend-mode:overlay"/></g>'


def estrela(x, y, tam, cor, atraso=0, dur=3.2):
    return (f'<g transform="translate({x} {y})"><g class="tw" style="animation-delay:{atraso}s;animation-duration:{dur}s">'
            f'<path transform="translate({-tam/2} {-tam/2}) scale({tam/100})" d="{ESTRELA}" fill="{cor}"/></g></g>')


def elipse(rx, ry):
    return f'M{-rx} 0a{rx} {ry} 0 1 0 {2*rx} 0a{rx} {ry} 0 1 0 {-2*rx} 0'


def orbita(id_, cx, cy, r, planeta='pVerde', brilho='rgba(34,197,94,.8)', raios=True, esc_=1.0, sat2=True, inclina=-16):
    """A arte de órbita da landing do Orbit, em escala `esc_`."""
    k = esc_
    rx1, ry1, rx2, ry2 = 190 * k, 64 * k, 270 * k, 92 * k
    s = [f'<g transform="translate({cx} {cy})">']
    if raios:
        linhas = ''.join(f'<line x1="0" y1="{-120*k}" x2="0" y2="{-330*k}" transform="rotate({i*5})"/>' for i in range(72))
        s.append(f'<g mask="url(#m{id_})"><g class="gira" stroke="rgba(255,255,255,.28)">{linhas}</g></g>')
    s.append(f'<g transform="rotate({inclina})"><ellipse rx="{rx1}" ry="{ry1}" stroke="rgba(255,255,255,.75)" stroke-width="1.5"/>'
             f'<ellipse rx="{rx2}" ry="{ry2}" stroke="rgba(255,255,255,.36)" stroke-dasharray="6 6" class="fluxo"/>'
             f'<path id="a{id_}" d="{elipse(rx1, ry1)}"/><path id="b{id_}" d="{elipse(rx2, ry2)}"/></g>')
    s.append(f'<circle r="{r}" fill="url(#{planeta})" class="brilho" style="--c:{brilho}"/>')
    s.append(f'<g transform="rotate({inclina})"><circle r="{max(3.5, 7*k)}" fill="#fff" filter="url(#luz)">'
             f'<animateMotion dur="10s" repeatCount="indefinite"><mpath href="#a{id_}"/></animateMotion></circle>')
    if sat2:
        s.append(f'<circle r="{max(3, 6*k)}" fill="{LARANJA}" filter="url(#luz)"><animateMotion dur="16s" begin="-6s" repeatCount="indefinite">'
                 f'<mpath href="#b{id_}"/></animateMotion></circle>')
    s.append('</g></g>')
    defs = (f'<radialGradient id="r{id_}"><stop offset=".33" stop-color="#000"/><stop offset=".45" stop-color="#fff"/>'
            f'<stop offset="1" stop-color="#000"/></radialGradient><mask id="m{id_}"><circle r="{340*k}" fill="url(#r{id_})"/></mask>')
    return ''.join(s), defs


def faixa(p, y, itens, tam=15, dur=34, mono=True, cor=BRANCO, sep=LARANJA, h=None, ls=1.5):
    """Texto correndo com estrelinhas laranja entre os itens."""
    x, g = 0, []
    for s in itens:
        g.append(p.txt(round(x, 1), 0, s, tam, cor, 500, mono, ls if mono else 0))
        x += mede(s, tam, mono, ls if mono else 0) + 26
        g.append(f'<path transform="translate({x:.1f} {-tam*.62:.1f}) scale(.11)" d="{ESTRELA}" fill="{sep}"/>')
        x += 11 + 26
    grupo = ''.join(g)
    nome = f'corre{len(p.css)}'
    p.css.append(f'.{nome}{{animation:{nome} {dur}s linear infinite}}@keyframes {nome}{{to{{transform:translateX(-{x:.1f}px)}}}}')
    return f'<g transform="translate(0 {y})"><g class="{nome}"><g>{grupo}</g><g transform="translate({x:.1f} 0)">{grupo}</g></g></g>'


# ------------------------------------------------------------------ peças
def banner():
    p = Peca('banner.svg', 1200, 600)
    grao = fundo(p, 0)
    arte, d = orbita('h', 900, 262, 46)
    p.defs.append(d)
    p.add(arte)
    p.add(estrela(720, 110, 40, BRANCO))
    p.add(estrela(1130, 380, 18, LARANJA, 1.4))
    p.add(estrela(1150, 70, 12, BRANCO, .7, 2.6))
    p.add(f'<g class="f" style="animation-delay:.05s"><circle cx="62" cy="118" r="4" fill="{VERDE}" class="pisca"/>'
          + p.txt(76, 123, 'Full-stack engineer · 17 · Brazil', 15, '#d4d4d4', 500, True) + '</g>')
    p.add(f'<g class="f" style="animation-delay:.2s">{p.txt(54, 220, "Hi, I’m", 88, BRANCO, 600, ls=-4)}</g>')
    p.add(f'<g class="f" style="animation-delay:.38s">{p.txt(54, 312, "Rudhery Hotz.", 88, BRANCO, 600, ls=-4)}</g>')
    p.add(f'<g class="f" style="animation-delay:.6s">{p.txt(58, 368, "I build products end to end: backend, web, desktop", 21, "#c4c4c4")}'
          f'{p.txt(58, 398, "and the details in between.", 21, "#c4c4c4")}</g>')
    p.add(f'<g class="f" style="animation-delay:.8s"><rect x="58" y="430" width="160" height="40" rx="10" fill="#fff"/>'
          + p.txt(138, 455, 'NextChat', 14, '#000', 600, True, anchor='middle')
          + '<rect x="228" y="430" width="186" height="40" rx="10" stroke="#3a3a3a"/>'
          + p.txt(321, 455, 'Delivery Fácil', 14, BRANCO, 500, True, anchor='middle')
          + p.txt(434, 455, '+ Cay · FolderHub · nudge', 14, CINZA2, 500, True) + '</g>')
    p.add(f'<rect y="532" width="1200" height="68" fill="#000"/><line x1="0" x2="1200" y1="532.5" y2="532.5" stroke="#1a1a1a"/>')
    p.add(faixa(p, 572, ['GO', 'ANGULAR', 'TYPESCRIPT', '.NET', 'POSTGRESQL', 'REDIS', 'ELECTRON', 'WIN32', 'DOCKER', 'RABBITMQ', 'CLAUDE', 'WHATSAPP'], 15, 40))
    p.add(grao)
    p.salva()


def nav(nome, rotulo, tipo='escuro', ponto=None):
    tam, ls = 14, 1.5
    w = round(mede(rotulo, tam, True, ls) + (64 if ponto else 44))
    p = Peca(nome, w, 48)
    fill, cor, borda = (BRANCO, '#000', None) if tipo == 'claro' else ('#0a0a0a', BRANCO, '#333')
    p.add(f'<rect x=".5" y=".5" width="{w-1}" height="47" rx="12" fill="{fill}"' + (f' stroke="{borda}"' if borda else '') + '/>')
    x = 22
    if ponto:
        p.add(f'<circle cx="26" cy="24" r="4" fill="{ponto}" class="pisca"/>')
        x = 42
    p.add(p.txt(x, 29, rotulo, tam, cor, 500, True, ls))
    p.salva()


def cabecalho(nome, num, titulo, sub):
    p = Peca(nome, 1200, 110)
    p.add('<rect width="1200" height="110" fill="#000"/>')
    p.add(f'<g class="f">{p.txt(22, 40, num, 14, LARANJA, 500, True, 1.5)}</g>')
    wt = mede(titulo, 44, ls=-1.6)
    p.add(f'<g class="f" style="animation-delay:.1s">{p.txt(20, 88, titulo, 44, BRANCO, 600, ls=-1.6)}'
          f'{p.txt(round(34 + wt), 88, sub, 20, CINZA2)}</g>')
    p.add(f'<line x1="20" x2="1180" y1="108" y2="108" stroke="#262626" stroke-dasharray="1160" class="risco" style="--l:1160"/>')
    p.add(estrela(1166, 52, 16, LARANJA, .4))
    p.salva()


def about():
    p = Peca('about.svg', 1200, 330)
    grao = fundo(p, 18, CARD)
    p.add(f'<rect x=".5" y=".5" width="1199" height="329" rx="18" stroke="{LINHA}"/>')
    p.add(f'<g class="f">{p.txt(40, 86, "I ship software that companies", 44, BRANCO, 600, ls=-1.8)}</g>')
    p.add(f'<g class="f" style="animation-delay:.12s">{p.txt(40, 138, "use every day.", 44, BRANCO, 600, ls=-1.8)}</g>')
    p.add(f'<g class="f" style="animation-delay:.3s">{p.txt(42, 186, "I care about clean architecture, fast interfaces, and the quiet polish", 18, CINZA)}'
          f'{p.txt(42, 212, "that separates good products from great ones.", 18, CINZA)}</g>')
    p.add(f'<g class="f" style="animation-delay:.45s">{p.txt(780, 66, "LATELY", 13, CINZA2, 500, True, 2)}</g>')
    itens = ['Go on PostgreSQL', 'Angular with signals', 'Native Windows apps on', 'the system compositor', 'AI agents through APIs and MCP']
    y = 106
    for i, s in enumerate(itens):
        cont = s == 'the system compositor'
        bol = '' if cont else f'<circle cx="786" cy="{y-6}" r="4" fill="{[VERDE, LARANJA, BRANCO, None, VERDE][i]}"/>'
        p.add(f'<g class="f" style="animation-delay:{.55+i*.1:.2f}s">{bol}{p.txt(802, y, s, 18, BRANCO)}</g>')
        y += 26 if i == 2 else 40
    arte, d = orbita('ab', 530, 278, 14, raios=False, esc_=.32, sat2=False, inclina=-8)
    p.defs.append(d)
    p.add(arte)
    p.add(grao)
    p.salva()


def projeto(nome, num, rotulo, titulo, frase, desc, stats, chips, planeta, brilho):
    p = Peca(nome, 1200, 433)
    grao = fundo(p, 18, CARD)
    p.add(f'<rect x=".5" y=".5" width="1199" height="432" rx="18" stroke="{LINHA}"/>')
    # painel da arte
    p.defs.append('<clipPath id="pa"><rect width="340" height="433" rx="18"/></clipPath>')
    arte, d = orbita('p', 170, 190, 40, planeta, brilho, True, .5)
    p.defs.append(d)
    p.add(f'<g clip-path="url(#pa)"><rect width="340" height="433" fill="#000"/>{arte}</g>')
    p.add(f'<line x1="340" x2="340" y1="0" y2="433" stroke="{LINHA}"/>')
    p.add(estrela(56, 60, 22, BRANCO))
    p.add(f'<g class="f">{p.txt(30, 400, num, 96, BRANCO, 600, ls=-5)}</g>')
    p.add(f'<g class="f" style="animation-delay:.1s">{p.txt(390, 60, rotulo, 13, CINZA2, 500, True, 2)}</g>')
    p.add(f'<g class="f" style="animation-delay:.2s">{p.txt(388, 116, titulo, 56, BRANCO, 600, ls=-2.4)}</g>')
    p.add(f'<g class="f" style="animation-delay:.32s">{p.txt(390, 156, frase, 22, "#d4d4d4", 500, ls=-.4)}</g>')
    p.add(f'<g class="f" style="animation-delay:.42s">' + ''.join(p.txt(390, 196 + i * 26, s, 16.5, CINZA) for i, s in enumerate(desc)) + '</g>')
    p.add(f'<line x1="390" x2="1160" y1="282" y2="282" stroke="{LINHA}" stroke-dasharray="770" class="risco" style="--l:770"/>')
    for i, (v, r) in enumerate(stats):
        x = 390 + i * 250
        p.add(f'<g class="f" style="animation-delay:{.55+i*.1:.2f}s">{p.txt(x, 330, v, 34, BRANCO, 600, ls=-1.2)}'
              f'{p.txt(x+2, 356, r, 12, CINZA2, 500, True, 1.8)}</g>')
    x = 390
    for i, c in enumerate(chips):
        w = mede(c, 12, True, 1) + 24
        p.add(f'<g class="f" style="animation-delay:{.8+i*.05:.2f}s"><rect x="{x:.1f}" y="378" width="{w:.1f}" height="28" rx="8" stroke="#333"/>'
              f'{p.txt(round(x+12, 1), 396, c, 12, BRANCO, 500, True, 1)}</g>')
        x += w + 8
    p.add(grao)
    p.salva()


def pequeno(nome, num, titulo, desc, tag, h=144, stats=None, cor=BRANCO):
    p = Peca(nome, 1200, h)
    grao = fundo(p, 16, CARD)
    p.add(f'<rect x=".5" y=".5" width="1199" height="{h-1}" rx="16" stroke="{LINHA}"/>')
    p.add(f'<g class="f">{p.txt(32, 50, num, 13, LARANJA, 500, True, 1.5)}</g>')
    p.add(f'<circle cx="96" cy="{h/2}" r="20" fill="url(#{cor})" class="brilho" style="--c:rgba(255,255,255,.35)"/>'
          f'<ellipse cx="96" cy="{h/2}" rx="38" ry="11" stroke="rgba(255,255,255,.45)" transform="rotate(-16 96 {h/2})" stroke-dasharray="4 5" class="fluxo"/>')
    p.add(f'<g class="f" style="animation-delay:.1s">{p.txt(160, 62 if len(desc) > 1 else (h/2)+2, titulo, 32, BRANCO, 600, ls=-1.2)}</g>')
    y0 = 92 if len(desc) > 1 else h / 2 + 30
    if len(desc) == 1 and h < 140:
        y0 = h / 2 + 30
    p.add(f'<g class="f" style="animation-delay:.2s">' + ''.join(p.txt(162, y0 + i * 23, s, 16, CINZA) for i, s in enumerate(desc)) + '</g>')
    tw = mede(tag, 12, True, 1.5) + 26
    xt = 1168 - tw
    if stats:
        for i, (v, r) in enumerate(stats):
            x = 820 + i * 150
            # padrão lido por update_readme.py: >N</text><text ...>RÓTULO</text>
            p.add(f'<g class="f" style="animation-delay:{.3+i*.1:.2f}s">{p.txt(x, h/2+4, v, 30, BRANCO, 600, ls=-1)}'
                  f'{p.txt(x+2, h/2+28, r, 12, CINZA2, 500, True, 1.8)}</g>')
        xt = 1168 - tw
        p.add(f'<g class="f" style="animation-delay:.4s"><rect x="{xt:.1f}" y="24" width="{tw:.1f}" height="28" rx="8" stroke="#333"/>'
              f'{p.txt(round(xt+13, 1), 42, tag, 12, BRANCO, 500, True, 1.5)}</g>')
    else:
        p.add(f'<g class="f" style="animation-delay:.3s"><rect x="{xt:.1f}" y="{h/2-14}" width="{tw:.1f}" height="28" rx="8" stroke="#333"/>'
              f'{p.txt(round(xt+13, 1), h/2+4, tag, 12, BRANCO, 500, True, 1.5)}</g>')
    p.add(grao)
    p.salva()


def stack():
    p = Peca('stack.svg', 1200, 594)
    p.add('<rect width="1200" height="594" fill="#000"/>')
    p.add(f'<g class="f">{p.txt(22, 40, "§ 04", 14, LARANJA, 500, True, 1.5)}</g>')
    p.add(f'<g class="f" style="animation-delay:.08s">{p.txt(20, 88, "Stack", 44, BRANCO, 600, ls=-1.6)}{p.txt(160, 88, "tools I ship with", 20, CINZA2)}</g>')
    grupos = [('Frontend', ['ANGULAR', 'TYPESCRIPT', 'TAILWIND CSS', 'VITEST', 'ASTRO'], BRANCO),
              ('Backend', ['GO', 'C# / .NET', 'NODE.JS'], LARANJA),
              ('Database', ['POSTGRESQL', 'MYSQL', 'REDIS', 'SQLITE'], BRANCO),
              ('Desktop & Mobile', ['ELECTRON', 'WIN32', 'FLUTTER', 'DART'], BRANCO),
              ('Infra & DevOps', ['DOCKER', 'NGINX', 'RABBITMQ', 'GITHUB ACTIONS', 'SENTRY', 'GRAFANA'], BRANCO),
              ('AI & Messaging', ['CLAUDE', 'WHATSAPP'], VERDE)]
    cw, ch = 380, 232
    for i, (nome, itens, cor) in enumerate(grupos):
        x, y = 20 + (i % 3) * (cw + 10), 116 + (i // 3) * (ch + 10)
        destaque = cor != BRANCO
        p.add(f'<g class="f" style="animation-delay:{.15+i*.1:.2f}s">'
              f'<rect x="{x+.5}" y="{y+.5}" width="{cw-1}" height="{ch-1}" rx="16" fill="#0a0a0a" stroke="{cor if destaque else LINHA}" stroke-opacity="{.7 if destaque else 1}"/>'
              f'<circle cx="{x+30}" cy="{y+38}" r="5" fill="{cor}"' + (' class="pisca"' if destaque else '') + '/>'
              + p.txt(x + 46, y + 45, nome, 24, BRANCO, 600, ls=-.6)
              + p.txt(x + cw - 24, y + 44, f'0{i+1}', 12, CINZA2, 500, True, anchor='end')
              + ''.join(p.txt(x + 26 + (j // 4) * 180, y + 90 + (j % 4) * 32, it, 15, '#d4d4d4', 500, True, 1) for j, it in enumerate(itens))
              + '</g>')
    p.add(estrela(1166, 52, 16, LARANJA, .4))
    p.salva()


def footer():
    p = Peca('footer.svg', 1200, 330)
    grao = fundo(p, 18)
    arte, d = orbita('ft', 1010, 130, 34, 'pLaranja', 'rgba(255,122,61,.8)', True, .55)
    p.defs.append(d)
    p.add(arte)
    p.add(f'<g class="f">{p.txt(40, 60, "§ 05 / CONTACT", 14, LARANJA, 500, True, 1.5)}</g>')
    p.add(f'<g class="f" style="animation-delay:.15s">{p.txt(38, 136, "Let’s build something.", 64, BRANCO, 600, ls=-2.8)}</g>')
    p.add(f'<g class="f" style="animation-delay:.3s">{p.txt(40, 180, "Open to collaborations, opportunities, and tech conversations.", 20, CINZA)}</g>')
    p.add(f'<g class="f" style="animation-delay:.45s"><rect x="40" y="204" width="300" height="44" rx="11" fill="#fff"/>'
          + p.txt(190, 231, 'rudhery.hotz@outlook.com', 14, '#000', 600, True, anchor='middle') + '</g>')
    p.add(estrela(760, 70, 28, BRANCO))
    p.add(f'<rect y="270" width="1200" height="60" fill="#000"/><line x1="0" x2="1200" y1="270.5" y2="270.5" stroke="#1a1a1a"/>')
    p.add(faixa(p, 306, ['OPEN TO COLLABORATIONS', 'OPPORTUNITIES', 'TECH CONVERSATIONS', 'SAY HI'], 14, 26))
    p.add(grao)
    p.salva()


if __name__ == '__main__':
    banner()
    nav('nav-nextchat.svg', 'NEXTCHAT', ponto=VERDE)
    nav('nav-delivery.svg', 'DELIVERY FÁCIL', ponto=LARANJA)
    nav('nav-projects.svg', 'PROJECTS')
    nav('nav-stack.svg', 'STACK')
    nav('nav-email.svg', 'EMAIL', 'claro')
    cabecalho('h-about.svg', '§ 01', 'About', 'the short version')
    cabecalho('h-work.svg', '§ 02', 'Selected work', 'shipped and in production')
    cabecalho('h-more.svg', '§ 03', 'More projects', 'built on the side')
    about()
    projeto('nextchat.svg', '01', 'PRIVATE · GO → DESKTOP', 'NextChat', 'One WhatsApp number, the whole team together.',
            ['A multi-user platform with per-agent login, sectors and handoff, a built-in Kanban,',
             'scheduled messages, automations, and an integrations API with webhooks and an',
             'MCP server, so AI agents can take conversations and pass them back to the team.'],
            [('60+', 'RELEASES'), ('90+', 'MERGED PRS'), ('90', 'MIGRATIONS')],
            ['GO', 'POSTGRESQL', 'ANGULAR', 'TAILWIND', 'ELECTRON', 'ASTRO'], 'pVerde', 'rgba(34,197,94,.8)')
    projeto('delivery.svg', '02', 'PRIVATE · V2', 'Delivery Fácil', 'Online ordering, rebuilt from scratch.',
            ['Each restaurant gets its own store with a step-by-step product builder, Pix checkout,',
             'coupons, loyalty, favorites, and live order tracking, synced in real time with the',
             'restaurant’s own system and a WhatsApp bot.'],
            [('400+', 'COMMITS ON V2'), ('100+', 'MERGED PRS'), ('14 → 22', 'ANGULAR')],
            ['ANGULAR 22', 'TAILWIND', '.NET 8', 'MYSQL', 'REDIS', 'RABBITMQ', 'SIGNALR', 'PIX'], 'pLaranja', 'rgba(255,122,61,.8)')
    # números do Cay: preserva os atuais (update_readme.py os mantém em dia)
    import re
    atual = (ROOT / 'assets/themes/noir/p-cay.svg').read_text(encoding='utf-8')
    rel = re.search(r'>([^<]*)</text><text[^>]*>RELEASES<', atual)
    dl = re.search(r'>([^<]*)</text><text[^>]*>DOWNLOADS<', atual)
    pequeno('p-cay.svg', '03', 'Cay', ['A native Dynamic Island for Windows on raw Win32', 'and Windows.UI.Composition.'],
            'WIN32 · OPEN SOURCE', stats=[(rel.group(1) if rel else '0', 'RELEASES'), (dl.group(1) if dl else '0', 'DOWNLOADS')], cor='pBranco')
    pequeno('p-folderhub.svg', '04', 'FolderHub', ['A folder is the configuration. A Windows 11 launcher that turns any', 'folder of shortcuts into a visual hub.'], 'WINDOWS 11', cor='pBranco')
    pequeno('p-nudge.svg', '05', 'nudge', ['A self-hosted life hub that nudges you on WhatsApp about tasks,', 'finances, and notes.'], 'SELF-HOSTED', cor='pVerde')
    pequeno('p-legacy.svg', '06', 'Legacy modernization', ['Moving a 10-year-old Pascal / Delphi system to the web with C#', 'and Angular.'], 'DELPHI → WEB', cor='pLaranja')
    pequeno('p-erp.svg', '07', 'ERP', ['A business management system.'], 'BUSINESS', h=120, cor='pBranco')
    stack()
    footer()
