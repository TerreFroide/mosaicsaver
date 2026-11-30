# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Français."""

STRINGS = {
    "lang.name": "Français",
    "lang.auto": "Automatique (langue du système)",

    # --- Onglets
    "tab.images.title": "Images",
    "tab.images.desc": "Les répertoires d'images à utiliser",
    "tab.display.title": "Affichage",
    "tab.display.desc": "Rythme et apparence du zoom",
    "tab.mosaic.title": "Mosaïque",
    "tab.mosaic.desc": "Choix des images et limitation de la charge",
    "tab.color.title": "Couleurs",
    "tab.color.desc": "Approximation et correction colorimétrique",
    "tab.index.title": "Indexation",
    "tab.index.desc": "Analyse des images",
    "tab.startup.title": "Démarrage",
    "tab.startup.desc": "Lancement automatique après inactivité",
    "tab.about": "À propos",

    # --- Unités
    "unit.s": "s", "unit.px": "px", "unit.cells": "cases", "unit.fps": "i/s",
    "unit.min": "min", "unit.h": "h",

    # --- Options
    "opt.directories.label": "Répertoires",
    "opt.directories.help": (
        "Liste des répertoires explorés pour trouver les images. Toutes les images "
        "trouvées sont analysées et rangées dans la base de données. Plus il y a "
        "d'images, plus la mosaïque est riche et fidèle (idéalement plusieurs centaines "
        "ou milliers).<br>Après une modification, pensez à <b>Indexer maintenant</b>."),
    "opt.recursive.label": "Inclure les sous-répertoires",
    "opt.recursive.help": (
        "Si coché, les sous-répertoires sont explorés aussi (les dossiers cachés, dont "
        "le nom commence par un point, sont ignorés)."),
    "opt.extensions.label": "Extensions acceptées",
    "opt.extensions.help": (
        "Types de fichiers considérés comme des images, séparés par des virgules. Le "
        "format HEIC (iPhone) nécessite le paquet optionnel <i>pillow-heif</i>."),
    "opt.display.hold_seconds.label": "Durée d'affichage",
    "opt.display.hold_seconds.help": (
        "Temps pendant lequel chaque image est affichée immobile avant que le zoom ne "
        "commence."),
    "opt.display.zoom_seconds.label": "Durée du zoom",
    "opt.display.zoom_seconds.help": (
        "Durée du zoom complet : de l'image entière jusqu'à ce que la case cible "
        "remplisse l'écran. Le zoom est exponentiel, sa vitesse paraît donc constante."),
    "opt.display.grid_size.label": "Taille de la mosaïque",
    "opt.display.grid_size.help": (
        "Nombre de « pixels » de mosaïque par côté (chaque case a le format de l'écran). "
        "Une valeur élevée donne un zoom plus long et plus détaillé mais demande plus "
        "de calcul."),
    "opt.display.fps.label": "Images par seconde",
    "opt.display.fps.help": (
        "Fréquence d'affichage visée. Sert aussi de référence au mécanisme adaptatif : "
        "si cette cadence n'est pas tenue, moins d'images sont affichées simultanément."),
    "opt.display.multi_monitor.label": 'Plusieurs écrans',
    "opt.display.multi_monitor.help": "Comportement avec plusieurs moniteurs. <b>Une mosaïque par écran</b> : chaque écran a sa propre animation, décalée dans le temps (plus de calcul). <b>Écrans secondaires en noir</b> : la mosaïque sur l'écran principal, les autres en noir. <b>Écran principal seulement</b> : les autres écrans ne sont pas touchés.",
    "opt.display.multi_monitor.mosaic": 'Une mosaïque par écran',
    "opt.display.multi_monitor.black": 'Écrans secondaires en noir',
    "opt.display.multi_monitor.primary": 'Écran principal seulement',
    "opt.display.pixel_visible.label": "Apparition des pixels",
    "opt.display.pixel_visible.help": (
        "Hauteur à l'écran (en pixels) d'une case de mosaïque à laquelle l'image devient "
        "franchement pixelisée."),
    "opt.display.tiles_start.label": "Début d'apparition des images",
    "opt.display.tiles_start.help": (
        "Hauteur d'une case à partir de laquelle les images commencent à remplacer les "
        "pixels (fondu). Doit être inférieure à la valeur de fin."),
    "opt.display.tiles_full.label": "Images complètement visibles",
    "opt.display.tiles_full.help": (
        "Hauteur d'une case à laquelle les images ont totalement remplacé les pixels."),
    "opt.mosaic.max_tiles.label": "Images simultanées (maxi)",
    "opt.mosaic.max_tiles.help": (
        "Nombre maximum d'images affichées en même temps à la place des pixels. Ce sont "
        "toujours les cases les plus proches du point de zoom ; les autres restent des "
        "pixels unis. Baissez cette valeur sur une machine modeste (ex. 150), montez-la "
        "avec une bonne carte graphique."),
    "opt.mosaic.adaptive.label": "Ajustement automatique",
    "opt.mosaic.adaptive.help": (
        "Mesure la fluidité en permanence : si des images sont perdues, le nombre "
        "d'images simultanées baisse automatiquement, puis remonte jusqu'au maximum "
        "quand la machine suit."),
    "opt.mosaic.tile_resolution.label": "Résolution des vignettes",
    "opt.mosaic.tile_resolution.help": (
        "Largeur en pixels des vignettes chargées en mémoire graphique. Plus élevé = plus "
        "net pendant le zoom mais plus de mémoire. Ne peut pas dépasser la taille des "
        "vignettes de l'index."),
    "opt.mosaic.candidates.label": "Variété",
    "opt.mosaic.candidates.help": (
        "Pour chaque case, une image est tirée au hasard parmi les N images de couleur "
        "la plus proche (avec une préférence pour les meilleures). 1 = toujours la "
        "meilleure (plus fidèle, plus répétitif)."),
    "opt.mosaic.recent_exclusion.label": "Anti-répétition",
    "opt.mosaic.recent_exclusion.help": (
        "L'image sur laquelle on zoome ne sera pas une des N dernières images déjà "
        "affichées en plein écran."),
    "opt.mosaic.min_color_jump.label": 'Écart de couleur minimal',
    "opt.mosaic.min_color_jump.help": "Écart de couleur (ΔE) minimal entre l'image affichée et l'image suivante. Évite que l'enchaînement des zooms reste bloqué dans une même teinte (par exemple des images de plus en plus blanches). 0 = aucune contrainte.",
    "opt.mosaic.prefer_detail.label": 'Préférence pour les images contrastées',
    "opt.mosaic.prefer_detail.help": 'Favorise, comme image suivante, les images contrastées plutôt que les images presque uniformes (ciel, mur, brume…), vers lesquelles le zoom avant a tendance à converger. 0 = aucune préférence, 1 = forte préférence.',
    "opt.mosaic.min_contrast.label": 'Contraste minimal',
    "opt.mosaic.min_contrast.help": "Contraste (écart-type de la luminance, de 0 à ~80) en dessous duquel une image n'est jamais choisie comme image suivante : images presque uniformes, surexposées, floues… Elles restent utilisables comme petites vignettes de la mosaïque. Repères : 5 = quasi uniforme, 20 = photo peu contrastée, 50 = très contrastée.",
    "opt.mosaic.escape_stuck.label": 'Sortir des enlisements',
    "opt.mosaic.escape_stuck.help": "Si l'enchaînement s'enlise (image trop uniforme, ou plusieurs images de suite dans la même teinte), le zoom vise une image contrastée tirée au hasard. La correction de couleur assure la transition, puis l'image retrouve ses vraies couleurs.",
    "opt.mosaic.loader_threads.label": "Threads de chargement",
    "opt.mosaic.loader_threads.help": (
        "Nombre de fils d'exécution qui décodent les images en arrière-plan."),
    "opt.color.tolerance.label": "Tolérance (ΔE)",
    "opt.color.tolerance.help": (
        "Écart de couleur accepté sans retouche, mesuré en ΔE (espace CIE Lab : ≈ 2 à "
        "peine perceptible, ≈ 10 nettement visible). Si la meilleure image disponible "
        "est plus éloignée que cela de la couleur de la case, elle est recolorée."),
    "opt.color.correction.label": "Force de la correction",
    "opt.color.correction.help": (
        "0 = ne jamais recolorer (on accepte l'approximation), 1 = recoloration complète "
        "de l'écart dépassant la tolérance. Utile surtout quand la base contient peu "
        "d'images."),
    "opt.color.fade_seconds.label": "Retour aux couleurs d'origine",
    "opt.color.fade_seconds.help": (
        "Une image recolorée qui arrive en plein écran retrouve progressivement ses "
        "vraies couleurs pendant cette durée."),
    "opt.index.workers.label": "Processus parallèles",
    "opt.index.workers.help": "Nombre de cœurs utilisés pour analyser les images. 0 = tous.",
    "opt.index.aspect.label": "Format de l'écran",
    "opt.index.aspect.help": (
        "Format utilisé pour calculer la couleur de la partie visible de chaque image. "
        "« auto » le détecte. Changer ce format provoque une nouvelle analyse complète."),
    "opt.index.thumb_size.label": "Taille des vignettes en cache",
    "opt.index.thumb_size.help": (
        "Plus grand côté des vignettes stockées sur disque. Une modification ne "
        "s'applique qu'aux images ré-analysées (utilisez « Tout réanalyser »)."),
    "opt.index.auto_hours.label": "Mise à jour automatique",
    "opt.index.auto_hours.help": (
        "Au lancement de l'économiseur, si la base a plus de N heures, elle est mise à "
        "jour en arrière-plan, en priorité basse (nouvelles photos prises en compte au "
        "lancement suivant). 0 = jamais."),
    "opt.daemon.idle_minutes.label": "Délai d'inactivité",
    'opt.daemon.idle_minutes.help': "Temps sans activité clavier/souris avant le lancement de l'économiseur. Linux : détecté par Mosaic Saver lui-même. Windows : appliqué au délai de l'écran de veille Windows quand Mosaic Saver est l'écran de veille actif.",
    "opt.daemon.lock_on_exit.label": "Verrouiller à la sortie",
    "opt.daemon.lock_on_exit.help": "À la sortie de l'économiseur (souris, clavier), la session est verrouillée : le mot de passe est demandé par l'écran de verrouillage habituel du système. Linux : la mosaïque reste affichée jusqu'à son apparition. Windows : règle la case « À la reprise, afficher l'écran d'ouverture de session ».",

    # --- Interface
    "gui.title": "{app} — Configuration",
    "gui.file_status": "Fichier : {path}",
    "btn.preview": "Aperçu",
    "tip.preview": ("Lance l'économiseur dans une fenêtre avec les réglages affichés "
                    "(même non enregistrés). Échap pour fermer. (F5)"),
    "btn.defaults": "Valeurs par défaut",
    "btn.revert": "Annuler les modifications",
    "btn.save": "Enregistrer",
    "menu.file": "&Fichier",
    "act.save": "&Enregistrer",
    "act.open_config": "Ouvrir le fichier de configuration",
    "act.open_cache": "Ouvrir le dossier du cache",
    "act.quit": "&Quitter",
    "menu.tools": "&Outils",
    "act.preview": "&Aperçu",
    "act.fullscreen": "Lancer en &plein écran",
    "act.index": "&Indexer maintenant",
    "act.reindex": "&Tout réanalyser",
    "act.desktop_entry": "Ajouter au menu des applications",
    "menu.language": "&Langue",
    "menu.help": "&Aide",
    "act.help": "&Aide",
    "act.options_ref": "Référence des &options",
    "act.license": "&Licence",
    "act.about": "À &propos",
    "dirs.add": "Ajouter…",
    "dirs.remove": "Retirer",
    "dirs.choose": "Choisir un répertoire d'images",
    "box.db": "Base d'images",
    "btn.index": "Indexer maintenant",
    "tip.index": ("Analyse les images nouvelles ou modifiées et retire celles qui ont "
                  "disparu (les réglages affichés sont enregistrés avant)."),
    "btn.reindex": "Tout réanalyser",
    "tip.reindex": ("Recalcule toutes les images (après un changement de format d'écran "
                    "ou de taille des vignettes)."),
    "db.status": "<b>{n}</b> image(s) dans la base — dernière mise à jour : {when}",
    "fmt.datetime": "%d/%m/%Y %H:%M",
    "db.never": "jamais",
    "box.autostart": "Lancement automatique",
    "auto.check": ("Lancer l'économiseur automatiquement après le délai d'inactivité "
                   "(à chaque ouverture de session)"),
    'auto.linux_info': "Mosaic Saver détecte lui-même l'inactivité (Wayland : KDE, Sway, Hyprland… ; GNOME ; X11) et démarre avec votre session via un service systemd utilisateur. État : <b>{state}</b>.",
    "auto.state_active": "activé et en fonctionnement",
    "auto.state_stopped": "activé mais arrêté",
    "auto.state_disabled": "désactivé",
    'auto.no_swayidle': "<span style='color:#c00'>L'inactivité ne peut pas être détectée dans cette session.</span> Installer swayidle peut aider : <code>{cmd}</code>.",
    "win.info": ("Windows lance lui-même l'écran de veille après le délai d'inactivité "
                 "(<i>Paramètres → Personnalisation → Écran de verrouillage → Écran de "
                 "veille</i>)."),
    "win.set_saver": "Définir comme écran de veille",
    "win.open_settings": "Paramètres d'écran de veille Windows…",
    "win.state_active": "<b style='color:green'>Mosaic Saver est l'écran de veille actif.</b>",
    "win.state_inactive": "Mosaic Saver n'est pas l'écran de veille actif.",
    "win.not_installed": ("Version non installée : utilisez l'installateur pour l'intégrer "
                          "aux écrans de veille Windows."),
    "help.title": "Aide — {app}",
    "help.guide": "Guide d'utilisation",
    "help.options": "Référence des options",
    "help.license": "Licence",
    "help.ref_title": "Référence des options",
    "help.hover_hint": 'Survolez une option pour afficher son aide ici. F1 : aide complète.',
    "about.title": "À propos de {app}",
    "about.desc": ("Économiseur d'écran à zoom infini en photomosaïque : une photo se "
                   "pixelise au fil du zoom et ses pixels deviennent d'autres photos de "
                   "même colorimétrie, puis l'une d'elles devient l'image suivante."),
    "about.license": "Logiciel à source ouverte distribué sous <b>licence PolyForm Noncommercial 1.0.0</b> : utilisation, copie, modification et redistribution gratuites pour tout usage non commercial (personnel, loisir, étude, recherche…) ainsi que pour toute association ou organisme caritatif, établissement d'enseignement, organisme de recherche publique, de santé, de protection de l'environnement ou administration, quel que soit son financement. Tout usage commercial nécessite l'accord des auteurs. Fourni « tel quel », sans garantie.",
    "about.credits": "Conçu par Denis Grenier, développé avec Claude AI (Anthropic).",
    "about.components": "Composants utilisés : pygame-ce / SDL2 (LGPL / zlib), Pillow (HPND), NumPy et SciPy (BSD), Qt 6 via PySide6 (LGPL), ou PyQt6 (GPL) s'il est déjà installé sur le système.",
    "err.invalid_title": "Réglages invalides",
    "err.tiles_order": ("« Début d'apparition des images » doit être inférieur à « Images "
                        "complètement visibles »."),
    "err.aspect": "Format d'écran invalide : « {a} » (exemple : 16:9).",
    "err.no_ext": "Aucune extension de fichier n'est acceptée.",
    "err.save_failed": "Enregistrement impossible :\n{e}",
    "info.no_dirs": ("Aucun répertoire d'images n'est indiqué : l'économiseur n'aura rien "
                     "à afficher."),
    "msg.saved": "Enregistré dans {path}",
    "msg.preview_failed": "Impossible de lancer l'aperçu.",
    "msg.index_done": "Indexation terminée",
    "msg.index_error": "Indexation en erreur (voir le journal)",
    "msg.systemctl_failed": "systemctl a échoué :\n{out}",
    "msg.desktop_added": "« Mosaic Saver » a été ajouté au menu des applications.\n({path})",
    "q.reindex_dirs": "Les répertoires ont changé. Mettre à jour la base d'images maintenant ?",
    "q.defaults": ("Remettre toutes les options à leur valeur par défaut ? (les répertoires "
                   "sont conservés ; rien n'est enregistré tant que vous ne cliquez pas sur "
                   "Enregistrer)"),
    "q.save_changes": "Enregistrer les modifications ?",
    "desktop.comment": "Configurer l'économiseur d'écran photomosaïque",

    # --- Indexation
    "idx.missing_dir": "répertoire introuvable : {d}",
    "idx.locked": "Une indexation est déjà en cours.",
    "idx.scanning": "Exploration de {n} répertoire(s)…",
    "idx.found": "{found} images trouvées, {todo} à analyser, {removed} supprimée(s).",
    "idx.scan_progress": "Recherche des images… {n} trouvée(s)",
    "idx.progress": "{done} / {total} images analysées",
    "idx.eta_wait": "estimation du temps restant…",
    "idx.eta_soon": "moins d'une minute restante",
    "idx.eta_min": "environ {n} min restante(s)",
    "idx.eta_hours": "environ {h} h {m} restantes",
    "idx.errors": "{n} erreur(s).",
    "idx.done": "Index à jour en {t} s ({path}).",

    # --- Économiseur
    "saver.load_error": "chargement impossible {key} : {e}",
    "saver.empty_title": "Mosaic Saver : aucune image dans la base",
    "saver.empty_hint": "Ouvrez la configuration pour choisir vos répertoires d'images.",
    "saver.indexing": "Analyse des images en cours… elles apparaîtront au prochain lancement.",

    # --- Ligne de commande
    "cli.description": "Économiseur d'écran à zoom infini en photomosaïque.",
    "cli.config": "fichier de configuration TOML",
    "cli.index": "analyse les répertoires et met à jour la base",
    "cli.force": "tout réanalyser",
    "cli.run": "lance l'économiseur en plein écran",
    "cli.window": "dans une fenêtre (Échap pour quitter)",
    "cli.record": "(debug) enregistre des images dans ce répertoire",
    "cli.duration": "(debug) durée en secondes",
    "cli.stats": '(debug) affiche la charge mesurée toutes les 5 s',
    "cli.preview": "aperçu dans une fenêtre",
    "cli.gui": "interface graphique de configuration",
    "cli.path": "affiche seulement le chemin du fichier de configuration",
    "cli.daemon": "(Linux) surveille l'inactivité et lance l'économiseur",
    "cli.screens": '(debug) simule N écrans dans des fenêtres',
    "cli.idle": "minutes d'inactivité",
    "cli.gui_unavailable": "Interface graphique indisponible ({e}).\nFichier : {path}",
    'daemon.need_swayidle': "l'inactivité ne peut pas être détectée dans cette session ; installer swayidle peut aider : {cmd}",
    "about.inspirations_title": 'Inspirations et œuvres antérieures',
    "about.inspirations_intro": "Le principe de la photomosaïque et du zoom infini a une longue histoire. Quelques œuvres et logiciels qui l'ont exploré avant Mosaic Saver :",
    "about.independent": 'Mosaic Saver est une réalisation indépendante : il ne reprend ni code, ni image, ni ressource de ces œuvres.',
    'btn.browse': 'Parcourir…',
    'act.welcome': 'Assistant de démarrage…',
    'welcome.title': 'Bienvenue dans {app}',
    'welcome.intro': "<b>Bienvenue !</b> Trois étapes et c'est prêt : choisissez le dossier de vos photos, {app} les analyse (quelques minutes la première fois), puis l'économiseur se lance tout seul quand l'ordinateur est inactif. Tout reste modifiable ensuite dans la configuration.",
    'welcome.folder': 'Dossier de photos',
    'welcome.auto': "Lancer l'économiseur automatiquement quand l'ordinateur est inactif",
    'welcome.note': "Conseil : plus il y a de photos (et de couleurs variées), plus la mosaïque est belle. Quelques milliers, c'est idéal ; les sous-dossiers sont inclus.",
    'welcome.start': 'Commencer',
    'welcome.later': 'Plus tard',
    'welcome.bad_folder': "Ce dossier n'existe pas.",
    'welcome.done': "Vos photos sont prêtes. Un aperçu va s'ouvrir dans une fenêtre : Espace pour zoomer tout de suite, Échap pour le fermer.",
    'about.charity': '❤ Si vous aimez ce logiciel, plutôt que de me payer une bière, je vous propose de verser quelque chose à une association caritative de votre choix.',
}
