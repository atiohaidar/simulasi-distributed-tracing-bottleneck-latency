"""Shared kit for flat-cartoon explainer videos: cast, props, timing, animation helpers and the page shell.

A video generator (make_<name>.py, next to this file) imports everything from here and holds only its own scenes:

    from kit import *

    V = Video("vid-<name>", PLAN)                    # clips of vid-<name>/voices.json placed in time
    T, L, W = V.T, V.L, V.W                          # W(clip, "phrase"): the second a phrase is spoken
    SUBS = V.subs({"n1": ["first piece,", "second piece."], ...})
    a, b = V.scene("s1", svg)                        # registers the scene and cross-fades into it at mark S1
    bob("#a-officer-head", a, b, -5, 2.6)            # timeline calls, written in Python
    V.write("Title", SUBS, sub_border=True)

Style rules (STYLE.md): flat cartoon people, no faces, heads float above the body, every woman wears a hijab.
Everything here is drawn by hand as SVG; there are no brand logos.

Conventions
- People are drawn with the feet at (0, 0). Full size is about 470 tall, mini about 230 tall. Place them with at().
- The first argument p is the id prefix. Animated parts: {p}-head (float), {p}-nod (nod while talking, full size only),
  {p}-arm, {p}-tab (the officer's tablet), {p}-mag (magnifier).
- Shoulder pivots for svgOrigin: villager, admin and manager "56 -304"; women "54 -306"; pump jack beam "34 -96".
- Some people take a parameter for a second look (prop=, hold=, cut=). Change a drawing only after rebuilding the
  videos that use it and looking at the stills.
"""
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ================================================================== palette and constants
INK = "#1F2A44"      # main ink, also the night-blue background
SKIN_O = "#F2C7A5"   # the officer
SKIN_W = "#C98F62"   # the villager
SKIN_A = "#D9A47A"   # Admin
SKIN_V = "#EBB893"   # Verifier
SKIN_M = "#C99A6E"   # manager (Regional), also the second field officer
SKIN_T = "#EBC09A"   # Top Management
GREEN, AMBER, RED, BLUE, TEAL, ORANGE, VIOLET = "#15803D", "#F2B544", "#D9573B", "#2563EB", "#0F8A78", "#F97316", "#7C3AED"

HID = 'opacity="0" visibility="hidden"'   # start hidden; show with autoAlpha

# Scene backgrounds already used. Give each scene one that differs clearly from the scene before it.
BG = {"sky": "#BFE3F2", "cream": "#FFF4E3", "paleblue": "#E8F4FB", "teal": "#1F8A8A", "desk": "#E9C99A", "yellow": "#FFC857",
      "palegreen": "#EAF6F0", "night": INK, "office": "#3A4E82", "navy": "#2D4A7A"}

# Record status chips: key → (text, background, text colour). Drawn by chip().
CHIP = {"draft": ("Draft", "#E2E8F0", "#334155"), "wait": ("Waiting for verification", "#1D4ED8", "#FFFFFF"),
        "fix": ("Needs fixing", "#C2410C", "#FFFFFF"), "ok": ("Verified", "#15803D", "#FFFFFF")}


def backdrop(c="sky"):
    """The full-frame background of a scene: a key of BG or any colour."""
    return f'<rect width="1920" height="1080" fill="{BG.get(c, c)}"/>'


# ================================================================== people, full size (feet at 0, 0; about 470 tall)
def officer(p, vest="#F97316", shirt="#3B82C4", hijab="#1D4E89", trousers="#2E4057"):
    return f'''<g id="{p}">
    <ellipse cx="0" cy="6" rx="92" ry="14" fill="#000" opacity=".14"/>
    <rect x="-40" y="-18" width="36" height="20" rx="8" fill="#2B2F3A"/><rect x="4" y="-18" width="36" height="20" rx="8" fill="#2B2F3A"/>
    <rect x="-36" y="-172" width="30" height="160" rx="12" fill="{trousers}"/><rect x="6" y="-172" width="30" height="160" rx="12" fill="{trousers}"/>
    <path d="M-60 -326 Q-68 -170 -54 -150 H54 Q68 -170 60 -326 Q0 -350 -60 -326Z" fill="{shirt}"/>
    <path d="M-60 -326 Q-64 -210 -56 -176 H-18 V-338 Q-42 -336 -60 -326Z" fill="{vest}"/>
    <path d="M60 -326 Q64 -210 56 -176 H18 V-338 Q42 -336 60 -326Z" fill="{vest}"/>
    <rect x="-60" y="-236" width="42" height="12" fill="#FDE68A"/><rect x="18" y="-236" width="42" height="12" fill="#FDE68A"/>
    <path d="M-54 -306 L-74 -232 L-26 -204" fill="none" stroke="{shirt}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M54 -306 L74 -232 L30 -204" fill="none" stroke="{shirt}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>
    <g id="{p}-tab"><g transform="rotate(-8 0 -210)"><rect x="-46" y="-246" width="96" height="68" rx="9" fill="#1F2937"/><rect x="-39" y="-239" width="82" height="54" rx="4" fill="#DDF1FF"/>
      <rect x="-31" y="-230" width="40" height="7" rx="3.5" fill="#3B82C4"/><rect x="-31" y="-217" width="62" height="6" rx="3" fill="#9CC3E6"/><rect x="-31" y="-205" width="50" height="6" rx="3" fill="#9CC3E6"/></g></g>
    <circle cx="-26" cy="-202" r="13" fill="{SKIN_O}"/><circle cx="32" cy="-202" r="13" fill="{SKIN_O}"/>
    <g id="{p}-head"><g id="{p}-nod"><g transform="translate(0 -34)">
      <path d="M-56 -372 Q-64 -322 0 -314 Q64 -322 56 -372Z" fill="{hijab}"/>
      <ellipse cx="0" cy="-386" rx="62" ry="66" fill="{hijab}"/>
      <ellipse cx="0" cy="-382" rx="41" ry="45" fill="{SKIN_O}"/>
      <path d="M-60 -412 Q-60 -474 0 -474 Q60 -474 60 -412Z" fill="#FFFFFF"/>
      <rect x="-68" y="-418" width="136" height="13" rx="6.5" fill="#E3E7EE"/><rect x="-6" y="-476" width="12" height="34" rx="6" fill="#E3E7EE"/>
    </g></g></g>
    </g>'''


def villager(p, shirt="#B5533C", trousers="#5B4636", hat="#E7C56B"):
    """The right arm is its own group, drawn pointing; rotate it about the shoulder (56, -304) to lower it."""
    return f'''<g id="{p}">
    <ellipse cx="0" cy="6" rx="92" ry="14" fill="#000" opacity=".14"/>
    <rect x="-42" y="-12" width="38" height="14" rx="7" fill="#7A5A3C"/><rect x="4" y="-12" width="38" height="14" rx="7" fill="#7A5A3C"/>
    <rect x="-34" y="-44" width="26" height="36" rx="10" fill="{SKIN_W}"/><rect x="8" y="-44" width="26" height="36" rx="10" fill="{SKIN_W}"/>
    <rect x="-38" y="-172" width="34" height="134" rx="12" fill="{trousers}"/><rect x="4" y="-172" width="34" height="134" rx="12" fill="{trousers}"/>
    <g id="{p}-arm">
      <path d="M56 -304 L84 -326" fill="none" stroke="{shirt}" stroke-width="32" stroke-linecap="round"/>
      <path d="M84 -326 L140 -366" fill="none" stroke="{SKIN_W}" stroke-width="24" stroke-linecap="round"/>
      <circle cx="146" cy="-370" r="14" fill="{SKIN_W}"/><path d="M150 -374 L176 -390" stroke="{SKIN_W}" stroke-width="11" stroke-linecap="round"/>
    </g>
    <path d="M-62 -322 Q-70 -170 -56 -150 H56 Q70 -170 62 -322 Q0 -346 -62 -322Z" fill="{shirt}"/>
    <rect x="-3" y="-336" width="6" height="186" fill="#000" opacity=".12"/>
    <path d="M-56 -304 L-72 -252" fill="none" stroke="{shirt}" stroke-width="32" stroke-linecap="round"/>
    <path d="M-72 -252 L-70 -190" fill="none" stroke="{SKIN_W}" stroke-width="24" stroke-linecap="round"/>
    <g id="{p}-head"><g id="{p}-nod"><g transform="translate(0 -12)">
      <circle cx="0" cy="-384" r="43" fill="{SKIN_W}"/>
      <path d="M-43 -392 Q-47 -366 -36 -352 L-39 -396Z" fill="#D9DCE2"/><path d="M43 -392 Q47 -366 36 -352 L39 -396Z" fill="#D9DCE2"/>
      <ellipse cx="0" cy="-414" rx="84" ry="13" fill="#D4AE4E"/><path d="M-84 -414 L0 -480 L84 -414Z" fill="{hat}"/>
      <path d="M-42 -447 L42 -447 M-63 -430 L63 -430" stroke="#D4AE4E" stroke-width="4"/>
    </g></g></g>
    </g>'''


def admin(p, shirt="#5B4BB7", trousers="#2B2F3A", skin=SKIN_A, prop="stamp"):
    """Man in a polo shirt with a lanyard, an ID card and a black cap (peci). The right arm {p}-arm swings about the
    shoulder (56, -304). prop="stamp": he holds a rubber stamp. prop="wrench": he holds a wrench up
   . The two drawings also differ in the collar, the card, the left arm and the height of the head."""
    if prop == "wrench":
        return f'''<g id="{p}">
    <ellipse cx="0" cy="6" rx="92" ry="14" fill="#000" opacity=".14"/>
    <rect x="-42" y="-16" width="38" height="18" rx="8" fill="#1B1E27"/><rect x="4" y="-16" width="38" height="18" rx="8" fill="#1B1E27"/>
    <rect x="-38" y="-172" width="34" height="160" rx="12" fill="{trousers}"/><rect x="4" y="-172" width="34" height="160" rx="12" fill="{trousers}"/>
    <path d="M-62 -322 Q-70 -170 -56 -150 H56 Q70 -170 62 -322 Q0 -346 -62 -322Z" fill="{shirt}"/>
    <path d="M-20 -338 L0 -306 L20 -338 Q0 -344 -20 -338Z" fill="#FFFFFF"/>
    <path d="M-22 -334 L0 -250 L22 -334" fill="none" stroke="#FDE68A" stroke-width="5"/>
    <rect x="-17" y="-254" width="34" height="42" rx="5" fill="#FFFFFF"/><rect x="-10" y="-246" width="20" height="12" rx="3" fill="#9CC3E6"/><rect x="-10" y="-228" width="20" height="5" rx="2.5" fill="{INK}"/>
    <path d="M-56 -304 L-64 -206" fill="none" stroke="{shirt}" stroke-width="32" stroke-linecap="round"/>
    <path d="M-64 -240 L-64 -200" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/><circle cx="-64" cy="-188" r="14" fill="{skin}"/>
    <g id="{p}-arm">
      <path d="M134 -356 L170 -440" fill="none" stroke="#9AA3B2" stroke-width="13" stroke-linecap="round"/>
      <path d="M156 -462 a22 22 0 1 0 34 14" fill="none" stroke="#9AA3B2" stroke-width="12" stroke-linecap="round"/>
      <path d="M56 -304 L96 -288" fill="none" stroke="{shirt}" stroke-width="32" stroke-linecap="round"/>
      <path d="M96 -288 L130 -346" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/><circle cx="133" cy="-352" r="14" fill="{skin}"/>
    </g>
    <g id="{p}-head"><g id="{p}-nod"><g transform="translate(0 -30)">
      <circle cx="0" cy="-384" r="43" fill="{skin}"/>
      <path d="M-42 -398 L-39 -440 Q0 -452 39 -440 L42 -398 Q0 -410 -42 -398Z" fill="#1F2430"/>
    </g></g></g>
    </g>'''
    return f'''<g id="{p}">
    <ellipse cx="0" cy="6" rx="92" ry="14" fill="#000" opacity=".14"/>
    <rect x="-42" y="-16" width="38" height="18" rx="8" fill="#1B1E27"/><rect x="4" y="-16" width="38" height="18" rx="8" fill="#1B1E27"/>
    <rect x="-38" y="-172" width="34" height="160" rx="12" fill="{trousers}"/><rect x="4" y="-172" width="34" height="160" rx="12" fill="{trousers}"/>
    <g id="{p}-arm">
      <path d="M56 -304 L98 -282" fill="none" stroke="{shirt}" stroke-width="32" stroke-linecap="round"/>
      <path d="M98 -282 L150 -296" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
      <rect x="146" y="-346" width="22" height="62" rx="9" fill="#8A5A3C"/>
      <rect x="136" y="-288" width="42" height="16" rx="5" fill="#5B3A22"/><rect x="132" y="-274" width="50" height="9" rx="3" fill="#D9573B"/>
      <circle cx="157" cy="-302" r="16" fill="{skin}"/>
    </g>
    <path d="M-62 -322 Q-70 -170 -56 -150 H56 Q70 -170 62 -322 Q0 -346 -62 -322Z" fill="{shirt}"/>
    <path d="M-17 -337 L0 -310 L17 -337Z" fill="#FFFFFF"/>
    <path d="M-15 -334 L0 -262 L15 -334" fill="none" stroke="#FDE68A" stroke-width="5"/>
    <rect x="-18" y="-266" width="36" height="44" rx="5" fill="#FFFFFF"/><rect x="-11" y="-258" width="22" height="15" rx="3" fill="#9CC3E6"/><rect x="-11" y="-237" width="22" height="5" rx="2.5" fill="#B8C3D4"/>
    <path d="M-56 -304 L-72 -252" fill="none" stroke="{shirt}" stroke-width="32" stroke-linecap="round"/>
    <path d="M-72 -252 L-70 -190" fill="none" stroke="{skin}" stroke-width="24" stroke-linecap="round"/>
    <g id="{p}-head"><g id="{p}-nod"><g transform="translate(0 -12)">
      <circle cx="0" cy="-384" r="43" fill="{skin}"/>
      <path d="M-44 -396 L-38 -440 Q0 -454 38 -440 L44 -396 Q0 -410 -44 -396Z" fill="#1F2430"/>
    </g></g></g>
    </g>'''


def woman(p, blazer=TEAL, inner="#F6F8FB", hijab="#9D2B4A", skirt="#1E3A4C", skin=SKIN_V, mag=False, hijab2="#7E1F3A"):
    """Woman in a hijab, blazer and long skirt. With mag=True the right arm holds a magnifier; the whole arm
    is the group {p}-mag and swings about the shoulder (54, -306)."""
    larm = f'<path d="M-54 -306 L-64 -206" fill="none" stroke="{blazer}" stroke-width="30" stroke-linecap="round"/><circle cx="-64" cy="-188" r="13" fill="{skin}"/>'
    if mag:
        larm = f'<path d="M-54 -306 L-74 -232 L-34 -206" fill="none" stroke="{blazer}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/><circle cx="-30" cy="-204" r="13" fill="{skin}"/>'
        arm = f'''<g id="{p}-mag"><path d="M54 -306 L96 -250 L150 -262" fill="none" stroke="{blazer}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="158" cy="-264" r="13" fill="{skin}"/><path d="M166 -266 L184 -270" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>
      <circle cx="212" cy="-276" r="30" fill="#DDF1FF" stroke="{INK}" stroke-width="8"/><path d="M198 -288 q10 -10 22 -6" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/></g>'''
    else:
        arm = f'<g id="{p}-arm"><path d="M54 -306 L62 -206" fill="none" stroke="{blazer}" stroke-width="30" stroke-linecap="round"/><circle cx="62" cy="-188" r="13" fill="{skin}"/></g>'
    return f'''<g id="{p}">
    <ellipse cx="0" cy="6" rx="92" ry="14" fill="#000" opacity=".14"/>
    <rect x="-38" y="-14" width="34" height="16" rx="8" fill="#2B2F3A"/><rect x="4" y="-14" width="34" height="16" rx="8" fill="#2B2F3A"/>
    <path d="M-50 -180 L-60 -12 H60 L50 -180Z" fill="{skirt}"/>
    <path d="M-60 -326 Q-68 -170 -54 -150 H54 Q68 -170 60 -326 Q0 -350 -60 -326Z" fill="{blazer}"/>
    <path d="M-18 -340 L0 -258 L18 -340Q0 -346 -18 -340Z" fill="{inner}"/>
    <circle cx="0" cy="-226" r="5" fill="#000" opacity=".28"/><circle cx="0" cy="-200" r="5" fill="#000" opacity=".28"/>
    {larm}
    {arm}
    <g id="{p}-head"><g id="{p}-nod"><g transform="translate(0 -42)">
      <path d="M-58 -372 Q-72 -318 0 -310 Q72 -318 58 -372Z" fill="{hijab}"/>
      <ellipse cx="0" cy="-386" rx="62" ry="66" fill="{hijab}"/>
      <ellipse cx="0" cy="-380" rx="41" ry="45" fill="{skin}"/>
      <path d="M-41 -388 Q-36 -428 0 -428 Q36 -428 41 -388 Q0 -412 -41 -388Z" fill="{hijab2}"/>
    </g></g></g>
    </g>'''


