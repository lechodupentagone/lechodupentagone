"""Reel « chaîne info » de L'Écho du Pentagone : fond animé, bandeaux qui glissent,
étiquette rouge, bandeau défilant en bas. Même écran final et même musique que reel_photo.py.
Usage : python reel_info.py plan.json sortie.mp4
plan.json : {"theme": "culture" (facultatif : palette chaude pour culture/patrimoine/sorties), "etiquette": "POINT DE VUE" (ou "INFO"), "defilant": "...", "sujet": ["LIGNE 1", "LIGNE 2"], "style": "trash" (glitch, flashs, tampons),
             "plans": [{"kicker": "ANNULATION", "texte": "...", "photo": optionnel, "tampon": "MOT", "duree": 3.6}]}
"""
import json, math, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parent))
from reel_photo import W, H, FPS, NAVY, JAUNE, BLANC, F, couper, ecran_fin, MUSIQUE, FONDU

ROUGE = (214, 28, 44)
FONCE_A, FONCE_B = (5, 14, 34), (16, 44, 92)
D_PLAN, D_FIN = 3.6, 4.0


def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3


def degrade():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * k) for a, b in zip(FONCE_A, FONCE_B)))
    return im


FOND = degrade()
BULLES = False

# Palettes : « info » (défaut, bleu nuit / rouge) et « culture » (prune / corail / pêche, bulles de lumière).
THEMES = {
    "info": {"FONCE_A": FONCE_A, "FONCE_B": FONCE_B, "ROUGE": ROUGE, "NAVY": NAVY, "JAUNE": JAUNE,
             "BLANC_BANDEAU": BLANC, "BULLES": False},
    "culture": {"FONCE_A": (38, 10, 56), "FONCE_B": (176, 52, 92), "ROUGE": (255, 112, 84),
                "NAVY": (52, 16, 66), "JAUNE": (255, 204, 128), "BLANC_BANDEAU": (255, 247, 238), "BULLES": True},
}
BLANC_BANDEAU = BLANC


def appliquer_theme(nom):
    global FONCE_A, FONCE_B, ROUGE, NAVY, JAUNE, BLANC_BANDEAU, BULLES, FOND
    t = THEMES.get(nom) or THEMES["info"]     # toujours réappliqué : plusieurs Reels dans le même processus
    FONCE_A, FONCE_B, ROUGE, NAVY, JAUNE = t["FONCE_A"], t["FONCE_B"], t["ROUGE"], t["NAVY"], t["JAUNE"]
    BLANC_BANDEAU, BULLES = t["BLANC_BANDEAU"], t["BULLES"]
    FOND = degrade()


def bulles(cal, t):
    """Halos de lumière chauds qui montent lentement (thème culture)."""
    d = ImageDraw.Draw(cal)
    for i in range(14):
        r = 40 + (i * 37) % 110
        x = (i * 263 + 60 * math.sin(t * 0.7 + i)) % (W + 2 * r) - r
        y = H - ((t * (28 + i * 6) + i * 211) % (H + 2 * r)) + r
        a = 40 + (i * 7) % 35
        col = (255, 190, 140, a) if i % 2 else (255, 120, 150, a)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def fond_anime(t, photo):
    if photo is not None:
        z = 1 + 0.06 * t
        rw, rh = photo.width / z, photo.height / z
        x0, y0 = (photo.width - rw) / 2, (photo.height - rh) / 2
        im = photo.crop((round(x0), round(y0), round(x0 + rw), round(y0 + rh))).resize((W, H), Image.BILINEAR)
        im = Image.blend(im, FOND, 0.45)
    else:
        im = FOND.copy()
    # bandes diagonales lumineuses qui défilent
    cal = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cal)
    if BULLES:
        bulles(cal, t); cal = cal.filter(ImageFilter.GaussianBlur(18))
    else:
        dec = (t * 220) % 360
        for x in range(-H, W + H, 360):
            x1 = x + dec
            d.polygon([(x1, 0), (x1 + 120, 0), (x1 + 120 - H * 0.45, H), (x1 - H * 0.45, H)], fill=(255, 255, 255, 14))
    im = im.convert("RGBA"); im.alpha_composite(cal)
    return im


