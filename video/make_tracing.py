"""Build vid-tracing/index.html: how distributed tracing finds a slow or failing step across three services.

The video explains this repository: Service A (gateway) -> Service B (orders) -> Service C (payment + database),
OpenTelemetry in every service, Jaeger drawing the waterfall, and the four scenarios of the dashboard.
Bar lengths in scenes 5 to 7 follow traces recorded from a real run of this project (latency, error, timeout).
Run:  ./build.sh tracing check
"""
from kit import *

P = "vid-tracing"

PLAN = """
S1 +lead n1 +turn k1 +out
S2 +lead n2 +turn n3 +out
S3 +lead n4 +turn n5 +turn s1 +out
S4 +lead n6 +turn n7 +hold
S5 +lead n8 +turn n9 +turn s2 +out
S6 +lead n10 +turn n11 +turn n12 +hold
S7 +lead n13 +turn n14 +turn s3 +out
S8 +lead n15 +turn n16 +hold
S9 +lead n17 +0.6
CARD +4.2 END
"""
V = Video(P, PLAN)
T, L, W = V.T, V.L, V.W

SUBS = V.subs({
    "n1": ["Budi taps Checkout on his phone to pay for an order.", "And then, he waits."],
    "n2": ["Behind that one tap,", "three small services pass the order along."],
    "n3": ["The gateway, the order service,", "and the payment service, with its database."],
    "n4": ["Sari, the engineer, opens the logs.", "Each service writes its own notes, in its own file."],
    "n5": ["The gateway only says: checkout took two seconds.", "But where did the time go?"],
    "n6": ["Distributed tracing gives every request one trace ID,", "carried in a header from service to service."],
    "n7": ["Each step records a span:", "when it started, and how long it took."],
    "n8": ["Put the spans together, and you get a waterfall."],
    "n9": ["Now the slow step stands out.", "The payment call used 2.0 of the 2.1 seconds."],
    "n10": ["Next, the payment database runs out of connections, and fails."],
    "n11": ["The order service fails because of it,", "and so does the gateway."],
    "n12": ["The gateway log blames the order service.", "The trace points to the first red span: the root cause."],
    "n13": ["One more case.", "The order service waits only one second, then gives up."],
    "n14": ["But payment keeps working alone, until 2.5 seconds.", "A ghost transaction."],
    "n15": ["In this project, OpenTelemetry runs inside each service,", "and sends every span to Jaeger."],
    "n16": ["Jaeger draws the waterfall.", "A dashboard with four buttons plays each case:", "normal, slow, failing, and timing out."],
    "n17": ["Find the slow step, fix it, and Budi's checkout is quick again."],
})

# ================================================================== shared drawings for this video
SVC = [("GATEWAY", BLUE), ("ORDERS", ORANGE), ("PAYMENT", TEAL)]
ROW = ["Gateway", "Orders", "Payment"]
ISL = [(360, 640), (960, 560), (1560, 640)]   # island centres of the three services
BX = 60                                        # building sits this far right of the island centre
STOP = [(cx - 130, cy - 60) for cx, cy in ISL]  # where a request card lands on each island


def g_clock(c, face="#FFFFFF"):
    return (f'<circle r="26" fill="{c}"/><circle r="19" fill="{face}"/>'
            f'<path d="M0 -12 V0 L9 6" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')


def g_db(c):
    return (f'<path d="M-20 -18 V18 A20 7 0 0 0 20 18 V-18Z" fill="{c}"/><ellipse cx="0" cy="-18" rx="20" ry="7" fill="#FFFFFF" stroke="{c}" stroke-width="4"/>'
            f'<path d="M-20 0 A20 7 0 0 0 20 0" fill="none" stroke="#FFFFFF" stroke-width="3"/>')


GLYPH = [lambda c: g_net(c), lambda c: g_assign(c), lambda c: g_lock(c, TEAL)]


def building(p, x, y, i, s=1.0):
    """A service as a small building with its glyph disc on top, ground centre (x, y). The red tint {p}-red starts hidden."""
    c = SVC[i][1]
    return f'<g id="{p}">' + at(x, y, s, f'''<ellipse cx="0" cy="4" rx="110" ry="12" fill="#000" opacity=".10"/>
    <rect x="-95" y="-180" width="190" height="180" rx="10" fill="#F6F8FB"/><rect x="-109" y="-194" width="218" height="28" rx="8" fill="{c}"/>
    <g fill="#9CC3E6"><rect x="-70" y="-148" width="34" height="34" rx="4"/><rect x="-17" y="-148" width="34" height="34" rx="4"/><rect x="36" y="-148" width="34" height="34" rx="4"/></g>
    <rect x="-19" y="-80" width="38" height="80" rx="4" fill="#8A5A3C"/>
    <rect id="{p}-red" x="-109" y="-194" width="218" height="194" rx="10" fill="{RED}" opacity="0"/>
    <circle cx="0" cy="-256" r="47" fill="#FFFFFF"/><circle cx="0" cy="-256" r="41" fill="{c}"/>
    <g transform="translate(0 -256) scale(1.15)">{GLYPH[i]("#FFFFFF")}</g>''') + '</g>'