def verifier(p, hold="out", blazer=TEAL, hijab="#9D2B4A", hijab2="#7E1F3A", skirt="#1E3A4C", skin=SKIN_V):
    """The Verifier: a woman in a hijab with a magnifier. hold="out": the magnifier is held forward and the arm is the
    group {p}-mag (this is woman(mag=True)). hold="up": the magnifier is raised and the arm is the
    group {p}-arm. Both swing about the shoulder (54, -306)."""
    if hold == "out":
        return woman(p, blazer=blazer, hijab=hijab, skirt=skirt, skin=skin, mag=True, hijab2=hijab2)
    return f'''<g id="{p}">
    <ellipse cx="0" cy="6" rx="92" ry="14" fill="#000" opacity=".14"/>
    <rect x="-38" y="-14" width="34" height="16" rx="8" fill="#2B2F3A"/><rect x="4" y="-14" width="34" height="16" rx="8" fill="#2B2F3A"/>
    <path d="M-54 -176 L-64 -14 H64 L54 -176Z" fill="{skirt}"/>
    <path d="M-60 -326 Q-68 -170 -54 -150 H54 Q68 -170 60 -326 Q0 -350 -60 -326Z" fill="{blazer}"/>
    <path d="M-17 -340 L0 -252 L17 -340Z" fill="#FFFFFF"/><circle cx="0" cy="-226" r="5" fill="#0B6B5D"/><circle cx="0" cy="-200" r="5" fill="#0B6B5D"/>
    <path d="M-54 -306 L-74 -232 L-34 -206" fill="none" stroke="{blazer}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="-30" cy="-204" r="13" fill="{skin}"/>
    <g id="{p}-arm">
      <path d="M54 -306 L90 -250 L114 -300" fill="none" stroke="{blazer}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M118 -312 L134 -340" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>
      <circle cx="148" cy="-368" r="30" fill="#DDF1FF" fill-opacity=".5" stroke="{INK}" stroke-width="9"/><path d="M134 -378 a18 18 0 0 1 14 -10" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>
      <circle cx="116" cy="-306" r="13" fill="{skin}"/>
    </g>
    <g id="{p}-head"><g id="{p}-nod"><g transform="translate(0 -34)">
      <path d="M-56 -372 Q-64 -322 0 -314 Q64 -322 56 -372Z" fill="{hijab}"/>
      <ellipse cx="0" cy="-386" rx="62" ry="66" fill="{hijab}"/>
      <ellipse cx="0" cy="-380" rx="41" ry="45" fill="{skin}"/>
      <path d="M-41 -388 Q-36 -428 0 -428 Q36 -428 41 -388 Q0 -412 -41 -388Z" fill="{hijab2}"/>
    </g></g></g>
    </g>'''


def top_management(p):
    """Top Management: a woman in a pink hijab and a dark violet blazer. The right arm is {p}-arm."""
    return woman(p, blazer="#3F3A7A", hijab="#D9839B", skirt="#1F2937", skin=SKIN_T, hijab2="#BF6480")


def manager(p, jacket="#3F4C63", shirt="#FFFFFF", tie="#D9573B", skin=SKIN_M, hair="#2B2F3A", trousers="#1F2937"):
    """Man in a suit. The right arm hangs straight; rotate it about the shoulder (56, -304): -75 points to the right."""
    return f'''<g id="{p}">
    <ellipse cx="0" cy="6" rx="92" ry="14" fill="#000" opacity=".14"/>
    <rect x="-42" y="-16" width="38" height="18" rx="8" fill="#14171F"/><rect x="4" y="-16" width="38" height="18" rx="8" fill="#14171F"/>
    <rect x="-38" y="-172" width="34" height="160" rx="12" fill="{trousers}"/><rect x="4" y="-172" width="34" height="160" rx="12" fill="{trousers}"/>
    <g id="{p}-arm"><path d="M56 -304 L60 -206" fill="none" stroke="{jacket}" stroke-width="32" stroke-linecap="round"/><circle cx="60" cy="-186" r="14" fill="{skin}"/></g>
    <path d="M-62 -322 Q-70 -170 -56 -150 H56 Q70 -170 62 -322 Q0 -346 -62 -322Z" fill="{jacket}"/>
    <path d="M-24 -337 L0 -246 L24 -337 Q0 -344 -24 -337Z" fill="{shirt}"/>
    <path d="M-7 -334 L0 -322 L7 -334 L6 -268 L0 -256 L-6 -268Z" fill="{tie}"/>
    <path d="M-24 -337 L-38 -296 L0 -246 M24 -337 L38 -296 L0 -246" fill="none" stroke="#000" stroke-opacity=".18" stroke-width="5" stroke-linejoin="round"/>
    <path d="M-56 -304 L-64 -206" fill="none" stroke="{jacket}" stroke-width="32" stroke-linecap="round"/><circle cx="-64" cy="-186" r="14" fill="{skin}"/>
    <g id="{p}-head"><g id="{p}-nod"><g transform="translate(0 -30)">
      <circle cx="0" cy="-384" r="43" fill="{skin}"/>
      <path d="M-43 -388 Q-46 -432 0 -432 Q46 -432 43 -388 Q22 -412 -12 -408 Q-32 -406 -43 -388Z" fill="{hair}"/>
    </g></g></g>
    </g>'''


# ================================================================== people, mini (feet at 0, 0; about 230 tall)
def mini_officer(p, vest="#F97316", hijab="#1D4E89", skin=SKIN_O):
    return f'''<g id="{p}"><ellipse cx="0" cy="4" rx="44" ry="8" fill="#000" opacity=".14"/>
    <rect x="-22" y="-34" width="18" height="34" rx="8" fill="#2E4057"/><rect x="4" y="-34" width="18" height="34" rx="8" fill="#2E4057"/>
    <rect x="-34" y="-96" width="68" height="70" rx="24" fill="{vest}"/><rect x="-34" y="-66" width="68" height="9" fill="#FDE68A"/>
    <rect x="12" y="-84" width="40" height="30" rx="5" fill="#1F2937" transform="rotate(-10 30 -70)"/><rect x="16" y="-80" width="32" height="22" rx="3" fill="#DDF1FF" transform="rotate(-10 30 -70)"/>
    <g id="{p}-head"><g transform="translate(0 -24)"><circle cx="0" cy="-138" r="52" fill="{hijab}"/>
    <ellipse cx="0" cy="-134" rx="35" ry="37" fill="{skin}"/>
    <path d="M-50 -158 Q-50 -206 0 -206 Q50 -206 50 -158Z" fill="#FFFFFF"/><rect x="-57" y="-163" width="114" height="11" rx="5.5" fill="#E3E7EE"/></g></g></g>'''


def mini_officer2(p, vest="#3FA57D", skin="#C99A6E"):
    """A field officer who is a man: vest and hard hat."""
    return f'''<g id="{p}"><ellipse cx="0" cy="4" rx="44" ry="8" fill="#000" opacity=".14"/>
    <rect x="-22" y="-34" width="18" height="34" rx="8" fill="#2E4057"/><rect x="4" y="-34" width="18" height="34" rx="8" fill="#2E4057"/>
    <rect x="-34" y="-96" width="68" height="70" rx="24" fill="{vest}"/><rect x="-34" y="-66" width="68" height="9" fill="#FDE68A"/>
    <rect x="12" y="-84" width="40" height="30" rx="5" fill="#1F2937" transform="rotate(-10 30 -70)"/><rect x="16" y="-80" width="32" height="22" rx="3" fill="#DDF1FF" transform="rotate(-10 30 -70)"/>
    <g id="{p}-head"><g transform="translate(0 -16)"><circle cx="0" cy="-134" r="40" fill="{skin}"/>
    <path d="M-44 -146 Q-44 -190 0 -190 Q44 -190 44 -146Z" fill="#FFFFFF"/><rect x="-51" y="-151" width="102" height="10" rx="5" fill="#E3E7EE"/></g></g></g>'''


def mini_villager(p):
    return f'''<g id="{p}"><ellipse cx="0" cy="4" rx="44" ry="8" fill="#000" opacity=".14"/>
    <rect x="-22" y="-34" width="18" height="34" rx="8" fill="#5B4636"/><rect x="4" y="-34" width="18" height="34" rx="8" fill="#5B4636"/>
    <rect x="-34" y="-96" width="68" height="70" rx="24" fill="#B5533C"/>
    <g id="{p}-head"><g transform="translate(0 -16)"><circle cx="0" cy="-134" r="40" fill="{SKIN_W}"/>
    <ellipse cx="0" cy="-164" rx="70" ry="11" fill="#D4AE4E"/><path d="M-70 -164 L0 -220 L70 -164Z" fill="#E7C56B"/></g></g></g>'''


def mini_admin(p):
    return f'''<g id="{p}"><ellipse cx="0" cy="4" rx="44" ry="8" fill="#000" opacity=".14"/>
    <rect x="-22" y="-34" width="18" height="34" rx="8" fill="#2B2F3A"/><rect x="4" y="-34" width="18" height="34" rx="8" fill="#2B2F3A"/>
    <rect x="-34" y="-96" width="68" height="70" rx="24" fill="#5B4BB7"/><path d="M-8 -96 L0 -78 L8 -96Z" fill="#FFFFFF"/>
    <rect x="-9" y="-74" width="18" height="22" rx="3" fill="#FFFFFF"/><rect x="-5" y="-70" width="10" height="7" rx="2" fill="#9CC3E6"/>
    <g id="{p}-stamp"><rect x="36" y="-92" width="12" height="26" rx="5" fill="#8A5A3C"/><rect x="29" y="-68" width="26" height="9" rx="3" fill="#5B3A22"/><rect x="27" y="-60" width="30" height="5" rx="2" fill="#D9573B"/></g>
    <g id="{p}-head"><g transform="translate(0 -16)"><circle cx="0" cy="-134" r="40" fill="{SKIN_A}"/>
    <path d="M-41 -146 L-35 -184 Q0 -197 35 -184 L41 -146 Q0 -159 -41 -146Z" fill="#1F2430"/></g></g></g>'''


def mini_woman(p, blazer=TEAL, hijab="#9D2B4A", skin=SKIN_V, hijab2="#7E1F3A", skirt="#1E3A4C", mag=True, cut="slim"):
    """A woman in a hijab, blazer and long skirt, small. mag=True adds the Verifier's magnifier {p}-mag.
    cut="slim" is look one; cut="wide" is look two (wider skirt and collar, magnifier 2 px closer)."""
    sk, col, mx = (("M-30 -40 L-36 0 H36 L30 -40Z", "M-9 -96 L0 -64 L9 -96Z", 48) if cut == "wide" else
                   ("M-28 -40 L-32 0 H32 L28 -40Z", "M-8 -96 L0 -70 L8 -96Z", 50))
    glass = f'''
    <g id="{p}-mag"><circle cx="{mx}" cy="-74" r="19" fill="#DDF1FF" stroke="{INK}" stroke-width="6"/><path d="M{mx + 13} -60 L{mx + 30} -42" stroke="{INK}" stroke-width="8" stroke-linecap="round"/></g>''' if mag else ''
    return f'''<g id="{p}"><ellipse cx="0" cy="4" rx="44" ry="8" fill="#000" opacity=".14"/>
    <path d="{sk}" fill="{skirt}"/>
    <rect x="-34" y="-96" width="68" height="70" rx="24" fill="{blazer}"/><path d="{col}" fill="#FFFFFF"/>
    <g id="{p}-head"><g transform="translate(0 -24)"><path d="M-46 -118 Q-50 -86 0 -82 Q50 -86 46 -118Z" fill="{hijab}"/><circle cx="0" cy="-138" r="52" fill="{hijab}"/>
    <ellipse cx="0" cy="-133" rx="35" ry="37" fill="{skin}"/><path d="M-35 -140 Q-30 -174 0 -174 Q30 -174 35 -140 Q0 -160 -35 -140Z" fill="{hijab2}"/></g></g>{glass}</g>'''


def mini_verifier(p, cut="slim", **colours):
    """The Verifier, small: a woman in a hijab with a magnifier {p}-mag (pivot about "48 -74")."""
    return mini_woman(p, mag=True, cut=cut, **colours)


def mini_top(p):
    """Top Management, small. New in the kit: no video has shown her at this size yet."""
    return mini_woman(p, blazer="#3F3A7A", hijab="#D9839B", skin=SKIN_T, hijab2="#BF6480", skirt="#1F2937", mag=False)


def mini_manager(p, jacket="#3F4C63", skin=SKIN_M, cut="slim"):
    """The manager, small. cut="slim" is look one; cut="wide" is look two (wider collar, plain tie)."""
    lapel, tie = (("M-12 -96 L0 -62 L12 -96Z", "M-4 -94 L0 -66 L4 -94Z") if cut == "wide" else
                  ("M-10 -96 L0 -62 L10 -96Z", "M-3 -94 L0 -88 L3 -94 L2 -70 L0 -66 L-2 -70Z"))
    return f'''<g id="{p}"><ellipse cx="0" cy="4" rx="44" ry="8" fill="#000" opacity=".14"/>
    <rect x="-22" y="-34" width="18" height="34" rx="8" fill="#1F2937"/><rect x="4" y="-34" width="18" height="34" rx="8" fill="#1F2937"/>
    <rect x="-34" y="-96" width="68" height="70" rx="24" fill="{jacket}"/><path d="{lapel}" fill="#FFFFFF"/><path d="{tie}" fill="{RED}"/>
    <g id="{p}-head"><g transform="translate(0 -16)"><circle cx="0" cy="-134" r="40" fill="{skin}"/>
    <path d="M-40 -140 Q-40 -180 0 -180 Q40 -180 40 -140 Q20 -160 -10 -156 Q-30 -154 -40 -140Z" fill="#2B2F3A"/></g></g></g>'''


# ================================================================== the cast table
# One row per character: the role label, the Kokoro voice, the default volume (the narrator is 1.0) and the builders.
# Voices and volumes that sound even next to the narrator (1.0). Volumes in use: officer 0.85 to 0.9, verifier 0.6 to 0.65.
# A clip's own volume in voices.json always wins over the default here.
CAST = {
    "narrator": dict(name="Narrator", role="Off screen", voice="am_michael", volume=1.0, full=None, mini=None),
    "officer": dict(name="Officer", role="Field officer", voice="af_heart", volume=0.85, full=officer, mini=mini_officer),
    "villager": dict(name="Villager", role="Villager", voice="bm_george", volume=0.75, full=villager, mini=mini_villager),
    "admin": dict(name="Admin", role="Admin", voice="am_adam", volume=0.55, full=admin, mini=mini_admin),
    "verifier": dict(name="Verifier", role="Verifier", voice="bf_emma", volume=0.65, full=verifier, mini=mini_verifier),
    # The manager has used the admin's voice. A separate voice to try: am_fenrir (proposed_voice), at the same volume.
    "manager": dict(name="Manager", role="Management", voice="am_adam", volume=0.5, full=manager, mini=mini_manager,
                    proposed_voice="am_fenrir"),
    "top": dict(name="Top Management", role="Top Management", voice=None, volume=None, full=top_management, mini=mini_top),
    # A field officer of another field, for scenes with several fields. Only drawn small so far.
    "officer2": dict(name="Second officer", role="Field officer", voice=None, volume=None, full=None, mini=mini_officer2),
}


# ================================================================== placing
def at(x, y, s, inner):
    return f'<g transform="translate({x} {y}) scale({s})">{inner}</g>'


def flip(inner):
    return f'<g transform="scale(-1 1)">{inner}</g>'


def float_(p, inner):
    return f'<g id="{p}-f">{inner}</g>'


# ================================================================== the world
def house(x, y, s=1, wall="#FBEFD9", roof="#B5533C"):
    return at(x, y, s, f'''<rect x="-56" y="-62" width="112" height="62" fill="{wall}"/><path d="M-74 -62 L-42 -112 H42 L74 -62Z" fill="{roof}"/>
    <rect x="-12" y="-40" width="24" height="40" fill="#8A5A3C"/><rect x="24" y="-44" width="20" height="18" fill="#9CC3E6"/><rect x="-44" y="-44" width="20" height="18" fill="#9CC3E6"/>''')


def tree(x, y, s=1, leaf="#2F8F6B", leaf2="#3FA57D"):
    return at(x, y, s, f'''<rect x="-6" y="-60" width="12" height="60" rx="4" fill="#7A5A3C"/>
    <circle cx="0" cy="-88" r="42" fill="{leaf}"/><circle cx="-26" cy="-66" r="28" fill="{leaf}"/><circle cx="26" cy="-68" r="30" fill="{leaf2}"/><circle cx="6" cy="-104" r="26" fill="{leaf2}"/>''')


def palm(x, y, s=1, leaf="#2F8F6B"):
    leaves = "".join(f'<ellipse cx="46" cy="0" rx="50" ry="13" fill="{leaf}" transform="rotate({a})"/>' for a in (-160, -120, -75, -35, 5, 200))
    return at(x, y, s, f'''<path d="M0 0 Q14 -90 -6 -180" fill="none" stroke="#8A6A45" stroke-width="13" stroke-linecap="round"/><g transform="translate(-6 -184)">{leaves}</g>''')


def pumpjack(p, x, y, s=1, c="#2F6F73"):
    """The beam and horsehead rock about the top of the A-frame (34, -96)."""
    return at(x, y, s, f'''<g fill="{c}" stroke="{c}" stroke-linecap="round" stroke-linejoin="round">
    <rect x="-70" y="-8" width="200" height="10" rx="4" stroke="none"/>
    <path d="M0 -4 L34 -96 L68 -4" fill="none" stroke-width="10"/><path d="M14 -44 H54" fill="none" stroke-width="8"/>
    <path d="M118 -106 L104 -44" fill="none" stroke-width="7"/><circle cx="104" cy="-40" r="24" stroke="none"/>
    <g id="{p}"><path d="M-58 -84 L124 -112" fill="none" stroke-width="13"/><path d="M-58 -118 Q-88 -84 -62 -46 L-50 -52 Z" stroke-width="6"/></g>
    </g>''')


