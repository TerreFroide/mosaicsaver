# Mosaic Saver

*[English version](README.en.md)*

Un économiseur d'écran qui fait un zoom infini en photomosaïque. Il affiche une photo puis zoome dessus. La photo se pixelise, et les « pixels » autour du point visé deviennent d'autres photos de couleur proche. L'une d'elles remplit l'écran à la fin du zoom, puis le cycle recommence.

## Installation (le plus simple)

Rien d'autre à installer : Python, les bibliothèques et l'interface sont inclus.

**Windows 10 / 11**
1. Télécharger `MosaicSaver-Setup-<version>.exe` (page [*Releases*](https://github.com/TerreFroide/mosaicsaver/releases) du projet).
2. Double-cliquer dessus. Si Windows affiche « Windows a protégé votre ordinateur », cliquer sur *Informations complémentaires* puis *Exécuter quand même* : l'installateur n'est pas encore signé numériquement.
3. Suivre l'installateur (aucun droit administrateur requis). À la fin, l'assistant de démarrage s'ouvre.

**Linux** (toute distribution récente : Ubuntu 22.04+, Debian 12+, Fedora, openSUSE, Mint, Arch…)
1. Télécharger `MosaicSaver-<version>-x86_64.AppImage`.
2. Le rendre exécutable : clic droit → *Propriétés* → *Permissions* → cocher *Exécutable* (ou `chmod +x MosaicSaver-*.AppImage`).
3. Double-cliquer dessus : l'assistant de démarrage s'ouvre.

Garder le fichier AppImage à un endroit stable (par exemple `~/Applications`) : l'entrée de menu et le lancement automatique pointent vers lui. Pour le déplacer, relancer ensuite l'assistant (*Aide → Assistant de démarrage*).

**L'assistant de démarrage** (au premier lancement, puis dans le menu *Aide*) demande seulement :
- le dossier des photos (le dossier Images de l'utilisateur est proposé) ;
- le délai d'inactivité ;
- s'il faut lancer l'économiseur automatiquement (sous Linux, il ajoute aussi Mosaic Saver au menu des applications).

Il analyse ensuite les photos, puis ouvre un aperçu. C'est tout.

## Installation depuis les sources (Linux, utilisateurs avancés)

Il faut Python 3.11 ou plus récent. Depuis le dossier du projet :
```sh
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
```
Si PySide6 ne fonctionne pas sur la distribution (bibliothèque système manquante), l'interface utilise automatiquement le paquet PyQt6 de la distribution, s'il est installé (`python3-pyqt6`, `python313-PyQt6`…).

## Démarrage rapide (Linux)

```sh
./mosaicsaver.sh config      # interface graphique de configuration (voir ci-dessous)
./mosaicsaver.sh index       # analyse les images (incrémental : seules les nouvelles sont traitées)
./mosaicsaver.sh preview     # aperçu en fenêtre (Espace = zoomer tout de suite, Échap = quitter)
./mosaicsaver.sh run         # plein écran, se ferme au moindre mouvement / touche
```

## Interface de configuration

`./mosaicsaver.sh config` ouvre une fenêtre à onglets : Images, Affichage, Mosaïque, Couleurs, Indexation, Démarrage et À propos.
- **Aide** : survolez une option (ou placez-y le curseur clavier) pour afficher son explication dans le panneau du bas. **F1** ouvre ce guide, la référence de toutes les options et la licence.
- **Aperçu (F5)** : teste les réglages affichés dans une fenêtre, même s'ils ne sont pas enregistrés.
- **Indexer maintenant / Tout réanalyser** : met à jour la base d'images, avec une barre de progression.
- **Démarrage** : une case à cocher installe ou retire le service de lancement automatique.
- **Outils → Ajouter au menu des applications** : ajoute un raccourci dans le menu des applications du bureau.

Le fichier `config.toml` reste modifiable à la main ; `./mosaicsaver.sh config --path` affiche son emplacement. L'interface utilise PySide6 s'il est installé, sinon le PyQt6 fourni par la distribution.

## Langues

L'interface, l'aide, les messages de l'économiseur et la ligne de commande sont traduits dans les 10 langues les plus parlées au monde : anglais, chinois (simplifié), hindi, espagnol, arabe, français, bengali, portugais, russe et ourdou. La langue suit celle du système, avec l'anglais par défaut. Le menu **Langue** de la configuration permet d'en imposer une (clé `language` : `"auto"`, `"en"`, `"zh"`, `"hi"`, `"es"`, `"ar"`, `"fr"`, `"bn"`, `"pt"`, `"ru"` ou `"ur"`).
- L'arabe et l'ourdou s'affichent de droite à gauche.
- Si aucune police installée ne couvre une écriture, le message affiché par l'économiseur passe en anglais. Windows fournit toutes les polices nécessaires ; sous Linux, installez les polices Noto (par exemple `google-noto-sans-sc-fonts` pour le chinois).
- Les traductions autres que le français et l'anglais ont été produites par IA ; une relecture par des locuteurs natifs est recommandée avant diffusion.
- Le guide d'aide (ce fichier) existe en français et en anglais ; les autres langues affichent la version anglaise.

Pour ajouter une langue : copier `mosaicsaver/locales/en.py` en `mosaicsaver/locales/<code>.py`, traduire les textes, puis l'ajouter à `CATALOGS` dans `mosaicsaver/i18n.py`.

## Lancement automatique (Linux)

Sous Linux, Mosaic Saver détecte lui-même l'inactivité, sans rien à installer :
- sessions Wayland dont le compositeur gère le protocole standard `ext-idle-notify` (KDE Plasma, Sway, Hyprland, niri, COSMIC…) ;
- GNOME, par son interface D-Bus ;
- sessions X11 (extension MIT-SCREEN-SAVER) ;
- en dernier recours, `swayidle` s'il est installé.

Il suffit de cocher la case de l'onglet *Démarrage* (ou celle de l'assistant) : un service systemd utilisateur est créé et activé.

Pour faire la même chose manuellement, depuis le dossier du projet :
```sh
sed "s|@INSTALL_DIR@|$PWD|g" mosaicsaver.service > ~/.config/systemd/user/mosaicsaver.service
systemctl --user enable --now mosaicsaver
```

Le démon met l'index à jour à chaque démarrage, puis lance l'économiseur après `daemon.idle_minutes` minutes d'inactivité. Les inhibitions sont respectées, donc rien ne se lance pendant une vidéo. Le verrouillage et la mise en veille de l'environnement de bureau continuent de fonctionner normalement. `python -m mosaicsaver.idle` indique la méthode de détection utilisée.

## Comment ça marche

| Étape | Détail |
|---|---|
| Indexation (`indexer.py`) | Les répertoires sont explorés en parallèle sur tous les cœurs. Pour chaque image, on calcule sa **colorimétrie globale** : la moyenne RGB de la zone visible au format de l'écran. C'est exactement la composante continue (DC) de la FFT de chaque canal, sans le coût de la FFT. Une vignette est aussi mise en cache. Tout est stocké dans une base SQLite (`~/.cache/mosaicsaver/`). |
| Correspondance (`matcher.py`) | Les couleurs sont comparées en CIE L\*a\*b\*, où la distance correspond à l'écart perçu par l'œil. La recherche des k plus proches voisins passe par un KD-tree (scipy). Sans scipy, une recherche par force brute prend le relais. |
| Zoom (`saver.py`) | Le zoom est exponentiel, donc à vitesse perçue constante. Son point fixe est calculé pour que la case cible remplisse exactement l'écran à la fin. L'image passe ensuite au plein écran sans raccord visible. Le rendu se fait sur le GPU (SDL2), et les images se chargent en arrière-plan. |

### Plusieurs écrans
L'option `display.multi_monitor` (onglet *Affichage*) règle le comportement avec plusieurs écrans :
- `mosaic` (par défaut) : chaque écran a sa propre mosaïque. Les écrans sont décalés dans le temps et n'affichent jamais la même image en même temps.
- `black` : la mosaïque reste sur l'écran principal, les autres écrans sont noirs.
- `primary` : seul l'écran principal est utilisé, les autres ne sont pas touchés.

Le mécanisme adaptatif tient compte de la charge totale. Pour tester sans plusieurs écrans : `./mosaicsaver.sh run --window --screens 3`.

### Limitation de la charge (machines modestes)
- `mosaic.max_tiles` fixe le nombre maximum d'images affichées en même temps. Ce sont toujours les cases les plus proches du point visé ; les autres restent des pixels unis.
- `mosaic.adaptive = true` mesure la fluidité en continu. Si des images sont perdues, la limite baisse, puis elle remonte quand la machine suit.
- Les vignettes sont envoyées au GPU par petits lots, pour éviter les saccades.

### Éviter que le zoom ne s'enlise
En zoomant vers l'avant, l'image suivante doit avoir la couleur de la case visée. Si l'on choisit simplement la case la mieux assortie, l'enchaînement converge vers les couleurs les plus fréquentes et les images les plus uniformes (ciel blanc, murs, brume…), puis il y reste bloqué. Une simulation de 300 zooms sur une base comptant 32 % d'images ternes en choisissait 97 % de ternes avec l'ancienne méthode, contre 0 % avec la méthode actuelle (`chooser.py`) :
- **contraste minimal** (`mosaic.min_contrast`, 10 par défaut) : une image presque uniforme (surexposée, ciel, brume…) n'est jamais choisie comme image suivante. Elle reste utilisable comme vignette dans la mosaïque. Le contraste est mesuré à l'indexation ; s'il est inconnu, il est calculé à la volée ;
- **saut de couleur minimal** (`mosaic.min_color_jump`, 20 ΔE par défaut) entre une image et la suivante, et pas de retour vers les couleurs des 4 dernières cibles ;
- **préférence pour les images contrastées** (`mosaic.prefer_detail`) : le contraste de chaque image est mesuré à l'indexation. C'est le levier principal : à 0, la convergence réapparaît ;
- pour sortir d'une image uniforme, l'image cible peut s'écarter un peu de la couleur de la case. La correction colorimétrique masque l'écart pendant la transition (5 ΔE en moyenne dans la simulation).

- **sortie des enlisements** (`mosaic.escape_stuck`) : si l'image actuelle est trop uniforme, ou si les 3 dernières images ont la même teinte, le zoom vise une image contrastée tirée au hasard. La correction de couleur assure la transition.

Chaque contrainte est relâchée progressivement si aucune case ne la satisfait (petites bases).

### Peu d'images / mauvaise correspondance
- Chaque case reçoit toujours l'image la plus proche, même si l'écart est grand.
- Si l'écart dépasse `color.tolerance` (ΔE), l'image est recolorée vers la couleur de la case. Seul l'excès d'écart est corrigé, avec la force `color.correction`.
- L'image cible garde cette correction quand elle remplit l'écran, pour que la transition reste invisible. Elle revient ensuite en douceur à ses vraies couleurs (`color.fade_seconds`).
- On évite que deux cases voisines affichent la même image, et que l'image cible soit une image vue récemment.

## Version Windows 10 / 11

Windows gère lui-même l'inactivité : il suffit d'installer l'économiseur, sans démon.

**Construire les installateurs**

*Automatiquement (recommandé)* : le dépôt contient `.github/workflows/build.yml`. Sur GitHub, chaque étiquette `v*` (`git tag v0.1.0 && git push --tags`) construit l'installateur Windows et l'AppImage Linux, puis les publie dans une *Release*. Aucun PC Windows n'est nécessaire.

*À la main, sous Windows* :
1. Installer Python 3.11 ou plus récent (`winget install Python.Python.3.13`) et, pour l'installateur, Inno Setup 6 (`winget install JRSoftware.InnoSetup`).
2. Copier le dossier du projet sur le PC, puis lancer dans PowerShell :
   ```powershell
   powershell -ExecutionPolicy Bypass -File windows\build.ps1
   ```
3. Le script produit `dist\MosaicSaver\` (contenant `MosaicSaver.exe` et `MosaicSaver.scr`) et `dist\MosaicSaver-Setup-0.1.0.exe`.

**Installer** : lancer `MosaicSaver-Setup-0.1.0.exe`. Aucun droit administrateur n'est nécessaire : l'installation se fait dans `%LOCALAPPDATA%\Programs\MosaicSaver`. L'installateur, en français ou en anglais :
- déclare Mosaic Saver comme écran de veille (case cochée par défaut) ;
- ajoute « Mosaic Saver » (configuration) au menu Démarrer ;
- ouvre la configuration à la fin pour choisir les répertoires d'images.

La désinstallation retire l'écran de veille s'il était actif.

**Fonctionnement sous Windows**
- Le `.scr` reconnaît les arguments standard : `/s` (plein écran), `/c` (configuration, aussi lancée sans argument) et `/p` (petit aperçu du panneau Windows, ignoré).
- Le délai d'inactivité de l'onglet *Démarrage* est appliqué au délai de l'écran de veille Windows. Les boutons *Définir comme écran de veille* et *Paramètres d'écran de veille Windows…* sont dans ce même onglet.
- La base est mise à jour automatiquement en arrière-plan, en priorité basse, quand l'économiseur démarre et que l'index a plus de `index.auto_hours` heures. Si la base est vide, un message s'affiche à l'écran et l'analyse démarre.
- La configuration est dans `%APPDATA%\mosaicsaver\config.toml`, le cache dans `%LOCALAPPDATA%\mosaicsaver\`.
- L'affichage est adapté à la mise à l'échelle Windows (125 %, 150 %…), donc en résolution native.

Limite actuelle : le petit aperçu du panneau Windows reste noir.

## macOS
Il faudra un petit bundle `.saver` en Swift (ScreenSaverView) qui lance ce programme. Le reste du code (chemins, langue, interface) gère déjà macOS.

## Inspirations et antériorité

La photomosaïque et le zoom infini ont une longue histoire :
- **Leon Harmon & Ken Knowlton** (Bell Labs), *Studies in Perception I* (1966), une des premières images faites d'images.
- **Robert Silvers**, *Photomosaic*® (1995–1997).
- **Nikolaus Baumgarten**, *The Zoomquilt* (2004), un zoom infini dessiné à plusieurs mains.
- **Metapixel** (Mark Probst, GPL) et **AndreaMosaic** (Andrea Denzler), des générateurs de photomosaïques.
- **Apple**, l'économiseur « Mosaic » de Mac OS X 10.5 Leopard (2007–2012), le plus proche de Mosaic Saver. Il a été réimplémenté depuis par *mosaic-screensaver-revived* (MIT) et *MarAlons0/photomosaic*.
- **Animosaix** et **MOSAICinfinite**, des économiseurs Windows du même genre.

Mosaic Saver est une réalisation indépendante. Il ne reprend ni code, ni image, ni ressource de ces œuvres. La liste figure aussi dans l'onglet *À propos*.

### Licences, brevets et marques (vérifié en novembre 2026, sans valeur de conseil juridique)
- **Droit d'auteur** : aucun code tiers n'a été copié, et une idée ou un principe visuel n'est pas protégeable par le droit d'auteur. Pas de conflit avec les licences des projets ci-dessus.
- **Brevet Silvers US 6,137,498** (composition de photomosaïques) : expiré le 27/10/2017.
- **Brevet Apple US 8,159,550** « Presenting images as mosaics » : en vigueur jusqu'en 2028 (date indicative donnée par Google Patents). Ses trois revendications indépendantes (1, 32, 35) exigent toutes une évaluation des cases par des **vecteurs de projection horizontaux/verticaux compressés**. Mosaic Saver compare uniquement des **couleurs moyennes** (espace Lab, recherche des plus proches voisins). Il ne met donc pas en œuvre ces revendications. Cette différence doit être conservée : une note dans `matcher.py` le rappelle.
- **Marque « Photomosaic »** : déposée aux États-Unis (enregistrement n° 2 750 625). Le logiciel n'utilise pas ce nom ; les textes anglais parlent de « photo mosaic ».
- **Bibliothèques** : `pillow-heif` a été écarté parce que ses binaires contiennent l'encodeur x265 (GPL), incompatible avec la licence non commerciale. Il est remplacé par `pi-heif`. Voir `THIRD-PARTY-NOTICES.md`.

## Soutenir

Si vous aimez ce logiciel, plutôt que de me payer une bière, je vous propose de verser quelque chose à une association caritative de votre choix. ❤

## Licence

Copyright © 2026 Denis Grenier & Claude AI (Anthropic). Logiciel distribué sous **licence PolyForm Noncommercial 1.0.0** (voir `LICENSE`) :
- **gratuit pour tout usage non commercial** : usage personnel, loisir, étude, recherche, tests… ;
- **gratuit pour toute association ou organisme caritatif**, ainsi que pour les établissements d'enseignement, les organismes de recherche publique, de santé, de sécurité publique ou de protection de l'environnement et les administrations, quel que soit leur financement ;
- copie, modification et redistribution autorisées dans ces mêmes cadres, à condition de conserver le texte de la licence et la ligne `Required Notice:` ;
- **tout usage commercial nécessite une licence distincte** accordée par les auteurs.

Le code source reste ouvert et consultable. En revanche, ce n'est pas une licence « open source » au sens de l'Open Source Initiative, puisque l'usage commercial y est restreint.

## Fichiers
`mosaicsaver/` contient `config.py`, `colors.py`, `imaging.py`, `db.py`, `indexer.py`, `matcher.py`, `chooser.py`, `saver.py`, `options.py` (structure des options), `i18n.py` et `locales/` (traductions, 10 langues), `gui.py` (interface), `winsaver.py` (intégration Windows) et `__main__.py` (ligne de commande). `idle.py` détecte l'inactivité sous Linux. `launcher.py`, `windows/` (PyInstaller, Inno Setup), `linux/` (AppImage, fiche AppStream) et `.github/workflows/` (construction automatique) servent à fabriquer les installateurs ; `packaging/` contient l'outil de version et le guide de publication (`packaging/PUBLIER.md` : GitHub, winget, AppImageHub). Le dépôt contient aussi `mosaicsaver.sh` (le lanceur, qui utilise `.venv`) `mosaicsaver.service` (le service systemd utilisateur), `mosaicsaver-config.desktop` (l'entrée de menu), `icon.png` / `icon.ico`, `requirements.txt`, `LICENSE` et `THIRD-PARTY-NOTICES.md`.
