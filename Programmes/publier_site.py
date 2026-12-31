# -*- coding: utf-8 -*-
from datetime import datetime
import ftplib
import hashlib
import html as html_lib
import io
import json
import re
import ssl
import unicodedata
from pathlib import Path
import tkinter as tk
from tkinter import simpledialog
import keyring

FTP_HOST = "ftpperso.free.fr"
FTP_PORT = 21
KEYRING_SERVICE = "Site_Perso_Free"
SITE_URL = "https://" + "benoit-foltz.pages-perso.free.fr"
FICHIER_CONTRIBUTIONS = "contributions_recues.txt"

SCRIPT_DIR = Path(__file__).resolve().parent
LOCAL_DIR = SCRIPT_DIR.parent / "WWW"
STATE_FILE = SCRIPT_DIR / ".deploy_state.json"
ARCHIVE_CONTRIBUTIONS = SCRIPT_DIR / "contributions_archive.txt"

IGNORE = {
    ".git",
    ".vscode",
    "__pycache__",
    "publier_site.py",
    ".deploy_state.json",
}

# Dossiers sur Free à ne jamais supprimer (même s'ils sont absents de WWW/)
PROTECTED_PREFIXES = ("infolettre_", "stats", "cgi-bin", "contributions_recues.txt")

PAGES_PRINCIPALES_PARCOURS_1 = {
    "programme_crpe.html",
    "notions.html",
    "annales.html",
    "outils.html",
}

# Sous-titres par défaut si une page n'a pas encore de <meta name="catalogue-parcours">
DEFAUT_PARCOURS = {
    "parcours_1": "Se préparer au concours • Mathématiques & Numérique",
    "parcours_2": "Conduire sa classe • Mathématiques & Didactique",
    "parcours_3": "Continuer à se former • Culture & Outils",
}

# Entrées fixes pour les outils interactifs TNI / VPI (détectés automatiquement s'ils existent dans WWW/outils/)
OUTILS_INTERACTIFS = [
    {
        "dossier": "glisse_nombre_cycle2",
        "titre": "Glisse-nombre (Cycle 2)",
        "parcours": "Continuer à se former • Outil interactif TNI / VPI",
        "url": "outils/glisse_nombre_cycle2/index.html",
        "motsCles": "glisse nombre glisse-nombre cycle 2 cp ce1 ce2 numeration multiplier diviser par 10 100 1000 tni vpi manipulation outil interactif",
    },
    {
        "dossier": "glisse_nombre_cycle3",
        "titre": "Glisse-nombre (Cycle 3)",
        "parcours": "Continuer à se former • Outil interactif TNI / VPI",
        "url": "outils/glisse_nombre_cycle3/index.html",
        "motsCles": "glisse nombre glisse-nombre cycle 3 cm1 cm2 6e nombres decimaux virgule multiplier diviser par 10 100 1000 tni vpi manipulation outil interactif",
    },
    {
        "dossier": "glisse_mesure",
        "titre": "Glisse-mesure (Conversions)",
        "parcours": "Continuer à se former • Outil interactif TNI / VPI",
        "url": "outils/glisse_mesure/index.html",
        "motsCles": "glisse mesure glisse-mesure grandeurs mesures conversion tableau longueur masse contenance metre gramme litre cycle 2 cycle 3 tni vpi outil interactif",
    },
]


def est_protege(chemin_relatif: str) -> bool:
    """Vérifie si le chemin appartient à un dossier protégé sur le serveur."""
    return any(
        part.lower().startswith(PROTECTED_PREFIXES)
        for part in Path(chemin_relatif).parts
    )


def normaliser_mots_cles(texte: str) -> str:
    """Supprime les accents, la ponctuation et les doublons pour le moteur de recherche."""
    texte = html_lib.unescape(texte).lower()
    texte = "".join(
        c
        for c in unicodedata.normalize("NFD", texte)
        if unicodedata.category(c) != "Mn"
    )
    mots = re.findall(r"[a-z0-9\+\-]+", texte)
    mots_uniques = list(dict.fromkeys(m for m in mots if len(m) > 1))
    return " ".join(mots_uniques)