def truck(p, s=1, box="#F2B544", cab="#D9573B", puff="#E9D8B4"):
    return f'''<g id="{p}"><g transform="scale({s})">
    <circle class="{p}-d" cx="-92" cy="-16" r="20" fill="{puff}" opacity=".95"/><circle class="{p}-d" cx="-126" cy="-30" r="27" fill="{puff}" opacity=".8"/>
    <circle class="{p}-d" cx="-168" cy="-22" r="22" fill="{puff}" opacity=".6"/><circle class="{p}-d" cx="-150" cy="-56" r="18" fill="{puff}" opacity=".5"/>
    <circle class="{p}-d" cx="-210" cy="-36" r="24" fill="{puff}" opacity=".4"/>
    <rect x="-66" y="-66" width="92" height="50" rx="5" fill="{box}"/><path d="M28 -52 H56 L72 -34 V-16 H28Z" fill="{cab}"/><rect x="36" y="-46" width="18" height="14" rx="2" fill="#DDF1FF"/>
    <circle cx="-40" cy="-12" r="13" fill="#2B2F3A"/><circle cx="48" cy="-12" r="13" fill="#2B2F3A"/><circle cx="-40" cy="-12" r="5" fill="#9AA3B2"/><circle cx="48" cy="-12" r="5" fill="#9AA3B2"/></g></g>'''


def water_truck(p, s=1):
    """A tanker that sprays water behind it."""
    return f'''<g id="{p}"><g transform="scale({s})">
    <g class="{p}-d" fill="#7CC4EE"><circle cx="-86" cy="-8" r="7"/><circle cx="-104" cy="-2" r="6"/><circle cx="-120" cy="-10" r="7"/><circle cx="-140" cy="-3" r="6"/><circle cx="-160" cy="-9" r="6"/><circle cx="-182" cy="-3" r="5"/></g>
    <path d="M-72 -22 L-200 -2 L-200 6 L-72 -10Z" fill="#BDE3F7" opacity=".7"/>
    <rect x="-70" y="-68" width="98" height="52" rx="26" fill="#3B82C4"/><rect x="-28" y="-76" width="16" height="12" rx="4" fill="#2F6FB0"/>
    <path d="M28 -52 H56 L72 -34 V-16 H28Z" fill="#F6F8FB"/><rect x="36" y="-46" width="18" height="14" rx="2" fill="#DDF1FF"/>
    <circle cx="-40" cy="-12" r="13" fill="#2B2F3A"/><circle cx="48" cy="-12" r="13" fill="#2B2F3A"/><circle cx="-40" cy="-12" r="5" fill="#9AA3B2"/><circle cx="48" cy="-12" r="5" fill="#9AA3B2"/></g></g>'''


def cloud(p, x, y, s=1, c="#FFFFFF", o=.95):
    return f'<g id="{p}">' + at(x, y, s, f'<g fill="{c}" opacity="{o}"><ellipse cx="0" cy="0" rx="70" ry="26"/><circle cx="-26" cy="-18" r="28"/><circle cx="18" cy="-26" r="34"/><circle cx="52" cy="-8" r="22"/></g>') + '</g>'


def island(cx, cy, rx, top="#8FD3A8", side="#C9A27A", side2="#B58E66"):
    return f'''<ellipse cx="{cx}" cy="{cy + rx * .62:.0f}" rx="{rx * .7:.0f}" ry="{rx * .07:.0f}" fill="#000" opacity=".08"/>
    <path d="M{cx-rx} {cy} C{cx-rx*.8:.0f} {cy+rx*.42:.0f} {cx-rx*.3:.0f} {cy+rx*.5:.0f} {cx} {cy+rx*.5:.0f} C{cx+rx*.3:.0f} {cy+rx*.5:.0f} {cx+rx*.8:.0f} {cy+rx*.42:.0f} {cx+rx} {cy}Z" fill="{side}"/>
    <path d="M{cx-rx*.5:.0f} {cy+rx*.2:.0f} C{cx-rx*.3:.0f} {cy+rx*.44:.0f} {cx+rx*.3:.0f} {cy+rx*.46:.0f} {cx+rx*.55:.0f} {cy+rx*.16:.0f} C{cx+rx*.3:.0f} {cy+rx*.3:.0f} {cx-rx*.2:.0f} {cy+rx*.32:.0f} {cx-rx*.5:.0f} {cy+rx*.2:.0f}Z" fill="{side2}" opacity=".6"/>
    <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx * .2:.0f}" fill="{top}"/>'''


def plateau(cx, cy, rx, ry, top="#8FD3A8", side="#C9A27A", depth=70):
    return f'''<ellipse cx="{cx}" cy="{cy + depth + 46}" rx="{rx * .86:.0f}" ry="{ry * .8:.0f}" fill="#000" opacity=".07"/>
    <path d="M{cx - rx} {cy} v{depth} a{rx} {ry} 0 0 0 {2 * rx} 0 v-{depth}Z" fill="{side}"/>
    <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{top}"/>'''


def flag(x, y, text, c):
    w = 44 + len(text) * 21
    return f'''<rect x="{x-3}" y="{y-150}" width="6" height="150" rx="3" fill="#7A5A3C"/><rect x="{x}" y="{y-150}" width="{w}" height="54" rx="8" fill="{c}"/>
    <text x="{x + w/2}" y="{y-113}" text-anchor="middle" font-size="28" font-weight="800" fill="#FFFFFF" letter-spacing="2">{text}</text>'''


# Grass tufts for the wide village scene, as one path: <path d="{TUFTS}" stroke="#7BCFA6" stroke-width="6" stroke-linecap="round" fill="none"/>
TUFTS = " ".join(f"M{x} {y} q20 -24 40 0" for x, y in [(40, 850), (150, 900), (300, 840), (420, 930), (90, 990), (260, 1010), (520, 850),
                                                        (1560, 860), (1700, 930), (1820, 850), (1600, 1000), (1800, 1010)])


# ================================================================== words on screen: bubbles, labels, chips, badges
def bubble(p, x, y, w, h, tail, lines, size=38):
    tx, ty = tail
    bx = max(x + 50, min(x + w - 50, tx))
    lh = size * 1.28
    y0 = y + h / 2 - (len(lines) - 1) * lh / 2 + size * 0.35
    txt = "".join(f'<text x="{x+w/2}" y="{y0+i*lh:.0f}" text-anchor="middle" font-size="{size}" font-weight="700" fill="{INK}">{l}</text>' for i, l in enumerate(lines))
    base = y + h - 2 if ty > y + h / 2 else y + 2
    return f'''<g id="{p}" opacity="0"><rect x="{x+4}" y="{y+8}" width="{w}" height="{h}" rx="34" fill="#000" opacity=".10"/>
    <path d="M{bx-26} {base} L{tx} {ty} L{bx+26} {base}Z" fill="#FFFFFF"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="34" fill="#FFFFFF"/>{txt}</g>'''


def label(p, cx, cy, text, size=34):
    w = 52 + len(text) * size * 0.6
    return f'''<g id="{p}" {HID}><rect x="{cx - w / 2:.0f}" y="{cy - 28}" width="{w:.0f}" height="56" rx="28" fill="#FFFFFF"/>
    <text x="{cx}" y="{cy + 11}" text-anchor="middle" font-size="{size}" font-weight="800" fill="{INK}">{text}</text></g>'''


def pill(p, cx, cy, text, bg, fg="#FFFFFF", size=30, k=.66, hidden=True):
    """A rounded label: role tags, place tags, status chips."""
    w = len(text) * size * k + 56
    h = size * 1.9
    op = ' opacity="0"' if hidden else ''
    return f'''<g id="{p}"{op}><rect x="{cx-w/2+3:.0f}" y="{cy-h/2+5:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{h/2:.0f}" fill="#000" opacity=".12"/>
    <rect x="{cx-w/2:.0f}" y="{cy-h/2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{h/2:.0f}" fill="{bg}"/>
    <text x="{cx}" y="{cy+size*.36:.0f}" text-anchor="middle" font-size="{size}" font-weight="800" fill="{fg}">{text}</text></g>'''


def chip(p, cx, cy, kind, size=28, hid=True):
    text, bg, fg = CHIP[kind]
    w = 56 + len(text) * size * 0.58
    return f'''<g id="{p}" {HID if hid else ""}><rect x="{cx - w / 2:.0f}" y="{cy - 27}" width="{w:.0f}" height="54" rx="27" fill="{bg}"/>
    <text x="{cx}" y="{cy + 10}" text-anchor="middle" font-size="{size}" font-weight="800" fill="{fg}">{text}</text></g>'''


def idtag(p, cx, cy, text, c, hid=True):
    w = 84 + len(text) * 20
    x0, x1 = cx - w / 2, cx + w / 2
    return f'''<g id="{p}" {HID if hid else ""}><path d="M{x0 + 24} {cy - 30} H{x1 - 10} a10 10 0 0 1 10 10 V{cy + 20} a10 10 0 0 1 -10 10 H{x0 + 24} L{x0} {cy}Z" fill="{c}"/>
    <circle cx="{x0 + 26}" cy="{cy}" r="7" fill="#FFFFFF"/>
    <text x="{cx + 16}" y="{cy + 11}" text-anchor="middle" font-size="30" font-weight="800" fill="#FFFFFF" letter-spacing="1">{text}</text></g>'''


def check_badge(p, x, y, r=40):
    return f'''<g id="{p}" opacity="0"><circle cx="{x}" cy="{y}" r="{r + 7}" fill="#FFFFFF"/><circle cx="{x}" cy="{y}" r="{r}" fill="{GREEN}"/>
    <path d="M{x - r*.42:.1f} {y + r*.02:.1f} l{r*.28:.1f} {r*.28:.1f} l{r*.5:.1f} -{r*.52:.1f}" fill="none" stroke="#FFFFFF" stroke-width="{r*.2:.1f}" stroke-linecap="round" stroke-linejoin="round"/></g>'''


def alert_badge(p, x, y, r=24, c=AMBER, hidden=True):
    """A round badge with an exclamation mark."""
    op = ' opacity="0"' if hidden else ''
    return f'''<g id="{p}"{op}><circle cx="{x}" cy="{y}" r="{r + r*.18:.1f}" fill="#FFFFFF"/><circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>
    <rect x="{x - r*.14:.1f}" y="{y - r*.58:.1f}" width="{r*.28:.1f}" height="{r*.72:.1f}" rx="{r*.14:.1f}" fill="#FFFFFF"/><circle cx="{x}" cy="{y + r*.44:.1f}" r="{r*.17:.1f}" fill="#FFFFFF"/></g>'''


# ================================================================== glyphs (drawn around 0, 0 in a box of about ±32) and icons
def g_pin(c, hole="#FFFFFF"):
    return f'<path d="M-20 -10 a20 20 0 1 1 40 0 c0 16 -20 38 -20 38 c0 0 -20 -22 -20 -38Z" fill="{c}"/><circle cx="0" cy="-10" r="8" fill="{hole}"/>'


def g_people(c):
    return (f'<circle cx="-13" cy="-12" r="11" fill="{c}"/><path d="M-31 26 q0 -24 18 -24 q18 0 18 24Z" fill="{c}"/>'
            f'<circle cx="16" cy="-6" r="9" fill="{c}" opacity=".7"/><path d="M2 26 q0 -19 14 -19 q14 0 14 19Z" fill="{c}" opacity=".7"/>')


def g_net(c):
    return (f'<path d="M0 -18 L-22 16 H22Z" fill="none" stroke="{c}" stroke-width="5"/>'
            f'<circle cx="0" cy="-18" r="11" fill="{c}"/><circle cx="-22" cy="16" r="11" fill="{c}"/><circle cx="22" cy="16" r="11" fill="{c}"/>')


def g_issue(c, mark="#FFFFFF"):
    return (f'<path d="M-28 -28 h56 a8 8 0 0 1 8 8 v30 a8 8 0 0 1 -8 8 h-30 l-14 14 v-14 h-12 a8 8 0 0 1 -8 -8 v-30 a8 8 0 0 1 8 -8Z" fill="{c}"/>'
            f'<rect x="-4" y="-21" width="8" height="20" rx="4" fill="{mark}"/><circle cx="0" cy="7" r="4.5" fill="{mark}"/>')


def g_risk(c, mark="#FFFFFF"):
    return (f'<path d="M0 -28 L30 24 H-30Z" fill="{c}" stroke="{c}" stroke-width="8" stroke-linejoin="round"/>'
            f'<rect x="-4" y="-12" width="8" height="20" rx="4" fill="{mark}"/><circle cx="0" cy="16" r="4.5" fill="{mark}"/>')


def g_cal(c, paper="#FFFFFF"):
    return (f'<rect x="-28" y="-24" width="56" height="52" rx="8" fill="{c}"/><rect x="-22" y="-8" width="44" height="30" rx="4" fill="{paper}"/>'
            f'<rect x="-16" y="-32" width="7" height="16" rx="3.5" fill="{c}"/><rect x="9" y="-32" width="7" height="16" rx="3.5" fill="{c}"/>'
            f'<circle cx="-11" cy="1" r="4" fill="{c}"/><circle cx="1" cy="1" r="4" fill="{c}"/><circle cx="13" cy="1" r="4" fill="{c}"/><circle cx="-11" cy="13" r="4" fill="{c}"/>')


def g_cam(c, lens="#FFFFFF"):
    return (f'<rect x="-30" y="-18" width="60" height="42" rx="8" fill="{c}"/><rect x="-14" y="-27" width="24" height="12" rx="4" fill="{c}"/>'
            f'<circle cx="0" cy="3" r="13" fill="{lens}"/><circle cx="0" cy="3" r="6" fill="{c}"/>')


def g_key(c):
    return (f'<circle cx="-14" cy="0" r="13" fill="none" stroke="{c}" stroke-width="8"/>'
            f'<path d="M0 0 H30 M17 0 V12 M28 0 V10" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round"/>')


def g_tag(c, hole="#FFFFFF"):
    return (f'<path d="M-30 -16 h36 l24 16 l-24 16 h-36Z" fill="{c}" stroke="{c}" stroke-width="6" stroke-linejoin="round"/>'
            f'<circle cx="12" cy="0" r="5" fill="{hole}"/><path d="M-22 -6 h18 M-22 6 h18" stroke="{hole}" stroke-width="4" stroke-linecap="round"/>')


def g_well(c):
    return (f'<g fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M-12 24 L2 -10 L16 24"/>'
            f'<path d="M-28 -6 L26 -18"/><path d="M-28 -22 Q-38 -6 -28 8"/><path d="M-30 26 H30"/></g>')


def g_assign(c):
    return (f'<circle cx="-20" cy="-10" r="9" fill="{c}"/><path d="M-34 20 q0 -18 14 -18 q14 0 14 18Z" fill="{c}"/>'
            f'<path d="M-3 2 H9 M4 -4 L10 2 L4 8" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<rect x="15" y="-18" width="21" height="34" rx="4" fill="none" stroke="{c}" stroke-width="5"/><path d="M20 -6 h11 M20 4 h11" stroke="{c}" stroke-width="3.5" stroke-linecap="round"/>')


def g_tablet(c, scr="#DDF1FF"):
    return f'<rect x="-30" y="-21" width="60" height="42" rx="7" fill="{c}"/><rect x="-23" y="-14" width="46" height="28" rx="3" fill="{scr}"/>'


def g_check(c):
    return f'<path d="M-20 2 L-6 16 L22 -16" fill="none" stroke="{c}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'


def g_bars(c):
    return f'<rect x="-24" y="2" width="12" height="22" rx="3" fill="{c}"/><rect x="-6" y="-10" width="12" height="34" rx="3" fill="{c}"/><rect x="12" y="-22" width="12" height="46" rx="3" fill="{c}"/>'


def g_gauge(c):
    return (f'<path d="M-26 14 A28 28 0 1 1 26 14" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M0 12 L14 -10" stroke="{c}" stroke-width="6" stroke-linecap="round"/><circle cx="0" cy="12" r="6" fill="{c}"/>')


def g_bell(c):
    return f'<path d="M-22 14 q6 -6 6 -22 a16 16 0 0 1 32 0 q0 16 6 22Z" fill="{c}"/><circle cx="0" cy="22" r="6" fill="{c}"/><rect x="-3" y="-32" width="6" height="8" rx="3" fill="{c}"/>'


def g_pen(c):
    return f'<path d="M-20 20 L-14 2 L10 -22 L22 -10 L-2 14Z" fill="{c}"/>'


def g_pen_no(c, bar=RED):
    return f'<path d="M-18 18 L-13 3 L8 -18 L18 -8 L-3 13Z" fill="{c}"/><path d="M-22 -22 L22 22" stroke="{bar}" stroke-width="8" stroke-linecap="round"/>'


def g_lock(c, hole="#FFFFFF"):
    return (f'<rect x="-20" y="-6" width="40" height="32" rx="7" fill="{c}"/><path d="M-12 -6 v-8 a12 12 0 0 1 24 0 v8" fill="none" stroke="{c}" stroke-width="7"/>'
            f'<circle cx="0" cy="9" r="5" fill="{hole}"/>')


def g_stamp(c):
    return f'<rect x="-22" y="14" width="44" height="10" rx="3" fill="{c}"/><path d="M-14 12 q0 -10 8 -12 v-8 a8 8 0 1 1 12 0 v8 q8 2 8 12Z" fill="{c}"/>'


