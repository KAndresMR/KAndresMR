"""Genera los SVG animados del perfil: assets/typing.svg y assets/about.svg.

Uso: python3 scripts/build_assets.py
Para cambiar las frases o el contenido de la terminal, edita las constantes de abajo.
Las animaciones usan SMIL/CSS dentro del SVG porque GitHub no ejecuta JavaScript.
"""
from pathlib import Path
from html import escape

ASSETS = Path(__file__).resolve().parent.parent / "assets"
MONO = "Consolas, 'SF Mono', Menlo, 'Courier New', monospace"
CHAR_W = 0.6  # ancho aproximado de un carácter monoespaciado, en em

# ---------------------------------------------------------------- typing.svg
FRASES = [
    "Full-stack developer: Flutter · Next.js · Python",
    "Turning prototypes into products people love",
    "Clean architecture, smooth UX, real impact",
    "Exploring CUDA, computer vision & machine learning",
    "Always shipping. Always learning.",
]
TYPE_S, HOLD_S, DEL_S, GAP_S = 0.055, 1.9, 0.022, 0.35


def build_typing() -> str:
    w, h, size = 900, 50, 22
    cw = size * CHAR_W
    # Ventanas de tiempo de cada frase dentro del ciclo completo
    slots, t = [], 0.0
    for f in FRASES:
        n = len(f)
        slots.append((t, n))
        t += n * TYPE_S + HOLD_S + n * DEL_S + GAP_S
    total = t

    def kt(x: float) -> str:
        return f"{min(max(x / total, 0), 1):.5f}"

    defs, body = [], []
    for i, (f, (start, n)) in enumerate(zip(FRASES, slots)):
        x0 = (w - n * cw) / 2
        # Ancho visible paso a paso: escribir, sostener, borrar
        times, widths = [0.0], [0.0]
        for c in range(1, n + 1):
            times.append(start + c * TYPE_S); widths.append(c * cw)
        t_del = start + n * TYPE_S + HOLD_S
        for c in range(n - 1, -1, -1):
            times.append(t_del + (n - c) * DEL_S); widths.append(c * cw)
        if times[1] <= 0:
            times[1] = 0.0001
        times.append(total); widths.append(0)
        # keyTimes debe empezar en 0, terminar en 1 y ser creciente
        pares = sorted(set(zip([round(x, 4) for x in times], widths)), key=lambda p: p[0])
        limpio = []
        for p in pares:
            if limpio and limpio[-1][0] == p[0]:
                limpio[-1] = p
            else:
                limpio.append(p)
        kts = ";".join(kt(p[0]) for p in limpio[:-1]) + ";1"
        vals_w = ";".join(f"{p[1]:.1f}" for p in limpio)
        vals_x = ";".join(f"{x0 + p[1]:.1f}" for p in limpio)
        vis = ";".join("1" if (start <= p[0] < t_del + n * DEL_S + 0.01) else "0" for p in limpio)
        dur = f"{total:.2f}s"
        defs.append(
            f'<clipPath id="c{i}"><rect x="{x0:.1f}" y="0" height="{h}" width="0">'
            f'<animate attributeName="width" values="{vals_w}" keyTimes="{kts}" dur="{dur}" calcMode="discrete" repeatCount="indefinite"/>'
            f"</rect></clipPath>"
        )
        body.append(
            f'<text x="{x0:.1f}" y="33" clip-path="url(#c{i})">{escape(f)}</text>'
            f'<rect y="13" width="3" height="26" rx="1.5" fill="#38BDF8" opacity="0">'
            f'<animate attributeName="x" values="{vals_x}" keyTimes="{kts}" dur="{dur}" calcMode="discrete" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{vis}" keyTimes="{kts}" dur="{dur}" calcMode="discrete" repeatCount="indefinite"/>'
            f"</rect>"
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
        f"<title>{escape(' · '.join(FRASES))}</title>"
        '<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#38BDF8"/><stop offset="1" stop-color="#A78BFA"/></linearGradient>'
        + "".join(defs)
        + "</defs>"
        f'<g font-family="{MONO}" font-size="{size}" font-weight="600" fill="url(#g)">'
        + "".join(body)
        + "</g></svg>"
    )


