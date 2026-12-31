"""Couleurs et polices partagées (les polices sont celles des slides)."""

import flet as ft

BG = "#2B2830"
SURFACE = "#3A3640"
LINE = "#6B6473"
TEXT = "#F4EEE2"
MUTED = "#B9B1BE"
GOLD = "#F1C232"
PARCHMENT = "#F7F2E6"
INK = "#2A2118"

TITLE = "Cinzel"
GOTHIC = "UnifrakturMaguntia"
BODY = "MedievalSharp"

FONTS = {
    TITLE: "fonts/Cinzel.ttf",
    GOTHIC: "fonts/UnifrakturMaguntia-Book.ttf",
    BODY: "fonts/MedievalSharp.ttf",
}

MOVE = ft.Animation(260, ft.AnimationCurve.EASE_OUT)
