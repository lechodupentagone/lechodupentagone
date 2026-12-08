"""Reel « photos + bandeaux » de L'Écho du Pentagone (style des vidéos de référence).
Usage : python reel_photo.py plan.json sortie.mp4
plan.json : {"titre": "...", "surtitre": "...", "plans": [{"photo": chemin, "texte": "...", "credit": "..."}]}
Le crédit des photos n’est pas affiché dans la vidéo : il va en bas de l’article.
Musique : assets/audio/musique-reels.m4a (celle des Reels de l’éditeur).
"""
import json, subprocess, sys, tempfile, math
from pathlib import Path
MUSIQUE = Path(__file__).resolve().parent.parent / "assets" / "audio" / "musique-reels.m4a"
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
NAVY, JAUNE, BLANC = (9, 27, 55), (245, 190, 60), (255, 255, 255)
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F = lambda t, b=True: ImageFont.truetype(BOLD if b else REG, t)
D_TITRE, D_PLAN, D_FIN, FONDU = 3.0, 4.2, 4.0, 0.4


def couper(d, texte, f, larg):
    lignes = []
    for para in texte.split("\n"):
        l = ""
        for m in para.split(" "):
            essai = (l + " " + m).strip()
            if d.textlength(essai, font=f) <= larg: l = essai
            else: lignes.append(l); l = m
        lignes.append(l)
    return lignes


def bloc_centre(d, lignes, f, cy, couleur, pas):
    y = cy - pas * len(lignes) / 2
    for l in lignes:
        d.text((W / 2, y + pas / 2), l, font=f, fill=couleur, anchor="mm"); y += pas


def ecran_titre(surtitre, titre):
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.text((W / 2, 640), surtitre.upper(), font=F(34), fill=JAUNE, anchor="mm")
    f = F(66); bloc_centre(d, couper(d, titre, f, W - 160), f, 820, JAUNE, 86)
    return im


def pentagone(cx, cy, r):
    return [(cx + r * math.cos(math.radians(-90 + 72 * k)), cy + r * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]


def ecran_fin():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    cx, cy = W / 2, 780
    d.polygon(pentagone(cx, cy, 200), fill=(70, 90, 125)); d.polygon(pentagone(cx, cy, 186), fill=NAVY)
    d.polygon(pentagone(cx, cy, 150), fill=BLANC); d.polygon(pentagone(cx, cy, 136), fill=NAVY)
    d.polygon(pentagone(cx, cy, 82), fill=JAUNE)
    d.text((W / 2, 1100), "L’Écho du Pentagone", font=F(62), fill=JAUNE, anchor="mm")
    f = F(40); bloc_centre(d, ["L’article est à lire gratuitement", "sur lechodupentagone.fr"], f, 1260, JAUNE, 58)
    return im


def calque(texte, credit):
    """Badge, bandeau de texte et crédit photo sur fond transparent."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fb = F(36); badge = "L’ÉCHO DU PENTAGONE"
    lb = d.textlength(badge, font=fb)
    d.rounded_rectangle([40, 130, 40 + lb + 56, 210], radius=18, fill=NAVY + (255,))
    d.text((40 + 28, 170), badge, font=fb, fill=JAUNE, anchor="lm")
    f = F(62); lignes = couper(d, texte, f, W - 230); pas = 82
    h = pas * len(lignes) + 110; cy = 1300
    d.rounded_rectangle([40, cy - h / 2, W - 40, cy + h / 2], radius=26, fill=NAVY + (255,))
    bloc_centre(d, lignes, f, cy, JAUNE, pas)
    return im


def fond(photo):
    if not photo:   # plan sans photo : fond marine
        return Image.new("RGB", (round(W * 1.12), round(H * 1.12)), NAVY)
    im = Image.open(photo).convert("RGB")
    s = max(W * 1.12 / im.width, H * 1.12 / im.height)   # marge pour le zoom lent
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def main(plan_f, sortie):
    plan = json.loads(Path(plan_f).read_text())
    tmp = Path(tempfile.mkdtemp()); n = 0
    segments = [("fixe", ecran_titre(plan["surtitre"], plan["titre"]), D_TITRE)]
    for p in plan["plans"]:
        segments.append(("photo", (fond(p.get("photo")), calque(p["texte"], p.get("credit", ""))), p.get("duree", D_PLAN)))
    segments.append(("fixe", ecran_fin(), D_FIN))
    precedent = None
    for i, (genre, contenu, duree) in enumerate(segments):
        nb = round(duree * FPS)
        for k in range(nb):
            if genre == "fixe": img = contenu
            else:
                bg, cal = contenu; z = 1 + 0.10 * k / nb   # zoom de 1,00 à 1,10
                # recadrage centré, de plus en plus serré
                rw, rh = bg.width / z / 1.0, bg.height / z / 1.0
                ratio = W / H
                if rw / rh > ratio: rw = rh * ratio
                else: rh = rw / ratio
                x0, y0 = (bg.width - rw) / 2, (bg.height - rh) / 2
                img = bg.crop((round(x0), round(y0), round(x0 + rw), round(y0 + rh))).resize((W, H), Image.BILINEAR)
                img = img.convert("RGBA"); img.alpha_composite(cal); img = img.convert("RGB")
            if precedent is not None and k < FONDU * FPS:
                img = Image.blend(precedent, img, (k + 1) / (FONDU * FPS + 1))
            img.save(tmp / f"{n:05d}.jpg", quality=90); n += 1
            dernier = img
        precedent = dernier
    duree = n / FPS
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "%05d.jpg"),
                    "-stream_loop", "-1", "-i", str(MUSIQUE), "-t", f"{duree:.2f}",
                    "-af", f"afade=t=out:st={max(duree - 1.5, 0):.2f}:d=1.5",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", sortie], check=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
