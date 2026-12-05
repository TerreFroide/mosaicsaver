#!/usr/bin/env python3
# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Outils de publication (Python standard uniquement).

  python3 packaging/prepare_release.py version 0.2.0
      Met le numéro de version à jour partout (programme, installateur Windows,
      ressources de l'exécutable, fiche AppStream).

  python3 packaging/prepare_release.py submit --repo UTILISATEUR/DEPOT
      Après la publication d'une Release GitHub (étiquette vX.Y.Z), génère dans
      dist/submit/ :
        - les manifestes winget (empreinte SHA-256 de l'installateur incluse) ;
        - le fichier à proposer à AppImageHub.
      Voir packaging/PUBLIER.md pour l'envoi.
"""
import argparse
import datetime
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG_ID = "DenisGrenier.MosaicSaver"
INNO_APPID = "{6F3B2C1E-8A4D-4E5B-9C7A-2D1E0F4B5A69}"
SCHEMA = "1.28.0"


def current_version():
    return re.search(r'__version__ = "(.+)"', (ROOT / "mosaicsaver/__init__.py").read_text(encoding="utf-8")).group(1)


def sub(path, pattern, repl, count=1):
    p = ROOT / path
    s = p.read_text(encoding="utf-8-sig" if path.endswith(".iss") else "utf-8")
    s2, n = re.subn(pattern, repl, s, count=count)
    if n == 0:
        sys.exit(f"{path}: motif introuvable : {pattern}")
    # installer.iss reste en UTF-8 avec BOM (exigé par Inno Setup pour les accents) ;
    # newline="\n" : garder les fins de ligne LF du dépôt, même sous Windows
    p.write_text(s2, encoding="utf-8-sig" if path.endswith(".iss") else "utf-8", newline="\n")


def set_version(v):
    if not re.fullmatch(r"\d+\.\d+\.\d+", v):
        sys.exit("version attendue : X.Y.Z")
    t = tuple(int(x) for x in v.split(".")) + (0,)
    sub("mosaicsaver/__init__.py", r'__version__ = ".*"', f'__version__ = "{v}"')
    sub("windows/installer.iss", r'#define AppVersion ".*"', f'#define AppVersion "{v}"')
    sub("windows/version_info.txt", r"filevers=\([^)]*\), prodvers=\([^)]*\)",
        f"filevers={t}, prodvers={t}")
    sub("windows/version_info.txt", r"'(File|Product)Version', '[^']*'", rf"'\1Version', '{v}'", 2)
    today = datetime.date.today().isoformat()
    meta = ROOT / "linux/mosaicsaver.metainfo.xml"
    if f'version="{v}"' not in meta.read_text(encoding="utf-8"):
        sub("linux/mosaicsaver.metainfo.xml", r"<releases>\n",
            f'<releases>\n    <release version="{v}" date="{today}"/>\n')
    print(f"Version {v}. Ensuite : git commit -am 'Version {v}' && git tag v{v} && git push --tags")


def asset_sha256(repo, tag, name):
    """Empreinte d'un fichier de la Release et date de publication de celle-ci.

    L'empreinte vient de l'API GitHub, sinon du téléchargement du fichier ;
    la date vient de l'API, sinon c'est la date du jour."""
    date = datetime.date.today().isoformat()
    url = f"https://github.com/{repo}/releases/download/{tag}/{name}"
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}",
                                     headers={"Accept": "application/vnd.github+json",
                                              "User-Agent": "mosaicsaver-release-tool"})
        with urllib.request.urlopen(req, timeout=30) as r:
            rel = json.load(r)
        if rel.get("published_at"):
            date = rel["published_at"][:10]
        for a in rel.get("assets", []):
            if a["name"] == name and str(a.get("digest", "")).startswith("sha256:"):
                return url, a["digest"].split(":", 1)[1].upper(), date
    except Exception as e:
        print(f"(API GitHub indisponible : {e} ; téléchargement du fichier)")
    h = hashlib.sha256()
    req = urllib.request.Request(url, headers={"User-Agent": "mosaicsaver-release-tool"})
    with urllib.request.urlopen(req, timeout=300) as r:
        for chunk in iter(lambda: r.read(1 << 20), b""):
            h.update(chunk)
    return url, h.hexdigest().upper(), date


def winget(repo, v, out):
    url, sha, date = asset_sha256(repo, f"v{v}", f"MosaicSaver-Setup-{v}.exe")
    d = out / "winget" / "manifests" / "d" / "DenisGrenier" / "MosaicSaver" / v
    d.mkdir(parents=True, exist_ok=True)
    head = "# yaml-language-server: $schema=https://aka.ms/winget-manifest.{}.%s.schema.json\n\n" % SCHEMA
    home = f"https://github.com/{repo}"
    common = f"PackageIdentifier: {PKG_ID}\nPackageVersion: {v}\n"
    files = {
        f"{PKG_ID}.yaml": head.format("version") + common +
            f"DefaultLocale: en-US\nManifestType: version\nManifestVersion: {SCHEMA}\n",
        f"{PKG_ID}.installer.yaml": head.format("installer") + common + f"""\
InstallerLocale: en-US
Platform:
- Windows.Desktop
MinimumOSVersion: 10.0.17763.0
InstallerType: inno
Scope: user
InstallModes:
- interactive
- silent
- silentWithProgress
UpgradeBehavior: install
ProductCode: '{INNO_APPID}_is1'
ReleaseDate: {date}
Installers:
- Architecture: x64
  InstallerUrl: {url}
  InstallerSha256: {sha}
ManifestType: installer
ManifestVersion: {SCHEMA}
""",
        f"{PKG_ID}.locale.en-US.yaml": head.format("defaultLocale") + common + f"""\
PackageLocale: en-US
Publisher: Denis Grenier & Claude AI (Anthropic)
PublisherUrl: {home}
PublisherSupportUrl: {home}/issues
Author: Denis Grenier & Claude AI (Anthropic)
PackageName: Mosaic Saver
PackageUrl: {home}
License: PolyForm Noncommercial 1.0.0
LicenseUrl: {home}/blob/main/LICENSE
Copyright: Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
ShortDescription: Screen saver with an infinite photo-mosaic zoom made from your own photos.
Description: |-
  Mosaic Saver shows one of your photos, then zooms into it endlessly: the photo becomes
  pixelated and each "pixel" turns into another of your photos with a matching color.
  A getting-started assistant asks for your photo folder. Interface in 10 languages,
  multi-monitor support. Free for non-commercial use and for charitable organizations.
Moniker: mosaicsaver
Tags:
- screensaver
- screen-saver
- photo
- mosaic
- photomosaic
- zoom
ReleaseNotesUrl: {home}/releases/tag/v{v}
ManifestType: defaultLocale
ManifestVersion: {SCHEMA}
""",
        f"{PKG_ID}.locale.fr-FR.yaml": head.format("locale") + common + f"""\
PackageLocale: fr-FR
Publisher: Denis Grenier & Claude AI (Anthropic)
PackageName: Mosaic Saver
License: PolyForm Noncommercial 1.0.0
ShortDescription: Économiseur d'écran à zoom infini en photomosaïque, réalisé avec vos propres photos.
Description: |-
  Mosaic Saver affiche une de vos photos puis zoome dedans sans fin : la photo se pixelise
  et chaque « pixel » devient une autre de vos photos de couleur proche. Un assistant
  demande le dossier de photos. Interface en 10 langues, multi-écran. Gratuit pour un
  usage non commercial et pour les organisations caritatives.
Tags:
- economiseur-ecran
- ecran-de-veille
- photo
- mosaique
ManifestType: locale
ManifestVersion: {SCHEMA}
""",
    }
    for name, text in files.items():
        (d / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"winget : {d}")


def appimagehub(repo, out):
    d = out / "appimagehub" / "data"
    d.mkdir(parents=True, exist_ok=True)
    # format AppImageHub : un fichier par application, contenant l'adresse du dépôt GitHub
    (d / "MosaicSaver").write_text(f"https://github.com/{repo}\n", encoding="utf-8", newline="\n")
    print(f"AppImageHub : {d / 'MosaicSaver'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("version")
    p.add_argument("version")
    p = sp.add_parser("submit")
    p.add_argument("--repo", required=True, help="UTILISATEUR/DEPOT sur GitHub")
    p.add_argument("--version", default=current_version())
    a = ap.parse_args()
    if a.cmd == "version":
        set_version(a.version)
    else:
        out = ROOT / "dist" / "submit"
        winget(a.repo, a.version, out)
        appimagehub(a.repo, out)


if __name__ == "__main__":
    main()
