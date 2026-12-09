"""Avis de taxe foncière FICTIF (exemple pédagogique) et Reel animé 2026 → 2027.

  python scripts/avis_tf.py image  sortie.png   [--base 3800]
  python scripts/avis_tf.py video  sortie.mp4   [--base 3800] [--reval 2.9] [--points 2.9]

Le calcul reproduit celui de l'administration : cotisation = base × taux (arrondi à l'euro),
frais de gestion = 3 % des parts commune + intercommunalité et 9 % des taxes spéciales.
Vérifié sur un avis réel 2026 de La Roche-sur-Yon (résultat identique à l'euro près).
"""
import argparse, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from reel_photo import W, H, FPS, NAVY, JAUNE, BLANC, F, ecran_fin, MUSIQUE, FONDU
from reel_info import FOND, entete, bandeaux, defilant, ROUGE, ease, tampon, glitch

VERT = (30, 74, 62); GRIS = (90, 90, 90); NOIR = (20, 20, 20)
SURLIGNE = (255, 236, 150)
TAUX_2026 = {"c": 45.69, "i": 5.00, "s": 0.387}


def calc(base, tc, ti, ts):
    c = round(base * tc / 100); i = round(base * ti / 100); s = round(base * ts / 100)
    f = round((c + i) * 0.03 + s * 0.09)
    return dict(base=base, tc=tc, ti=ti, ts=ts, c=c, i=i, s=s, tot=c + i + s, frais=f, montant=c + i + s + f)


def fr(x, dec=0):
    s = f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")
    return s


def avis(v, annee, surligne=(), larg=1000):
    """Dessine l'avis (version lisible sur téléphone). v : valeurs (éventuellement interpolées)."""
    h = 800; im = Image.new("RGB", (larg, h), BLANC); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, larg, 70], fill=VERT)
    d.text((larg / 2, 35), f"TAXES FONCIÈRES {annee}", font=F(36), fill=BLANC, anchor="mm")
    d.text((larg / 2, 100), "EXEMPLE FICTIF · propriété bâtie · La Roche-sur-Yon", font=F(24, False), fill=GRIS, anchor="mm")
    cols = [("", 190), ("Commune", 215), ("Intercom-\nmunalité", 195), ("Taxes\nspéciales", 200), ("Total", 200)]
    x = 0; xs = []
    for _, w in cols: xs.append((x, x + w)); x += w
    y0 = 135
    d.rectangle([0, y0, larg, y0 + 80], fill=VERT)
    for (t, _), (a, b) in zip(cols, xs):
        if t: d.multiline_text(((a + b) / 2, y0 + 40), t, font=F(24), fill=BLANC, anchor="mm", align="center", spacing=2)
    lignes = [("Taux", [fr(v["tc"], 2) + " %", fr(v["ti"], 2) + " %", fr(v["ts"], 3) + " %", ""], ("tc", "ti", "ts", None)),
              ("Base", [fr(v["base"])] * 3 + [""], ("base", "base", "base", None)),
              ("Cotisation", [fr(v["c"]), fr(v["i"]), fr(v["s"]), fr(v["tot"])], ("c", "i", "s", "tot"))]
    y = y0 + 80
    for nom, vals, cles in lignes:
        d.rectangle([0, y, larg, y + 100], outline=VERT, width=2)
        d.text((20, y + 50), nom, font=F(29), fill=NOIR, anchor="lm")
        for (a, b), val, k in zip(xs[1:], vals, cles):
            if k in surligne: d.rectangle([a + 6, y + 8, b - 6, y + 92], fill=SURLIGNE)
            d.text((b - 18, y + 50), val, font=F(36), fill=NOIR, anchor="rm")
        y += 100
    for a, b in xs[1:]: d.line([(a, y0 + 80), (a, y)], fill=VERT, width=2)
    y += 40
    for nom, k, gros in [("Frais de gestion de la fiscalité locale", "frais", False), ("Montant de votre impôt", "montant", True)]:
        hh = 110 if gros else 90
        d.rectangle([0, y, larg, y + hh], outline=VERT, width=3 if gros else 2)
        if k in surligne: d.rectangle([larg - 260, y + 8, larg - 8, y + hh - 8], fill=SURLIGNE)
        d.text((24, y + hh / 2), nom, font=F(40 if gros else 28), fill=NOIR, anchor="lm")
        d.text((larg - 24, y + hh / 2), fr(v[k]) + " €", font=F(48 if gros else 32), fill=NOIR, anchor="rm")
        y += hh + 20
    d.rectangle([0, 0, larg - 1, h - 1], outline=VERT, width=3)
    return im


def melange(a, b, t, cles):
    v = dict(a)
    for k in cles:
        v[k] = a[k] + (b[k] - a[k]) * t
        if k not in ("tc", "ti", "ts"): v[k] = round(v[k])
    return v


