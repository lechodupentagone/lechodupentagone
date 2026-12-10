"""Reel pédagogique : forfait communal des maternelles privées (2026-2027).
python scripts/reel_forfait.py sortie.mp4
"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from reel_photo import W, H, FPS, NAVY, JAUNE, BLANC, F, ecran_fin, MUSIQUE, FONDU
from reel_info import FOND, entete, bandeaux, defilant, ROUGE, ease, tampon, glitch

CARTE = (18, 40, 76); DOUX = (170, 184, 205)
ELEM = (654, 675); MAT = (1384, 1353); MAT_INFL = round(1384 * 675 / 654)  # 1 428
ECART = MAT_INFL - MAT[1]                                                  # 75
ECOLES = [("Notre-Dame", 111), ("Jeanne-d’Arc", 107), ("Saint-André", 91),
          ("Sainte-Famille", 87), ("Charles-de-Foucauld", 69), ("Sainte-Thérèse", 59)]
TOTAL = sum(n for _, n in ECOLES) * ECART
DEFIL = ("Forfaits votés le 8 décembre 2026 • Élémentaire 654 € → 675 € • Maternelle 1 384 € → 1 353 € "
         "• Effectifs rentrée 2025, ministère de l’Éducation nationale • Montants maximaux")


def fr(x): return f"{round(x):,}".replace(",", "\u00a0")


def fleche(d, x, y_haut, y_bas, couleur, monte, p):
    """Flèche qui se dessine progressivement (p de 0 à 1)."""
    if p <= 0: return
    long = (y_bas - y_haut) * p
    if monte:
        y1 = y_bas - long
        if y_bas > y1 + 40: d.rectangle([x - 16, y1 + 40, x + 16, y_bas], fill=couleur)
        d.polygon([(x - 44, y1 + 48), (x + 44, y1 + 48), (x, y1)], fill=couleur)
    else:
        y1 = y_haut + long
        if y1 - 40 > y_haut: d.rectangle([x - 16, y_haut, x + 16, y1 - 40], fill=couleur)
        d.polygon([(x - 44, y1 - 48), (x + 44, y1 - 48), (x, y1)], fill=couleur)


def cartes(d, e, m, m_couleur, fl_e, fl_m, fantome=None):
    y0, y1 = 520, 1230
    for cx, titre, an, val, coul, fl, monte in [
            (285, "ÉLÉMENTAIRE", ELEM[0], e, JAUNE if e > ELEM[0] else BLANC, fl_e, True),
            (795, "MATERNELLE", MAT[0], m, m_couleur, fl_m, False)]:
        d.rounded_rectangle([cx - 235, y0, cx + 235, y1], radius=26, fill=CARTE)
        d.text((cx, y0 + 60), titre, font=F(44), fill=BLANC, anchor="mm")
        d.text((cx, y0 + 130), f"2025 : {fr(an)} €", font=F(36, False), fill=DOUX, anchor="mm")
        fleche(d, cx, y0 + 180, y0 + 410, coul, monte, fl)
        d.text((cx, y0 + 500), f"{fr(val)} €", font=F(84), fill=coul, anchor="mm")
        diff = val - an
        if abs(diff) >= 1:
            sig = f"+{diff / an * 100:.1f} %".replace(".", ",") if diff > 0 else f"−{fr(-diff)} €"
            d.text((cx, y0 + 588), sig, font=F(50), fill=coul, anchor="mm")
    if fantome is not None:
        d.text((795, y0 + 662), f"aurait dû : {fr(fantome)} €", font=F(34), fill=JAUNE, anchor="mm")


def grille(d, p):
    y0 = 520; cw, ch = (W - 100 - 30) / 2, 200
    for k, (nom, n) in enumerate(ECOLES):
        x = 50 + (k % 2) * (cw + 30); y = y0 + (k // 2) * (ch + 18)
        q = ease((p * 11 - k) / 1.2)          # les cartes s'allument l'une après l'autre
        if q <= 0: continue
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=20, fill=CARTE)
        d.rectangle([x, y + 22, x + 10, y + ch - 22], fill=ROUGE)
        d.text((x + 36, y + 48), nom, font=F(36), fill=BLANC, anchor="lm")
        d.text((x + 36, y + 114), f"−{fr(n * ECART * q)} €", font=F(66), fill=ROUGE, anchor="lm")
        d.text((x + 36, y + 172), f"{n} enfants × {ECART} €", font=F(26, False), fill=DOUX, anchor="lm")


def total(d, p):
    d.text((W / 2, 640), "Pour les 6 écoles privées", font=F(48), fill=BLANC, anchor="mm")
    d.text((W / 2, 720), "jusqu’à", font=F(50), fill=BLANC, anchor="mm")
    d.text((W / 2, 880), f"−{fr(TOTAL * ease(p))} €", font=F(150), fill=ROUGE, anchor="mm")
    d.text((W / 2, 1030), "chaque année", font=F(60), fill=BLANC, anchor="mm")
    d.text((W / 2, 1140), f"{sum(n for _, n in ECOLES)} enfants × {ECART} € d’écart", font=F(36, False), fill=DOUX, anchor="mm")


def main(sortie):
    tmp = Path(tempfile.mkdtemp()); n = 0; dernier = None
    # Accroche
    for k in range(round(3.4 * FPS)):
        tl = k / FPS
        im = Image.new("RGB", (W, H), (120, 8, 16) if (k // 4) % 2 == 0 and tl < 0.8 else (25, 4, 10))
        d = ImageDraw.Draw(im)
        for x in range(-H, W + H, 160):
            x1 = x + (tl * 300) % 160
            d.polygon([(x1, 0), (x1 + 60, 0), (x1 + 60 - 400, 140), (x1 - 400, 140)], fill=(200, 20, 30))
            d.polygon([(x1, H - 140), (x1 + 60, H - 140), (x1 + 60 - 400, H), (x1 - 400, H)], fill=(200, 20, 30))
        d.text((W / 2, 470), "ÉCOLES PRIVÉES", font=F(70), fill=JAUNE, anchor="mm")
        d.text((W / 2, 570), "MATERNELLES", font=F(68), fill=BLANC, anchor="mm")
        z = ease(tl / 0.35); taille = round(300 * (2.0 - 1.0 * z))
        d.text((W / 2 + (12 * (-1) ** k if tl < 0.7 else 0), 880), "−31 €", font=F(taille), fill=BLANC,
               anchor="mm", stroke_width=10, stroke_fill=ROUGE)
        if tl > 1.0: d.text((W / 2, 1150), "PAR ENFANT", font=F(72), fill=JAUNE, anchor="mm")
        if tl > 1.6: d.text((W / 2, 1290), "On vous explique.", font=F(52), fill=BLANC, anchor="mm")
        if tl < 0.3 or k % 23 == 7: im = glitch(im, 0.8 if tl < 0.3 else 0.4, n)
        im.save(tmp / f"{n:05d}.jpg", quality=90); n += 1
    # Étapes : (durée, kicker, texte, tampon, fonction de dessin(d, p))
    etapes = [
        (4.4, "LE PRINCIPE", "La Ville verse un forfait par élève aux écoles privées",
         "", lambda d, p: cartes(d, ELEM[0], MAT[0], BLANC, 0, 0)),
        (4.4, "ÉLÉMENTAIRE", "Il suit l’inflation : +3,2\u00a0%",
         "", lambda d, p: cartes(d, ELEM[0] + (ELEM[1] - ELEM[0]) * ease((p - .15) / .5), MAT[0], BLANC, ease(p / .5), 0)),
        (4.4, "LOGIQUEMENT", f"La maternelle aurait dû passer à {fr(MAT_INFL)}\u00a0€",
         "", lambda d, p: cartes(d, ELEM[1], MAT[0] + (MAT_INFL - MAT[0]) * ease((p - .15) / .5), JAUNE, 1, 0)),
        (4.8, "LA DÉCISION", f"La Ville l’a baissée à {fr(MAT[1])}\u00a0€",
         "", lambda d, p: cartes(d, ELEM[1], MAT_INFL + (MAT[1] - MAT_INFL) * ease((p - .1) / .4), ROUGE,
                                       1, ease((p - .1) / .4), fantome=MAT_INFL if p > .5 else None)),
        (9.0, "ÉCOLE PAR ÉCOLE", f"{ECART}\u00a0€ de moins par enfant",
         "", lambda d, p: grille(d, p)),
        (4.6, "AU TOTAL", "Il aurait dû augmenter. Il baisse.",
         "", lambda d, p: total(d, p / .6)),
    ]
    t_glob = 0.0
    for duree, kicker, texte, tp, dessin in etapes:
        nb = round(duree * FPS)
        for k in range(nb):
            tl = k / FPS; p = k / nb
            im = FOND.copy().convert("RGBA"); d = ImageDraw.Draw(im)
            entete(d, "POINT DE VUE")
            d.text((W / 2, 330), "FORFAIT COMMUNAL", font=F(80), fill=BLANC, anchor="mm")
            d.text((W / 2, 425), "DES ÉCOLES PRIVÉES", font=F(56), fill=JAUNE, anchor="mm")
            dessin(d, p)
            im = im.convert("RGB")
            bandeaux(im, tl, kicker, texte)
            defilant(im, t_glob + tl, DEFIL)
            im = tampon(im, tp, tl)
            if kicker == "LA DÉCISION" and 0.45 < tl < 0.65: im = glitch(im, 0.5, n)
            im.save(tmp / f"{n:05d}.jpg", quality=90); n += 1; dernier = im
        t_glob += duree
    fin = ecran_fin()
    for k in range(round(4.0 * FPS)):
        im = Image.blend(dernier, fin, (k + 1) / (FONDU * FPS + 1)) if k < FONDU * FPS else fin
        im.save(tmp / f"{n:05d}.jpg", quality=90); n += 1
    duree = n / FPS
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "%05d.jpg"),
                    "-stream_loop", "-1", "-i", str(MUSIQUE), "-t", f"{duree:.2f}",
                    "-af", f"afade=t=out:st={max(duree - 1.5, 0):.2f}:d=1.5",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", sortie], check=True)


if __name__ == "__main__":
    main(sys.argv[1])