# ----------------------------------------------------------------- about.svg
# Cada línea: (tipo, segmentos). tipo "cmd" se escribe letra a letra; "out" aparece con fundido.
# Segmentos: (texto, color)
P, K, S, T, M, C = "#4ADE80", "#7DD3FC", "#C4B5FD", "#E8EAED", "#8B95A5", "#F8D866"
TERMINAL = [
    ("cmd", [("$ ", P), ("whoami", T)]),
    ("out", [("Andres Morocho", T), (" — full-stack developer from Cuenca, Ecuador", M)]),
    ("cmd", [("$ ", P), ("cat about.json", T)]),
    ("out", [("{", T)]),
    ("out", [('  "focus"   ', K), (": ", T), ('["Flutter", "Next.js", "Python", "Firebase"]', S), (",", T)]),
    ("out", [('  "learning"', K), (": ", T), ('["CUDA", "Computer Vision", "Machine Learning"]', S), (",", T)]),
    ("out", [('  "building"', K), (": ", T), ('["Misión Down (thesis)", "CredyNox"]', S), (",", T)]),
    ("out", [('  "loves"   ', K), (": ", T), ('["clean architecture", "smooth UX", "shipping"]', S)]),
    ("out", [("}", T)]),
    ("cmd", [("$ ", P), ("echo $MOTTO", T)]),
    ("out", [('"I don\'t just write code — I craft products people enjoy using."', C)]),
]


def build_about() -> str:
    w, size, lh, top = 900, 16, 26, 74
    cw = size * CHAR_W
    h = top + lh * (len(TERMINAL) + 1) + 10
    parts, defs, t = [], [], 0.6
    for i, (tipo, segs) in enumerate(TERMINAL):
        y = top + i * lh
        x, spans = 28, []
        for texto, color in segs:
            spans.append(f'<tspan fill="{color}">{escape(texto)}</tspan>')
            x += len(texto) * cw
        texto_total = "".join(s for s, _ in segs)
        line = f'<text x="28" y="{y}" xml:space="preserve">{"".join(spans)}</text>'
        if tipo == "cmd":
            n = len(texto_total) - 2  # el prompt "$ " aparece de golpe
            dur = max(n * 0.07, 0.3)
            defs.append(
                f'<clipPath id="l{i}"><rect x="0" y="{y - lh + 6}" height="{lh}" width="{28 + 2 * cw:.1f}">'
                f'<animate attributeName="width" from="{28 + 2 * cw:.1f}" to="{28 + len(texto_total) * cw + 4:.1f}" '
                f'begin="{t + 0.25:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
            )
            parts.append(
                f'<g opacity="0" clip-path="url(#l{i})"><set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/>{line}</g>'
            )
            t += 0.25 + dur + 0.35
        else:
            parts.append(
                f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur="0.35s" fill="freeze"/>{line}</g>'
            )
            t += 0.18
    # Prompt final con cursor parpadeante
    y = top + len(TERMINAL) * lh
    parts.append(
        f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t + 0.2:.2f}s" fill="freeze"/>'
        f'<text x="28" y="{y}" fill="{P}">$</text>'
        f'<rect x="{28 + 2 * cw:.1f}" y="{y - 14}" width="9" height="18" fill="{T}">'
        f'<animate attributeName="opacity" values="1;0" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect></g>'
    )
    alt = " ".join("".join(s for s, _ in segs) for _, segs in TERMINAL)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
        f"<title>{escape(alt)}</title>"
        f"<defs>{''.join(defs)}</defs>"
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="#0D1117" stroke="#30363D" stroke-width="1.5"/>'
        f'<path d="M1 15 a14 14 0 0 1 14 -14 h{w - 30} a14 14 0 0 1 14 14 v25 h-{w - 2} z" fill="#161B22"/>'
        '<circle cx="26" cy="21" r="6" fill="#FF5F57"/><circle cx="46" cy="21" r="6" fill="#FEBC2E"/><circle cx="66" cy="21" r="6" fill="#28C840"/>'
        f'<text x="{w / 2}" y="26" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{M}">andres@cuenca: ~</text>'
        f'<g font-family="{MONO}" font-size="{size}">{"".join(parts)}</g>'
        "</svg>"
    )


if __name__ == "__main__":
    (ASSETS / "typing.svg").write_text(build_typing(), encoding="utf-8")
    (ASSETS / "about.svg").write_text(build_about(), encoding="utf-8")
    print("Generados typing.svg y about.svg")