def charger_photo(chemin):
    if not chemin: return None
    im = Image.open(chemin).convert("RGB")
    s = max(W * 1.08 / im.width, H * 1.08 / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return im.filter(ImageFilter.GaussianBlur(2))


def entete(d, etiquette):
    fb = F(34); badge = "L’ÉCHO DU PENTAGONE"; lb = d.textlength(badge, font=fb)
    d.rounded_rectangle([40, 130, 40 + lb + 52, 206], radius=14, fill=NAVY)
    d.text((66, 168), badge, font=fb, fill=JAUNE, anchor="lm")
    if etiquette:
        fe = F(34); le = d.textlength(etiquette, font=fe)
        d.rectangle([W - 40 - le - 48, 130, W - 40, 206], fill=ROUGE)
        d.text((W - 40 - 24, 168), etiquette, font=fe, fill=BLANC, anchor="rm")


def sujet(d, lignes, t):
    """Grand titre du sujet en haut, apparaît en fondu au début."""
    y = 560
    for i, l in enumerate(lignes):
        f = F(96 if i == 0 else 84)
        couleur = BLANC if i == 0 else JAUNE
        d.text((W / 2, y), l, font=f, fill=couleur, anchor="mm"); y += 116


def defilant(im, t, texte):
    d = ImageDraw.Draw(im); y0, h = H - 250, 86
    d.rectangle([0, y0, W, y0 + h], fill=BLANC_BANDEAU)
    f = F(36); motif = texte + "   •   "; lm = d.textlength(motif, font=f)
    x = 330 - (t * 170) % lm
    while x < W:
        d.text((x, y0 + h / 2), motif, font=f, fill=NAVY, anchor="lm"); x += lm
    d.rectangle([0, y0, 310, y0 + h], fill=ROUGE)
    d.text((155, y0 + h / 2), "LA ROCHE-SUR-YON", font=F(26), fill=BLANC, anchor="mm")


def bandeaux(im, t_local, kicker, texte):
    d = ImageDraw.Draw(im)
    f = F(64); lignes = couper(d, texte, f, W - 200); pas = 84
    h = pas * len(lignes) + 70; y_bas = H - 320; y_haut = y_bas - h
    # bandeau principal blanc, glisse depuis la gauche
    dx = -W * (1 - ease(t_local / 0.35))
    d.rectangle([40 + dx, y_haut, W - 40 + dx, y_bas], fill=BLANC_BANDEAU)
    d.rectangle([40 + dx, y_haut, 56 + dx, y_bas], fill=ROUGE)
    y = y_haut + 35
    for l in lignes:
        d.text((90 + dx, y + pas / 2), l, font=f, fill=NAVY, anchor="lm"); y += pas
    # kicker rouge, arrive juste après
    if kicker:
        fk = F(44); lk = d.textlength(kicker, font=fk)
        dk = -W * (1 - ease((t_local - 0.15) / 0.3))
        d.rectangle([40 + dk, y_haut - 92, 40 + lk + 60 + dk, y_haut], fill=ROUGE)
        d.text((70 + dk, y_haut - 46), kicker, font=fk, fill=BLANC, anchor="lm")


def glitch(im, force, graine):
    """Effet « trash » : décalage des couches RVB et tranches horizontales décalées."""
    import random
    rnd = random.Random(graine)
    r, g, b = im.split()
    dx = round(28 * force)
    r = r.transform(r.size, Image.AFFINE, (1, 0, dx, 0, 1, 0))
    b = b.transform(b.size, Image.AFFINE, (1, 0, -dx, 0, 1, 0))
    im = Image.merge("RGB", (r, g, b))
    for _ in range(round(10 * force)):
        y = rnd.randrange(0, H - 60); h = rnd.randrange(12, 70); dec = rnd.randrange(-90, 90)
        tranche = im.crop((0, y, W, y + h)); im.paste(tranche, (dec, y))
    return im


def tampon(im, texte, tl):
    """Gros mot rouge incliné qui « claque » à l'écran."""
    if not texte or tl < 0.5: return im
    k = ease((tl - 0.5) / 0.18)
    base = 190
    while ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(texte, font=F(base)) > W - 220: base -= 6
    taille = round(base * (1.6 - 0.6 * k))
    f = F(taille); cal = Image.new("RGBA", (W, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(cal)
    lt = d.textlength(texte, font=f)
    d.rectangle([W / 2 - lt / 2 - 30, 300 - taille * 0.62, W / 2 + lt / 2 + 30, 300 + taille * 0.62], outline=ROUGE + (255,), width=12)
    d.text((W / 2, 300), texte, font=f, fill=ROUGE + (255,), anchor="mm")
    cal = cal.rotate(-8, resample=Image.BICUBIC)
    im = im.convert("RGBA"); im.alpha_composite(cal, (0, 690)); return im.convert("RGB")


def main(plan_f, sortie):
    plan = json.loads(Path(plan_f).read_text())
    appliquer_theme(plan.get("theme"))
    tmp = Path(tempfile.mkdtemp()); n = 0; precedent = None
    photos = [charger_photo(p.get("photo")) for p in plan["plans"]]
    t_global = 0.0
    for i, p in enumerate(plan["plans"]):
        nb = round(p.get("duree", D_PLAN) * FPS)
        for k in range(nb):
            tl = k / FPS
            im = fond_anime(t_global + tl, photos[i])
            d = ImageDraw.Draw(im); entete(d, plan.get("etiquette", ""))
            if plan.get("sujet"): sujet(d, plan["sujet"], t_global + tl)
            bandeaux(im, tl, p.get("kicker", ""), p["texte"])
            defilant(im, t_global + tl, plan["defilant"])
            im = im.convert("RGB")
            if plan.get("style") == "trash":
                im = tampon(im, p.get("tampon", ""), tl)
                if tl < 0.22: im = glitch(im, 1 - tl / 0.22, n)
                elif k % 37 == 11: im = glitch(im, 0.35, n)      # petits sursauts
                if k < 2: im = Image.blend(im, Image.new("RGB", (W, H), ROUGE), 0.55 - 0.25 * k)  # flash rouge
                if 0.5 <= tl < 0.62 and p.get("tampon"):          # secousse à l'impact
                    im = im.transform(im.size, Image.AFFINE, (1, 0, 14 * (-1) ** k, 0, 1, 9 * (-1) ** (k + 1)))
            im.save(tmp / f"{n:05d}.jpg", quality=90); n += 1
            dernier = im
        t_global += nb / FPS
    fin = ecran_fin()
    for k in range(round(D_FIN * FPS)):
        im = Image.blend(dernier, fin, (k + 1) / (FONDU * FPS + 1)) if k < FONDU * FPS else fin
        im.save(tmp / f"{n:05d}.jpg", quality=90); n += 1
    duree = n / FPS
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "%05d.jpg"),
                    "-stream_loop", "-1", "-i", str(MUSIQUE), "-t", f"{duree:.2f}",
                    "-af", f"afade=t=out:st={max(duree - 1.5, 0):.2f}:d=1.5",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", sortie], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
