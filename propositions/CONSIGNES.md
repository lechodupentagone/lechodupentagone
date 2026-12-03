# Propositions du matin — consignes de rédaction

Chaque matin, Claude prépare 3 à 5 sujets pour L'Écho du Pentagone. L’éditeur poste lui-même sur Instagram et Facebook et publie les articles sur le site en cochant « publier » dans la Google Sheet.

## Matière première
1. `data/veille.json` : éléments collectés automatiquement sur 7 jours (presse, actes municipaux avec lien PDF).
2. La recherche web du jour : La Roche-sur-Yon, Agglo, Vendée. Pour chaque sujet retenu, lire les articles sources.
3. Écarter ce qui figure dans les `propositions/*/brouillon.json` des 7 derniers jours, sauf fait nouveau.

## Choix des sujets
- Priorité à ce qui touche le quotidien des Yonnais et des Vendéens : décisions municipales et de l'Agglo, travaux, transports, écoles, commerces, sécurité, sport et culture locaux.
- Les actes municipaux non délibérés (décisions du maire, arrêtés) sont un angle propre au média. Expliquer ce qu'ils changent concrètement, en citant le numéro de l'acte.
- Mélanger les catégories. Au moins un sujet « positif » ou pratique par jour.

## Règles de rédaction
- Écrire avec nos propres mots. Ne jamais reproduire de phrase d'un article de presse (droit voisin), ni de photo. Citer et lier chaque source.
- N'écrire que des faits vérifiés dans les sources : dates, montants, noms. Sinon, ne pas l'écrire. Pas d'extrapolation.
- Ton neutre et factuel. Le média « parle à tout le monde » : pas d'opinion, pas d'adjectifs de jugement, pas de prise de parti politique. Les positions des élus et des groupes sont rapportées comme telles, avec leur auteur.
- Faits divers : pas de nom de victime ni de mis en cause non public, pas de détail sordide, présomption d'innocence.
- Le gentilé est « Yonnais » (jamais « Rochelais »).

## Formats (champ du brouillon)
- `categorie` : rubrique principale (sa couleur habille les visuels). `autres_rubriques` (facultatif) : liste des rubriques où l'article doit aussi apparaître, par exemple un sujet de l'Agglo qui touche aussi l'Économie.
- `titre` : 60 à 110 caractères, informatif, sans point d'exclamation.
- `article` : 250 à 600 mots en Markdown. Un chapeau en gras, puis les faits, le contexte, et « ce qui va se passer ».
- `legende_instagram` : 400 à 900 caractères. Une accroche, 3 à 5 phrases, « Lien en bio », puis 5 à 8 hashtags (#LaRocheSurYon #Vendée …).
- `texte_facebook` : 400 à 1 000 caractères, plus développé. Terminer par « Source : … ».
- `carrousel` : 3 à 5 diapos `{titre ≤ 40 caractères, texte ≤ 220 caractères}`. La couverture et la diapo finale sont ajoutées automatiquement.
- `reel` : 4 à 7 phrases de 3 à 12 mots. La première accroche, la dernière conclut.

## Fabrication
1. Écrire `propositions/AAAA-MM-JJ/brouillon.json` (liste de sujets, voir l'en-tête de `scripts/propositions.py`).
2. `pip install -r requirements.txt --break-system-packages -q`
3. `python scripts/propositions.py propositions/AAAA-MM-JJ/brouillon.json`
4. Commit et push sur `main`. La prochaine collecte importe les articles dans la Sheet.
5. Publier la page `propositions/AAAA-MM-JJ/index.html` et ses fichiers comme artifact. Republier l'artifact dont le slug figure dans `propositions/ARTIFACT.txt`, en mode replace, pour garder le même lien.

## Reels « photos » (style de référence, déc. 2026)
Pour un Reel illustré de vraies photos : `python scripts/reel_photo.py plan.json sortie.mp4`.
- Écran titre bleu marine, surtitre « LA ROCHE-SUR-YON » (ajouter « · POINT DE VUE » pour un texte d’opinion), question en jaune.
- 4 à 6 plans photo : badge « L’ÉCHO DU PENTAGONE » en haut à gauche, une phrase courte dans un bandeau marine, texte jaune ; zoom lent et fondus.
- Écran final : logo, « L’article est à lire gratuitement sur lechodupentagone.fr ».
- Musique : toujours `assets/audio/musique-reels.m4a`, ajoutée automatiquement avec un fondu final.
- Photos : uniquement des images libres (Wikimedia Commons, domaine public) ou fournies par l’éditeur. Aucun crédit dans la vidéo : la licence (CC BY-SA) est respectée en créditant auteur et licence en bas de l’article du site. Jamais de photo de presse.
- Pas d’image d’illustration sans rapport avec le sujet.

## Articles proposés par l’éditeur (déc. 2026)
Quand l’éditeur transmet un article qu’il a rédigé, en une seule passe :
1. Mise en page pour le site : correction de l’orthographe et de la syntaxe seulement, chapeau en gras, intertitres, visuel de couverture, rubriques ; « Point de vue » si c’est un texte d’opinion. Commit et push sur `main` (mise en ligne automatique).
2. Reel avec `scripts/reel_photo.py` (style et musique ci-dessus), ajouté à l’article (`video:`) et envoyé à l’éditeur.
3. Un texte court, identique pour Facebook et Instagram, pour accompagner le Reel : titre, 2 à 3 phrases, lien de l’article (`https://lechodupentagone.fr/AAAA/MM/slug/`), 4 à 6 hashtags.

## Reels « chaîne info » (déc. 2026)
Sur demande de l’éditeur (style « BFM / CNews ») : `python scripts/reel_info.py plan.json sortie.mp4`.
Fond bleu animé, grand titre du sujet en haut, étiquette rouge (« POINT DE VUE » pour l’opinion, « INFO » sinon), bandeaux blancs avec un mot-clé rouge qui glissent, bandeau défilant en bas, même écran final et même musique. Aucun logo ni charte d’une vraie chaîne.

## Dates et rubrique « Chronique politique » (déc. 2026)
- Toujours dater un article avec l’heure de mise en ligne : `date: AAAA-MM-JJ HH:MM:SS +0100`. Sans heure, les articles d’un même jour sont classés par ordre alphabétique et non par ordre de parution.
- Tout texte d’opinion (`point_de_vue: true`) reçoit aussi la rubrique « Chronique politique » en première position dans `rubriques`.
