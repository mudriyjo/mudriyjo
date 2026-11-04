"""Generate assets/header.svg and assets/footer.svg for the profile README.

Usage: python3 scripts/make_header.py assets

Neovim-window styled banner with a SMIL typing animation (works inside <img>,
no external fonts or services).
"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

BG = "#141321"
BAR = "#1b1730"
LINE = "#2a2440"
CURSORLINE = "#1d1931"
PINK = "#fe428e"
CYAN = "#a9fef7"
YELLOW = "#f8d847"
DIM = "#6f6890"
TEXT = "#d9d4f0"
MONO = "'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

W, H = 1200, 300
CW = 0.6  # monospace advance as a fraction of font size


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def mono(x, y, s, size, fill, weight=400, anchor="start", extra=""):
    """Monospace text with a fixed textLength so layout never depends on the fallback font."""
    length = len(s) * size * CW
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}" textLength="{length:.1f}" lengthAdjust="spacingAndGlyphs"{extra}>{esc(s)}</text>'
    )


# ---------------------------------------------------------------- typing line
PHRASES = [
    "Rust · Elixir · TypeScript",
    "Terraform → AWS · Kubernetes",
    "Event-driven backends & microservices",
    "Everything happens in Neovim",
]
TYPE_SIZE = 26
TYPE_CW = TYPE_SIZE * CW
TYPE_X = 84 + 2 * TYPE_CW  # after the "λ " prompt
TYPE_Y = 228
T_TYPE, T_HOLD, T_DEL, T_GAP = 0.065, 2.6, 0.025, 0.35

# global timeline of (time, phrase_index, visible_chars)
events = []
t = 0.0
for i, p in enumerate(PHRASES):
    n = len(p)
    for k in range(n + 1):
        events.append((t + k * T_TYPE, i, k))
    t += n * T_TYPE + T_HOLD
    for k in range(n - 1, -1, -1):
        t += T_DEL
        events.append((t, i, k))
    t += T_GAP
TOTAL = t


def anim(attr, pairs, extra=""):
    """Discrete SMIL animation from (time, value) pairs over the whole cycle."""
    # keyTimes must start at 0 and be strictly increasing within [0, 1]
    if pairs[0][0] > 0:
        pairs = [(0.0, pairs[0][1])] + pairs
    kt, vals, last = [], [], -1.0
    for tm, v in pairs:
        f = round(tm / TOTAL, 5)
        if f <= last:  # same instant: the later value wins
            vals[-1] = v
            continue
        kt.append(f)
        vals.append(v)
        last = f
    return (
        f'<animate attributeName="{attr}" dur="{TOTAL:.3f}s" repeatCount="indefinite" calcMode="discrete" '
        f'keyTimes="{";".join(f"{k:g}" for k in kt)}" values="{";".join(str(v) for v in vals)}"{extra}/>'
    )


clip_defs, typed = [], []
for i, p in enumerate(PHRASES):
    pairs = [(0.0, 0)]
    for tm, idx, k in events:
        if idx == i:
            pairs.append((tm, round(k * TYPE_CW, 1)))
    clip_defs.append(
        f'<clipPath id="c{i}"><rect x="{TYPE_X:.1f}" y="{TYPE_Y - 30}" width="0" height="40">'
        f"{anim('width', pairs)}</rect></clipPath>"
    )
    typed.append(
        f'<g clip-path="url(#c{i})">{mono(f"{TYPE_X:.1f}", TYPE_Y, p, TYPE_SIZE, CYAN, 500)}</g>'
    )

cursor_pairs = [(tm, round(TYPE_X + k * TYPE_CW, 1)) for tm, _, k in events]
cursor = (
    f'<rect x="{TYPE_X:.1f}" y="{TYPE_Y - 22}" width="{TYPE_CW * 0.9:.1f}" height="28" rx="2" fill="{PINK}">'
    f"{anim('x', cursor_pairs)}"
    f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/>'
    f"</rect>"
)

# ---------------------------------------------------------------- statusline
SL_Y, SL_H, SL_SIZE = H - 40, 40, 15
sl_base = SL_Y + 26
seg = []
x = 0
for label, bg, fg, weight in [
    (" NORMAL ", PINK, BG, 700),
    (" git:main ", "#2a2440", CYAN, 500),
    (" README.md ", "#201b34", TEXT, 400),
]:
    w = len(label) * SL_SIZE * CW + 16
    seg.append(f'<rect x="{x:.1f}" y="{SL_Y}" width="{w:.1f}" height="{SL_H}" fill="{bg}"/>')
    seg.append(mono(f"{x + 8:.1f}", sl_base, label, SL_SIZE, fg, weight))
    x += w

right_tail = " λ 100% "
rt_w = len(right_tail) * SL_SIZE * CW + 16
seg.append(f'<rect x="{W - rt_w:.1f}" y="{SL_Y}" width="{rt_w:.1f}" height="{SL_H}" fill="{YELLOW}"/>')
seg.append(mono(f"{W - rt_w + 8:.1f}", sl_base, right_tail, SL_SIZE, BG, 700))
langs = "rust │ elixir │ typescript │ terraform │ lua"
seg.append(mono(f"{W - rt_w - 18:.1f}", sl_base, langs, SL_SIZE, DIM, 400, anchor="end"))

# ---------------------------------------------------------------- gutter
ROWS = [96, 140, 184, 228]
gutter = [f'<rect x="0" y="44" width="64" height="{SL_Y - 44}" fill="#17142a"/>']
for n, y in enumerate(ROWS, 1):
    gutter.append(mono(48, y - 2, str(n), 16, YELLOW if n == 4 else "#4b4566", 600 if n == 4 else 400, anchor="end"))

header = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="MudriyJo · λ LambdaCalc — Rust, Elixir, TypeScript, Terraform, Neovim">
<title>MudriyJo · λ LambdaCalc</title>
<defs>
<clipPath id="win"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<linearGradient id="name" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{PINK}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<radialGradient id="glow" cx="0.85" cy="0.35" r="0.6"><stop offset="0" stop-color="{PINK}" stop-opacity="0.16"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
{''.join(clip_defs)}
</defs>
<g clip-path="url(#win)" font-family="{MONO}">
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>
<text x="1065" y="248" font-size="220" font-weight="700" fill="url(#name)" fill-opacity="0.09" text-anchor="middle">λ</text>

<rect width="{W}" height="44" fill="{BAR}"/>
<rect y="43" width="{W}" height="1" fill="{LINE}"/>
<circle cx="26" cy="22" r="7" fill="{PINK}"/><circle cx="50" cy="22" r="7" fill="{YELLOW}"/><circle cx="74" cy="22" r="7" fill="{CYAN}"/>
{mono(W / 2, 28, "nvim ~/mudriyjo/README.md", 15, DIM, 400, anchor="middle")}

{''.join(gutter)}
<rect x="64" y="{TYPE_Y - 30}" width="{W - 64}" height="42" fill="{CURSORLINE}"/>

<text x="84" y="{ROWS[0]}" font-size="20" fill="{DIM}">-- <tspan fill="{YELLOW}" font-weight="600">λ LambdaCalc</tspan> · backend engineer · functional programming</text>
{mono(84, 178, "MudriyJo", 68, "url(#name)", 800)}

{mono(84, TYPE_Y, "λ", TYPE_SIZE, PINK, 700)}
{''.join(typed)}
{cursor}

{''.join(seg)}
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="{LINE}"/>
</svg>
"""

FH = 56
footer = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{FH}" viewBox="0 0 {W} {FH}" role="img" aria-label=":wq — thanks for stopping by">
<title>:wq</title>
<g font-family="{MONO}">
<rect x="0.5" y="0.5" width="{W - 1}" height="{FH - 1}" rx="12" fill="{BG}" stroke="{LINE}"/>
{mono(24, 35, ":wq", 20, PINK, 700)}
{mono(24 + 3 * 20 * CW + 26, 35, "— thanks for stopping by", 18, DIM, 400)}
{mono(W - 24, 35, "λ", 22, YELLOW, 700, anchor="end")}
<rect x="{24 + 3 * 20 * CW + 2:.1f}" y="17" width="10" height="24" rx="2" fill="{PINK}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect>
</g>
</svg>
"""

(OUT / "header.svg").write_text(header, encoding="utf-8")
(OUT / "footer.svg").write_text(footer, encoding="utf-8")
print(f"cycle {TOTAL:.2f}s, header {len(header)} bytes")
