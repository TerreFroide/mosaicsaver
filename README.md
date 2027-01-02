# Mosaic Saver

*[English version](README.en.md)*

Un économiseur d'écran à zoom infini en photomosaïque, fait avec vos propres photos. Une photo s'affiche, puis le zoom avance dessus : elle se pixelise et chaque « pixel » devient une autre de vos photos de couleur proche. L'une d'elles finit par remplir l'écran, et le voyage continue.

Linux et Windows 10 / 11 · interface en 10 langues · multi-écran · gratuit pour un usage non commercial.

![Une photo d'arbres en automne, recomposée avec des centaines d'autres photos](docs/screenshot-1.jpg)
![Plus près : chaque case est une photo de couleur proche](docs/screenshot-2.jpg)
![La fenêtre de configuration](docs/screenshot-3.png)

## Installation

Python, les bibliothèques et l'interface sont inclus : il n'y a rien d'autre à installer. Les fichiers se téléchargent sur la page [*Releases*](https://github.com/TerreFroide/mosaicsaver/releases).

**Windows 10 / 11**
1. Télécharger `MosaicSaver-Setup-<version>.exe`, puis double-cliquer dessus.
2. Si Windows affiche « Windows a protégé votre ordinateur », cliquer sur *Informations complémentaires*, puis sur *Exécuter quand même* : l'installateur n'est pas signé numériquement.
3. Suivre l'installateur. Aucun droit administrateur n'est demandé.

**Linux** (distributions récentes : Ubuntu 22.04+, Debian 12+, Fedora, openSUSE, Mint, Arch…)
1. Télécharger `MosaicSaver-<version>-x86_64.AppImage` et le placer à un endroit stable, par exemple `~/Applications`.
2. Le rendre exécutable : clic droit → *Propriétés* → *Permissions* → *Exécutable* (ou `chmod +x MosaicSaver-*.AppImage`).
3. Double-cliquer dessus.

**Au premier lancement**, un assistant demande :
- le dossier des photos (le dossier Images est proposé) ;
- le délai d'inactivité ;
- si l'économiseur doit se lancer automatiquement.

Il analyse ensuite les photos et ouvre un aperçu. Sous Linux, il ajoute aussi Mosaic Saver au menu des applications. On peut relancer l'assistant à tout moment, par exemple après avoir déplacé l'AppImage, depuis *Aide → Assistant de démarrage*.

## Utilisation

La fenêtre de configuration s'ouvre depuis le menu des applications ou le menu Démarrer. Ses onglets sont : Images, Affichage, Mosaïque, Couleurs, Indexation, Démarrage et À propos.
- **Aide** : survoler une option affiche son explication dans le panneau du bas. **F1** ouvre ce guide, la référence des options et la licence.
- **Aperçu (F5)** : essaie les réglages affichés dans une fenêtre. Dans l'aperçu, *Espace* zoome tout de suite et *Échap* ferme.
- **Indexer maintenant** : met à jour la base d'images tout de suite (voir *Mise à jour de la base* ci-dessous).
- **Démarrage** : active ou désactive le lancement automatique.

Les plus grosses bases (plusieurs dizaines de milliers de photos) donnent les plus belles mosaïques. Les sous-dossiers sont inclus, et les formats JPEG, PNG, WebP, BMP, TIFF, GIF et HEIC sont reconnus.

### Mise à jour de la base

Rien n'est à faire à la main : la base se met à jour toute seule, et seulement pour ce qui a changé.
- **Automatiquement** : au démarrage de l'économiseur, si la base a plus de 24 heures (option *Mise à jour automatique*, `index.auto_hours` ; 0 = jamais), elle est mise à jour en arrière-plan, en priorité basse. Les nouvelles photos apparaissent au démarrage suivant de l'économiseur.
- **De façon incrémentale** : les dossiers sont parcourus rapidement, puis seules les photos nouvelles ou modifiées (date ou taille différente) sont analysées. Les photos supprimées sont retirées de la base avec leurs vignettes.
- **Indexer maintenant** fait la même mise à jour tout de suite, par exemple après avoir ajouté des photos.
- **Tout réanalyser** n'est utile qu'après avoir changé la taille des vignettes, ou si la base semble abîmée. Le texte sous la barre indique l'avancement et le temps restant.

