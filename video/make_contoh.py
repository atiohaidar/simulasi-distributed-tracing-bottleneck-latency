"""Build vid-contoh/index.html: a short sample video (about 25 seconds, four scenes) that uses the main parts of kit.py.

The story is made up: a dry water tap in a fictional village is reported, checked and fixed. Copy this file to
make_<name>.py and vid-contoh/voices.json to vid-<name>/voices.json to start a new video.
The four scenes use the three camera looks in turn (STYLE.md): A wide village, B close-up, C mini world, A again.
Run:  ./build.sh contoh check
"""
from kit import *

P = "vid-contoh"

# ================================================================== the script: clips of voices.json placed in time
# A clip id starts the clip; +name / +seconds waits; any other word is a mark (scene S1, S2 ..., CARD, END).
PLAN = """
S1 +lead n1 +turn k1 +out
S2 +lead n2 +hold
S3 +lead n3 +turn v1 +out
S4 +lead n4 +0.6
CARD +4.2 END
"""
V = Video(P, PLAN)
T, L, W = V.T, V.L, V.W

# Subtitles in normal spelling ("Pak" on screen, "Pahk" for the voice). Dialogue goes in bubbles, not subtitles.
SUBS = V.subs({
    "n1": ["In a small village, the water tap by the road has stopped working."],
    "n2": ["Sari, the field officer, writes it down,", "with the place and a photo."],
    "n3": ["The report travels to the office,", "where a checker looks at it."],
    "n4": ["Two days later, the water runs again."],
})

TAP = (560, 960)   # where the village tap stands in scenes 1 and 4


def tap(p, flowing=False):
    """A village water tap on a post, ground point (0, 0). {p}-drop is the water: a few drops, or a stream."""
    water = (f'<g id="{p}-drop"><path d="M58 -112 V-8" stroke="#7CC4EE" stroke-width="14" stroke-linecap="round"/>'
             f'<ellipse cx="58" cy="-2" rx="34" ry="8" fill="#7CC4EE" opacity=".8"/></g>' if flowing else
             f'<g id="{p}-drop" opacity="0"><path d="M58 -98 q-9 13 0 18 q9 -5 0 -18Z" fill="#7CC4EE"/></g>')
    return f'''<g id="{p}"><ellipse cx="20" cy="0" rx="70" ry="12" fill="#000" opacity=".12"/>
    <rect x="-14" y="-150" width="28" height="150" rx="8" fill="#5B6B82"/><rect x="-24" y="-162" width="48" height="22" rx="8" fill="#3F4C63"/>
    <path d="M14 -140 H58 V-112" fill="none" stroke="#3F4C63" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="22" y="-160" width="34" height="12" rx="6" fill="{RED}"/>{water}</g>'''


# ================================================================== scene 1: the village (look A). The tap is dry
S1 = f"""
{backdrop("sky")}
<g id="a-cam">
{village("a")}
{at(*TAP, 1.1, tap("a-tap"))}
{at(760, 960, 1.12, villager("a-vil"))}
{at(1150, 968, 1.12, officer("a-off"))}
</g>
{bubble("a-b1", 420, 210, 470, 130, (760, 410), ["The tap is dry again!"], 38)}
"""
a, b = V.scene("s1", S1)
ft("#a-cam", 0, b, dict(scale=1, svgOrigin="760 700"), scale=1.06, ease="none")
alive("a", 0, b)
st("#a-truck", autoAlpha=0)
st("#a-dust", autoAlpha=0)
bob("#a-vil-head", 0, b, -5, 2.2)
bob("#a-off-head", 0, b, -5, 2.6)
t = W("n1", "the water tap")
pulse("#a-tap", t, TAP[0], TAP[1], 1.08)
ft("#a-tap-drop", t + .4, .5, dict(opacity=0, y=-6), opacity=1, y=26, ease="power1.in", repeat=2, repeatDelay=.3)
ft("#a-vil-arm", T["k1"] - .3, .5, dict(rotation=110, svgOrigin="56 -304"), rotation=0, ease="back.out(1.6)")
V.say("#a-b1", "#a-vil-nod", "k1")
to("#a-vil-arm", T["k1"] + L["k1"] + .2, .5, rotation=110, ease="power2.inOut")