def disc(p, x, y, r, bg, glyph, s=1.0, hidden=True):
    op = ' opacity="0"' if hidden else ''
    return f'''<g id="{p}"{op}><circle cx="{x}" cy="{y + r * .1:.0f}" r="{r}" fill="#000" opacity=".14"/><circle cx="{x}" cy="{y}" r="{r}" fill="{bg}"/>
    <g transform="translate({x} {y}) scale({s})">{glyph}</g></g>'''


ICO_DOC = '<path d="M-18 -26 H6 L20 -12 V26 H-18Z" fill="#FFFFFF" stroke="#334155" stroke-width="4" stroke-linejoin="round"/><path d="M-9 -4 H11 M-9 7 H11 M-9 17 H3" stroke="#334155" stroke-width="4" stroke-linecap="round"/>'
ICO_PHOTO = '<rect x="-27" y="-21" width="54" height="42" rx="7" fill="#BFE3F2" stroke="#334155" stroke-width="4"/><path d="M-24 17 L-8 -1 L3 9 L11 3 L24 17Z" fill="#D9B77A"/><circle cx="12" cy="-8" r="5.5" fill="#F2B544"/>'
ICO_PERSON = '<circle cx="0" cy="-13" r="12" fill="#F97316"/><path d="M-21 24 Q-21 3 0 3 Q21 3 21 24Z" fill="#F97316"/>'
ICO_LOCK = '<circle r="30" fill="#FFFFFF"/><rect x="-15" y="-5" width="30" height="24" rx="6" fill="#F2B544"/><path d="M-8 -5 v-7 a8 8 0 0 1 16 0 v7" fill="none" stroke="#B7791F" stroke-width="5"/>'
CROSS = '<path d="M-20 -20 L20 20 M20 -20 L-20 20" fill="none" stroke="#DC2626" stroke-width="11" stroke-linecap="round"/>'
KIND = {  # what a row asks: colour and white pictogram
    "name": ("#2563EB", '<path d="M-15 -12 H3 L16 0 L3 12 H-15Z" fill="#FFFFFF"/><circle cx="-7" cy="0" r="3.5" fill="#2563EB"/>'),
    "what": ("#7C3AED", '<path d="M-13 -9 H13 M-13 0 H13 M-13 9 H4" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>'),
    "where": ("#D9573B", '<path d="M-11 -5 a11 11 0 1 1 22 0 c0 9 -11 20 -11 20 c0 0 -11 -11 -11 -20Z" fill="#FFFFFF"/><circle cx="0" cy="-5" r="4" fill="#D9573B"/>'),
    "level": ("#0EA5A4", '<path d="M-15 9 a15 15 0 0 1 30 0" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/><path d="M0 9 L8 -4" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/>'),
}


def cal(c="#D9573B", dots=1):
    d = "".join(f'<circle cx="{-10 + i * 10}" cy="9" r="3.5" fill="#334155"/>' for i in range(dots))
    return f'<rect x="-22" y="-21" width="44" height="42" rx="8" fill="#FFFFFF" stroke="#334155" stroke-width="4"/><path d="M-22 -8 v-5 a8 8 0 0 1 8 -8 h28 a8 8 0 0 1 8 8 v5Z" fill="{c}" stroke="#334155" stroke-width="4"/>{d}'


def face(kind):
    """A head alone, around (0, 0), to mark whose cursor it is."""
    if kind == "officer":
        return f'''<circle r="52" fill="#1D4E89"/><ellipse cy="4" rx="35" ry="37" fill="{SKIN_O}"/>
        <path d="M-50 -20 Q-50 -68 0 -68 Q50 -68 50 -20Z" fill="#FFFFFF"/><rect x="-57" y="-25" width="114" height="11" rx="5.5" fill="#E3E7EE"/>'''
    if kind == "adm":
        return f'''<circle r="42" fill="{SKIN_A}"/><path d="M-43 -12 L-37 -52 Q0 -66 37 -52 L43 -12 Q0 -26 -43 -12Z" fill="#1F2430"/>'''
    return f'''<circle r="52" fill="#9D2B4A"/><ellipse cy="5" rx="35" ry="37" fill="{SKIN_V}"/><path d="M-35 -2 Q-30 -36 0 -36 Q30 -36 35 -2 Q0 -22 -35 -2Z" fill="#7E1F3A"/>'''


# ================================================================== records and papers
def rowstrip(p, w, kind, ans_w, sx, h=100, icons_hidden=True, left=None):
    """One register row around (0, 0): what is asked, the answer bar, then source, evidence and owner."""
    x0 = -w / 2
    kc, kico = KIND[kind]
    lead = left if left else f'<circle cx="{x0 + 58}" cy="0" r="33" fill="{kc}"/><g transform="translate({x0 + 58} 0) scale(1.25)">{kico}</g>'
    if ans_w:
        ans = f'<rect x="{x0 + 116}" y="-15" width="{ans_w}" height="30" rx="15" fill="#334155"/>'
    else:
        ans = f'<rect id="{p}-empty" x="{x0 + 116}" y="-26" width="380" height="52" rx="14" fill="#F8FAFC" stroke="#94A3B8" stroke-width="5" stroke-dasharray="14 10"/>'
    slots = "".join(f'<g id="{p}-i{i + 1}" {HID if icons_hidden else ""}><g transform="translate({sx + i * 90} 0)">{ic}</g></g>' for i, ic in enumerate((ICO_DOC, ICO_PHOTO, ICO_PERSON)))
    return f'''<g id="{p}"><rect x="{x0 + 5}" y="{-h / 2 + 8}" width="{w}" height="{h}" rx="24" fill="#000" opacity=".10"/>
    <rect x="{x0}" y="{-h / 2}" width="{w}" height="{h}" rx="24" fill="#FFFFFF"/>
    <rect id="{p}-ring" x="{x0}" y="{-h / 2}" width="{w}" height="{h}" rx="24" fill="none" stroke="#EA580C" stroke-width="9" {HID}/>
    {lead}<g id="{p}-ans">{ans}</g>{slots if ans_w else ""}</g>'''


TABS = ["#2563EB", "#0EA5A4", "#F97316", "#D9573B", "#7C3AED", "#DB2777", "#16A34A", "#CA8A04"]


def _py(x, y0=-136, yc=-180, y1=-126, half=410):
    """Height of a ruled line on the open book at x (the pages curve up towards the middle of each page)."""
    t = 1 - abs(x) / half
    return (1 - t) ** 2 * y0 + 2 * (1 - t) * t * yc + t * t * y1


def workbook(p):
    """Open ledger around (0, 0), about 900 wide and 420 high, with eight coloured index tabs (the eight domains)."""
    tabs = "".join(f'<rect class="{p}-tab" x="396" y="{-152 + i * 39}" width="60" height="32" rx="9" fill="{c}"/>' for i, c in enumerate(TABS))
    rows = "".join(f'<path d="M-410 {-136 + k * 54} Q-205 {-180 + k * 54} 0 {-126 + k * 54} Q205 {-180 + k * 54} 410 {-136 + k * 54}" fill="none" stroke="#D5DDE8" stroke-width="4"/>' for k in range(1, 6))
    bars = [(-380, 0, 120, 1), (-230, 0, 70, 0), (-380, 1, 90, 1), (-260, 1, 150, 0), (-380, 2, 140, 1), (-210, 2, 60, 0), (-380, 3, 70, 1), (-280, 3, 120, 0), (-380, 4, 110, 1),
            (40, 0, 110, 1), (180, 0, 90, 0), (40, 1, 150, 1), (220, 1, 60, 0), (40, 2, 80, 1), (150, 2, 130, 0), (40, 3, 120, 1), (40, 4, 60, 1), (130, 4, 100, 0)]
    cells = "".join(f'<rect x="{x}" y="{_py(x + w / 2) + k * 54 + 19:.0f}" width="{w}" height="16" rx="8" fill="{"#64748B" if d else "#B8C3D4"}"/>' for x, k, w, d in bars)
    return f'''<g id="{p}">
    <path d="M-432 -168 Q-216 -214 0 -158 Q216 -214 432 -168 V196 Q216 150 0 206 Q-216 150 -432 196Z" fill="#166534"/>
    {tabs}
    <path d="M-410 -180 Q-205 -224 0 -170 V180 Q-205 126 -410 170Z" fill="#FFFFFF"/><path d="M410 -180 Q205 -224 0 -170 V180 Q205 126 410 170Z" fill="#F4F7FB"/>
    <path d="M-410 -180 Q-205 -224 0 -170 Q205 -224 410 -180 v44 Q205 -180 0 -126 Q-205 -180 -410 -136Z" fill="#BBE5C8"/>
    {rows}{cells}
    <path d="M0 -170 V180" stroke="#CBD5E1" stroke-width="6"/></g>'''


def cursor(p, x, y, c, s=1.7, hid=True, who=None):
    av = f'<g transform="translate(46 62)"><circle r="27" fill="#FFFFFF" stroke="{c}" stroke-width="4"/><g transform="scale(.42)">{face(who)}</g></g>' if who else ""
    return f'<g id="{p}" {HID if hid else ""}><g transform="translate({x} {y}) scale({s})">{av}<path d="M0 0 V34 L9 26 L16 42 L23 39 L16 24 H28Z" fill="{c}" stroke="#FFFFFF" stroke-width="3" stroke-linejoin="round"/></g></g>'


def defbook(p):
    """The Instruction sheet as a small open book, with one line marked."""
    return f'''<g id="{p}"><path d="M-164 -84 Q-82 -108 0 -82 Q82 -108 164 -84 V98 Q82 74 0 100 Q-82 74 -164 98Z" fill="#B45309"/>
    <path d="M-152 -96 Q-76 -118 0 -92 V88 Q-76 62 -152 84Z" fill="#FFFFFF"/><path d="M152 -96 Q76 -118 0 -92 V88 Q76 62 152 84Z" fill="#F4F7FB"/>
    <path d="M-128 -62 L-22 -58 M-128 -32 L-22 -28 M-128 -2 L-52 0 M-128 28 L-22 32" stroke="#CBD5E1" stroke-width="8" stroke-linecap="round"/>
    <rect id="{p}-hl" x="20" y="-74" width="114" height="30" rx="7" fill="#FDE047"/>
    <path d="M28 -59 L126 -61" stroke="#334155" stroke-width="8" stroke-linecap="round"/>
    <path d="M28 -28 L126 -32 M28 2 L96 0 M28 32 L126 28" stroke="#CBD5E1" stroke-width="8" stroke-linecap="round"/>
    <path d="M0 -92 V88" stroke="#CBD5E1" stroke-width="5"/><path d="M100 -118 v52 l12 -11 l12 11 v-52Z" fill="#D9573B"/></g>'''


def polaroid(p):
    """The evidence photo. The date strip is on the lower right; {p}-slot marks it missing, {p}-date fills it."""
    return f'''<g id="{p}"><rect x="-124" y="-108" width="260" height="240" rx="12" fill="#000" opacity=".15"/>
    <rect x="-130" y="-118" width="260" height="240" rx="12" fill="#FFFFFF"/>
    <rect x="-112" y="-100" width="224" height="152" rx="6" fill="#BFE3F2"/><path d="M-112 8 h224 v38 a6 6 0 0 1 -6 6 h-212 a6 6 0 0 1 -6 -6Z" fill="#EBDDBB"/>
    <circle cx="-70" cy="-6" r="17" fill="#D9C08E"/><circle cx="-44" cy="2" r="22" fill="#D9C08E"/><circle cx="-14" cy="-14" r="27" fill="#E3CFA2"/>
    <rect x="22" y="-28" width="54" height="36" rx="4" fill="#F2B544"/><path d="M78 -18 h16 l12 13 v13 h-28Z" fill="#D9573B"/><circle cx="40" cy="12" r="9" fill="#2B2F3A"/><circle cx="90" cy="12" r="9" fill="#2B2F3A"/>
    <rect x="-112" y="72" width="92" height="12" rx="6" fill="#D5DDE8"/>
    <g id="{p}-slot" {HID}><rect x="0" y="62" width="112" height="44" rx="10" fill="#FFF7ED" stroke="#EA580C" stroke-width="6" stroke-dasharray="12 9"/></g>
    <g id="{p}-date" {HID}><rect x="0" y="62" width="112" height="44" rx="10" fill="#ECFDF5"/><g transform="translate(24 84) scale(.72)">{cal("#15803D", 2)}</g><rect x="46" y="77" width="54" height="14" rx="7" fill="#334155"/></g></g>'''


def notes(p):
    """Minutes of the village meeting: three people, a few lines, a signature."""
    ppl = "".join(f'<circle cx="{dx}" cy="-84" r="13" fill="{c}"/><path d="M{dx - 20} -48 q0 -22 20 -22 q20 0 20 22Z" fill="{c}"/>' for dx, c in ((-56, "#B5533C"), (0, "#3B82C4"), (56, "#F2B544")))
    return f'''<g id="{p}"><rect x="-104" y="-126" width="220" height="270" rx="10" fill="#000" opacity=".15"/><rect x="-110" y="-135" width="220" height="270" rx="10" fill="#FFFBEB"/>
    {ppl}<path d="M-84 -30 H84" stroke="#E7D9A8" stroke-width="5"/>
    <path d="M-80 -4 H80 M-80 24 H84 M-80 52 H30" stroke="#CBD5E1" stroke-width="9" stroke-linecap="round"/>
    <path d="M14 104 q12 -30 24 0 t24 0 t22 -8" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
    <rect x="-24" y="-152" width="48" height="32" rx="9" fill="#64748B"/></g>'''


def complaint(p):
    """What the villager said, as a small bubble with dust and a truck."""
    return f'''<g id="{p}" {HID}><path d="M-60 52 L-88 92 L-20 56Z" fill="#FFFFFF"/><rect x="-104" y="-70" width="208" height="130" rx="38" fill="#FFFFFF"/>
    <circle cx="-56" cy="6" r="18" fill="#D9C08E"/><circle cx="-30" cy="-8" r="24" fill="#E3CFA2"/><circle cx="-4" cy="10" r="16" fill="#D9C08E"/>
    <rect x="18" y="-22" width="44" height="30" rx="4" fill="#F2B544"/><path d="M64 -14 h13 l10 11 v11 h-23Z" fill="#D9573B"/><circle cx="32" cy="12" r="8" fill="#2B2F3A"/><circle cx="74" cy="12" r="8" fill="#2B2F3A"/></g>'''


def task(p):
    """The assignment: a clipboard with an orange dot (the officer's colour)."""
    return f'''<g id="{p}" {HID}><rect x="-44" y="-52" width="88" height="112" rx="10" fill="#8A5A3C"/><rect x="-36" y="-42" width="72" height="94" rx="5" fill="#FFFFFF"/>
    <rect x="-18" y="-64" width="36" height="22" rx="7" fill="#64748B"/><circle cx="-18" cy="-16" r="10" fill="#F97316"/>
    <path d="M0 -16 H24 M-26 8 H24 M-26 28 H8" stroke="#B8C3D4" stroke-width="7" stroke-linecap="round"/></g>'''


def rec_card(p, hidden=True, states=True):
    """A record as a small card around (0, 0). With states=True it carries hidden states: orange tint {p}-tint,
    check {p}-ok, chips {p}-v and {p}-x. states=False is the plain card of the first sample."""
    op = ' opacity="0"' if hidden else ''
    tint = tail = ''
    if states:
        chip_v = pill(f"{p}-v", 0, -86, "Verified", GREEN, size=28)
        chip_x = pill(f"{p}-x", 0, -86, "Needs fixing", AMBER, INK, size=28)
        tint = f'''
    <rect id="{p}-tint" x="-70" y="-46" width="140" height="92" rx="14" fill="#F9B36B" opacity="0"/>'''
        tail = f'''
    <g id="{p}-ok" opacity="0"><circle cx="58" cy="-40" r="26" fill="#FFFFFF"/><circle cx="58" cy="-40" r="21" fill="{GREEN}"/>
    <path d="M48 -40 l7 7 l12 -13" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>
    {chip_v}{chip_x}'''
    return f'''<g id="{p}"{op}><rect x="-66" y="-40" width="140" height="92" rx="14" fill="#000" opacity=".12"/><rect x="-70" y="-46" width="140" height="92" rx="14" fill="#FFFFFF"/>{tint}
    <path d="M-50 -18 a14 14 0 1 1 28 0 c0 11 -14 26 -14 26 c0 0 -14 -15 -14 -26Z" fill="{RED}"/><circle cx="-36" cy="-18" r="5.5" fill="#FFFFFF"/>
    <rect x="-10" y="-26" width="64" height="10" rx="5" fill="{INK}"/><rect x="-10" y="-6" width="46" height="8" rx="4" fill="#B8C3D4"/><rect x="-52" y="20" width="104" height="8" rx="4" fill="#D5DDE8"/>{tail}</g>'''


def tile(p):
    """A verified record on its way to the map: a small card with a green check, around (0, 0)."""
    return f'''<g id="{p}" opacity="0"><rect x="-41" y="-27" width="88" height="62" rx="11" fill="#000" opacity=".12"/><rect x="-44" y="-31" width="88" height="62" rx="11" fill="#FFFFFF"/>
    <rect x="-30" y="-16" width="34" height="8" rx="4" fill="{INK}"/><rect x="-30" y="0" width="26" height="7" rx="3.5" fill="#B8C3D4"/>
    <circle cx="22" cy="2" r="15" fill="{GREEN}"/><path d="M15 2 l5 5 l9 -10" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>'''