def extraire_meta(contenu: str, nom: str) -> str:
    """Extrait l'attribut content d'une balise <meta name='...'> quel que soit l'ordre des attributs."""
    pattern = re.compile(
        rf'<meta\b[^>]*\bname=["\']{re.escape(nom)}["\'][^>]*>',
        re.IGNORECASE | re.DOTALL,
    )
    match = pattern.search(contenu)
    if not match:
        return ""
    content_match = re.search(
        r'\bcontent=["\'](.*?)["\']', match.group(0), re.IGNORECASE | re.DOTALL
    )
    return html_lib.unescape(content_match.group(1)).strip() if content_match else ""


def charger_catalogue_existant(catalogue_path: Path) -> dict[str, dict[str, str]]:
    """Récupère les entrées actuelles de catalogue.js pour préserver les pages déjà créées."""
    if not catalogue_path.is_file():
        return {}
    contenu = catalogue_path.read_text(encoding="utf-8")
    bloc_pattern = re.compile(
        r'\{\s*titre:\s*"(.*?)",\s*parcours:\s*"(.*?)",\s*url:\s*"(.*?)",\s*motsCles:\s*"(.*?)",?\s*\}',
        re.DOTALL,
    )
    existant: dict[str, dict[str, str]] = {}
    for m in bloc_pattern.finditer(contenu):
        existant[m.group(3)] = {
            "titre": m.group(1),
            "parcours": m.group(2),
            "url": m.group(3),
            "motsCles": m.group(4),
        }
    return existant