def dbcyl(p, x, y, s=1.0):
    return f'<g id="{p}">' + at(x, y, s, f'''<path d="M-38 -110 V-14 A38 13 0 0 0 38 -14 V-110Z" fill="#5B6B82"/>
    <ellipse cx="0" cy="-110" rx="38" ry="13" fill="#8A9AB2"/><path d="M-38 -78 A38 13 0 0 0 38 -78 M-38 -46 A38 13 0 0 0 38 -46" fill="none" stroke="#8A9AB2" stroke-width="5"/>
    <path id="{p}-red" d="M-38 -110 V-14 A38 13 0 0 0 38 -14 V-110 A38 13 0 0 0 -38 -110Z" fill="{RED}" opacity="0"/>''') + '</g>'


def world(p, rx=250, pos=ISL, s=1.0, sign_dy=170):
    """The three services on floating islands. Groups {p}-i0..2 bob; buildings {p}-h0..2; database {p}-db."""
    out = []
    for i, (cx, cy) in enumerate(pos):
        top = ["#8FD3A8", "#F6D9A8", "#A9DCC0"][i]
        extra = dbcyl(f"{p}-db", cx + 205 * s, cy + 22 * s, .8 * s) if i == 2 else ""
        out.append(f'''<g id="{p}-i{i}">{island(cx, cy, rx * s, top)}{building(f"{p}-h{i}", cx + BX * s, cy + 14 * s, i, s)}{extra}
        {sign(cx, cy + sign_dy * s, SVC[i][0], SVC[i][1], size=30)}</g>''')
    return "\n".join(out)


def keep_world(p, a, b):
    for i, per in enumerate((3.0, 3.4, 3.2)):
        bob(f"#{p}-i{i}", a, b, (-8, 8, -8)[i], per)


def bar(p, x, y, w, c, h=46, op=1.0):
    """A span bar that grow() reveals from its left end."""
    return f'<rect id="{p}" x="{x:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2:.0f}" fill="{c}" opacity="{op}"/>'


def grow(sel, t, d, x, y, ease="power1.inOut"):
    ft(sel, t, d, dict(scaleX=0, svgOrigin=f"{x:.1f} {y:.1f}"), scaleX=1, ease=ease)


def shake(sel, t, n=6, dx=7):
    ft(sel, t, .07, dict(x=0), x=dx, ease="sine.inOut", yoyo=True, repeat=n * 2 - 1, immediateRender=False)


def qdisc(p, x, y, r=46, c=AMBER):
    return (f'<g id="{p}" opacity="0"><circle cx="{x}" cy="{y}" r="{r + 7}" fill="#FFFFFF"/><circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
            f'<text x="{x}" y="{y + r * .38:.0f}" text-anchor="middle" font-size="{r * 1.15:.0f}" font-weight="800" fill="{INK}">?</text></g>')