def sticky(p, x, y, rot):
    return f'''<g id="{p}" opacity="0"><g transform="rotate({rot} {x} {y})"><rect x="{x-76}" y="{y-72}" width="160" height="160" fill="#000" opacity=".12"/>
    <rect x="{x-80}" y="{y-80}" width="160" height="160" fill="#FDE68A"/><path d="M{x+80} {y+44} v36 h-36Z" fill="#E9C94F"/>
    <path d="M{x-54} {y-40} h100 M{x-54} {y-8} h84 M{x-54} {y+24} h60" stroke="{INK}" stroke-opacity=".45" stroke-width="9" stroke-linecap="round"/></g></g>'''


def sheet(p, x, y, rot):
    cells = "".join(f'<rect x="{x-78+c*54}" y="{y-58+r*34}" width="48" height="26" rx="3" fill="{"#BFE9C9" if (r+c) % 3 == 0 else "#EEF2F6"}"/>' for r in range(5) for c in range(3))
    return f'''<g id="{p}" opacity="0"><g transform="rotate({rot} {x} {y})"><rect x="{x-86}" y="{y-104}" width="180" height="228" fill="#000" opacity=".12"/>
    <rect x="{x-90}" y="{y-110}" width="180" height="228" rx="6" fill="#FFFFFF"/><rect x="{x-90}" y="{y-110}" width="180" height="38" rx="6" fill="{GREEN}"/>{cells}</g></g>'''


def phone(p, x, y, rot):
    return f'''<g id="{p}" opacity="0"><g transform="rotate({rot} {x} {y})"><rect x="{x-62}" y="{y-112}" width="124" height="224" rx="22" fill="#1F2937"/>
    <rect x="{x-52}" y="{y-96}" width="104" height="192" rx="10" fill="#EAF4FF"/>
    <rect x="{x-44}" y="{y-80}" width="70" height="34" rx="14" fill="#FFFFFF"/><rect x="{x-24}" y="{y-34}" width="68" height="34" rx="14" fill="#3B82C4"/><rect x="{x-44}" y="{y+12}" width="58" height="34" rx="14" fill="#FFFFFF"/>
    <circle cx="{x+54}" cy="{y-106}" r="17" fill="{RED}"/></g></g>'''


def envelope(p, x, y, rot):
    return f'''<g id="{p}" opacity="0"><g transform="rotate({rot} {x} {y})"><rect x="{x-80}" y="{y-52}" width="160" height="104" rx="8" fill="#FFFFFF"/>
    <path d="M{x-80} {y-48} L{x} {y+8} L{x+80} {y-48}" fill="none" stroke="#B8C3D4" stroke-width="7" stroke-linejoin="round"/></g></g>'''


def slip(p, x, y, rot):
    return f'''<g id="{p}" opacity="0"><g transform="rotate({rot} {x} {y})"><rect x="{x-56}" y="{y-70}" width="112" height="140" rx="6" fill="#F6F8FB"/>
    <path d="M{x-36} {y-38} h72 M{x-36} {y-12} h60 M{x-36} {y+14} h72 M{x-36} {y+40} h40" stroke="#B8C3D4" stroke-width="8" stroke-linecap="round"/></g></g>'''


# ================================================================== the hub (a planned system, as a small lighthouse)
def hub(p, sign=True, icons=False, beam=900, name="HUB"):
    """The hub as a small lighthouse of three floors and a lantern, ground centre at (0, 0), 512 tall.
    Pieces: {p}-f1 (enter), {p}-f2 (verify), {p}-f3 (dashboard), {p}-top (lantern), {p}-lamp, {p}-beam (pivot 0 -400)."""
    def deco(i):
        if icons:
            g = [g_tablet("#FFFFFF", "#9CC3E6"), g_check("#FFFFFF"), g_bars("#FFFFFF")][i]
            return at(0, [-60, -178, -290][i], 1.25, g)
        if i == 0:
            s = (f'<rect x="-92" y="-98" width="184" height="60" rx="12" fill="{INK}"/><text x="0" y="-54" text-anchor="middle" font-size="42" font-weight="800" fill="#FFFFFF" letter-spacing="3">{name}</text>'
                 if sign else '<rect x="-24" y="-70" width="48" height="70" rx="8" fill="#1F4E86"/>')
            return s
        if i == 1:
            return '<g fill="#BFE9DF"><rect x="-104" y="-200" width="46" height="46" rx="8"/><rect x="-23" y="-200" width="46" height="46" rx="8"/><rect x="58" y="-200" width="46" height="46" rx="8"/></g>'
        return '<circle cx="0" cy="-290" r="30" fill="#FFE2BF"/>'
    return f'''<g id="{p}">
    <g id="{p}-beam" opacity="0"><path d="M0 -400 L{beam} -480 L{beam} -320Z" fill="#FFE09A" opacity=".5"/></g>
    <g id="{p}-f1"><rect x="-180" y="-120" width="360" height="120" rx="14" fill="#3B82C4"/><rect x="-180" y="-120" width="360" height="14" rx="7" fill="#2F6FB0"/>{deco(0)}</g>
    <g id="{p}-f2"><rect x="-150" y="-235" width="300" height="115" rx="14" fill="{TEAL}"/><rect x="-150" y="-235" width="300" height="14" rx="7" fill="#0B7263"/>{deco(1)}</g>
    <g id="{p}-f3"><rect x="-120" y="-345" width="240" height="110" rx="14" fill="{ORANGE}"/><rect x="-120" y="-345" width="240" height="14" rx="7" fill="#DB6410"/>{deco(2)}</g>
    <g id="{p}-top"><rect x="-96" y="-359" width="192" height="14" rx="6" fill="{INK}"/><rect id="{p}-lamp" x="-58" y="-441" width="116" height="82" rx="8" fill="#FFE9A8"/>
    <path d="M-20 -441 V-359 M20 -441 V-359" stroke="#E7C56B" stroke-width="6"/><path d="M-78 -441 L0 -512 L78 -441Z" fill="{RED}"/><circle cx="0" cy="-514" r="8" fill="{INK}"/></g>
    </g>'''


# ================================================================== paths
def bezier(p0, p1, p2, p3, n=14):
    pts = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        pts.append((round(a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], 1), round(a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1], 1)))
    return pts


# ================================================================== timing, from the clip lengths in voices.json
# Never type a start time that follows from a clip length. Write the clips into <project>/voices.json, run
# "python3 voice.py <project> --update", then let lay_out() place them.
GAPS = {"lead": 0.5,    # scene cut → first line of the scene
        "turn": 0.35,   # one speaker → the next, inside a scene
        "out": 0.7,     # last line of a scene → scene cut
        "hold": 0.8}    # the same, when the picture needs a moment longer


def voices(project):
    """Read <project>/voices.json. Returns three dicts in playing order: clip id → seconds, → volume, → Kokoro voice."""
    clips = json.loads((HERE / project / "voices.json").read_text(encoding="utf-8"))["clips"]
    return ({c["id"]: c["seconds"] for c in clips}, {c["id"]: float(c.get("volume", 1.0)) for c in clips},
            {c["id"]: c["voice"] for c in clips})


def lay_out(project, plan, gaps=GAPS):
    """Lay the voice clips out one after another. plan is a string of words, read left to right from second 0:

        a clip id        the clip starts here, and the clock moves on by its length (from voices.json)
        +name or +1.5    wait: a named gap from GAPS, or a number of seconds
        any other word   a mark at this moment: a scene cut such as S2, or END

    Example:  "S1 +lead n1 +turn k1 +out  S2 +lead n2 +hold  END"
    Returns (T, L, VOL). T maps every clip id and mark to its second, rounded to 0.01, in plan order.
    L and VOL are the clip lengths and volumes. Every clip in voices.json must be placed exactly once."""
    L, VOL, _ = voices(project)
    T, t = {}, 0.0
    for w in plan.split():
        if w.startswith("+"):
            t += gaps[w[1:]] if w[1:] in gaps else float(w[1:])
            continue
        assert w not in T, f"{w} appears twice in the plan"
        T[w] = t
        if w in L:
            t += L[w]
    missing = [k for k in L if k not in T]
    assert not missing, f"clips in voices.json that the plan does not place: {missing}"
    return {k: round(v, 2) for k, v in T.items()}, L, VOL


def subs_at(T, lines):
    """Subtitles written per narrator line, {clip id: [(from, to, text), ...]} in seconds from the start of that line,
    turned into the flat list [(start, end, text)] that page() takes."""
    return [(round(T[k] + a, 2), round(T[k] + b, 2), txt) for k, parts in lines.items() for a, b, txt in parts]


# ================================================================== timeline helpers: Python calls that emit GSAP calls
# Each call appends one line of JavaScript to J; script_from_calls() pastes J into the page. Times are seconds.
#   to(sel, t, d, **props)          tween to props at second t over d seconds (ease power2.out unless given)
#   ft(sel, t, d, frm, **props)     the same, from the start state frm
#   st(sel, **props)                set props at second 0
#   note(text)                      a comment line in the page script, to mark a scene
#   pop(sel, t, ox, oy)             appear with a small bounce about the point (ox, oy)
#   hide(sel, t)                    fade out
#   bob(sel, a, b, dy, period)      gentle endless float between seconds a and b (floating heads, islands)
#   talk(sel, a, length)            quick nods while a character speaks; use the {p}-nod group
#   rock(sel, a, b)                 the pump jack beam
#   drift(sel, a, b, x0, x1)        slow sideways move (clouds)
#   cut(frm, to_, t)                cross-fade from one scene to the next
#   fly(sel, pts, t, d)             move along the points of bezier()
#   place(sel, x, y)                park an element drawn around (0, 0) before it appears
J = []


def to(sel, t, d, **p):
    p.setdefault("ease", "power2.out")
    p["duration"] = d
    J.append(f"      tl.to({json.dumps(sel)}, {json.dumps(p)}, {round(t, 3)});")


def ft(sel, t, d, frm, **p):
    p.setdefault("ease", "power2.out")
    p["duration"] = d
    J.append(f"      tl.fromTo({json.dumps(sel)}, {json.dumps(frm)}, {json.dumps(p)}, {round(t, 3)});")


def st(sel, **p):
    J.append(f"      tl.set({json.dumps(sel)}, {json.dumps(p)}, 0);")


def note(text):
    J.append(f"\n      // ---------- {text}")


def pop(sel, t, ox, oy, d=.45):
    ft(sel, t, d, dict(opacity=0, scale=.5, svgOrigin=f"{ox} {oy}"), opacity=1, scale=1, ease="back.out(1.8)")


def hide(sel, t, d=.25):
    to(sel, t, d, opacity=0)


def reps(a, b, half):
    return max(1, round((b - a) / half) - 1)


def bob(sel, a, b, dy, period):
    ft(sel, a, period / 2, dict(y=0), y=dy, ease="sine.inOut", yoyo=True, repeat=reps(a, b, period / 2))


def talk(sel, a, ln):
    ft(sel, a, .16, dict(y=0), y=-9, ease="sine.inOut", yoyo=True, repeat=max(1, 2 * round(ln / .32) - 1))


def rock(sel, a, b):
    ft(sel, a, 1.3, dict(rotation=-5, svgOrigin="34 -96"), rotation=5, ease="sine.inOut", yoyo=True, repeat=max(1, round((b - a) / 1.3)))


def drift(sel, a, b, x0, x1):
    ft(sel, a, b - a, dict(x=x0), x=x1, ease="none")


def cut(frm, to_, t):
    to(to_, t, .4, autoAlpha=1, ease="power1.inOut")
    to(frm, t + .05, .4, autoAlpha=0, ease="power1.inOut")


def fly(sel, pts, t, d, ease="power1.inOut", **p):
    p["keyframes"] = {"x": [q[0] for q in pts], "y": [q[1] for q in pts], "ease": ease}
    p["duration"] = d
    J.append(f"      tl.to({json.dumps(sel)}, {json.dumps(p)}, {round(t, 3)});")


def place(sel, x, y, scale=.3, rotation=0):
    """Park an element that is drawn around (0, 0) at a start point, small, before it appears."""
    st(sel, x=x, y=y, scale=scale, rotation=rotation, svgOrigin="0 0")


# ================================================================== JavaScript helpers
# For a page whose timeline is written as JavaScript. name: (comment, code). js_helpers() pastes them.
# show_plain is show without the constant E; script_from_calls() uses it.
JSH = {
    "tl": (None,
        'const tl = gsap.timeline({ paused: true });'),
    "E": (None,
        'const E = "power2.out";'),
    "show": (None,
        'const show = (sel, a, b) => { tl.to(sel, { autoAlpha: 1, duration: 0.25, ease: E }, a); tl.to(sel, { autoAlpha: 0, duration: 0.2, ease: E }, b - 0.2); };'),
    "cut": (None,
        'const cut = (from, to, t) => { tl.to(to, { autoAlpha: 1, duration: 0.4, ease: "power1.inOut" }, t); tl.to(from, { autoAlpha: 0, duration: 0.4, ease: "power1.inOut" }, t + 0.05); };'),
    "bob": ('gentle endless float, from a to b',
        'const bob = (sel, a, b, dy, period) => tl.fromTo(sel, { y: 0 }, { y: dy, duration: period / 2, ease: "sine.inOut", yoyo: true, repeat: Math.max(1, Math.round((b - a) / (period / 2)) - 1) }, a);'),
    "talk": ('quick nods while a character speaks (full-size people have a separate nod group)',
        'const talk = (sel, a, len) => tl.fromTo(sel, { y: 0 }, { y: -9, duration: 0.16, ease: "sine.inOut", yoyo: true, repeat: Math.max(1, 2 * Math.round(len / 0.32) - 1) }, a);'),
    "tilt": ('small people tilt the head instead, so it does not fight the float',
        'const tilt = (sel, a, len, oy = -100) => tl.fromTo(sel, { rotation: 0, svgOrigin: "0 " + oy }, { rotation: 5, duration: 0.16, ease: "sine.inOut", yoyo: true, repeat: Math.max(1, 2 * Math.round(len / 0.32) - 1), immediateRender: false }, a);'),
    "pop": (None,
        'const pop = (sel, t, ox, oy, d = 0.45, first = true) => tl.fromTo(sel, { autoAlpha: 0, scale: 0.5, svgOrigin: ox + " " + oy }, { autoAlpha: 1, scale: 1, duration: d, ease: "back.out(1.8)", immediateRender: first }, t);'),
    "rock": (None,
        'const rock = (sel, a, b) => tl.fromTo(sel, { rotation: -5, svgOrigin: "34 -96" }, { rotation: 5, duration: 1.3, ease: "sine.inOut", yoyo: true, repeat: Math.round((b - a) / 1.3) }, a);'),
    "fin": (None,
        'const fin = (sel, t, d = 0.3) => tl.to(sel, { autoAlpha: 1, duration: d, ease: E }, t);'),
    "fout": (None,
        'const fout = (sel, t, d = 0.3) => tl.to(sel, { autoAlpha: 0, duration: d, ease: E }, t);'),
    "pulse": (None,
        'const pulse = (sel, t, s = 1.14) => tl.to(sel, { scale: s, duration: 0.18, ease: "sine.inOut", yoyo: true, repeat: 1 }, t);'),
    "hop": (None,
        'const hop = (sel, t, dy = -16) => tl.to(sel, { y: dy, duration: 0.16, ease: "power2.out", yoyo: true, repeat: 1 }, t);'),
    "drift": (None,
        'const drift = (sel, a, b, x0, x1) => tl.fromTo(sel, { x: x0 }, { x: x1, duration: b - a, ease: "none" }, a);'),
    "show_plain": (None,
        'const show = (sel, a, b) => { tl.to(sel, { autoAlpha: 1, duration: 0.25, ease: "power2.out" }, a); tl.to(sel, { autoAlpha: 0, duration: 0.2, ease: "power2.out" }, b - 0.2); };'),
}


def js_helpers(*names, comments=True):
    """The named JavaScript helpers from JSH, indented for a page script. Without names: all of them, in order."""
    out = []
    for n in names or [k for k in JSH if k != "show_plain"]:
        c, code = JSH[n]
        if c and comments:
            out.append("      // " + c)
        out.append("      " + code)
    return "\n".join(out)


# ================================================================== page shell
def scene_svgs(scenes, overflow=False):
    """scenes: [(id, svg body)]. overflow=True tells the HyperFrames layout check that parts may leave the frame."""
    a = " data-layout-allow-overflow" if overflow else ""
    return "\n".join(f'      <svg id="{i}" class="scene"{a} viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg">{body}</svg>' for i, body in scenes)


def subtitle_divs(subs):
    """subs: [(start, end, text)]. The narrator subtitle pills, one per piece."""
    return "\n".join(f'      <div id="sub{i}" class="sub"><span>{t}</span></div>' for i, (_, _, t) in enumerate(subs))


def subtitle_calls(subs):
    return "\n".join(f'      show("#sub{i}", {a}, {b});' for i, (a, b, _) in enumerate(subs))


def audio_tags(T, L, VOL):
    """One <audio> per clip of voices.json: T gives the start, L the length, VOL the volume (see voices(), lay_out())."""
    return "\n".join(f'      <audio id="vo-{k}" src="assets/{k}.wav" data-start="{T[k]}" data-duration="{L[k]}" data-volume="{VOL[k]}" data-track-index="1"></audio>' for k in L)


def check_ids(scenes):
    """Stop when two elements share an id: GSAP would then animate only one of them."""
    dup = [k for k, n in Counter(re.findall(r'id="([^"]+)"', "".join(b for _, b in scenes))).items() if n > 1]
    assert not dup, f"duplicate ids: {dup}"


def script_end(subs, end):
    """The last part of every page script: the subtitle calls, a tiny tween that fixes the timeline length at end
    (a number, or a JavaScript expression such as "T.END"), and the registration HyperFrames looks for."""
    return f'''
      // ---------- narrator subtitles
{subtitle_calls(subs)}
      tl.to({{}}, {{ duration: 0.01 }}, {end} - 0.01);

      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
      tl.seek(0);
'''