def generer_catalogue() -> None:
    """Met à jour automatiquement WWW/js/catalogue.js (ou WWW/catalogue.js)."""
    catalogue_path = (
        LOCAL_DIR / "js" / "catalogue.js"
        if (LOCAL_DIR / "js").is_dir()
        else LOCAL_DIR / "catalogue.js"
    )
    existant = charger_catalogue_existant(catalogue_path)

    html_dir = LOCAL_DIR / "html"
    if not html_dir.is_dir():
        return

    sections = {
        "parcours_1": ("1. PARCOURS 1 — SE PRÉPARER AU CONCOURS", []),
        "parcours_2": ("2. PARCOURS 2 — CONDUIRE SA CLASSE", []),
        "parcours_3": ("3. PARCOURS 3 — CONTINUER À SE FORMER", []),
    }

    for fichier in sorted(html_dir.rglob("*.html")):
        rel_url = fichier.relative_to(LOCAL_DIR).as_posix()
        dossier_parcours = next(
            (p for p in sections if p in fichier.parts), "parcours_1"
        )
        contenu = fichier.read_text(encoding="utf-8")

        # 1. Titre depuis <h1> (ou repli sur le catalogue existant)
        h1_match = re.search(r"<h1[^>]*>(.*?)</h1>", contenu, re.IGNORECASE | re.DOTALL)
        titre_h1 = (
            html_lib.unescape(re.sub(r"<[^>]+>", "", h1_match.group(1))).strip()
            if h1_match
            else ""
        )
        ancien = existant.get(rel_url, {})
        titre = titre_h1 or ancien.get("titre", fichier.stem)

        # 2. Parcours depuis <meta name="catalogue-parcours"> (ou repli sur l'existant)
        meta_parcours = extraire_meta(contenu, "catalogue-parcours")
        parcours = (
            meta_parcours
            or ancien.get("parcours")
            or DEFAUT_PARCOURS.get(dossier_parcours, "")
        )

        # 3. Mots-clés : fusion de l'existant + <meta name="keywords"> + textes des boutons de la page
        meta_keywords = extraire_meta(contenu, "keywords")
        spans = " ".join(
            re.findall(r"<span>(.*?)</span>", contenu, re.IGNORECASE | re.DOTALL)
        )
        source_mots = f"{ancien.get('motsCles', '')} {meta_keywords} {titre} {spans}"
        mots_cles = normaliser_mots_cles(source_mots)

        sections[dossier_parcours][1].append(
            {
                "titre": titre,
                "parcours": parcours,
                "url": rel_url,
                "motsCles": mots_cles,
            }
        )

    # 4. Ajout des outils interactifs TNI / VPI présents dans WWW/outils/
    items_outils = []
    for outil in OUTILS_INTERACTIFS:
        outil_index = LOCAL_DIR / outil["url"]
        if outil_index.is_file():
            ancien = existant.get(outil["url"], {})
            mots_fusion = f"{ancien.get('motsCles', '')} {outil['motsCles']}"
            items_outils.append(
                {
                    "titre": ancien.get("titre", outil["titre"]),
                    "parcours": ancien.get("parcours", outil["parcours"]),
                    "url": outil["url"],
                    "motsCles": normaliser_mots_cles(mots_fusion),
                }
            )

    lignes = [
        "// Fichier généré automatiquement par publier_site.py",
        "const catalogueRessources = [",
    ]
    for titre_section, items in sections.values():
        if not items:
            continue
        lignes.extend(
            [
                "  // =========================================================================",
                f"  // {titre_section}",
                "  // =========================================================================",
            ]
        )
        for item in items:
            t = item["titre"].replace('"', '\\"')
            p = item["parcours"].replace('"', '\\"')
            u = item["url"]
            m = item["motsCles"].replace('"', '\\"')
            lignes.extend(
                [
                    "  {",
                    f'    titre: "{t}",',
                    f'    parcours: "{p}",',
                    f'    url: "{u}",',
                    f'    motsCles: "{m}",',
                    "  },",
                ]
            )

    if items_outils:
        lignes.extend(
            [
                "  // =========================================================================",
                "  // 4. OUTILS INTERACTIFS TNI / VPI",
                "  // =========================================================================",
            ]
        )
        for item in items_outils:
            t = item["titre"].replace('"', '\\"')
            p = item["parcours"].replace('"', '\\"')
            u = item["url"]
            m = item["motsCles"].replace('"', '\\"')
            lignes.extend(
                [
                    "  {",
                    f'    titre: "{t}",',
                    f'    parcours: "{p}",',
                    f'    url: "{u}",',
                    f'    motsCles: "{m}",',
                    "  },",
                ]
            )

    lignes.append("];")
    nouveau_contenu = "\n".join(lignes) + "\n"

    if not catalogue_path.is_file() or catalogue_path.read_text(encoding="utf-8") != nouveau_contenu:
        catalogue_path.parent.mkdir(parents=True, exist_ok=True)
        catalogue_path.write_text(nouveau_contenu, encoding="utf-8")
        total = sum(len(items) for _, items in sections.values()) + len(items_outils)
        print(f"Catalogue mis à jour ({total} ressources).")