# ================================================================== scene 2: close-up (look B). The report is made
S2 = f"""
{backdrop("yellow")}
<path d="M1060 0 H1920 V1080 H820Z" fill="#1F8A8A"/>
<circle id="b-o1" cx="450" cy="560" r="330" fill="#FFD77F"/><circle id="b-o2" cx="1470" cy="540" r="330" fill="#2A9D9D"/>
<g opacity=".5">{house(110, 1010, 1.2, "#E9A93A", "#D9942A")}</g>
{at(1470, 1400, 2.4, officer("b-off"))}
<g transform="rotate(-3 700 515)"><g id="b-card" opacity="0">
  <rect x="488" y="342" width="440" height="370" rx="28" fill="#000" opacity=".14"/>
  <rect x="480" y="330" width="440" height="370" rx="28" fill="#FFFFFF"/>
  <g id="b-title"><text x="520" y="394" font-size="28" font-weight="800" fill="#5B6B82" letter-spacing="3">NEW REPORT</text>
  <text x="520" y="456" font-size="52" font-weight="800" fill="{INK}">Dry water tap</text></g>
  <rect x="520" y="484" width="360" height="4" rx="2" fill="#E3E7EE"/>
  <g id="b-place" opacity="0"><g id="b-pin"><path d="M526 528 a22 22 0 1 1 44 0 c0 17 -22 40 -22 40 c0 0 -22 -23 -22 -40Z" fill="{RED}"/><circle cx="548" cy="528" r="8.5" fill="#FFFFFF"/></g>
  <text x="590" y="550" font-size="38" font-weight="700" fill="{INK}">Village A</text></g>
  <g id="b-photo" opacity="0"><rect x="520" y="590" width="150" height="90" rx="12" fill="#BFE3F2"/><path d="M520 646 h150 v22 a12 12 0 0 1 -12 12 h-126 a12 12 0 0 1 -12 -12Z" fill="#EBDDBB"/>
  <rect x="586" y="606" width="12" height="44" rx="4" fill="#5B6B82"/><path d="M598 614 H618 V628" fill="none" stroke="#3F4C63" stroke-width="7" stroke-linecap="round"/>
  <text x="694" y="648" font-size="36" font-weight="700" fill="{INK}">Photo</text></g>
</g></g>
{chip("b-draft", 700, 770, "draft")}
<g id="b-tag" opacity="0"><path d="M1444 140 L1470 172 L1496 140Z" fill="#FFFFFF"/><rect x="1290" y="74" width="360" height="70" rx="35" fill="#FFFFFF"/>
<text x="1470" y="121" text-anchor="middle" font-size="34" font-weight="800" fill="{INK}">Sari · Officer</text></g>
"""
a, b = V.scene("s2", S2)
ft("#b-off", a + .5, .7, dict(x=260), x=0, ease="power3.out")
ft("#b-o1", a, 2.6, dict(scale=.94, svgOrigin="450 560"), scale=1.04, ease="sine.inOut", yoyo=True, repeat=reps(a, b, 2.6))
bob("#b-off-head", a, b, -4, 2.0)
show("#b-tag", T["n2"] + .2, 1470, 172)
t = W("n2", "writes it down")
talk("#b-off-nod", t, 1.2)
ft("#b-off-tab", t, .14, dict(rotation=0, svgOrigin="0 -212"), rotation=4, ease="sine.inOut", yoyo=True, repeat=7)
show("#b-card", t + .1, 700, 515, .5)
ft("#b-title", t + .22, .35, dict(opacity=0, x=-24), opacity=1, x=0)
t = W("n2", "with the place")
to("#b-place", t, .3, opacity=1)
ft("#b-pin", t, .7, dict(y=-70), y=0, ease="bounce.out")
t = W("n2", "a photo")
ft("#b-photo", t, .5, dict(opacity=0, x=90), opacity=1, x=0, ease="back.out(1.4)")
show("#b-draft", t + .6, 700, 770)

