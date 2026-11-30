# Publier Mosaic Saver

Ce guide va de zéro à une version téléchargeable sur GitHub, puis présente sa soumission à **winget** (Windows) et à **AppImageHub** (Linux). Le dépôt est <https://github.com/TerreFroide/mosaicsaver> (l'étape 1 est déjà faite) ; dans les commandes, `UTILISATEUR` = `TerreFroide`.

## 1. Dépôt GitHub (une seule fois)

1. Créez un compte sur <https://github.com>. Dans *Settings → Emails*, cochez **Keep my email addresses private**. GitHub vous attribue alors une adresse du type `12345+UTILISATEUR@users.noreply.github.com` : utilisez-la pour signer vos commits, pour que votre adresse personnelle n'apparaisse pas publiquement dans l'historique.
2. Créez un dépôt **public** vide nommé `mosaicsaver`, sans README, sans licence et sans .gitignore : le projet les contient déjà.
3. Depuis le dossier du projet :
   ```sh
   git config user.name  "Denis Grenier"
   git config user.email "12345+UTILISATEUR@users.noreply.github.com"
   git remote add origin https://github.com/UTILISATEUR/mosaicsaver.git
   git push -u origin main
   ```
   Pour s'authentifier, le plus simple est l'outil `gh` (`gh auth login`), ou un *Personal access token* utilisé comme mot de passe.

## 2. Publier une version

```sh
python3 packaging/prepare_release.py version 0.1.0   # met le numéro à jour partout (inutile pour 0.1.0)
git commit -am "Version 0.1.0"                        # seulement si quelque chose a changé
git tag v0.1.0
git push --tags
```

L'onglet **Actions** du dépôt montre alors la construction, qui dure environ 15 minutes. À la fin, la page **Releases** contient :
- `MosaicSaver-Setup-0.1.0.exe` (Windows) ;
- `MosaicSaver-0.1.0-x86_64.AppImage` (Linux).

**Testez ces deux fichiers** avant toute soumission, de préférence sur une machine ou dans une machine virtuelle « neuve ».

## 3. Générer les fichiers de soumission

```sh
python3 packaging/prepare_release.py submit --repo UTILISATEUR/mosaicsaver
```

Cette commande calcule l'empreinte SHA-256 de l'installateur publié, puis crée :
- `dist/submit/winget/manifests/d/DenisGrenier/MosaicSaver/0.1.0/` : 4 fichiers YAML ;
- `dist/submit/appimagehub/data/MosaicSaver` : une ligne, l'adresse du dépôt.

## 4. winget (Windows)

1. Sur GitHub, faites un *fork* de <https://github.com/microsoft/winget-pkgs>.
2. Copiez le dossier `manifests/d/DenisGrenier/MosaicSaver/0.1.0/` au même emplacement dans votre fork, dans une nouvelle branche. L'interface web de GitHub le permet : *Add file → Upload files*.
3. Ouvrez une *Pull Request* vers `microsoft/winget-pkgs`. Un robot valide les manifestes, puis installe et analyse le logiciel. Un modérateur fusionne ensuite, en général sous quelques jours.
4. Ensuite, n'importe qui peut taper `winget install DenisGrenier.MosaicSaver` (ou `winget install mosaicsaver`).

Il est conseillé de vérifier les fichiers avant la Pull Request, depuis un PC Windows :
```powershell
winget validate --manifest <dossier 0.1.0>
winget install --manifest <dossier 0.1.0>   # installation de test
```
(La seconde commande nécessite `winget settings --enable LocalManifestFiles`, en administrateur.)

Pour les versions suivantes, il suffit de refaire les étapes 2 à 4 avec le nouveau numéro.

## 5. AppImageHub (Linux)

1. Faites un *fork* de <https://github.com/AppImage/appimage.github.io>.
2. Ajoutez le fichier `data/MosaicSaver`, généré à l'étape 3, à votre fork.
3. Ouvrez une *Pull Request*. Le robot d'AppImageHub télécharge la dernière AppImage de vos Releases, la lance sur un système de test et fait une capture d'écran, puis un mainteneur fusionne.

Les versions suivantes sont détectées automatiquement : il n'y a rien à refaire.

La fiche reprend les captures d'écran déclarées dans `linux/mosaicsaver.metainfo.xml` (fichiers `docs/screenshot-*`, depuis la version 0.2.0). Pour les changer, remplacez ces fichiers par des images réalisées avec des photos **publiables** (ni visage reconnaissable ni texte privé lisible), puis publiez une nouvelle version.

## 6. Autres vitrines (facultatif)

- **KDE Store** (<https://store.kde.org>) : créez un compte et un « produit » de type *AppImage*, et mettez le lien de la Release. Il apparaît alors dans Discover.
- **Softpedia, MajorGeeks, Clubic/01net** : formulaires de soumission de logiciel, avec le lien de la Release.
- Attention : une fois un fichier publié, il peut être copié ou archivé ailleurs, même s'il est retiré plus tard.

## Ce qui est automatique et ce qui ne l'est pas

| Étape | Automatique ? |
|---|---|
| Construction des installateurs à chaque étiquette `v*` | oui (GitHub Actions) |
| Publication sur la page Releases | oui |
| Mise à jour sur AppImageHub | oui, après la première Pull Request |
| Mise à jour sur winget | non : une Pull Request par version (étapes 3 et 4) |
| Signature de l'installateur Windows | non : pas encore en place (voir le README) |
