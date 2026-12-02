"""Miniatures WebP des visuels et des affiches de vidéos, pour le site.

Lancé par le workflow « Publication » juste avant la construction Jekyll :
  site/assets/visuels/x.jpg  -> site/assets/miniatures/visuels/x.webp
  site/assets/videos/x.jpg   -> site/assets/miniatures/videos/x.webp
Les miniatures ne sont pas versionnées (voir .gitignore) : elles sont
recréées à chaque déploiement. Les originaux restent utilisés pour les
aperçus de partage (og:image) et les réseaux sociaux.

Usage : python scripts/miniatures.py [largeur]   (720 px par défaut)
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

RACINE = Path(__file__).resolve().parent.parent / "site" / "assets"
SOURCES = ["visuels", "videos"]
EXTENSIONS = {".jpg", ".jpeg", ".png"}


def main(largeur: int = 720) -> None:
    n = 0
    for dossier in SOURCES:
        sortie = RACINE / "miniatures" / dossier
        sortie.mkdir(parents=True, exist_ok=True)
        for src in sorted((RACINE / dossier).iterdir()):
            if src.suffix.lower() not in EXTENSIONS:
                continue
            cible = sortie / (src.stem + ".webp")
            if cible.exists() and cible.stat().st_mtime >= src.stat().st_mtime:
                continue
            with Image.open(src) as im:
                im = ImageOps.exif_transpose(im)
                if im.width > largeur:
                    im = im.resize((largeur, round(im.height * largeur / im.width)), Image.LANCZOS)
                if im.mode not in ("RGB", "RGBA"):
                    im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
                im.save(cible, "WEBP", quality=80, method=6)
            n += 1
    print(f"{n} miniature(s) générée(s) dans {RACINE / 'miniatures'}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 720)