def generer_sitemap() -> None:
    """Génère automatiquement WWW/sitemap.xml avec la date de dernière modification."""
    entrees: list[tuple[str, str, str]] = []

    index_file = LOCAL_DIR / "index.html"
    date_index = datetime.fromtimestamp(
        index_file.stat().st_mtime if index_file.is_file() else datetime.now().timestamp()
    ).strftime("%Y-%m-%d")
    entrees.append((f"{SITE_URL}/", date_index, "1.0"))

    proposer_file = LOCAL_DIR / "proposer.php"
    if proposer_file.is_file():
        date_prop = datetime.fromtimestamp(proposer_file.stat().st_mtime).strftime("%Y-%m-%d")
        entrees.append((f"{SITE_URL}/proposer.php", date_prop, "0.5"))

    html_dir = LOCAL_DIR / "html"
    if html_dir.is_dir():
        for fichier in sorted(html_dir.rglob("*.html")):
            rel = fichier.relative_to(LOCAL_DIR).as_posix()
            lastmod = datetime.fromtimestamp(fichier.stat().st_mtime).strftime("%Y-%m-%d")
            priorite = (
                "0.7"
                if ("parcours_1" in rel and fichier.name not in PAGES_PRINCIPALES_PARCOURS_1)
                else "0.8"
            )
            entrees.append((f"{SITE_URL}/{rel}", lastmod, priorite))

    outils_dir = LOCAL_DIR / "outils"
    if outils_dir.is_dir():
        for fichier in sorted(outils_dir.glob("*/index.html")):
            rel = fichier.relative_to(LOCAL_DIR).as_posix()
            lastmod = datetime.fromtimestamp(fichier.stat().st_mtime).strftime("%Y-%m-%d")
            entrees.append((f"{SITE_URL}/{rel}", lastmod, "0.7"))

    lignes = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.' + 'sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, lastmod, priorite in entrees:
        lignes.extend(
            [
                "  <url>",
                f"    <loc>{loc}</loc>",
                f"    <lastmod>{lastmod}</lastmod>",
                f"    <priority>{priorite}</priority>",
                "  </url>",
            ]
        )
    lignes.append("</urlset>")

    nouveau_contenu = "\n".join(lignes) + "\n"
    sitemap_path = LOCAL_DIR / "sitemap.xml"

    if not sitemap_path.is_file() or sitemap_path.read_text(encoding="utf-8") != nouveau_contenu:
        sitemap_path.write_text(nouveau_contenu, encoding="utf-8")
        print(f"Sitemap mis à jour ({len(entrees)} URLs).")


def obtenir_identifiants_ftp() -> tuple[str, str] | None:
    """Récupère les identifiants FTP depuis le gestionnaire Windows."""
    root = tk.Tk()
    root.withdraw()

    try:
        identifiant = keyring.get_password(KEYRING_SERVICE, "identifiant")
        if not identifiant:
            identifiant = simpledialog.askstring(
                "Connexion FTP", "Identifiant FTP Free :"
            )
            if not identifiant:
                return None
            keyring.set_password(KEYRING_SERVICE, "identifiant", identifiant)

        mot_de_passe = keyring.get_password(KEYRING_SERVICE, identifiant)
        if not mot_de_passe:
            mot_de_passe = simpledialog.askstring(
                "Connexion FTP", "Mot de passe FTP Free :", show="*"
            )
            if not mot_de_passe:
                return None
            keyring.set_password(KEYRING_SERVICE, identifiant, mot_de_passe)

        return identifiant, mot_de_passe
    finally:
        root.destroy()


def calculer_empreinte(fichier: Path) -> str:
    """Calcule une empreinte MD5 rapide du contenu du fichier."""
    return hashlib.md5(fichier.read_bytes()).hexdigest()


def charger_etat() -> dict[str, str]:
    if STATE_FILE.is_file():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def sauvegarder_etat(etat: dict[str, str]) -> None:
    STATE_FILE.write_text(json.dumps(etat, indent=2), encoding="utf-8")


def verifier_contributions_ftp(ftp: ftplib.FTP_TLS, vider_apres_lecture: bool = True) -> None:
    """Télécharge, affiche et archive les contributions reçues sur Free."""
    ftp.cwd("/")
    tampon = io.BytesIO()
    try:
        ftp.retrbinary(f"RETR {FICHIER_CONTRIBUTIONS}", tampon.write)
    except ftplib.error_perm:
        return

    contenu = tampon.getvalue().decode("utf-8", errors="replace").strip()
    if not contenu:
        return

    print("\n" + "=" * 65)
    print("NOUVELLES CONTRIBUTIONS / SIGNALEMENTS REÇUS :")
    print("=" * 65 + "\n")
    print(contenu)

    horodatage = datetime.now().strftime("%d/%m/%Y à %H:%M")
    with ARCHIVE_CONTRIBUTIONS.open("a", encoding="utf-8") as f:
        f.write(f"--- Récupéré le {horodatage} ---\n{contenu}\n\n")
    print(f"Messages archivés localement dans : {ARCHIVE_CONTRIBUTIONS}")

    if vider_apres_lecture:
        ftp.storbinary(f"STOR {FICHIER_CONTRIBUTIONS}", io.BytesIO(b""))
        print("Fichier distant vidé sur Free (prêt pour les prochains messages).\n")


