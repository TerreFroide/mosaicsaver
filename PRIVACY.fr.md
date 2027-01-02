# Politique de confidentialité de Mosaic Saver

*[English version](PRIVACY.md)*

Date d'entrée en vigueur : 2 janvier 2027. S'applique à Mosaic Saver pour Windows et Linux, publié par Denis Grenier.

## En bref

Mosaic Saver fonctionne entièrement sur votre ordinateur. Il n'a ni compte, ni publicité, ni télémétrie, ni mesure d'audience, ni rapport de plantage, ni recherche de mise à jour, et aucune de ses fonctions n'envoie vos photos ou d'autres données sur le réseau. L'éditeur ne reçoit rien du logiciel.

## Ce que le logiciel lit

Mosaic Saver lit les fichiers image des dossiers que vous choisissez, et de leurs sous-dossiers si cette option est active. L'assistant de premier lancement propose votre dossier Images. Les photos sont ouvertes en lecture seule : elles ne sont jamais modifiées, déplacées ni supprimées.

Il lit aussi les informations techniques nécessaires à son fonctionnement : taille des écrans, langue du système et, sous Linux, inactivité de la session.

## Ce que le logiciel enregistre

Tout ce qui suit reste dans votre profil utilisateur.

| Données | Contenu | Windows | Linux |
|---|---|---|---|
| Base d'images (`index.sqlite`) | Pour chaque photo : chemin du fichier, date de modification, taille du fichier, dimensions, couleur moyenne, contraste et chemin de la vignette. Aussi le format de l'écran et la date de la dernière mise à jour. | `%LOCALAPPDATA%\mosaicsaver\` | `~/.cache/mosaicsaver/` |
| Vignettes (`thumbs`) | Une copie réduite de chaque photo. Les données EXIF, dont l'appareil et la position GPS, ne sont pas copiées. Un commentaire texte intégré au fichier image peut être conservé. | même dossier | même dossier |
| Fichiers de travail | Les réglages du dernier aperçu, et un fichier verrou pendant l'indexation. | même dossier | même dossier |
| Réglages (`config.toml`) | Vos options, dont les dossiers choisis. | `%APPDATA%\mosaicsaver\` | `~/.config/mosaicsaver/` |

**Réglages de l'écran de veille Windows** : si vous définissez Mosaic Saver comme écran de veille, son emplacement, le délai et le choix « À la reprise, demander l'ouverture de session » sont enregistrés dans les réglages Windows habituels de votre compte (`HKEY_CURRENT_USER\Control Panel\Desktop`).

**Démarrage et menu sous Linux** : selon vos choix, un service utilisateur (`~/.config/systemd/user/mosaicsaver.service`), une entrée de menu et une icône (dans `~/.local/share/`) sont créés. Les messages d'erreur du service peuvent apparaître dans le journal du système et contenir des noms de fichiers ou de dossiers.

« Verrouiller à la sortie » demande au système de verrouiller la session. Mosaic Saver ne voit et n'enregistre jamais votre mot de passe.

## Transmission et partage

Mosaic Saver ne transmet rien et ne partage rien avec l'éditeur ou des tiers. Certaines actions extérieures au logiciel lui-même peuvent utiliser le réseau :
- si votre dossier de photos est sur un lecteur réseau ou synchronisé par un service en ligne comme OneDrive, la lecture des photos peut amener ce service à les télécharger, selon sa propre politique de confidentialité ;
- les liens de l'aide s'ouvrent dans votre navigateur, seulement quand vous cliquez dessus ;
- le téléchargement du logiciel, par exemple depuis GitHub ou avec winget, relève des politiques de ces services.

Si vos propres outils de sauvegarde ou de synchronisation couvrent les dossiers ci-dessus, ils peuvent copier ces données.

## Conservation et suppression

Les données sont conservées jusqu'à ce que vous les supprimiez ; elles n'expirent pas automatiquement. Quand une photo est supprimée ou que son dossier est retiré des réglages, son entrée dans la base et sa vignette sont effacées à la mise à jour suivante de la base.

Pour tout supprimer :
- **Windows** : désinstallez Mosaic Saver et répondez *Oui* à la question sur la suppression de ses données internes. La réponse par défaut est *Non*, et une désinstallation silencieuse conserve les données. Vous pouvez aussi effacer à la main les deux dossiers ci-dessus.
- **Linux** : désactivez le démarrage automatique dans l'onglet *Démarrage*, puis effacez les dossiers et fichiers ci-dessus, ainsi que l'AppImage.

Ces suppressions ne touchent jamais vos photos.

## Sécurité

Mosaic Saver ne chiffre pas la base, les vignettes ni les réglages. Ils sont protégés par les droits d'accès de votre compte utilisateur, et par le chiffrement du disque si vous l'utilisez. Toute personne ayant accès à votre compte ou à ces dossiers peut voir les vignettes et les noms de fichiers.

L'économiseur affiche vos photos sur vos écrans : les personnes à proximité peuvent les voir. Choisissez des dossiers dont le contenu peut être montré.

## Vos moyens de contrôle

Vous pouvez à tout moment :
- choisir, changer ou retirer les dossiers de photos, et inclure ou non les sous-dossiers ;
- désactiver la mise à jour périodique au lancement de l'économiseur (option *Mise à jour automatique* à 0) ;
- désactiver le démarrage automatique ;
- ouvrir, depuis le menu de l'application, le dossier qui contient la base et les vignettes, et effacer son contenu.

## Modifications et contact

Les modifications de cette politique sont publiées sur cette page, et son historique est public dans le [dépôt GitHub](https://github.com/TerreFroide/mosaicsaver/commits/main/PRIVACY.fr.md).

Pour toute question, ouvrez un [ticket sur GitHub](https://github.com/TerreFroide/mosaicsaver/issues). Les tickets sont publics : n'y mettez ni photos ni informations personnelles.