def script_from_calls(subs, end):
    """The whole page script for a generator that wrote its timeline with the Python helpers above (the list J)."""
    return "\n" + js_helpers("tl", "show_plain") + "\n" + "\n".join(J) + "\n" + script_end(subs, end)


_PAGE = '''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>@TITLE@</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1920px; height: 1080px; overflow: hidden; background: @BG@; }
      #root { position: relative; width: 1920px; height: 1080px; overflow: hidden; font-family: "Inter", "DejaVu Sans", sans-serif; }
      .scene { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; display: block; }
      .scene text { font-family: "Inter", "DejaVu Sans", sans-serif; }
      @HIDDEN@ { opacity: 0; visibility: hidden; }
      .sub { position: absolute; left: 0; bottom: 56px; width: 1920px; text-align: center; opacity: 0; visibility: hidden; }
      .sub span { display: inline-block; padding: 12px 34px; border-radius: 999px; background: rgba(31, 42, 68, @ALPHA@);@BORDER@ color: #FFFFFF; font-size: 38px; font-weight: 600; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="@DUR@" data-width="1920" data-height="1080">
@SVGS@
@SUBS@
@AUDIO@
    </div>
    <script>@SCRIPT@    </script>
  </body>
</html>
'''


def page(title, dur, scenes, subs, audio, script, bg="sky", hide="list", sub_alpha=0.9, sub_border=False, overflow=False, unique_ids=True):
    """The whole index.html as a string.

    title      page title
    dur        length of the video in seconds
    scenes     [(id, svg body)] in playing order; the first one is visible at second 0, the others start hidden
    subs       [(start, end, text)] narrator subtitles
    audio      the <audio> tags, from audio_tags()
    script     the page script: script_from_calls(subs, dur), or JavaScript written by the generator that starts and
               ends with a newline and closes with script_end()
    bg         colour behind the scenes: a key of BG or any colour
    hide       how the CSS hides the later scenes: "list" names them, "not-first" uses :not(#first)
    sub_alpha, sub_border   the subtitle pill: darkness of the fill, and a thin light outline
    overflow   see scene_svgs()"""
    if unique_ids:
        check_ids(scenes)
    ids = [i for i, _ in scenes]
    vals = {"TITLE": title, "BG": BG.get(bg, bg), "DUR": str(dur),
            "HIDDEN": f".scene:not(#{ids[0]})" if hide == "not-first" else ", ".join("#" + i for i in ids[1:]),
            "ALPHA": str(sub_alpha), "BORDER": " border: 2px solid rgba(255, 255, 255, 0.22);" if sub_border else "",
            "SVGS": scene_svgs(scenes, overflow), "SUBS": subtitle_divs(subs), "AUDIO": audio, "SCRIPT": script}
    return re.sub(r"@([A-Z]+)@", lambda m: vals[m.group(1)], _PAGE)


def write_page(project, html):
    """Write <project>/index.html next to this file and return its path."""
    out = HERE / project / "index.html"
    out.write_text(html, encoding="utf-8")
    return out


# ================================================================== the Video class and the helpers of longer videos
# A video is written like this:
#
#     V = Video("vid-<name>", PLAN)                   # clips placed by lay_out(); scene marks are S1, S2, ...; END
#     T, L, W = V.T, V.L, V.W                         # W(clip, "phrase"): the second at which a phrase is spoken
#     SUBS = V.subs({"n1": ["first piece,", "second piece."], ...})
#     a, b = V.scene("s1", svg)                       # registers the scene and cross-fades into it at mark S1
#     ...timeline calls...
#     V.write("Title", SUBS, sub_border=True)
import array
import random
import wave


# ---------- small timeline helpers (both long videos defined these for themselves)
def G(i, inner):
    """A group that starts invisible; bring it in with show()."""
    return f'<g id="{i}" opacity="0">{inner}</g>'


def show(sel, t, ox=None, oy=None, d=.4):
    """Appear. With a point: pop with a small bounce about it. Works for parts hidden by opacity or by HID."""
    if ox is None:
        to(sel, t, d, autoAlpha=1)
    else:
        ft(sel, t, d, dict(autoAlpha=0, scale=.5, svgOrigin=f"{ox} {oy}"), autoAlpha=1, scale=1, ease="back.out(1.8)")


def gone(sel, t, d=.25):
    to(sel, t, d, autoAlpha=0)


def pulse(sel, t, ox, oy, s=1.16, n=1):
    """Swell and settle n times about the point (ox, oy)."""
    ft(sel, t, .2, dict(scale=1, svgOrigin=f"{ox} {oy}"), scale=s, ease="sine.inOut", yoyo=True, repeat=2 * n - 1, immediateRender=False)


def hop(sel, t, dy=-14):
    ft(sel, t, .15, dict(y=0), y=dy, ease="power1.out", yoyo=True, repeat=1, immediateRender=False)


def flash(sel, t, n=2):
    """Blink a part that is normally invisible (a ring, a glow) n times."""
    ft(sel, t, .22, dict(opacity=0), opacity=1, ease="sine.inOut", yoyo=True, repeat=2 * n - 1, immediateRender=False)


def line(i, d, n, c=INK, w=7, dash=None, cap="round"):
    """A path that draw() reveals from its start: n is at least its length. With dash it is dotted and starts
    invisible instead; bring that one in with show()."""
    if dash:
        return f'<path id="{i}" d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}" stroke-dasharray="{dash}" opacity="0"/>'
    return f'<path id="{i}" d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round" stroke-dasharray="{n}" stroke-dashoffset="{n}"/>'


def draw(sel, t, d=.6):
    """Reveal a path made by line() (stroke-dasharray = stroke-dashoffset = its length)."""
    to(sel, t, d, strokeDashoffset=0, ease="power1.inOut")


def park(p, x, y, s=1, rot=0):
    """Put a thing drawn around (0, 0) at its starting place. Call it before any tween of that thing: the origin has to
    be set first, and at once, or GSAP shifts the thing when the origin arrives later."""
    J.append(f"      gsap.set({json.dumps('#' + p)}, {json.dumps(dict(x=x, y=y, scale=s, rotation=rot, svgOrigin='0 0'))});")


def ring(p, x, y, r, c=AMBER, w=9):
    """An invisible circle to flash() around something that is being talked about."""
    return f'<circle id="{p}" cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="{w}" opacity="0"/>'


def oval(p, x, y, rx, ry, c=AMBER, w=9):
    """The same as ring(), as an ellipse."""
    return f'<ellipse id="{p}" cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="none" stroke="{c}" stroke-width="{w}" opacity="0"/>'


def sign(cx, cy, text, bg=INK, fg="#FFFFFF", size=32):
    """The name board of a place: a short label."""
    w = len(text) * size * .6 + 60
    return (f'<rect x="{cx - w / 2:.0f}" y="{cy - 32}" width="{w:.0f}" height="64" rx="14" fill="{bg}"/>'
            f'<text x="{cx}" y="{cy + size * .36:.0f}" text-anchor="middle" font-size="{size}" font-weight="800" fill="{fg}" letter-spacing="1">{text}</text>')


def gdisc(p, x, y, r, bg, glyph, s=1.0, hidden=True):
    """A white-rimmed disc with a glyph."""
    op = ' opacity="0"' if hidden else ''
    return (f'<g id="{p}"{op}><circle cx="{x}" cy="{y}" r="{r + 5}" fill="#FFFFFF"/><circle cx="{x}" cy="{y}" r="{r}" fill="{bg}"/>'
            f'<g transform="translate({x} {y}) scale({s})">{glyph}</g></g>')


# ---------- timing from the audio of each clip
def clip_audio(path):
    """Where the speech starts and ends inside a voice clip, and the pauses of 0.11 s or more in between (seconds)."""
    with wave.open(str(path)) as w:
        assert w.getsampwidth() == 2 and w.getnchannels() == 1, f"{path}: expected 16-bit mono"
        sr = w.getframerate()
        a = array.array("h", w.readframes(w.getnframes()))
    win = sr // 100
    env = [max(max(a[i:i + win]), -min(a[i:i + win])) for i in range(0, len(a) - win, win)]
    loud = [e > max(env) * .035 for e in env]
    first, last = loud.index(True), len(loud) - loud[::-1].index(True)
    pauses, i = [], first
    while i < last:
        if not loud[i]:
            j = i
            while j < last and not loud[j]:
                j += 1
            if j - i >= 11:
                pauses.append((i / 100, j / 100))
            i = j
        else:
            i += 1
    return first / 100, last / 100, pauses


_WT = {",": 4, ":": 7, ".": 7, ";": 6, "!": 6, "?": 6, " ": .6}   # how long a character sounds, roughly, in letters


def _cum(text):
    out, s = [0], 0
    for ch in text:
        s += _WT.get(ch, 1)
        out.append(s)
    return out


class Video:
    """One video: its voice clips placed in time, moments inside a spoken line, subtitles and scenes.

    Write one sentence or phrase per clip in voices.json; then a picture cue is usually just T[clip], and W() finds a
    phrase inside a clip from its place in the text, moved to a pause in the audio when it follows punctuation.
    Scene marks in the plan are S1, S2, ... (any mark that starts with S); the plan ends with END."""

    def __init__(self, project, plan, gaps=GAPS):
        self.project = project
        self.T, self.L, self.VOL = lay_out(project, plan, gaps)
        self.END = self.T["END"]
        self.TEXT = {c["id"]: c["text"] for c in json.loads((HERE / project / "voices.json").read_text(encoding="utf-8"))["clips"]}
        missing = [k for k in self.L if not (HERE / project / "assets" / f"{k}.wav").exists()]
        assert not missing, f"voice clips not made yet (run voice.py {project}): {missing}"
        self.AUD = {k: clip_audio(HERE / project / "assets" / f"{k}.wav") for k in self.L}
        self.marks = [k for k in self.T if k not in self.L]
        self.scenes = []

    def snap(self, clip, t, want="mid", tol=.45):
        """Move a moment inside a clip to the nearest pause in its audio, when there is one within tol seconds."""
        best = None
        for a, b in self.AUD[clip][2]:
            m = (a + b) / 2
            if abs(m - t) <= tol and (best is None or abs(m - t) < abs(best[2] - t)):
                best = (a, b, m)
        if not best:
            return t
        return {"mid": best[2], "start": best[0], "end": best[1]}[want]

    def W(self, clip, phrase, end=False):
        """The second at which a phrase of a spoken line starts (or ends). phrase is text as written in voices.json."""
        text = self.TEXT[clip]
        i = text.index(phrase) + (len(phrase) if end else 0)
        c = _cum(text)
        first, last, _ = self.AUD[clip]
        t = first + (last - first) * c[i] / c[-1]
        if not end and i and text[:i].rstrip()[-1:] in ",.:;?":
            t = self.snap(clip, t, "end")
        return round(self.T[clip] + t, 2)

    def subs(self, lines):
        """Subtitles: {clip: [piece, ...]} in normal spelling. A line of several pieces is cut where its audio pauses."""
        T, L, out = self.T, self.L, []
        for k, parts in lines.items():
            first, last, _ = self.AUD[k]
            c, tot, bounds = 0, sum(_cum(p + " ")[-1] for p in parts), []
            for p in parts[:-1]:
                c += _cum(p + " ")[-1]
                bounds.append(round(T[k] + self.snap(k, first + (last - first) * c / tot, tol=.6 if p[-1] in ",.:;" else .45), 2))
            edges = [round(T[k] - .1, 2)] + bounds + [round(T[k] + L[k] + .45, 2)]
            out += [(edges[i], edges[i + 1], p) for i, p in enumerate(parts)]
        out.sort()
        return [(a, min(b, out[i + 1][0]) if i + 1 < len(out) else b, t) for i, (a, b, t) in enumerate(out)]

    def span(self, sid):
        """(start, end) in seconds of scene sid ("s3" has the mark S3): until the next scene mark, or END."""
        m = sid.upper()
        later = self.marks[self.marks.index(m) + 1:]
        return self.T[m], self.T[next((k for k in later if k.startswith("S")), "END")]

    def scene(self, sid, svg):
        """Register the next scene and cross-fade into it at its mark. Returns (a, b): the time its parts should keep
        moving, half a second longer than it is on screen at both ends."""
        t0, t1 = self.span(sid)
        note(f"scene {sid}: {t0} to {t1}")
        if self.scenes:
            cut("#" + self.scenes[-1][0], "#" + sid, t0)
        self.scenes.append((sid, svg))
        return max(0, t0 - .5), t1 + .5

    def say(self, bub, nod, clip, keep=.3):
        """A spoken line of a character: its bubble (made by bubble()) shows while the clip plays, the head nods."""
        to(bub, self.T[clip] - .05, .3, opacity=1)
        if nod:
            talk(nod, self.T[clip], self.L[clip])
        to(bub, self.T[clip] + self.L[clip] + keep, .25, opacity=0)

    def write(self, title, subs, **kw):
        """Write <project>/index.html. kw goes to page() (bg, sub_border, overflow ...)."""
        html = page(title, self.END, self.scenes, subs, audio_tags(self.T, self.L, self.VOL), script_from_calls(subs, self.END), **kw)
        return write_page(self.project, html)


# ---------- more glyphs (around 0, 0 in a box of about ±32)
def g_person(c):
    return f'<circle cx="0" cy="-11" r="11" fill="{c}"/><path d="M-20 22 Q-20 3 0 3 Q20 3 20 22Z" fill="{c}"/>'


def g_book(c, page="#FFFFFF"):
    return f'<path d="M-28 -18 Q-14 -27 0 -16 Q14 -27 28 -18 V20 Q14 11 0 22 Q-14 11 -28 20Z" fill="{c}"/><path d="M0 -15 V21" stroke="{page}" stroke-width="4"/>'


def g_mag(c):
    return f'<circle cx="-5" cy="-5" r="15" fill="none" stroke="{c}" stroke-width="7"/><path d="M7 7 L22 22" stroke="{c}" stroke-width="8" stroke-linecap="round"/>'


def g_home(c, door="#FFFFFF"):
    return f'<path d="M-26 -4 L0 -28 L26 -4 V24 H-26Z" fill="{c}" stroke="{c}" stroke-width="5" stroke-linejoin="round"/><rect x="-7" y="4" width="14" height="20" rx="2" fill="{door}"/>'


def g_road(c, mark="#FFFFFF"):
    return (f'<path d="M-14 26 L-6 -26 H6 L14 26Z" fill="{c}" stroke="{c}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M0 -20 V-10 M0 -2 V8 M0 16 V24" stroke="{mark}" stroke-width="4" stroke-linecap="round"/>')


def g_crack(c):
    return f'<path d="M-4 -28 L6 -12 L-8 -2 L8 10 L-2 28" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'


def g_drop(c, shine="#FFFFFF"):
    return f'<path d="M0 -28 C14 -8 22 2 22 10 a22 22 0 0 1 -44 0 C-22 2 -14 -8 0 -28Z" fill="{c}"/><path d="M-10 10 a10 10 0 0 0 8 10" fill="none" stroke="{shine}" stroke-width="4" stroke-linecap="round"/>'


def g_field(c):
    return "".join(f'<path d="M{x} 20 q-8 -16 0 -34 q8 18 0 34Z" fill="{c}"/>' for x in (-20, -7, 7, 20)) + f'<path d="M-28 24 H28" stroke="{c}" stroke-width="5" stroke-linecap="round"/>'


def g_star(c):
    return f'<path d="M0 -27 L8 -9 L27 -7 L13 6 L17 25 L0 15 L-17 25 L-13 6 L-27 -7 L-8 -9Z" fill="{c}" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>'


def g_helmet(c, band="#FFFFFF"):
    return (f'<path d="M-24 6 Q-24 -24 0 -24 Q24 -24 24 6Z" fill="{c}"/><rect x="-30" y="4" width="60" height="10" rx="5" fill="{c}"/>'
            f'<rect x="-3" y="-27" width="6" height="16" rx="3" fill="{band}" opacity=".7"/>')


def g_map(c, fold="#FFFFFF"):
    return (f'<path d="M-28 -18 L-9 -24 L9 -18 L28 -24 V18 L9 24 L-9 18 L-28 24Z" fill="{c}" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M-9 -24 V18 M9 -18 V24" stroke="{fold}" stroke-width="3" opacity=".8"/>')


def g_route(c):
    return (f'<path d="M-22 20 C-22 -4 22 6 22 -18" fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 11"/>'
            f'<circle cx="-22" cy="22" r="7" fill="{c}"/><path d="M14 -20 L22 -30 L30 -20Z" fill="{c}" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>')


def g_talk(c, c2=None):
    c2 = c2 or c
    return (f'<path d="M-30 -24 h34 a8 8 0 0 1 8 8 v14 a8 8 0 0 1 -8 8 h-18 l-10 10 v-10 h-6 a8 8 0 0 1 -8 -8 v-14 a8 8 0 0 1 8 -8Z" fill="{c}"/>'
            f'<path d="M0 6 h22 a8 8 0 0 1 8 8 v8 a8 8 0 0 1 -8 8 h-2 v8 l-9 -8 h-11 a8 8 0 0 1 -8 -8Z" fill="{c2}" opacity=".75"/>')


def g_sprout(c):
    return (f'<path d="M0 26 V-2" stroke="{c}" stroke-width="6" stroke-linecap="round"/><path d="M0 -2 C-2 -20 -18 -24 -28 -22 C-28 -8 -16 0 0 -2Z" fill="{c}"/>'
            f'<path d="M0 6 C2 -8 14 -12 26 -10 C26 2 14 8 0 6Z" fill="{c}"/>')