def video(sortie, base, reval, points):
    v26 = calc(base, *TAUX_2026.values())
    b27 = round(base * (1 + reval / 100))
    v27 = calc(b27, TAUX_2026["c"] + points, TAUX_2026["i"] + points, TAUX_2026["s"])
    hausse = v27["montant"] - v26["montant"]; pct = hausse / v26["montant"] * 100
    etapes = [  # (durée, clés qui changent, année affichée, kicker, texte, tampon)
        (4.2, (), "2026", "EXEMPLE 2026", f"Base {fr(base)} : {fr(v26['montant'])} € à payer", ""),
        (4.6, ("base",), "2027 · simulation", "ÉTAPE 1", f"La base augmente de {fr(reval, 1)} %", ""),
        (4.6, ("tc", "c"), "2027 · simulation", "ÉTAPE 2", f"Commune : +{fr(points, 1)} points", ""),
        (4.6, ("ti", "i"), "2027 · simulation", "ÉTAPE 3", f"Agglo : +{fr(points, 1)} points (vote la semaine prochaine)", ""),
        (4.6, ("s", "tot", "frais", "montant"), "2027 · simulation", "RÉSULTAT", f"{fr(v26['montant'])} € → {fr(v27['montant'])} €", ""),
        (4.6, (), "2027 · simulation", "SOIT", f"+{fr(hausse)} € par an, +{fr(pct, 1)} %", f"+{fr(hausse)} €"),
    ]
    tmp = Path(tempfile.mkdtemp()); n = 0; cour = dict(v26); t_glob = 0.0; dernier = None
    # Accroche choc : le pourcentage claque à l'écran
    gros = f"+{fr(pct, 1)} %"
    for k in range(round(3.4 * FPS)):
        tl = k / FPS
        im = Image.new("RGB", (W, H), (120, 8, 16) if (k // 4) % 2 == 0 and tl < 0.8 else (25, 4, 10))
        d = ImageDraw.Draw(im)
        for x in range(-H, W + H, 160):     # bandes d'alerte
            x1 = x + (tl * 300) % 160
            d.polygon([(x1, 0), (x1 + 60, 0), (x1 + 60 - 400, 140), (x1 - 400, 140)], fill=(200, 20, 30))
            d.polygon([(x1, H - 140), (x1 + 60, H - 140), (x1 + 60 - 400, H), (x1 - 400, H)], fill=(200, 20, 30))
        d.text((W / 2, 470), "ALERTE", font=F(70), fill=JAUNE, anchor="mm")
        d.text((W / 2, 570), "TAXE FONCIÈRE 2027", font=F(68), fill=BLANC, anchor="mm")
        z = ease(tl / 0.35); taille = round(250 * (2.2 - 1.2 * z))
        f = F(taille)
        while d.textlength(gros, font=f) > W - 60: taille -= 8; f = F(taille)
        d.text((W / 2 + (12 * (-1) ** k if tl < 0.7 else 0), 900), gros, font=f, fill=BLANC, anchor="mm",
               stroke_width=10, stroke_fill=ROUGE)
        if tl > 1.0:
            d.text((W / 2, 1180), "À LA ROCHE-SUR-YON ?", font=F(72), fill=JAUNE, anchor="mm")
        if tl > 1.6:
            d.text((W / 2, 1320), "On a fait le calcul.", font=F(52), fill=BLANC, anchor="mm")
            d.text((W / 2, 1400), "(simulation)", font=F(34, False), fill=(230, 200, 200), anchor="mm")
        if tl < 0.3 or k % 23 == 7: im = glitch(im, 0.8 if tl < 0.3 else 0.4, n)
        im.save(tmp / f"{n:05d}.jpg", quality=90); n += 1
    for duree, cles, annee, kicker, texte, tp in etapes:
        depart = dict(cour); cible = melange(depart, v27, 1, cles)
        nb = round(duree * FPS)
        for k in range(nb):
            tl = k / FPS
            t = ease((tl - 0.6) / 1.6) if cles else 1
            v = melange(depart, cible, t, cles)
            im = FOND.copy().convert("RGBA"); d = ImageDraw.Draw(im)
            entete(d, "SIMULATION")
            d.text((W / 2, 330), "TAXE FONCIÈRE", font=F(84), fill=BLANC, anchor="mm")
            d.text((W / 2, 430), "CE QUI VOUS ATTEND EN 2027", font=F(56), fill=JAUNE, anchor="mm")
            pan = avis(v, annee, surligne=cles if 0.4 < tl < duree - 0.2 else ())
            pan = pan.resize((round(pan.width * 0.98), round(pan.height * 0.98)))
            im.paste(pan, ((W - pan.width) // 2, 520))
            im = im.convert("RGB")
            bandeaux(im, tl, kicker, texte)
            defilant(im, t_glob + tl, "Exemple fictif • Base revalorisée de " + fr(reval, 1) + " % • Taux de la commune et de l’Agglo : +" + fr(points, 1) + " points • Calcul identique à celui de l’avis officiel")
            im = tampon(im, tp, tl)
            im.save(tmp / f"{n:05d}.jpg", quality=90); n += 1; dernier = im
        cour = cible; t_glob += duree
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
    print(v26, v27, hausse, round(pct, 1))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["image", "video"]); p.add_argument("sortie")
    p.add_argument("--base", type=int, default=3800)
    p.add_argument("--reval", type=float, default=2.9); p.add_argument("--points", type=float, default=2.9)
    a = p.parse_args()
    if a.mode == "image":
        avis(calc(a.base, *TAUX_2026.values()), "2026").save(a.sortie); print(calc(a.base, *TAUX_2026.values()))
    else:
        video(a.sortie, a.base, a.reval, a.points)