# ================================================================== scene 3: mini world (look C). The report is checked
ARC = bezier((760, 600), (960, 380), (1220, 330), (1450, 440))
S3 = f"""
{backdrop("cream")}
<circle cx="300" cy="230" r="230" fill="#FFE7C2"/><circle cx="1650" cy="880" r="260" fill="#FDE2D0"/>
{cloud("c-c1", 1000, 250, 1.2, "#FFFFFF", 1)}{cloud("c-c2", 130, 470, .9, "#FFFFFF", 1)}
<g id="c-v">
{island(620, 720, 470)}
{house(380, 660, 1.05)}{house(520, 652, .9, roof="#C4673F")}{palm(650, 660, .8)}{tree(900, 700, .8, "#3FA57D", "#55B98F")}
{at(560, 820, 1, mini_villager("c-vil"))}
{at(720, 826, 1, mini_officer("c-off"))}
{flag(220, 744, "VILLAGE", "#2563EB")}
</g>
<g id="c-o">
{island(1560, 540, 270, "#A9DCC0")}
<rect x="1470" y="350" width="190" height="180" rx="10" fill="#F6F8FB"/><rect x="1456" y="336" width="218" height="26" rx="8" fill="{TEAL}"/>
<g fill="#9CC3E6"><rect x="1492" y="382" width="34" height="34" rx="4"/><rect x="1548" y="382" width="34" height="34" rx="4"/><rect x="1604" y="382" width="34" height="34" rx="4"/></g>
<rect x="1546" y="450" width="38" height="80" rx="4" fill="#8A5A3C"/>
{flag(1730, 540, "OFFICE", TEAL)}
{at(1640, 610, 1, mini_verifier("c-ver"))}
</g>
<path id="c-arc" d="M760 600 C960 380 1220 330 1450 440" fill="none" stroke="{INK}" stroke-width="6" stroke-dasharray="2 18" stroke-linecap="round" opacity="0"/>
{rec_card("c-card")}
{bubble("c-b1", 1200, 130, 520, 130, (1620, 400), ["Clear and complete."], 38)}
"""
a, b = V.scene("s3", S3)
bob("#c-v", a, b, -9, 3.0)
bob("#c-o", a, b, 9, 3.4)
drift("#c-c1", a, b, -20, 40)
bob("#c-off-head", a, b, -3, 1.8)
bob("#c-vil-head", a, b, -3, 2.2)
bob("#c-ver-head", a, b, -3, 2.0)
park("c-card", ARC[0][0], ARC[0][1], .3, -10)
t = T["n3"] + .3
to("#c-arc", t, .5, opacity=.55)
to("#c-card", t + .2, .4, opacity=1, scale=1, ease="back.out(1.8)")
fly("#c-card", ARC, W("n3", "travels") + .2, 1.7, rotation=8)
t = W("n3", "a checker")
ft("#c-ver-mag", t, .2, dict(rotation=0, svgOrigin="54 -306"), rotation=-9, ease="sine.inOut", yoyo=True, repeat=5)
V.say("#c-b1", None, "v1")
tilt_t = T["v1"]
ft("#c-ver-head", tilt_t, .16, dict(rotation=0, svgOrigin="0 -100"), rotation=5, ease="sine.inOut", yoyo=True,
   repeat=max(1, 2 * round(L["v1"] / .32) - 1), immediateRender=False)
show("#c-card-v", W("v1", "complete"), 0, -86)
show("#c-card-ok", W("v1", "complete") + .3, 58, -40)

# ================================================================== scene 4: back in the village (look A), then the end card
S4 = f"""
{backdrop("sky")}
<g id="u-cam">
{village("u")}
{at(*TAP, 1.1, tap("u-tap", flowing=True))}
{at(760, 960, 1.12, villager("u-vil"))}
{at(1150, 968, 1.12, officer("u-off"))}
{check_badge("u-tick", 640, 760, 34)}
</g>
<g id="x-card" opacity="0">
<rect width="1920" height="1080" fill="{INK}" opacity=".95"/>
<g id="x-ok"><circle cx="960" cy="360" r="112" fill="#FFFFFF"/><circle cx="960" cy="360" r="100" fill="{GREEN}"/><g transform="translate(960 360) scale(2.6)">{g_check("#FFFFFF")}</g></g>
<g id="x-title"><text x="960" y="620" text-anchor="middle" font-size="58" font-weight="800" fill="#FFFFFF">One report, checked and fixed.</text></g>
<g id="x-small"><text x="960" y="694" text-anchor="middle" font-size="32" font-weight="600" fill="#C9D3E3">Names and places are made-up examples.</text></g>
</g>
"""
a, b = V.scene("s4", S4)
END = V.END
ft("#u-cam", a, T["CARD"] - a + 1, dict(scale=1.06, svgOrigin="760 700"), scale=1, ease="none")
alive("u", a, END)
st("#u-truck", autoAlpha=0)
st("#u-dust", autoAlpha=0)
st("#u-vil-arm", rotation=110, svgOrigin="56 -304")
bob("#u-vil-head", a, T["CARD"] + 1, -5, 2.2)
bob("#u-off-head", a, T["CARD"] + 1, -5, 2.6)
ft("#u-tap-drop", a, .3, dict(scaleY=.96, svgOrigin="58 -112"), scaleY=1.04, ease="sine.inOut", yoyo=True, repeat=reps(a, T["CARD"] + 1, .3))
t = W("n4", "the water runs")
show("#u-tick", t, 640, 760)
hop("#u-vil", t + .2, -18)
hop("#u-off-tab", t + .5, -10)
to("#x-card", T["CARD"], .6, opacity=1, ease="power1.inOut")
ft("#x-ok", T["CARD"] + .2, .6, dict(opacity=0, scale=.5, svgOrigin="960 360"), opacity=1, scale=1, ease="back.out(1.6)")
ft("#x-title", T["CARD"] + .5, .6, dict(opacity=0, y=26), opacity=1, y=0)
ft("#x-small", T["CARD"] + 1.1, .6, dict(opacity=0, y=18), opacity=1, y=0)

V.write("Sample · The dry tap", SUBS, bg="sky", sub_border=True, overflow=True)   # overflow: big close-up people leave the frame on purpose
print(f"{P}: {V.END} s, {len(V.scenes)} scenes, {len(SUBS)} subtitle pieces, {len(J)} timeline calls")