def g_steps(c):
    return f'<path d="M-26 22 H-10 V8 H4 V-6 H18 V-20 H28" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'


def g_eye(c, pupil="#FFFFFF"):
    return f'<path d="M-28 0 Q0 -24 28 0 Q0 24 -28 0Z" fill="{c}"/><circle r="9" fill="{pupil}"/><circle r="4.5" fill="{c}"/>'


def g_heart(c):
    return f'<path d="M0 24 C-34 2 -26 -24 -10 -22 C-4 -22 0 -16 0 -12 C0 -16 4 -22 10 -22 C26 -24 34 2 0 24Z" fill="{c}"/>'


def g_leaf(c, vein="#FFFFFF"):
    return f'<path d="M-22 22 C-28 -10 -4 -28 26 -24 C28 6 10 28 -22 22Z" fill="{c}"/><path d="M-20 20 L14 -12" stroke="{vein}" stroke-width="4" stroke-linecap="round"/>'


def g_loop(c):
    return (f'<path d="M-20 -6 A21 21 0 0 1 18 -12" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round"/><path d="M12 -24 L22 -10 L6 -6Z" fill="{c}"/>'
            f'<path d="M20 6 A21 21 0 0 1 -18 12" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round"/><path d="M-12 24 L-22 10 L-6 6Z" fill="{c}"/>')


# ---------- the eight domains (order of the governance pyramid) and the row that shows where a video is
# Colours: Area, Stakeholder and Issue use the colours of their ID tags (STYLE.md); the other five were chosen for
# the series and are not from the documents. Glyphs are drawn here, not taken from the slides.
TAG_ORANGE = "#EA580C"
DOMAINS = [   # the eight parts of a series, in pyramid order: (key, name on screen, colour, glyph). Rename per project.
    ("place", "Place", GREEN, g_pin),
    ("people", "People", "#0EA5A4", g_people),
    ("partner", "Partners", TAG_ORANGE, g_person),
    ("case", "Cases", RED, g_issue),
    ("risk", "Risks", "#CA8A04", g_risk),
    ("trust", "Trust", "#DB2777", g_heart),
    ("impact", "Impact", BLUE, g_leaf),
    ("future", "Future", VIOLET, g_loop),
]
TAGC = {"ITEM": BLUE, "PLACE": GREEN, "CASE": RED, "PERSON": TAG_ORANGE, "RISK": "#CA8A04"}   # colour of an ID tag by its prefix


def tag(p, cx, cy, text, c=None, hid=True):
    """An ID tag in the colour of its prefix, hidden by opacity so that show() can pop it."""
    body = idtag(p + "-t", cx, cy, text, c or TAGC.get(text.split("-")[0], "#64748B"), hid=False)
    return G(p, body) if hid else f'<g id="{p}">{body}</g>'


PYR = [(-250, 0), (0, 0), (250, 0), (-190, -190), (0, -190), (190, -190), (-95, -380), (95, -380)]   # disc centres, domain 1 to 8


def pyramid(p, now=0, done=0, r=58):
    """The governance pyramid around (0, 0) (the middle of its lowest row of discs), about 700 wide and 780 high:
    three domains on the foundational level, three on the dynamic level, two on the strategic level, and the executive
    level (dashboard) on top. now: the domain lit at the start (1 to 8, 0 for none); the first `done` domains carry a
    check. Parts: {p}-k{i} the whole disc, {p}-c{i} lit, {p}-d{i} check, {p}-t{i} its name (one place for all, under
    the base). domain_to() lights one later."""
    slabs = "".join(f'<rect x="{-hw}" y="{y + 68}" width="{2 * hw}" height="38" rx="14" fill="{c}"/><rect x="{-hw}" y="{y + 68}" width="{2 * hw}" height="12" rx="6" fill="#FFFFFF" opacity=".35"/>'
                    for hw, y, c in ((350, 0, "#C9A27A"), (290, -190, "#D4B088"), (195, -380, "#DFC19C"), (84, -548, "#E8D0B0")))
    out = ""
    for i, ((_, name, c, glyph), (x, y)) in enumerate(zip(DOMAINS, PYR), 1):
        two = glyph in (g_pin, g_issue, g_risk)
        g = glyph("#94A3B8", "#EEF2F6") if two else glyph("#94A3B8")
        gw = glyph("#FFFFFF", c) if two else glyph("#FFFFFF")
        w = len(name) * 21 + 64
        out += f'''<g id="{p}-k{i}"><circle cx="{x}" cy="{y}" r="{r}" fill="#EEF2F6" stroke="#CBD5E1" stroke-width="4"/>
    <g transform="translate({x} {y}) scale({r / 44 * .9:.2f})">{g}</g>
    <g id="{p}-c{i}"{"" if i == now else ' opacity="0"'}><circle cx="{x}" cy="{y}" r="{r + 10}" fill="#FFFFFF"/><circle cx="{x}" cy="{y}" r="{r + 3}" fill="{c}"/><g transform="translate({x} {y}) scale({r / 44:.2f})">{gw}</g></g>
    <g id="{p}-d{i}"{"" if i <= done else ' opacity="0"'}><circle cx="{x + 44}" cy="{y - 44}" r="23" fill="#FFFFFF"/><circle cx="{x + 44}" cy="{y - 44}" r="18" fill="{GREEN}"/>
      <g transform="translate({x + 44} {y - 44}) scale(.42)">{g_check("#FFFFFF")}</g></g></g>
    <g id="{p}-t{i}"{"" if i == now else ' opacity="0"'}><rect x="{-w / 2:.0f}" y="124" width="{w}" height="58" rx="29" fill="{c}"/>
      <text x="0" y="165" text-anchor="middle" font-size="34" font-weight="800" fill="#FFFFFF">{name}</text></g>'''
    top = f'<circle cx="0" cy="-548" r="46" fill="{INK}"/><g transform="translate(0 -548) scale(.95)">{g_bars("#FFFFFF")}</g>'
    return f'<g id="{p}">{slabs}{top}{out}</g>'


def domain_to(p, i, t, check_prev=True):
    """Domain i of pyramid() lights up at second t; with check_prev the one before it gets its check."""
    x, y = PYR[i - 1]
    if check_prev and i > 1:
        px, py = PYR[i - 2]
        to(f"#{p}-c{i - 1}", t, .25, opacity=0)
        to(f"#{p}-t{i - 1}", t, .2, opacity=0)
        show(f"#{p}-d{i - 1}", t, px + 44, py - 44)
    show(f"#{p}-c{i}", t + .15, x, y)
    to(f"#{p}-t{i}", t + .35, .3, opacity=1)


def cam_to(sel, t, d, px, py, s, cx=960, cy=540, ease="power2.inOut"):
    """Move a camera group (a <g> around a whole scene, parked first with park(id, 0, 0, 1)) so that the point
    (px, py) of the scene sits at (cx, cy) of the frame at scale s. cam_to(sel, t, d, 960, 540, 1) goes back."""
    to(sel, t, d, x=round(cx - s * px, 1), y=round(cy - s * py, 1), scale=s, ease=ease)


# ---------- the steps of one domain: the big staircase (once) and the strip that stays in the corner
STEP_DX, STEP_R = 62, 22


def step_xy(k):
    """Centre of stone k (from 1) of steps(), in the strip's own coordinates."""
    return 40 + STEP_R + (k - 1) * STEP_DX, 48


def steps(p, names, now=0, c=GREEN, title=""):
    """The strip of a domain video: one stone per module, top-left corner at (0, 0); place it with at(44, 36, 1, ...)
    in every scene that belongs to a module. names: short module names ("|" marks a line break for stairs() and is a
    space here). now: the step that is lit when the scene starts (0: none); the steps before it are done.
    title: shown in the place of the name while no step is lit (now = 0, or now = len(names) + 1 when all are done).
    Parts: {p}-n{k} the number of a stone still to come, {p}-c{k} lit stone, {p}-d{k} done stone, {p}-l{k} coloured
    link to the next stone, {p}-t{k} its name, {p}-t0 the title."""
    n = len(names)
    w = 80 + 2 * STEP_R + (n - 1) * STEP_DX
    x1, y = step_xy(1)
    xn, _ = step_xy(n)
    out = f'<path d="M{x1} {y} H{xn}" stroke="#CBD5E1" stroke-width="6" stroke-linecap="round"/>'
    out += f'<g id="{p}-t0"{"" if now in (0, n + 1) else ' opacity="0"'}><text x="26" y="{y + 70}" font-size="28" font-weight="800" fill="{c}">{title}</text></g>'
    for k in range(1, n):
        x, _ = step_xy(k)
        out += f'<path id="{p}-l{k}" d="M{x} {y} h{STEP_DX}" stroke="{c}" stroke-width="6"{"" if k < now else ' opacity="0"'}/>'
    for k, name in enumerate(names, 1):
        x, _ = step_xy(k)
        out += f'''<circle cx="{x}" cy="{y}" r="{STEP_R}" fill="#EEF2F6" stroke="#CBD5E1" stroke-width="3"/><g id="{p}-n{k}"{"" if k > now else ' opacity="0"'}><text x="{x}" y="{y + 10}" text-anchor="middle" font-size="28" font-weight="800" fill="#64748B">{k}</text></g>
    <g id="{p}-d{k}"{"" if k < now else ' opacity="0"'}><circle cx="{x}" cy="{y}" r="{STEP_R}" fill="{c}"/><g transform="translate({x} {y}) scale(.5)">{g_check("#FFFFFF")}</g></g>
    <g id="{p}-c{k}"{"" if k == now else ' opacity="0"'}><circle cx="{x}" cy="{y}" r="{STEP_R + 10}" fill="{AMBER}"/><circle cx="{x}" cy="{y}" r="{STEP_R + 5}" fill="{c}"/>
      <text x="{x}" y="{y + 11}" text-anchor="middle" font-size="30" font-weight="800" fill="#FFFFFF">{k}</text></g>
    <g id="{p}-t{k}"{"" if k == now else ' opacity="0"'}><text x="26" y="{y + 70}" font-size="28" font-weight="800" fill="{INK}">{name.replace("|", " ")}</text></g>'''
    return f'''<g id="{p}"><rect x="4" y="6" width="{w}" height="140" rx="26" fill="#000" opacity=".10"/>
    <rect x="0" y="0" width="{w}" height="140" rx="26" fill="#FFFFFF" opacity=".94"/>{out}</g>'''


def step_to(p, k, t):
    """Stone k becomes the current step at second t; the one before it gets its check mark."""
    x, y = step_xy(k)
    if k == 1:
        to(f"#{p}-t0", t, .15, opacity=0)
    if k > 1:
        to(f"#{p}-c{k - 1}", t, .2, opacity=0)
        to(f"#{p}-d{k - 1}", t, .25, opacity=1)
        to(f"#{p}-l{k - 1}", t, .3, opacity=1)
        to(f"#{p}-t{k - 1}", t, .15, opacity=0)
    show(f"#{p}-c{k}", t + .12, x, y)
    to(f"#{p}-n{k}", t + .3, .1, opacity=0)
    to(f"#{p}-t{k}", t + .25, .3, opacity=1)
    hop(f"#{p}", t + .12, -7)


def steps_done(p, n, t):
    """The last stone (n) gets its check at second t, and the title of the strip comes back."""
    to(f"#{p}-c{n}", t, .2, opacity=0)
    to(f"#{p}-d{n}", t, .25, opacity=1)
    to(f"#{p}-t{n}", t, .15, opacity=0)
    to(f"#{p}-t0", t + .25, .3, opacity=1)
    hop(f"#{p}", t + .12, -7)


def stairs(p, names, c=GREEN, x0=270, x1=1650, y0=800, rise=62):
    """The modules of a domain as a staircase across the frame, for the scene that introduces them. Tread k is the
    group {p}-k{k} (hidden; pop it about stair_xy()), its name board is part of it."""
    n = len(names)
    out = ""
    for k, name in enumerate(names, 1):
        x, y = stair_xy(k, n, x0, x1, y0, rise)
        rows = name.split("|")
        bw = max(len(r_) for r_ in rows) * 17.5 + 44
        bh = 26 + 34 * len(rows)
        txt = "".join(f'<text x="{x:.0f}" y="{y + 92 + i * 34:.0f}" text-anchor="middle" font-size="29" font-weight="800" fill="{INK}">{r_}</text>' for i, r_ in enumerate(rows))
        out += f'''<g id="{p}-k{k}" opacity="0"><rect x="{x - 96:.0f}" y="{y + 10:.0f}" width="192" height="{1010 - y:.0f}" rx="10" fill="{c}" opacity=".16"/>
    <rect x="{x - 110:.0f}" y="{y - 26:.0f}" width="220" height="52" rx="20" fill="#000" opacity=".12" transform="translate(5 8)"/><rect x="{x - 110:.0f}" y="{y - 26:.0f}" width="220" height="52" rx="20" fill="{c}"/>
    <circle cx="{x - 70:.0f}" cy="{y:.0f}" r="20" fill="#FFFFFF"/><text x="{x - 70:.0f}" y="{y + 10:.0f}" text-anchor="middle" font-size="28" font-weight="800" fill="{c}">{k}</text>
    <rect x="{x - bw / 2:.0f}" y="{y + 54:.0f}" width="{bw:.0f}" height="{bh}" rx="18" fill="#FFFFFF"/>{txt}</g>'''
    return f'<g id="{p}">{out}</g>'


def stair_xy(k, n, x0=270, x1=1650, y0=800, rise=62):
    """Centre of tread k of n in stairs()."""
    return x0 + (k - 1) * (x1 - x0) / (n - 1), y0 - (k - 1) * rise


# ---------- levels without numbers, and a map of areas coloured by level
LEVELS = [("Very low", "#3FA57D"), ("Low", "#A8D672"), ("Moderate", "#F2C94C"), ("High", "#F2994A"), ("Critical", "#D9573B")]


def level_strip(p, w=520, h=46, ends=False, ink=INK):
    """Five levels from very low (left) to critical (right) around (0, 0), without numbers. Segments {p}-1 .. {p}-5;
    the marker {p}-m starts hidden above the middle: move it with to(x=level_x(i, w)). ends=True writes the two end names."""
    sw = w / 5
    seg = "".join(f'<rect id="{p}-{i + 1}" x="{-w / 2 + i * sw + 3:.1f}" y="{-h / 2}" width="{sw - 6:.1f}" height="{h}" rx="{h / 2 if i in (0, 4) else 8:.0f}" fill="{c}"/>' for i, (_, c) in enumerate(LEVELS))
    lab = (f'<text x="{-w / 2 + 4:.0f}" y="{h / 2 + 40}" font-size="28" font-weight="800" fill="{ink}">Very low</text>'
           f'<text x="{w / 2 - 4:.0f}" y="{h / 2 + 40}" text-anchor="end" font-size="28" font-weight="800" fill="{ink}">Critical</text>') if ends else ''
    return f'''<g id="{p}"><rect x="{-w / 2 - 10}" y="{-h / 2 - 10}" width="{w + 20}" height="{h + 20}" rx="{h / 2 + 10:.0f}" fill="#FFFFFF"/>{seg}{lab}
    <g id="{p}-m" opacity="0"><path d="M-22 {-h / 2 - 52} h44 v22 l-22 22 l-22 -22Z" fill="{ink}" stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round"/></g></g>'''


def level_x(i, w=520):
    """x of the middle of level i (1 very low .. 5 critical) in level_strip()."""
    return (i - 3) * w / 5


def area_map(p, levels, cols=4, w=820, h=480, seed=11, later=None):
    """Areas side by side as a patchwork around (0, 0): one tile per entry of levels (1 very low .. 5 critical),
    row by row. Tile k (from 1) is {p}-a{k}. later={k: level}: a second colour for that tile, {p}-b{k}, hidden, for a
    change between two periods. Returns (svg, centres): centres[k - 1] is the middle of tile k."""
    rows = -(-len(levels) // cols)
    rnd = random.Random(seed)
    gx, gy = w / cols, h / rows
    pt = [[(-w / 2 + c * gx + (rnd.uniform(-.2, .2) * gx if 0 < c < cols else rnd.uniform(-.05, .05) * gx),
            -h / 2 + r * gy + (rnd.uniform(-.2, .2) * gy if 0 < r < rows else rnd.uniform(-.06, .06) * gy)) for c in range(cols + 1)] for r in range(rows + 1)]
    tiles, over, centres = "", "", []
    for k, lv in enumerate(levels, 1):
        r, c = divmod(k - 1, cols)
        q = [pt[r][c], pt[r][c + 1], pt[r + 1][c + 1], pt[r + 1][c]]
        d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in q) + "Z"
        centres.append((round(sum(x for x, _ in q) / 4), round(sum(y for _, y in q) / 4)))
        tiles += f'<path id="{p}-a{k}" d="{d}" fill="{LEVELS[lv - 1][1]}" stroke="#FFFFFF" stroke-width="7" stroke-linejoin="round"/>'
        if later and k in later:
            over += f'<path id="{p}-b{k}" d="{d}" fill="{LEVELS[later[k] - 1][1]}" stroke="#FFFFFF" stroke-width="7" stroke-linejoin="round" opacity="0"/>'
    return f'<g id="{p}">{tiles}{over}</g>', centres