def panel(p, x0, y0, w, rows, colors, starts, ends, lx=None, h=210):
    """A small trace panel: one row per service, label on the left, bar (hidden by scale) on the right.
    starts/ends are fractions of the bar area. Bars are {p}-b0..; returns (svg, [(id, x, y)])."""
    lx = lx or x0 + 26
    bx0, bw = x0 + 190, w - 220
    gap = (h - 40) / len(rows)
    svg = [f'<g id="{p}" opacity="0"><rect x="{x0 + 5}" y="{y0 + 8}" width="{w}" height="{h}" rx="22" fill="#000" opacity=".12"/>'
           f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="22" fill="#FFFFFF"/>']
    meta = []
    for i, r in enumerate(rows):
        y = y0 + 20 + gap * (i + .5)
        bx, bwid = bx0 + bw * starts[i], bw * (ends[i] - starts[i])
        svg.append(f'<text x="{lx}" y="{y + 10:.0f}" font-size="28" font-weight="700" fill="{INK}">{r}</text>')
        svg.append(f'<rect x="{bx0}" y="{y - 15:.0f}" width="{bw}" height="30" rx="15" fill="#EEF2F6"/>')
        svg.append(bar(f"{p}-b{i}", bx, y, bwid, colors[i], h=30))
        meta.append((f"#{p}-b{i}", bx, y))
    svg.append('</g>')
    return "".join(svg), meta


# ================================================================== scene 1: the village (look A). Checkout is slow
HAND = (924, 546)   # the villager's raised hand, villager at (760, 960) scale 1.12


def phone_in_hand(p, ok=False):
    spin = (f'<g id="{p}-spin" opacity="0"><circle cx="{HAND[0] + 4}" cy="{HAND[1] - 120}" r="40" fill="#FFFFFF"/>'
            f'<circle cx="{HAND[0] + 4}" cy="{HAND[1] - 120}" r="26" fill="none" stroke="{INK}" stroke-opacity=".18" stroke-width="9"/>'
            f'<circle id="{p}-arc" cx="{HAND[0] + 4}" cy="{HAND[1] - 120}" r="26" fill="none" stroke="{BLUE}" stroke-width="9" stroke-linecap="round" stroke-dasharray="44 120"/></g>')
    return (at(HAND[0] + 4, HAND[1] - 6, .5, f'<g transform="rotate(-10)"><rect x="-62" y="-112" width="124" height="224" rx="22" fill="#1F2937"/>'
            f'<rect x="-52" y="-96" width="104" height="192" rx="10" fill="#EAF4FF"/><rect x="-40" y="-78" width="80" height="16" rx="8" fill="#9CC3E6"/>'
            f'<rect x="-40" y="-50" width="56" height="12" rx="6" fill="#C9D9EA"/><rect id="{p}-btn" x="-40" y="34" width="80" height="40" rx="20" fill="{GREEN}"/></g>')
            + spin)


S1 = f"""
{backdrop("sky")}
<g id="a-cam">
{village("a")}
{at(760, 960, 1.12, villager("a-vil"))}
{phone_in_hand("a-ph")}
</g>
{pill("a-co", 1170, 330, "Checkout", GREEN, size=34)}
{bubble("a-b1", 280, 140, 470, 130, (735, 400), ["Why is it so slow?"], 38)}
"""
a, b = V.scene("s1", S1)
ft("#a-cam", 0, b, dict(scale=1, svgOrigin="900 640"), scale=1.07, ease="none")
alive("a", 0, b)
st("#a-truck", autoAlpha=0)
st("#a-dust", autoAlpha=0)
bob("#a-vil-head", 0, b, -5, 2.2)
t = W("n1", "taps Checkout")
show("#a-co", t, 1170, 330)
pulse("#a-ph-btn", t + .3, HAND[0] - 10, HAND[1] + 20, 1.25, 2)
gone("#a-co", W("n1", "And then") - .1)
t = W("n1", "he waits")
show("#a-ph-spin", t - .2)
ft("#a-ph-arc", t - .2, .8, dict(rotation=0, svgOrigin=f"{HAND[0] + 4} {HAND[1] - 120}"), rotation=360, ease="none", repeat=reps(t, b, .8))
V.say("#a-b1", "#a-vil-nod", "k1")

# ================================================================== scene 2: mini world (look C). Three services
ARCS = [bezier((170, 300), (190, 360), (220, 480), STOP[0]),
        bezier(STOP[0], (420, 300), (690, 280), STOP[1]),
        bezier(STOP[1], (1060, 280), (1300, 330), STOP[2])]
S2 = f"""
{backdrop("cream")}
<circle cx="300" cy="200" r="210" fill="#FFE7C2"/><circle cx="1690" cy="200" r="190" fill="#FDE2D0"/>
{cloud("c-c1", 980, 170, 1.2, "#FFFFFF", 1)}{cloud("c-c2", 1500, 120, .8, "#FFFFFF", 1)}
{world("c")}
{at(170, 668, 1, mini_villager("c-vil"))}
{at(210, 560, .26, '<rect x="-62" y="-112" width="124" height="224" rx="22" fill="#1F2937"/><rect x="-52" y="-96" width="104" height="192" rx="10" fill="#EAF4FF"/>')}
<path id="c-p1" d="M250 580 C420 300 690 280 830 500" fill="none" stroke="{INK}" stroke-width="6" stroke-dasharray="2 18" stroke-linecap="round" opacity="0"/>
<path id="c-p2" d="M830 500 C1060 280 1300 330 1430 580" fill="none" stroke="{INK}" stroke-width="6" stroke-dasharray="2 18" stroke-linecap="round" opacity="0"/>
{rec_card("c-card", states=False)}
"""
a, b = V.scene("s2", S2)
keep_world("c", a, b)
drift("#c-c1", a, b, -20, 40)
bob("#c-vil-head", a, b, -3, 2.2)
park("c-card", 170, 300, .3, -8)
t = T["n2"] + .2
to("#c-card", t, .4, opacity=1, scale=1, ease="back.out(1.8)")
fly("#c-card", ARCS[0], t + .4, .7)
t = W("n2", "pass the order")
to("#c-p1", t - .3, .4, opacity=.5)
fly("#c-card", ARCS[1], t, .9, rotation=6)
to("#c-p2", t + .7, .4, opacity=.5)
fly("#c-card", ARCS[2], t + 1.0, .9, rotation=-4)
for i, ph in enumerate(["The gateway", "the order service", "the payment service"]):
    cx, cy = ISL[i]
    pulse(f"#c-h{i}", W("n3", ph), cx + BX, cy - 100, 1.1)
pulse("#c-db", W("n3", "its database"), ISL[2][0] + 205, ISL[2][1] - 30, 1.18, 2)

# ================================================================== scene 3: close-up (look B). Logs don't say where
NOTES = [(250, 290, -7, BLUE), (520, 220, 5, ORANGE), (330, 600, 4, TEAL)]
S3 = f"""
{backdrop("yellow")}
<path d="M1080 0 H1920 V1080 H860Z" fill="#1F8A8A"/>
<circle id="b-o1" cx="470" cy="500" r="340" fill="#FFD77F"/><circle id="b-o2" cx="1480" cy="540" r="330" fill="#2A9D9D"/>
{"".join(sticky(f"b-n{i}", x, y, r) for i, (x, y, r, c) in enumerate(NOTES))}
{"".join(f'<circle id="b-d{i}" cx="{x + 52}" cy="{y - 52}" r="20" fill="{c}" opacity="0"/>' for i, (x, y, r, c) in enumerate(NOTES))}
<g transform="rotate(-3 700 470)"><g id="b-log" opacity="0">
  <rect x="438" y="368" width="560" height="250" rx="28" fill="#000" opacity=".14"/>
  <rect x="430" y="356" width="560" height="250" rx="28" fill="#FFFFFF"/>
  <rect x="430" y="356" width="560" height="62" rx="28" fill="{BLUE}"/><rect x="430" y="390" width="560" height="28" fill="{BLUE}"/>
  <text x="470" y="400" font-size="30" font-weight="800" fill="#FFFFFF" letter-spacing="3">GATEWAY LOG</text>
  <g transform="translate(500 518) scale(1.5)">{g_clock(BLUE)}</g>
  <text x="560" y="535" font-size="50" font-weight="800" fill="{INK}">checkout · 2 s</text>
</g></g>
{qdisc("b-q", 830, 700, 58)}
{at(1500, 1400, 2.4, flip(verifier("b-sari")))}
<g id="b-tag" opacity="0"><path d="M1474 144 L1500 176 L1526 144Z" fill="#FFFFFF"/><rect x="1310" y="76" width="380" height="70" rx="35" fill="#FFFFFF"/>
<text x="1500" y="123" text-anchor="middle" font-size="34" font-weight="800" fill="{INK}">Sari · Engineer</text></g>
{bubble("b-b1", 900, 70, 460, 120, (1420, 230), ["Slow, but where?"], 38)}
"""
a, b = V.scene("s3", S3)
ft("#b-sari", a + .5, .7, dict(x=260), x=0, ease="power3.out")
ft("#b-o1", a, 2.6, dict(scale=.95, svgOrigin="470 500"), scale=1.04, ease="sine.inOut", yoyo=True, repeat=reps(a, b, 2.6))
bob("#b-sari-head", a, b, -4, 2.0)
show("#b-tag", W("n4", "the engineer") - .2, 1500, 176)
t = W("n4", "opens the logs")
ft("#b-sari-mag", t, .25, dict(rotation=0, svgOrigin="54 -306"), rotation=-8, ease="sine.inOut", yoyo=True, repeat=3)
for i, (x, y, r, c) in enumerate(NOTES):
    show(f"#b-n{i}", t + .2 + i * .25, x, y)
t = W("n4", "its own notes")
for i, (x, y, r, c) in enumerate(NOTES):
    show(f"#b-d{i}", t + i * .3, x + 52, y - 52)
t = W("n5", "The gateway only says")
show("#b-log", t, 710, 480, .5)
pulse("#b-log", W("n5", "two seconds"), 710, 480, 1.06)
show("#b-q", W("n5", "But where"), 830, 700)
V.say("#b-b1", "#b-sari-nod", "s1")

# ================================================================== scene 4: mini world (look C). One trace ID, one span per step
PX0, PY0, PW = 560, 34, 800
SPAN_S, SPAN_E = [0, .1, .22], [1, .92, .8]
PAN4, BARS4 = panel("d-pan", PX0, PY0, PW, ROW, [BLUE, ORANGE, TEAL], SPAN_S, SPAN_E)
ARC4 = [bezier((120, 330), (150, 380), (190, 480), STOP[0]), ARCS[1], ARCS[2]]
S4 = f"""
{backdrop("palegreen")}
<circle cx="200" cy="200" r="180" fill="#D6EFE3"/><circle cx="1760" cy="860" r="240" fill="#D6EFE3"/>
{world("d")}
<g id="d-pack" opacity="0">{rec_card("d-card", hidden=False, states=False)}
  <g transform="translate(0 -84)">{idtag("d-id", 0, 0, "trace 4bf9", VIOLET, hid=False)}</g></g>
{PAN4}
"""
a, b = V.scene("s4", S4)
keep_world("d", a, b)
park("d-pack", 120, 330, .4, -6)
t = W("n6", "one trace")
to("#d-pack", t - .3, .4, opacity=1, scale=1, ease="back.out(1.8)")
pulse("#d-id", t + .4, 0, -84, 1.15, 2)
t = W("n6", "carried in a header")
fly("#d-pack", ARC4[0], t - .5, .7)
fly("#d-pack", ARC4[1], t + .6, 1.0, rotation=6)
fly("#d-pack", ARC4[2], t + 1.9, 1.0, rotation=-4)
t = W("n7", "Each step records a span")
show("#d-pan", t - .3)
for i, (sel, x, y) in enumerate(BARS4):
    st(sel, scaleX=0, svgOrigin=f"{x:.1f} {y:.1f}")
    cx, cy = ISL[i]
    pulse(f"#d-h{i}", t + .2 + i * .5, cx + BX, cy - 100, 1.1)
    grow(sel, t + .2 + i * .5, 1.4 - i * .3, x, y)
flash_t = W("n7", "how long")
pulse("#d-pan", flash_t, PX0 + PW / 2, PY0 + 105, 1.04)

# ================================================================== scene 5: close-up (look B). The waterfall shows the bottleneck
# From the recorded latency trace: gateway 0-2082 ms, orders 13-2081, payment 34-2068, payment call 53-2055.
X0, PXMS = 420, 760 / 2100
WF = [("Gateway", 0, 2082, BLUE), ("Orders", 13, 2081, ORANGE), ("Payment", 34, 2068, TEAL), ("pay call", 53, 2055, RED)]
WY = [250, 360, 470, 580]


def wf_rows(p, rows, ys, x0, pxms, label_x):
    s = []
    for i, (name, t0, t1, c) in enumerate(rows):
        indent = 26 if i == 3 else 0
        s.append(f'<text x="{label_x + indent}" y="{ys[i] + 11}" font-size="32" font-weight="700" fill="{INK}">{name}</text>')
        s.append(bar(f"{p}-r{i}", x0 + t0 * pxms, ys[i], max(8, (t1 - t0) * pxms), c, h=56))
    return "".join(s)


S5 = f"""
{backdrop("desk")}
<circle cx="1560" cy="560" r="360" fill="#F1D9B0"/>
<g id="e-board">
<rect x="98" y="128" width="1150" height="640" rx="30" fill="#000" opacity=".12"/>
<rect x="90" y="118" width="1150" height="640" rx="30" fill="#FFFFFF"/>
{"".join(f'<path d="M{X0 + s * 1000 * PXMS:.0f} 196 V636" stroke="#E3E7EE" stroke-width="3"/><text x="{X0 + s * 1000 * PXMS:.0f}" y="690" text-anchor="middle" font-size="30" font-weight="700" fill="#5B6B82">{s} s</text>' for s in (0, 1, 2))}
{wf_rows("e", WF, WY, X0, PXMS, 130)}
</g>
{oval("e-ring", 802, 580, 400, 56, RED, 8)}
{pill("e-lab", 830, 172, "2.0 s of 2.1 s", RED, size=34)}
{at(1600, 1400, 2.4, flip(verifier("e-sari")))}
{bubble("e-b1", 1260, 64, 500, 120, (1560, 230), ["Found it. Payment!"], 38)}
"""
a, b = V.scene("s5", S5)
bob("#e-sari-head", a, b, -4, 2.0)
t = W("n8", "Put the spans")
for i, (name, t0, t1, c) in enumerate(WF):
    x = X0 + t0 * PXMS
    st(f"#e-r{i}", scaleX=0, svgOrigin=f"{x:.1f} {WY[i]}")
    grow(f"#e-r{i}", t + i * .35, 1.1, x, WY[i])
t = W("n9", "the slow step")
ft("#e-sari-mag", t, .25, dict(rotation=0, svgOrigin="54 -306"), rotation=-10, ease="sine.inOut", yoyo=True, repeat=3)
t = W("n9", "The payment call")
draw_t = t
to("#e-ring", draw_t, .3, opacity=1)
pulse("#e-r3", draw_t + .2, 802, 580, 1.04, 2)
show("#e-lab", W("n9", "two of the"), 830, 172)
V.say("#e-b1", "#e-sari-nod", "s2")

# ================================================================== scene 6: mini world (look C). Cascading failure, root cause
# From the recorded error trace: gateway 0-105 ms, orders 15-103, payment 37-102; all three marked error.
PAN6, BARS6 = panel("f-pan", PX0, PY0, PW, ROW, [RED, RED, RED], [0, 15 / 110, 37 / 110], [105 / 110, 103 / 110, 102 / 110])
RED_ARCS = ['M1440 470 C1300 330 1080 330 990 380', 'M830 380 C700 300 520 330 420 420']
S6 = f"""
{backdrop("paleblue")}
<circle cx="1700" cy="230" r="200" fill="#D5EAF6"/><circle cx="240" cy="880" r="230" fill="#D5EAF6"/>
{world("f")}
{"".join(f'<path id="f-a{i}" d="{d}" fill="none" stroke="{RED}" stroke-width="8" stroke-dasharray="4 20" stroke-linecap="round" opacity="0"/>' for i, d in enumerate(RED_ARCS))}
{pill("f-c2", ISL[2][0] + BX, ISL[2][1] - 340, "500", RED, size=36)}
{pill("f-c1", ISL[1][0] + BX, ISL[1][1] - 340, "502", RED, size=36)}
{pill("f-c0", ISL[0][0] + BX, ISL[0][1] - 340, "502", RED, size=36)}
<g id="f-note" opacity="0"><g transform="rotate(-5 150 330)"><rect x="60" y="250" width="180" height="150" rx="8" fill="#FDE68A"/>
<path d="M84 290 h120 M84 322 h100 M84 354 h70" stroke="{INK}" stroke-opacity=".45" stroke-width="9" stroke-linecap="round"/></g></g>
<path id="f-blame" d="M250 300 C450 160 700 170 860 250" fill="none" stroke="{INK}" stroke-width="7" stroke-dasharray="3 18" stroke-linecap="round" opacity="0"/>
{PAN6}
{oval("f-ring", PX0 + 190 + 580 * (37 / 110 + 102 / 110) / 2, PY0 + 20 + 170 / 3 * 2.5, 210, 30, AMBER, 8)}
{pill("f-root", 1540, 196, "ROOT CAUSE", AMBER, INK, size=34)}
"""
a, b = V.scene("s6", S6)
keep_world("f", a, b)
t = W("n10", "runs out of connections")
to("#f-db-red", t, .3, opacity=.55)
shake("#f-db", t, 5, 6)
t = W("n10", "and fails")
to("#f-h2-red", t, .3, opacity=.45)
shake("#f-h2", t, 4, 7)
show("#f-c2", t + .1, ISL[2][0] + BX, ISL[2][1] - 340)
t = W("n11", "The order service")
to("#f-a0", t - .2, .3, opacity=.9)
to("#f-h1-red", t + .2, .3, opacity=.45)
shake("#f-h1", t + .2, 4, 7)
show("#f-c1", t + .3, ISL[1][0] + BX, ISL[1][1] - 340)
t = W("n11", "so does the gateway")
to("#f-a1", t - .3, .3, opacity=.9)
to("#f-h0-red", t, .3, opacity=.45)
shake("#f-h0", t, 4, 7)
show("#f-c0", t + .1, ISL[0][0] + BX, ISL[0][1] - 340)
t = W("n12", "The gateway log")
show("#f-note", t, 150, 330)
to("#f-blame", W("n12", "blames"), .4, opacity=.8)
t = W("n12", "The trace points")
gone("#f-note", t - .3)
gone("#f-blame", t - .3)
gone("#f-c1", t - .3)
show("#f-pan", t - .1)
for i, (sel, x, y) in enumerate(BARS6):
    st(sel, scaleX=0, svgOrigin=f"{x:.1f} {y:.1f}")
    grow(sel, t + .1 + i * .2, .6, x, y)
t = W("n12", "the first red span")
to("#f-ring", t, .3, opacity=1)
pulse("#f-h2", t + .1, ISL[2][0] + BX, ISL[2][1] - 100, 1.12, 2)
show("#f-root", W("n12", "the root cause"), 1540, 196)

# ================================================================== scene 7: close-up (look B). Timeout and the ghost transaction
# From the recorded timeout trace: orders 14-1039 ms (gives up, 504); payment 34-2565 ms, still finishing the payment.
GX0, GPX = 990, 800 / 2600
GY = [300, 450]
ONE = GX0 + 1000 * GPX
S7 = f"""
{backdrop("navy")}
<circle cx="400" cy="560" r="360" fill="#36588F"/>
<rect x="788" y="128" width="1080" height="560" rx="30" fill="#000" opacity=".18"/>
<rect x="780" y="118" width="1080" height="560" rx="30" fill="#FFFFFF"/>
{"".join(f'<path d="M{GX0 + s * 1000 * GPX:.0f} 220 V540" stroke="#E3E7EE" stroke-width="3"/><text x="{GX0 + s * 1000 * GPX:.0f}" y="600" text-anchor="middle" font-size="30" font-weight="700" fill="#5B6B82">{s} s</text>' for s in (0, 1, 2))}
<text x="820" y="{GY[0] + 11}" font-size="32" font-weight="700" fill="{INK}">Orders</text>
<text x="820" y="{GY[1] + 11}" font-size="32" font-weight="700" fill="{INK}">Payment</text>
{bar("g-r0", GX0 + 14 * GPX, GY[0], (1039 - 14) * GPX, ORANGE, h=56)}
{bar("g-r1a", GX0 + 34 * GPX, GY[1], (1036 - 34) * GPX, TEAL, h=56)}
<g id="g-ghost">{bar("g-r1b", ONE - 20, GY[1], (2565 - 1000) * GPX + 20, TEAL, h=56, op=.45)}</g>
<path id="g-line" d="M{ONE:.0f} 170 V560" stroke="{RED}" stroke-width="6" stroke-dasharray="14 12" opacity="0"/>
{pill("g-504", ONE + 10, GY[0] - 80, "504 · gave up", RED, size=32)}
{pill("g-paid", GX0 + 2565 * GPX - 20, GY[1] + 90, "PAID", GREEN, size=34)}
{at(380, 1400, 2.4, verifier("g-sari"))}
{bubble("g-b1", 40, 50, 720, 120, (420, 232), ["The payment still went through!"], 36)}
"""
a, b = V.scene("s7", S7)
bob("#g-sari-head", a, b, -4, 2.0)
bob("#g-ghost", a, b, -3, 1.6)
st("#g-r0", scaleX=0, svgOrigin=f"{GX0 + 14 * GPX:.1f} {GY[0]}")
st("#g-r1a", scaleX=0, svgOrigin=f"{GX0 + 34 * GPX:.1f} {GY[1]}")
st("#g-r1b", scaleX=0, svgOrigin=f"{ONE - 20:.1f} {GY[1]}")
t = W("n13", "The order service")
grow("#g-r0", t, 1.6, GX0 + 14 * GPX, GY[0], ease="none")
grow("#g-r1a", t + .05, 1.6, GX0 + 34 * GPX, GY[1], ease="none")
t = W("n13", "then gives up")
to("#g-line", t - .1, .3, opacity=1)
show("#g-504", t, ONE + 10, GY[0] - 80)
t = W("n14", "keeps working alone")
grow("#g-r1b", t, 2.6, ONE - 20, GY[1], ease="none")
t = W("n14", "A ghost transaction")
pulse("#g-ghost", t, ONE + 200, GY[1], 1.05, 2)
show("#g-paid", T["s3"] - .1, GX0 + 2565 * GPX - 20, GY[1] + 90)
ft("#g-sari-mag", T["s3"], .2, dict(rotation=0, svgOrigin="54 -306"), rotation=-10, ease="sine.inOut", yoyo=True, repeat=3)
V.say("#g-b1", "#g-sari-nod", "s3")

# ================================================================== scene 8: mini world (look C). What this project is made of
ISL8 = [(250, 700), (580, 560), (910, 700)]
HUB = (1530, 840)
S8 = f"""
{backdrop("cream")}
<circle cx="1530" cy="420" r="300" fill="#FFE7C2"/>
{cloud("h-c1", 1100, 160, 1.0, "#FFFFFF", 1)}
{world("h", 240, ISL8, .7, 220)}
{"".join(pill(f"h-ot{i}", x + BX * .7, y - 250, "OTel", VIOLET, size=30) for i, (x, y) in enumerate(ISL8))}
{"".join(tile(f"h-t{i}") for i in range(3))}
{at(HUB[0], HUB[1], .9, hub("h-hub", name="JAEGER"))}
<g id="h-dash" opacity="0">
<rect x="68" y="34" width="660" height="220" rx="26" fill="#000" opacity=".12"/><rect x="60" y="24" width="660" height="220" rx="26" fill="{INK}"/>
<rect x="84" y="46" width="612" height="176" rx="16" fill="#F6F8FB"/>
</g>
{"".join(gdisc(f"h-k{i}", 165 + i * 150, 100, 40, c, g) + label(f"h-kl{i}", 165 + i * 150, 182, w, 28) for i, (c, g, w) in enumerate([(GREEN, g_check("#FFFFFF"), "normal"), (AMBER, g_clock("#FFFFFF", AMBER), "slow"), (RED, g_crack("#FFFFFF"), "error"), (VIOLET, g_clock("#FFFFFF", VIOLET), "timeout")]))}
"""
a, b = V.scene("s8", S8)
keep_world("h", a, b)
drift("#h-c1", a, b, -20, 30)
t = W("n15", "Open Telemetry")
for i, (x, y) in enumerate(ISL8):
    show(f"#h-ot{i}", t + i * .25, x + BX * .7, y - 250)
t = W("n15", "sends every span")
for i, (x, y) in enumerate(ISL8):
    start = (x + BX * .7, y - 200)
    path = bezier(start, (start[0] + 250, start[1] - 260), (HUB[0] - 260, HUB[1] - 560), (HUB[0], HUB[1] - 380))
    park(f"h-t{i}", start[0], start[1], .4)
    to(f"#h-t{i}", t + i * .35, .3, opacity=1, scale=1)
    fly(f"#h-t{i}", path, t + .2 + i * .35, 1.2)
    to(f"#h-t{i}", t + 1.35 + i * .35, .2, opacity=0)
t = W("n16", "draws the waterfall")
to("#h-hub-beam", t - .2, .4, opacity=1)
pulse("#h-hub-lamp", t, HUB[0], HUB[1] - 360, 1.15, 2)
t = W("n16", "A dashboard")
show("#h-dash", t - .1)
for i, w in enumerate(["normal", "slow", "failing", "timing out"]):
    tw = W("n16", w)
    show(f"#h-k{i}", tw, 165 + i * 150, 100)
    show(f"#h-kl{i}", tw + .1)

# ================================================================== scene 9: back in the village (look A), then the end card
S9 = f"""
{backdrop("sky")}
<g id="u-cam">
{village("u")}
{at(760, 960, 1.12, villager("u-vil"))}
{phone_in_hand("u-ph")}
{check_badge("u-tick", HAND[0] + 4, HAND[1] - 120, 38)}
</g>
<g id="x-card" opacity="0">
<rect width="1920" height="1080" fill="{INK}" opacity=".96"/>
<g id="x-ok"><circle cx="960" cy="360" r="112" fill="#FFFFFF"/><circle cx="960" cy="360" r="100" fill="{VIOLET}"/>
<g transform="translate(960 360) scale(2.4)">{g_net("#FFFFFF")}</g></g>
<g id="x-title"><text x="960" y="620" text-anchor="middle" font-size="58" font-weight="800" fill="#FFFFFF">One trace ID shows where time and errors go.</text></g>
<g id="x-small"><text x="960" y="694" text-anchor="middle" font-size="32" font-weight="600" fill="#C9D3E3">A simulation. Names and failures are made-up examples.</text></g>
</g>
"""
a, b = V.scene("s9", S9)
END = V.END
ft("#u-cam", a, T["CARD"] - a + 1, dict(scale=1.07, svgOrigin="900 640"), scale=1, ease="none")
alive("u", a, END)
st("#u-truck", autoAlpha=0)
st("#u-dust", autoAlpha=0)
bob("#u-vil-head", a, T["CARD"] + 1, -5, 2.2)
t = W("n17", "fix it")
pulse("#u-ph-btn", t, HAND[0] - 10, HAND[1] + 20, 1.25, 1)
t = W("n17", "quick again")
show("#u-tick", t, HAND[0] + 4, HAND[1] - 120)
hop("#u-vil", t + .2, -18)
to("#x-card", T["CARD"], .6, opacity=1, ease="power1.inOut")
ft("#x-ok", T["CARD"] + .2, .6, dict(opacity=0, scale=.5, svgOrigin="960 360"), opacity=1, scale=1, ease="back.out(1.6)")
ft("#x-title", T["CARD"] + .5, .6, dict(opacity=0, y=26), opacity=1, y=0)
ft("#x-small", T["CARD"] + 1.1, .6, dict(opacity=0, y=18), opacity=1, y=0)

V.write("How distributed tracing finds the slow step", SUBS, bg="sky", sub_border=True, overflow=True)
print(f"{P}: {V.END} s, {len(V.scenes)} scenes, {len(SUBS)} subtitle pieces, {len(J)} timeline calls")