def publier_site(forcer_tout: bool = False) -> None:
    """Synchronise les ajouts, modifications et suppressions de WWW/ vers Free."""
    if not LOCAL_DIR.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {LOCAL_DIR}")

    # 0. Mise à jour automatique du catalogue et du sitemap avant l'analyse MD5
    generer_catalogue()
    generer_sitemap()

    ancien_etat = {} if forcer_tout else charger_etat()
    nouvel_etat: dict[str, str] = {}
    fichiers_a_envoyer: list[Path] = []

    # 1. Analyse locale de WWW/
    for element in LOCAL_DIR.rglob("*"):
        if any(
            part in IGNORE or part.startswith(".")
            for part in element.relative_to(LOCAL_DIR).parts
        ):
            continue

        if element.is_file():
            rel_path = element.relative_to(LOCAL_DIR).as_posix()
            empreinte = calculer_empreinte(element)
            nouvel_etat[rel_path] = empreinte

            if ancien_etat.get(rel_path) != empreinte:
                fichiers_a_envoyer.append(element)

    # 2. Détection des fichiers supprimés de WWW/ (hors dossiers protégés)
    fichiers_a_supprimer = [
        chemin
        for chemin in ancien_etat
        if chemin not in nouvel_etat and not est_protege(chemin)
    ]

    # 3. Connexion FTP uniquement s'il y a des opérations à effectuer
    identifiants = obtenir_identifiants_ftp()
    if identifiants is None:
        raise RuntimeError("Publication annulée : identifiants non renseignés.")

    identifiant, mot_de_passe = identifiants
    ftp = ftplib.FTP_TLS(context=ssl.create_default_context())

    try:
        ftp.connect(FTP_HOST, FTP_PORT, timeout=30)
        ftp.auth()
        ftp.login(identifiant, mot_de_passe)
        ftp.prot_p()
        ftp.set_pasv(True)
        ftp.cwd("/")

        # Envoi des fichiers nouveaux ou modifiés
        for fichier in fichiers_a_envoyer:
            rel_path = fichier.relative_to(LOCAL_DIR)
            ftp.cwd("/")
            for dossier in rel_path.parent.parts:
                try:
                    ftp.mkd(dossier)
                except ftplib.error_perm:
                    pass
                ftp.cwd(dossier)

            with fichier.open("rb") as f:
                print(f"Envoi : {rel_path.as_posix()}")
                ftp.storbinary(f"STOR {fichier.name}", f)

        # Suppression des anciens fichiers retirés de WWW/
        for rel_str in fichiers_a_supprimer:
            try:
                ftp.cwd("/")
                ftp.delete(rel_str)
                print(f"Supprimé sur Free : {rel_str}")
            except ftplib.error_perm:
                pass

        # Récupération et archivage automatique des contributions reçues
        verifier_contributions_ftp(ftp, vider_apres_lecture=True)

        ftp.quit()
        sauvegarder_etat(nouvel_etat)
        print(
            f"\nPublication terminée : {len(fichiers_a_envoyer)} envoyé(s), "
            f"{len(fichiers_a_supprimer)} supprimé(s) sur {SITE_URL}"
        )

    except Exception:
        try:
            ftp.close()
        except Exception:
            pass
        raise


if __name__ == "__main__":
    publier_site(forcer_tout=False)