# ---------- one entity's profile: its ID tag and one line per module
def profile_card(p, tagtext, glyphs, c=GREEN, checked=True):
    """A profile around (0, 0), 320 wide: the ID tag on top, one row per glyph ({p}-r1 ..., all visible), and a green
    check {p}-ok at the lower right (hidden unless checked)."""
    n = len(glyphs)
    h = 96 + n * 50
    rows = "".join(f'<g id="{p}-r{i + 1}"><circle cx="-116" cy="{-h / 2 + 108 + i * 50}" r="19" fill="{c}"/><g transform="translate(-116 {-h / 2 + 108 + i * 50}) scale(.44)">{g}</g>'
                   f'<rect x="-84" y="{-h / 2 + 99 + i * 50}" width="{(170, 120, 150, 100, 140, 160, 110, 150)[i % 8]}" height="18" rx="9" fill="{"#334155" if i % 2 == 0 else "#94A3B8"}"/></g>' for i, g in enumerate(glyphs))
    ok = f'''<g id="{p}-ok"{"" if checked else ' opacity="0"'}><circle cx="150" cy="{h / 2 - 6}" r="36" fill="#FFFFFF"/><circle cx="150" cy="{h / 2 - 6}" r="29" fill="{GREEN}"/>
    <g transform="translate(150 {h / 2 - 6}) scale(.72)">{g_check("#FFFFFF")}</g></g>'''
    return f'''<g id="{p}"><rect x="-154" y="{-h / 2 + 10}" width="320" height="{h}" rx="24" fill="#000" opacity=".13"/>
    <rect x="-160" y="{-h / 2}" width="320" height="{h}" rx="24" fill="#FFFFFF" stroke="{INK}" stroke-width="6"/>
    <g transform="translate(0 {-h / 2 + 46})">{idtag(p + "-tag", 0, 0, tagtext, c, hid=False)}</g>
    <path d="M-136 {-h / 2 + 82} H136" stroke="#E2E8F0" stroke-width="4"/>{rows}{ok}</g>'''


# ---------- the village of the first videos, as one wide background
def village(p):
    """The wide village (hills, two houses, two pump jacks, the dusty road and the truck {p}-truck). the villager stands at
    about (700, 960) and the officer at (1150, 968), both at scale 1.12. Moving parts: clouds {p}-c1..c3, pump jacks {p}-pj1,
    {p}-pj2, dust {p}-dust; keep them alive with alive()."""
    return f'''<circle cx="1560" cy="210" r="170" fill="#FFF3D1" opacity=".7"/><circle cx="1560" cy="210" r="112" fill="#FFE09A"/>
{cloud(p + "-c1", 420, 150, 1.5)}{cloud(p + "-c2", 1010, 110, 1.1)}{cloud(p + "-c3", 1800, 330, .9, o=.85)}
<path d="M-100 560 C300 430 620 520 900 462 S1520 400 2020 520 V1180 H-100Z" fill="#A5D6BC"/>
{pumpjack(p + "-pj1", 1790, 500, 1.1, "#4C9A93")}{pumpjack(p + "-pj2", 930, 462, .7, "#4C9A93")}
<path d="M-100 650 C380 560 800 668 1200 600 S1700 596 2020 650 V1180 H-100Z" fill="#79C39B"/>
{house(250, 632, 1.25)}{house(430, 650, 1.05, roof="#C4673F")}{tree(120, 650, 1.3)}{tree(540, 690, .75)}{tree(340, 668, .8, "#3FA57D", "#55B98F")}
<path d="M2100 640 C1500 610 1050 660 1000 760 C960 840 1150 930 1000 1180 H1420 C1500 940 1260 850 1330 770 C1400 700 1700 690 2100 700Z" fill="#EBDDBB"/>
{cloud(p + "-dust", 1490, 690, 1.0, "#E3CFA2", .9)}
{truck(p + "-truck", 1.15)}
{tree(1800, 720, 1.5, "#2F8F6B", "#3FA57D")}{palm(1680, 716, 1.2)}
<path d="M-100 800 C500 730 780 800 1002 770 C960 840 1150 930 1000 1180 H-100Z" fill="#4FAE82"/>
<path d="M1420 1180 C1500 940 1260 850 1330 770 C1560 742 1760 772 2020 752 V1180Z" fill="#4FAE82"/>
<path d="{TUFTS}" stroke="#7BCFA6" stroke-width="6" stroke-linecap="round" fill="none"/>
<path d="M-40 1080 C0 960 60 940 120 1080Z" fill="#2F8F6B"/><path d="M60 1080 C120 980 170 990 210 1080Z" fill="#3FA57D"/>
<path d="M1780 1080 C1820 950 1880 950 1960 1080Z" fill="#2F8F6B"/>'''


def alive(p, a, b):
    """What always moves in village(): clouds and pump jacks, from second a to b."""
    drift(f"#{p}-c1", a, b, -30, 40)
    drift(f"#{p}-c2", a, b, 0, 70)
    drift(f"#{p}-c3", a, b, -20, 30)
    rock(f"#{p}-pj1", a, b)
    rock(f"#{p}-pj2", a, b)


# ---------- one neighbourhood (an RT) as a small island: the place the domain videos keep coming back to
HOOD_HOUSES = [(-360, -30), (-235, -30), (-110, -30), (15, -30), (140, -30)]   # ground point of each house, left to right


def hood(p, roofs=("#B5533C", "#C4673F", "#B5533C", "#A8563F", "#C4673F")):
    """An RT around (0, 0), the middle of its ground (an ellipse 1040 wide and 300 deep; the island is 70 thick):
    five houses in a row behind the paved main road, a rice field in front on the left, an irrigation channel behind
    the left houses, and a dirt access road to a pump jack at the back on the right. Parts: {p}-road, {p}-acc (access road),
    {p}-chan (channel), {p}-field, {p}-h1 .. {p}-h5 (houses), {p}-pj (the beam, for rock()), {p}-fac (the pump jack)."""
    hs = "".join(f'<g id="{p}-h{i + 1}">{house(x, y, .6, roof=roofs[i])}</g>' for i, (x, y) in enumerate(HOOD_HOUSES))
    return f'''<g id="{p}"><clipPath id="{p}-clip"><ellipse cx="0" cy="0" rx="520" ry="150"/></clipPath>
    {plateau(0, 0, 520, 150)}
    <g clip-path="url(#{p}-clip)">
      <g id="{p}-chan"><path d="M-530 -56 C-400 -84 -260 -76 -150 -112 C-110 -126 -80 -140 -56 -156" fill="none" stroke="#7CC4EE" stroke-width="22" stroke-linecap="round"/>
        <path d="M-530 -56 C-400 -84 -260 -76 -150 -112 C-110 -126 -80 -140 -56 -156" fill="none" stroke="#C9E8F8" stroke-width="5" stroke-dasharray="26 22" stroke-linecap="round"/></g>
      <g id="{p}-field"><path d="M-440 64 C-380 46 -200 48 -120 68 C-100 100 -180 140 -300 140 C-400 136 -470 102 -440 64Z" fill="#CBE38F"/>
        <path d="M-420 80 C-340 62 -220 64 -134 82 M-414 102 C-330 86 -226 88 -146 104 M-384 122 C-320 110 -236 112 -176 124" fill="none" stroke="#9CC45C" stroke-width="6" stroke-linecap="round"/></g>
      <path id="{p}-acc" d="M170 -4 C230 -28 290 -50 392 -74" fill="none" stroke="#EBDDBB" stroke-width="24" stroke-linecap="round"/>
      <g id="{p}-road"><path d="M-540 -2 C-300 34 100 -30 540 26" fill="none" stroke="#B4BCC8" stroke-width="42"/>
        <path d="M-540 -2 C-300 34 100 -30 540 26" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-dasharray="20 18" opacity=".85"/></g>
    </g>
    <g id="{p}-fac">{pumpjack(p + "-pj", 392, -86, .55)}</g>
    {hs}{tree(-462, 34, .5)}{tree(452, 76, .58, "#3FA57D", "#55B98F")}{tree(262, 96, .5)}{palm(-28, 118, .42)}</g>'''


HOOD_ROAD = ((-540, -2), (-300, 34), (100, -30), (540, 26))     # the main road of hood(): the four points of its curve
HOOD_ACCESS = ((170, -4), (230, -28), (290, -50), (392, -74))   # the access road of hood()


# ---------- the same RT as a wide view
GROUND_HOUSES = [330, 560, 790, 1020, 1250]   # x of the five houses of ground(); they stand on y = 650
GROUND_BAD = (1150, 722)                      # the middle of the damaged stretch of the main road


def ground(p, roofs=("#B5533C", "#C4673F", "#B5533C", "#A8563F", "#C4673F")):
    """The RT of hood() as a wide scene (the whole frame, drawn on top of a sky backdrop): five houses {p}-h1 .. {p}-h5
    behind the paved main road {p}-road, the irrigation channel {p}-chan behind the houses on the left, rice fields
    {p}-field in front on the left, the dirt access road {p}-acc up to the pump jack ({p}-pj is the beam) on the right.
    One stretch of the main road is damaged: {p}-bad. Hidden parts for a later period: {p}-fix (the stretch repaired),
    {p}-plot (one rice field turned into a yard with a shed), {p}-n1 and {p}-n2 (two new houses in front on the
    right). Moving parts: clouds {p}-c1 .. {p}-c3 and {p}-pj."""
    hs = "".join(f'<g id="{p}-h{i + 1}">{house(x, 650, 1.15, roof=roofs[i])}</g>' for i, x in enumerate(GROUND_HOUSES))
    road = "M-100 722 C400 700 900 740 1300 714 S1800 700 2020 716"
    rows = "".join(f'<path d="M{x0} {y0} L{x1} {y1}" stroke="#9CC45C" stroke-width="5" stroke-linecap="round"/>' for x0, y0, x1, y1 in (
        (76, 874, 304, 860), (70, 898, 312, 884), (66, 922, 320, 908), (340, 858, 568, 848), (346, 882, 580, 872), (352, 906, 594, 896),
        (602, 846, 800, 838), (614, 868, 818, 860), (626, 890, 838, 882)))
    return f'''<circle cx="1500" cy="170" r="150" fill="#FFF3D1" opacity=".7"/><circle cx="1500" cy="170" r="98" fill="#FFE09A"/>
{cloud(p + "-c1", 700, 150, 1.4)}{cloud(p + "-c2", 1130, 260, 1.0)}{cloud(p + "-c3", 1830, 320, .9, o=.85)}
<path d="M-100 500 C300 410 700 470 1000 430 S1600 380 2020 460 V1180 H-100Z" fill="#A5D6BC"/>
<g id="{p}-fac">{pumpjack(p + "-pj", 1640, 446, 1.0, "#4C9A93")}</g>
<g id="{p}-chan"><path d="M-60 612 C160 560 420 592 640 548 C760 524 840 480 900 436" fill="none" stroke="#7CC4EE" stroke-width="34" stroke-linecap="round"/>
  <path d="M-60 612 C160 560 420 592 640 548 C760 524 840 480 900 436" fill="none" stroke="#C9E8F8" stroke-width="6" stroke-dasharray="34 28" stroke-linecap="round"/></g>
<path d="M-100 640 C400 610 900 650 1300 624 S1800 612 2020 636 V1180 H-100Z" fill="#79C39B"/>
<path id="{p}-acc" d="M1612 452 C1570 520 1500 580 1476 690" fill="none" stroke="#EBDDBB" stroke-width="30" stroke-linecap="round"/>
{tree(1392, 646, 1.0)}{palm(1840, 644, 1.0)}{tree(1760, 650, .8, "#3FA57D", "#55B98F")}
{hs}
<g id="{p}-road"><path d="{road}" fill="none" stroke="#98A1AF" stroke-width="100"/><path d="{road}" fill="none" stroke="#B4BCC8" stroke-width="90"/>
  <path d="{road}" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-dasharray="44 38" opacity=".9"/></g>
<g id="{p}-bad"><ellipse cx="1108" cy="742" rx="34" ry="12" fill="#6B7280"/><ellipse cx="1108" cy="744" rx="23" ry="7" fill="#4B5563"/>
  <ellipse cx="1222" cy="704" rx="26" ry="9" fill="#6B7280"/><ellipse cx="1222" cy="706" rx="17" ry="5" fill="#4B5563"/>
  <path d="M1020 696 l26 14 l-12 16 l30 10 l-8 18 M1150 690 l14 20 l-20 12 l24 16 l-6 18 M1262 730 l22 -12 l14 18 l24 -8" fill="none" stroke="#4B5563" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>
<g id="{p}-fix" opacity="0"><path d="M1000 727 C1100 733 1200 724 1300 714" fill="none" stroke="#7D8696" stroke-width="88" stroke-linecap="round"/>
  <path d="M1000 727 C1100 733 1200 724 1300 714" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-dasharray="44 38"/></g>
<path d="M-100 800 C400 770 900 810 1300 784 S1800 770 2020 790 V1180 H-100Z" fill="#4FAE82"/>
<g id="{p}-field"><path d="M70 850 L300 836 L330 936 L56 950Z" fill="#CBE38F"/><path d="M334 834 L562 824 L606 922 L364 934Z" fill="#CBE38F"/><path d="M596 822 L792 814 L852 906 L640 920Z" fill="#CBE38F"/>{rows}</g>
<g id="{p}-plot" opacity="0"><path d="M596 822 L792 814 L852 906 L640 920Z" fill="#D8D2C4"/>{house(722, 892, .95, wall="#E5E7EB", roof="#64748B")}</g>
<g id="{p}-n1" opacity="0">{house(1500, 930, 1.25)}</g><g id="{p}-n2" opacity="0">{house(1720, 940, 1.25, roof="#C4673F")}</g>
<path d="M1100 880 q20 -24 40 0 M1290 930 q20 -24 40 0 M1840 880 q20 -24 40 0 M960 1010 q20 -24 40 0 M150 1010 q20 -24 40 0 M1600 1020 q20 -24 40 0" stroke="#7BCFA6" stroke-width="6" stroke-linecap="round" fill="none"/>
<path d="M-40 1080 C0 980 60 960 120 1080Z" fill="#2F8F6B"/><path d="M1790 1080 C1830 970 1890 970 1960 1080Z" fill="#2F8F6B"/>'''


# ---------- small props of the domain videos
def g_truck(c, win="#FFFFFF"):
    return (f'<rect x="-30" y="-16" width="36" height="26" rx="4" fill="{c}"/><path d="M8 -8 H20 L30 2 V10 H8Z" fill="{c}"/><rect x="12" y="-4" width="9" height="7" rx="1.5" fill="{win}"/>'
            f'<circle cx="-16" cy="14" r="7" fill="{c}" stroke="{win}" stroke-width="3"/><circle cx="18" cy="14" r="7" fill="{c}" stroke="{win}" stroke-width="3"/>')


def token(p, c=ORANGE, hidden=True):
    """A very small person without any detail (about 46 high, feet at (0, 0)): people moving on an island or a map."""
    op = ' opacity="0"' if hidden else ''
    return (f'<g id="{p}"{op}><ellipse cx="0" cy="2" rx="14" ry="4" fill="#000" opacity=".15"/><path d="M-13 0 q0 -27 13 -27 q13 0 13 27Z" fill="{c}"/>'
            f'<circle cx="0" cy="-35" r="11" fill="{c}"/><circle cx="0" cy="-35" r="11" fill="#FFFFFF" opacity=".3"/></g>')


def profile_copy(p, c=GREEN, hidden=True):
    """A small copy of a profile without words, around (0, 0), 84 x 104: what each reader of profile_card() holds."""
    op = ' opacity="0"' if hidden else ''
    return f'''<g id="{p}"{op}><rect x="-38" y="-46" width="84" height="104" rx="10" fill="#000" opacity=".14"/><rect x="-42" y="-52" width="84" height="104" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="4"/>
    <path d="M-40 -24 V-42 a8 8 0 0 1 8 -8 H32 a8 8 0 0 1 8 8 V-24Z" fill="{c}"/>
    <path d="M-28 -8 H26 M-28 8 H12 M-28 24 H22 M-28 40 H0" stroke="#94A3B8" stroke-width="6" stroke-linecap="round"/>
    <circle cx="24" cy="36" r="12" fill="{GREEN}"/><path d="M18 36 l5 5 l8 -9" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></g>'''


def beat(p, k, text, c=INK, hidden=True):
    """A numbered heading for the part of a domain video that says what the organization gets ("1 Information"):
    a white pill with its top-left corner at (0, 0). Place it where the strip of steps was: at(44, 36, 1, ...).
    k = 0 draws a check instead of a number."""
    w = 96 + len(text) * 21.5 + 30
    op = ' opacity="0"' if hidden else ''
    mark = (f'<text x="46" y="52" text-anchor="middle" font-size="34" font-weight="800" fill="#FFFFFF">{k}</text>' if k else
            f'<g transform="translate(46 40) scale(.62)">{g_check("#FFFFFF")}</g>')
    return f'''<g id="{p}"{op}><rect x="4" y="6" width="{w:.0f}" height="80" rx="40" fill="#000" opacity=".10"/><rect x="0" y="0" width="{w:.0f}" height="80" rx="40" fill="#FFFFFF" opacity=".96"/>
    <circle cx="46" cy="40" r="26" fill="{c}"/>{mark}<text x="88" y="53" font-size="36" font-weight="800" fill="{INK}">{text}</text></g>'''


def period(p, dots, c=RED, r=54):
    """A reporting period as a round calendar badge around (0, 0): dots = which period (1, 2, 3)."""
    return f'''<g id="{p}"><circle cx="0" cy="{r * .1:.0f}" r="{r}" fill="#000" opacity=".12"/><circle r="{r}" fill="#FFFFFF"/><g transform="scale({r / 34:.2f})">{cal(c, dots)}</g></g>'''
