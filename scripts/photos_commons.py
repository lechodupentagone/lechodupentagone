"""Photos libres de Wikimedia Commons pour les Reels : téléchargement (mis en cache) et crédit.
  python scripts/photos_commons.py "Hôtel Ville - La Roche-sur-Yon (FR85) - 2026-08-02 - 3.jpg"
Le crédit (auteur, licence) n'apparaît jamais dans la vidéo : il va en bas de l'article.
"""
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

RACINE = Path(__file__).resolve().parent.parent
CACHE = RACINE / "data" / "photos"
INDEX = "https://commons.wikimedia.org/w/index.php"

LICENCES = {"cc-by-sa-4.0": "CC BY-SA 4.0", "cc-by-sa-3.0": "CC BY-SA 3.0", "cc-by-4.0": "CC BY 4.0",
            "cc-by-3.0": "CC BY 3.0", "cc-zero": "CC0", "cc0": "CC0"}


def _curl(*args):
    return subprocess.run(["curl", "-sfL", *args], check=True, capture_output=True).stdout


def _licence(wikitexte):
    for cle, nom in LICENCES.items():
        if re.search(r"\{\{[^}]*\b" + re.escape(cle) + r"\b", wikitexte, re.I):
            return nom
    if re.search(r"\{\{\s*PD-", wikitexte):
        return "domaine public"
    raise ValueError("licence non reconnue : vérifier la page Commons à la main")


def _auteur(wikitexte):
    m = re.search(r"\|\s*author\s*=\s*(.+)", wikitexte)
    if not m:
        return "auteur inconnu"
    a = m.group(1).strip()
    a = re.sub(r"\[\[[^|\]]*\|([^\]]+)\]\]", r"\1", a)       # [[User:X|X]] → X
    a = re.sub(r"\[\[(?:User:)?([^\]]+)\]\]", r"\1", a)
    a = re.sub(r"\[https?://\S+ ([^\]]+)\]", r"\1", a)
    a = re.sub(r"\{\{\s*anonymous\s*\}\}", "auteur anonyme", a, flags=re.I)
    a = re.sub(r"\{\{[^}]*\}\}", "", a)
    return a.strip() or "auteur inconnu"


def photo(nom, largeur=1600):
    """Renvoie (chemin local, crédit) pour un fichier Commons (nom sans « File: »)."""
    nom = nom.removeprefix("File:").replace("_", " ")
    CACHE.mkdir(parents=True, exist_ok=True)
    meta_f = CACHE / "credits.json"
    meta = json.loads(meta_f.read_text()) if meta_f.exists() else {}
    local = CACHE / re.sub(r"[^\w.-]+", "_", nom)
    if not (local.exists() and nom in meta):
        wiki = _curl("-G", INDEX, "--data-urlencode", f"title=File:{nom}", "--data", "action=raw").decode()
        page = _curl(f"https://commons.wikimedia.org/wiki/File:{quote(nom.replace(' ', '_'))}").decode()
        m = re.search(r'https://upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"?&]+', page)
        if not m:
            raise ValueError(f"fichier introuvable sur Commons : {nom}")
        local.write_bytes(_curl(m.group(0)))
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(local)).convert("RGB")
        im.thumbnail((largeur, largeur * 2))
        im.save(local, "JPEG", quality=90)
        meta[nom] = f"{_auteur(wiki)}, Wikimedia Commons, {_licence(wiki)}"
        meta_f.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return local, meta[nom]


def ligne_credits(credits):
    """Paragraphe à placer en bas de l'article (crédits dédoublonnés, dans l'ordre)."""
    vus = list(dict.fromkeys(c for c in credits if c))
    if not vus:
        return ""
    return ('<p class="credits" style="font-size:.8em;opacity:.7">Photos de la vidéo : '
            + " ; ".join(vus) + ".</p>")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        print(*photo(n), sep="  |  ")
