"""Reel de rétrospective annuelle avec vœux : style « chaîne info » (reel_info.py), écran final de vœux.
Usage : python scripts/reel_annee.py plan.json sortie.mp4
plan.json : même format que reel_info.py, plus "voeux": ["Bonne année", "2027"] (écran final).
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reel_info
from reel_photo import W, H, NAVY, JAUNE, BLANC, F, pentagone, bloc_centre


def fin_voeux(lignes):
    def ecran():
        im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
        cx, cy = W / 2, 560
        d.polygon(pentagone(cx, cy, 170), fill=(70, 90, 125)); d.polygon(pentagone(cx, cy, 158), fill=NAVY)
        d.polygon(pentagone(cx, cy, 128), fill=BLANC); d.polygon(pentagone(cx, cy, 116), fill=NAVY)
        d.polygon(pentagone(cx, cy, 70), fill=JAUNE)
        d.text((W / 2, 900), lignes[0], font=F(96), fill=BLANC, anchor="mm")
        d.text((W / 2, 1060), lignes[1], font=F(190), fill=JAUNE, anchor="mm")
        d.text((W / 2, 1290), "L’Écho du Pentagone", font=F(58), fill=JAUNE, anchor="mm")
        bloc_centre(d, ["Merci de nous lire", "lechodupentagone.fr"], F(40), 1420, BLANC, 58)
        return im
    return ecran


if __name__ == "__main__":
    plan = json.loads(Path(sys.argv[1]).read_text())
    reel_info.ecran_fin = fin_voeux(plan.get("voeux", ["Bonne année", "2027"]))
    reel_info.D_FIN = 5.0
    reel_info.main(sys.argv[1], sys.argv[2])