**Changement d'écran** : la couleur moyenne de chaque photo est calculée sur la partie visible au format de l'écran principal (16:9, 16:10…). Si ce format change, par exemple avec un nouvel écran, la mise à jour suivante (automatique ou *Indexer maintenant*) le détecte et réanalyse toute la base d'elle-même. Un changement de définition au même format (1920×1080 → 2560×1440) ne demande rien. On peut aussi fixer le format avec l'option *Format de l'écran* (`index.aspect`, par exemple `16:9`) au lieu de `auto`.

Les réglages sont dans un fichier texte `config.toml`, modifiable à la main :
- Linux : `~/.config/mosaicsaver/` ;
- Windows : `%APPDATA%\mosaicsaver\`.

La base d'images et les vignettes sont dans un autre dossier :
- Linux : `~/.cache/mosaicsaver/` ;
- Windows : `%LOCALAPPDATA%\mosaicsaver\`.

## Lancement automatique

**Windows** gère lui-même l'économiseur d'écran. L'installateur déclare Mosaic Saver comme écran de veille, et le délai réglé dans Mosaic Saver devient le délai de Windows. Le `.scr` accepte les arguments standard `/s`, `/c` et `/p`. Le petit aperçu du panneau de Windows reste noir.

**Linux** : un service utilisateur lance l'économiseur après le délai d'inactivité. Mosaic Saver détecte l'inactivité lui-même :
- sous Wayland, avec les compositeurs qui gèrent `ext-idle-notify` (KDE Plasma, Sway, Hyprland, niri, COSMIC…) ;
- sous GNOME ;
- sous X11 ;
- ou, à défaut, avec `swayidle` s'il est installé.

Rien ne se lance pendant une vidéo, et le verrouillage et la mise en veille du bureau fonctionnent normalement.

**Verrouiller à la sortie** (onglet Démarrage, désactivé par défaut) : quand on bouge la souris ou qu'on appuie sur une touche, la session est verrouillée et le mot de passe est demandé par l'écran de verrouillage habituel du système. Mosaic Saver ne gère jamais le mot de passe lui-même.
- Linux : la demande passe par logind (`loginctl lock-session`), sinon par `org.freedesktop.ScreenSaver` ou `xdg-screensaver`. La mosaïque reste affichée jusqu'à l'apparition de l'écran de verrouillage, et la session est aussi verrouillée si l'économiseur s'arrête anormalement.
- Windows : l'option règle la case « À la reprise, afficher l'écran d'ouverture de session » de Windows.

Dans les deux cas, la base est mise à jour en arrière-plan, en priorité basse, quand elle a plus de `index.auto_hours` heures (24 par défaut ; voir *Mise à jour de la base*).

## Fonctionnement

| Étape | Principe |
|---|---|
| Indexation | Chaque photo est résumée par sa **couleur moyenne** (dans la zone visible au format de l'écran) et par son **contraste**. Une vignette est aussi mise en cache. L'analyse est parallèle et incrémentale. |
| Correspondance | Les couleurs sont comparées dans l'espace CIE L\*a\*b\*, proche de la perception humaine. Une recherche des plus proches voisins (arbre k-d) trouve les photos de couleur proche. |
| Zoom | Le zoom est exponentiel, donc sa vitesse paraît constante. Il est calculé pour que la case visée remplisse exactement l'écran à la fin, ce qui rend la transition invisible. Le rendu se fait sur le processeur graphique. |
| Choix de l'image suivante | La case visée est choisie pour que l'enchaînement reste varié : l'image suivante doit être assez contrastée et changer nettement de couleur, sans revenir aux teintes récentes. Si l'enchaînement tourne en rond, le zoom part vers une image tirée au hasard. |
| Correction des couleurs | Quand aucune photo n'a exactement la bonne couleur, la plus proche est légèrement recolorée. L'image qui remplit l'écran retrouve ensuite ses vraies couleurs en douceur. |
| Charge | Seules les cases proches du point visé affichent une photo, dans la limite de `mosaic.max_tiles`. La limite s'ajuste à la fluidité mesurée, et rien n'est redessiné pendant les pauses. L'économiseur tourne en priorité basse. |

**Plusieurs écrans** (`display.multi_monitor`) :
- `mosaic` : une mosaïque indépendante par écran ;
- `black` : les écrans secondaires restent noirs ;
- `primary` : seul l'écran principal est utilisé.

## Langues

Anglais, chinois (simplifié), hindi, espagnol, arabe, français, bengali, portugais, russe et ourdou. L'arabe et l'ourdou s'affichent de droite à gauche. La langue suit celle du système ; le menu **Langue** permet d'en imposer une. Ce guide existe en français et en anglais.

Les traductions autres que le français et l'anglais ont été produites par IA, et les relectures par des locuteurs natifs sont les bienvenues. Sous Linux, l'affichage de certaines écritures (chinois, hindi, bengali, ourdou) nécessite les polices Noto correspondantes.

## Développement

**Lancer depuis les sources** (Linux, Python 3.11+) :
```sh
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
./mosaicsaver.sh config     # ou index, preview, run, daemon
```
L'interface utilise PySide6, ou à défaut le PyQt6 de la distribution.

**Construire les installateurs** : chaque étiquette `v*` poussée sur GitHub construit l'installateur Windows et l'AppImage (`.github/workflows/build.yml`), puis les publie dans une *Release*. À la main :
- Windows : `windows\build.ps1`, avec PyInstaller et Inno Setup 6 ;
- Linux : `linux/build-appimage.sh`.

`packaging/prepare_release.py` change le numéro de version partout et génère les fichiers de soumission pour winget et AppImageHub (voir `packaging/PUBLIER.md`).

**Organisation du code** (`mosaicsaver/`) :

| Fichier | Rôle |
|---|---|
| `indexer.py`, `db.py`, `imaging.py` | analyse des photos et base SQLite |
| `matcher.py`, `colors.py` | correspondance et correction des couleurs |
| `chooser.py` | choix de l'image suivante |
| `saver.py` | affichage |
| `gui.py`, `options.py` | interface de configuration |
| `i18n.py`, `locales/` | traductions |
| `idle.py` | détection d'inactivité sous Linux |
| `winsaver.py` | intégration à Windows |
| `config.py` | réglages par défaut et chemins |
| `__main__.py` | ligne de commande |

La correspondance doit rester fondée sur les seules couleurs moyennes : le brevet Apple US 8,159,550, en vigueur jusqu'en 2028, couvre une méthode à base de vecteurs de projection.

## Inspirations

La photomosaïque et le zoom infini ont une longue histoire :
- Leon Harmon et Ken Knowlton, *Studies in Perception I* (1966) ;
- Robert Silvers, *Photomosaic*® (années 1990) ;
- *The Zoomquilt* (2004) ;
- les générateurs Metapixel et AndreaMosaic ;
- l'économiseur « Mosaic » de Mac OS X 10.5 et ses réimplémentations ;
- les économiseurs Windows Animosaix et MOSAICinfinite.

Mosaic Saver est une réalisation indépendante qui ne reprend ni code ni ressource de ces œuvres. Les licences des bibliothèques utilisées sont dans `THIRD-PARTY-NOTICES.md`.

## Soutenir

Si vous aimez ce logiciel, plutôt que de me payer une bière, je vous propose de verser quelque chose à une association caritative de votre choix. ❤

## Confidentialité

Tout reste sur votre ordinateur : Mosaic Saver n'envoie rien sur le réseau. Voir la [politique de confidentialité](https://github.com/TerreFroide/mosaicsaver/blob/main/PRIVACY.fr.md).

## Licence

Copyright © 2026 Denis Grenier. Mosaic Saver est distribué sous **licence PolyForm Noncommercial 1.0.0** (fichier `LICENSE`).
- **Gratuit pour tout usage non commercial** : usage personnel, loisir, étude, recherche…
- **Gratuit pour les associations et organismes caritatifs**, ainsi que pour les établissements d'enseignement, les organismes publics de recherche et de santé et les administrations.
- Copie, modification et redistribution sont autorisées dans ce même cadre, en conservant la licence et la ligne `Required Notice:`.
- Tout usage commercial nécessite une licence distincte accordée par l'auteur.

Conçu par Denis Grenier, développé avec l'aide de Claude AI (Anthropic).

Le code source est consultable, mais ce n'est pas une licence « open source » au sens de l'OSI, puisque l'usage commercial y est restreint.
