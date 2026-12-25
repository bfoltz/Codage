# -*- coding: utf-8 -*-
"""
Générateur d'infolettres « Sciences au musée »
À placer dans D:\\Codage\\Infolettres, les fichiers :
  modele.html
  contenus.csv
  rubriques.csv
Les CSV utilisent le séparateur point-virgule.
"""

from __future__ import annotations
import csv
import ftplib
import keyring
import ssl
from pathlib import Path
import html
import os
import re
import sys
import webbrowser
from urllib.parse import unquote
import tkinter as tk
from tkinter import simpledialog
from tkinter import messagebox, ttk

PROJECT_DIR = Path(__file__).resolve().parent
ARCHIVES_DIR = PROJECT_DIR / "archives"
MODEL_FILE = PROJECT_DIR / "modele.html"
URL_SITE = "http://benoit.foltz.free.fr"
FTP_HOST = "ftpperso.free.fr"
FTP_PORT = 21

GREEN = "#6da800"
PAGE_GREY = "#f0f0f0"
WHITE = "#ffffff"
BLACK = "#222222"

BUTTON_WIDTH = 300
BUTTON_HEIGHT = 38
BUTTON_STYLE = (
    "display:inline-flex;"
    "width:300px;"
    "height:38px;"
    "align-items:center;"
    "justify-content:center;"
    "padding:0 12px;"
    "box-sizing:border-box;"
    "background-color:#6da800;"
    "border:1px solid #6da800;"
    "border-radius:6px;"
    "color:#ffffff;"
    "font-family:Arial,Helvetica,sans-serif;"
    "font-size:14px;"
    "font-weight:bold;"
    "text-align:center;"
    "text-decoration:none;"
)

CONTENT_FIELDS = [
    "rubrique", "ordre", "titre", "sous_titre", "moment",
    "informations", "fichier", "image", "lien_image", "lien_bouton", "libelle_bouton"
]
SECTION_FIELDS = ["ordre", "nom", "style"]

# Fonctions générales
def clean_header(value: str) -> str:
    return value.lstrip("\ufeff").strip().lower()

def read_csv_file(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable :\n{path}")

    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter=";")
        if not reader.fieldnames:
            raise ValueError(f"Le fichier CSV est vide ou sans en-tête :\n{path}")

        rows = []
        for raw in reader:
            row = {
                clean_header(key): (value or "").strip()
                for key, value in raw.items()
                if key is not None
            }
            if any(row.values()):
                rows.append(row)
    return rows

def find_csv(archive_dir: Path, stem: str, edition: str) -> Path:
    number = int(edition)
    candidates = [
        archive_dir / f"{stem}.csv",
        archive_dir / f"{stem}_{edition}.csv",
        archive_dir / f"{stem}_{number:02d}.csv",
        PROJECT_DIR / f"{stem}.csv",
        PROJECT_DIR / f"{stem}_{edition}.csv",
        PROJECT_DIR / f"{stem}_{number:02d}.csv",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        f"Impossible de trouver {stem}.csv.\n\nEmplacements vérifiés :\n"
        + "\n".join(str(path) for path in candidates)
    )

def check_fields(rows: list[dict[str, str]], required: list[str], path: Path) -> None:
    if not rows:
        raise ValueError(f"Aucune donnée dans le fichier :\n{path}")
    missing = [field for field in required if field not in rows[0]]
    if missing:
        raise ValueError(
            f"Colonnes manquantes dans {path.name} :\n{', '.join(missing)}"
        )

def sort_order(value: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 9999

def escape(value: str | None) -> str:
    return html.escape(value or "", quote=True)

def escape_with_br(value: str | None) -> str:
    """Échappe le texte tout en conservant les balises <br />."""
    parts = re.split(r"(<br\s*/?>)", value or "", flags=re.IGNORECASE)
    return "".join(
        part if re.fullmatch(r"<br\s*/?>", part, flags=re.IGNORECASE)
        else escape(part)
        for part in parts
    )

def read_html(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Fichier HTML introuvable :\n{path}")
    return path.read_text(encoding="utf-8-sig")

def find_article_file(archive_dir: Path, filename: str) -> Path:
    filename = (filename or "").strip()
    if not filename:
        raise ValueError("La colonne « fichier » est vide pour un article.")

    relative = Path(filename)
    if relative.suffix.lower() != ".html":
        relative = relative.with_suffix(".html")

    candidates = [
        archive_dir / relative,
        archive_dir / "articles" / relative.name,
        PROJECT_DIR / relative,
        PROJECT_DIR / "articles" / relative.name,
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        f"Fichier article introuvable pour « {filename} ».\n"
        + "\n".join(str(path) for path in candidates)
    )

def add_basic_article_styles(content: str) -> str:
    """Applique les styles de base et met en forme les boutons des articles."""

    replacements = {
        "<p>": (
            '<p style="margin:0 0 12px 0;font-family:Arial,Helvetica,sans-serif;'
            'font-size:15px;line-height:1.55;color:#222222;">'
        ),
        "<ul>": (
            '<ul style="margin:0 0 12px 0;padding-left:22px;'
            'font-family:Arial,Helvetica,sans-serif;font-size:15px;'
            'line-height:1.55;color:#222222;">'
        ),
        "<ol>": (
            '<ol style="margin:0 0 12px 0;padding-left:22px;'
            'font-family:Arial,Helvetica,sans-serif;font-size:15px;'
            'line-height:1.55;color:#222222;">'
        ),
    }

    for old, new in replacements.items():
        content = re.sub(re.escape(old), new, content, flags=re.IGNORECASE)

    # Repérage des liens ayant la classe "bouton"
    button_pattern = re.compile(
        r'<a\b(?=[^>]*\bclass=["\'][^"\']*\bbouton\b[^"\']*["\'])'
        r'(?P<attrs>[^>]*)>(?P<label>.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )

    def remplacer_bouton(match):
        attrs = match.group("attrs")
        label = match.group("label")

        # Remplace un éventuel style existant par le style commun
        attrs = re.sub(
            r'\sstyle\s*=\s*(["\']).*?\1',
            '',
            attrs,
            flags=re.IGNORECASE | re.DOTALL,
        )

        lien = f'<a{attrs} style="{BUTTON_STYLE}">{label}</a>'

        return f"""
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
  <tr>
    <td align="center" style="text-align:center;padding:15px 0;">
      {lien}
    </td>
  </tr>
</table>"""

    content = button_pattern.sub(remplacer_bouton, content)

    return content

def make_article_block(article: dict[str, str], archive_dir: Path) -> str:
    title = escape(article.get("titre"))
    subtitle = escape_with_br(article.get("sous_titre"))
    moment = escape_with_br(article.get("moment")).replace("\r\n", "<br>").replace("\n", "<br>").replace("\r", "<br>")
    info = escape_with_br(article.get("informations"))
    image = (article.get("image") or "").strip()
    if image and not image.lower().startswith(("http://", "https://", "data:", "cid:")):
        image_path = local_image_path(image, archive_dir)
        if image_path:
            image = image_path.relative_to(archive_dir).as_posix()
    lien_bouton = (article.get("lien_bouton") or "").strip()
    if not lien_bouton:
        raise ValueError(
            f"Le lien du bouton est obligatoire pour l'article : {article.get('titre', '')}"
        )
    lien_image = (article.get("lien_image") or "").strip() or lien_bouton
    button_label = escape(article.get("libelle_bouton", ""))
    article_file = find_article_file(archive_dir, article.get("fichier", ""))
    article_html = add_basic_article_styles(read_html(article_file))
    image_cell = ""
    if image:
        image_html = f"""
<img src="{escape(image)}" alt="" width="100%"
     style="display:block;width:100%;max-width:350px;height:auto;border:0;border-radius:6px;">"""

        if lien_image:
            image_html = f"""
<a href="{escape(lien_image)}" target="_blank">
  {image_html}
</a>"""

        image_cell = f"""
<td class="column-top" width="55%" valign="top" align="center"
    style="width:55%;padding:0 14px 12px 0;">
  {image_html}
</td>"""
        metadata_width = "45%"
        metadata_width_style = "width:45%;"
    else:
        metadata_width = "100%"
        metadata_width_style = "width:100%;"

    metadata = []
    if title:
        metadata.append(
            f'<div style="margin:0 0 7px;font-family:Arial,Helvetica,sans-serif;'
            f'font-size:19px;line-height:1.25;font-weight:bold;color:{GREEN};">{title}</div>'
        )
    if subtitle:
        metadata.append(
            f'<div style="margin:0 0 9px;font-family:Arial,Helvetica,sans-serif;'
            f'font-size:16px;line-height:1.35;font-weight:normal;color:{GREEN};">{subtitle}</div>'
        )
    if moment:
        metadata.append(
            f'<div style="margin:0 0 8px;font-family:Arial,Helvetica,sans-serif;'
            f'font-size:14px;line-height:1.4;font-weight:bold;color:{BLACK};">{moment}</div>'
        )
    if info:
        metadata.append(
            f'<div style="margin:0;font-family:Arial,Helvetica,sans-serif;'
            f'font-size:14px;line-height:1.45;font-weight:normal;color:{BLACK};">{info}</div>'
        )

    button = ""
    if lien_bouton:
        button = f"""
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
    <tr>
        <td align="center" style="text-align:center;padding:18px 0 0;">
        <a class="bouton" href="{escape(lien_bouton)}"
            target="_blank" style="{BUTTON_STYLE}">{button_label}</a>
        </td>
    </tr>
    </table>"""
    return f"""
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
       style="width:100%;border-collapse:collapse;background-color:{WHITE};">
  <tr>
    <td style="padding:14px 20px 8px;background-color:{WHITE};">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
             style="width:100%;border-collapse:collapse;">
        <tr>
          {image_cell}
          <td class="column" width="{metadata_width}" valign="top"
              style="{metadata_width_style}padding:0 0 12px;font-family:Arial,Helvetica,sans-serif;">
            {"".join(metadata)}
          </td>
        </tr>
      </table>
    </td>
  </tr>
  <tr>
    <td style="padding:4px 20px 10px;background-color:{WHITE};
               font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.55;color:{BLACK};">
      {article_html}
      {button}
    </td>
  </tr>
</table>"""

def make_section_block(section: dict[str, str], articles: list[dict[str, str]],
                       archive_dir: Path) -> str:
    section_name = escape(section.get("nom", ""))
    blocks = [f"""
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
       style="width:100%;border-collapse:collapse;background-color:{WHITE};">
  <tr>
    <td align="center" style="padding:18px 18px 14px;font-family:Arial,Helvetica,sans-serif;
                               font-size:21px;line-height:1.3;font-weight:bold;color:{GREEN};text-align:center;">
      {section_name}
    </td>
  </tr>
</table>"""]
    
    # Espace gris entre le titre de la rubrique et le premier article
    blocks.append(f"""
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
       style="width:100%;border-collapse:collapse;background-color:{PAGE_GREY};">
  <tr><td height="10" style="height:10px;font-size:1px;line-height:1px;">&nbsp;</td></tr>
</table>""")
    for index, article in enumerate(articles):
        blocks.append(make_article_block(article, archive_dir))
        if index < len(articles) - 1:
            blocks.append(f"""
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
       style="width:100%;border-collapse:collapse;background-color:{PAGE_GREY};">
  <tr><td height="10" style="height:10px;font-size:1px;line-height:1px;">&nbsp;</td></tr>
</table>""")

    blocks.append(f"""
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
       style="width:100%;border-collapse:collapse;background-color:{PAGE_GREY};">
  <tr><td height="12" style="height:12px;font-size:1px;line-height:1px;">&nbsp;</td></tr>
</table>""")
    return "\n".join(blocks)

def generate_html(edition: str, date_label: str) -> Path:
    number = int(edition)
    archive_dir = ARCHIVES_DIR / f"Infolettre_{number:02d}"
    if not archive_dir.exists():
        archive_dir = ARCHIVES_DIR / f"Infolettre_{number}"
    if not archive_dir.exists():
        raise FileNotFoundError(f"Dossier d'archive introuvable :\n{archive_dir}")
    if not MODEL_FILE.exists():
        raise FileNotFoundError(f"Modèle HTML introuvable :\n{MODEL_FILE}")

    content_csv = find_csv(archive_dir, "contenus", edition)
    sections_csv = find_csv(archive_dir, "rubriques", edition)
    contents = read_csv_file(content_csv)
    sections = read_csv_file(sections_csv)
    check_fields(contents, CONTENT_FIELDS, content_csv)
    check_fields(sections, SECTION_FIELDS, sections_csv)

    introduction = read_html(archive_dir / "introduction.html")
    sections.sort(key=lambda row: sort_order(row.get("ordre", "")))
    html_sections = []

    for section in sections:
        name = section.get("nom", "").strip()
        section_articles = [
            article for article in contents
            if article.get("rubrique", "").strip() == name
        ]
        section_articles.sort(key=lambda row: sort_order(row.get("ordre", "")))
        if section_articles:
            html_sections.append(make_section_block(section, section_articles, archive_dir))

    section_names = {section.get("nom", "").strip() for section in sections}
    unknown_sections = sorted({
        article.get("rubrique", "").strip()
        for article in contents
        if article.get("rubrique", "").strip()
        and article.get("rubrique", "").strip() not in section_names
    })
    if unknown_sections:
        raise ValueError(
            "Rubrique(s) présente(s) dans contenus.csv mais absente(s) de rubriques.csv :\n"
            + "\n".join(f"• {name}" for name in unknown_sections)
        )

    model = MODEL_FILE.read_text(encoding="utf-8-sig")
    replacements = {
        "{{TITRE_PAGE}}": f"Sciences au musée — Infolettre {number:02d}",
        "{{LIEN_VERSION_WEB}}": (f"{URL_SITE}/Infolettre_{number:02d}/infolettre.html"),
        "{{DATE_INFOLETTRE}}": escape(date_label),
        "{{BLOC_INTRODUCTION}}": introduction,
        "{{BLOCS_RUBRIQUES}}": "\n".join(html_sections),
    }
    for marker, value in replacements.items():
        model = model.replace(marker, value)

    responsive_css = """
<style type="text/css">
@media only screen and (max-width:480px) {
  .column, .column-top {
    display:block !important;
    width:100% !important;
    max-width:100% !important;
    float:left !important;
  }
  .column-top img {
    width:100% !important;
    max-width:100% !important;
    height:auto !important;
  }
}
</style>
"""
    head_match = re.search(r"</head\s*>", model, flags=re.IGNORECASE)
    if head_match:
        model = model[:head_match.start()] + responsive_css + model[head_match.start():]

    output = archive_dir / "infolettre.html"
    output.write_text(model, encoding="utf-8")
    return output

# Outlook classique : images locales incluses en pièces jointes CID.
def local_image_path(src: str, archive_dir: Path) -> Path | None:
    src = unquote((src or "").strip())
    if not src or src.lower().startswith(("http://", "https://", "data:", "cid:")):
        return None
    # Recherche directement dans le dossier images de l'édition
    candidate = archive_dir / "images" / Path(src).name
    if candidate.is_file():
        return candidate.resolve()
    return None

def transformer_boutons_outlook(html: str) -> str:
    """Transforme les liens .bouton en boutons compatibles Outlook."""

    pattern = re.compile(
        r'<a\b(?=[^>]*\bclass=["\'][^"\']*\bbouton\b[^"\']*["\'])'
        r'(?P<attrs>[^>]*)>(?P<label>.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )

    def remplacer(match):
        attrs = match.group("attrs")
        label = match.group("label")

        href_match = re.search(
            r'\bhref\s*=\s*(["\'])(.*?)\1',
            attrs,
            re.IGNORECASE | re.DOTALL,
        )

        if not href_match:
            return match.group(0)

        url = href_match.group(2)

        return f"""
<!--[if mso]>
<v:roundrect xmlns:v="urn:schemas-microsoft-com:vml"
    href="{url}"
    style="height:38px;v-text-anchor:middle;width:300px;"
    arcsize="16%"
    fillcolor="#6da800"
    strokecolor="#6da800">
    <w:anchorlock/>
    <center style="color:#ffffff;font-family:Arial,sans-serif;
        font-size:14px;font-weight:bold;">
        {label}
    </center>
</v:roundrect>
<![endif]-->
<!--[if !mso]><!-->
<a{attrs}>{label}</a>
<!--<![endif]-->
"""

    return pattern.sub(remplacer, html)

def prepare_outlook_draft(html_file: Path, edition: str) -> None:
    if sys.platform != "win32":
        raise RuntimeError("La préparation Outlook est disponible sous Windows.")

    try:
        import win32com.client  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "pywin32 n'est pas installé. Dans PowerShell :\n"
            "py -m pip install pywin32"
        ) from exc

    archive_dir = html_file.parent
    body = html_file.read_text(encoding="utf-8")
    body = transformer_boutons_outlook(body)
    image_sources = re.findall(
        r"""(?i)\bsrc\s*=\s*["']([^"']+)["']""", body
    )

    attachments: list[tuple[Path, str]] = []
    used_paths: set[Path] = set()
    for src in image_sources:
        path = local_image_path(src, archive_dir)
        if path is None or path in used_paths:
            continue
        used_paths.add(path)
        cid = f"newsletter_image_{len(attachments) + 1}"
        attachments.append((path, cid))
        body = re.sub(
            r"""(?i)(\bsrc\s*=\s*["'])""" + re.escape(src) + r"""(["'])""",
            lambda match: match.group(1) + f"cid:{cid}" + match.group(2),
            body,
        )

    outlook = win32com.client.Dispatch("Outlook.Application")
    mail = outlook.CreateItem(0)
    mail.Subject = f"Sciences au musée — Infolettre {int(edition):02d}"
    mail.To = "tous.enseignants.inspe@listes.u-pec.fr; tous.etu.inspe@listes.u-pec.fr"
    mail.HTMLBody = body

    for path, cid in attachments:
        attachment = mail.Attachments.Add(str(path))
        attachment.PropertyAccessor.SetProperty(
            "http://schemas.microsoft.com/mapi/proptag/0x3712001F", cid
        )
        mime = "image/jpeg" if path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        attachment.PropertyAccessor.SetProperty(
            "http://schemas.microsoft.com/mapi/proptag/0x370E001F", mime
        )

    mail.Save()
    mail.Display()

def generate_pdf(html_file: Path, edition: str) -> Path:
    """Génère le PDF à partir du fichier HTML de l'infolettre."""

    from playwright.sync_api import sync_playwright

    numero = int(edition)
    fichier_pdf = html_file.parent / f"infolettre_{numero:02d}.pdf"

    with sync_playwright() as playwright:
        navigateur = playwright.chromium.launch()

        try:
            page = navigateur.new_page()
            
            # Ouvre le fichier HTML local
            page.goto(
                html_file.resolve().as_uri(),
                wait_until="load"
            )

            # Attend le chargement des images
            page.evaluate("""
                async () => {
                    const images = Array.from(document.images);
                    await Promise.all(
                        images.map(image => {
                            if (image.complete) return Promise.resolve();
                            return new Promise(resolve => {
                                image.addEventListener("load", resolve, {once: true});
                                image.addEventListener("error", resolve, {once: true});
                            });
                        })
                    );
                }
            """)

            # Produit le PDF au format A4
            page.pdf(
                path=str(fichier_pdf),
                format="A4",
                print_background=True,
                prefer_css_page_size=True
            )

        finally:
            navigateur.close()

    return fichier_pdf

def publier_free(fichier_html: Path, numero: str) -> None:
    """Publie une édition sur l'espace personnel Free."""

    # Vérification des fichiers locaux
    if not fichier_html.is_file():
        raise FileNotFoundError(
            f"Fichier HTML introuvable : {fichier_html}"
        )

    dossier_images = fichier_html.parent / "images"

    # Récupération des identifiants Windows
    identifiants = obtenir_identifiants_ftp()

    if identifiants is None:
        raise RuntimeError("Publication annulée : identifiants non renseignés.")

    identifiant, mot_de_passe = identifiants
        
    dossier_distant = f"Infolettre_{int(numero):02d}"

    ftp = ftplib.FTP_TLS(
        context=ssl.create_default_context()
    )

    try:
        # Connexion sécurisée au serveur
        ftp.connect(FTP_HOST, FTP_PORT, timeout=30)
        ftp.auth()
        ftp.login(identifiant, mot_de_passe)
        ftp.prot_p()
        ftp.set_pasv(True)

        # Accès à la racine du site
        ftp.cwd("/")

        # Création du dossier de l'édition si nécessaire
        try:
            ftp.mkd(dossier_distant)
        except ftplib.error_perm:
            # Le dossier existe peut-être déjà :
            # on vérifie simplement qu'il est accessible.
            pass

        ftp.cwd(dossier_distant)

        # Envoi du fichier HTML
        with fichier_html.open("rb") as fichier:
            ftp.storbinary(
                "STOR infolettre.html",
                fichier
            )

        # Envoi des images, y compris les sous-dossiers
        if dossier_images.is_dir():

            def envoyer_dossier(dossier_local: Path) -> None:
                for element in dossier_local.iterdir():

                    if element.is_dir():
                        try:
                            ftp.mkd(element.name)
                        except ftplib.error_perm:
                            pass

                        ftp.cwd(element.name)
                        envoyer_dossier(element)
                        ftp.cwd("..")

                    elif element.is_file():
                        with element.open("rb") as fichier:
                            ftp.storbinary(
                                f"STOR {element.name}",
                                fichier
                            )

            # Création ou accès au dossier images
            try:
                ftp.mkd("images")
            except ftplib.error_perm:
                pass

            ftp.cwd("images")
            envoyer_dossier(dossier_images)

        ftp.quit()

    except Exception:
        try:
            ftp.close()
        except Exception:
            pass
        raise

def obtenir_identifiants_ftp() -> tuple[str, str] | None:
    """Récupère les identifiants FTP depuis Windows."""

    service = "Infolettres_Free"

    # Récupération de l'identifiant enregistré
    identifiant = keyring.get_password(service, "identifiant")

    if not identifiant:
        identifiant = simpledialog.askstring(
            "Connexion FTP",
            "Identifiant FTP Free :"
        )

        if not identifiant:
            return None

        keyring.set_password(
            service,
            "identifiant",
            identifiant
        )

    # Récupération du mot de passe
    mot_de_passe = keyring.get_password(service, identifiant)

    if not mot_de_passe:
        mot_de_passe = simpledialog.askstring(
            "Connexion FTP",
            "Mot de passe FTP Free :",
            show="*"
        )

        if not mot_de_passe:
            return None

        keyring.set_password(
            service,
            identifiant,
            mot_de_passe
        )

    return identifiant, mot_de_passe

class NewsletterApp(tk.Tk):

    def __init__(self) -> None:
        super().__init__()
        self.title("Infolettres Universcience")
        self.geometry("850x700")
        self.minsize(780, 650)
        self.configure(bg=GREEN)
        self.edition_var = tk.StringVar()
        self.date_var = tk.StringVar()
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        # Fond général vert
        self.style.configure(
            "Fond.TFrame",
            background=GREEN
        )
        # Libellés sur fond vert
        self.style.configure(
            "Fond.TLabel",
            background=GREEN,
            foreground=WHITE,
            font=("Segoe UI", 10)
        )
        # Bandeau du titre
        self.style.configure(
            "Titre.TLabel",
            font=("Segoe UI", 19, "bold"),
            foreground="#ffff00",
            background="#008000"
        )
        # Zone de travail blanche
        self.style.configure(
            "Zone.TFrame",
            background=WHITE
        )
        # Textes dans la zone blanche
        self.style.configure(
            "Zone.TLabel",
            background=WHITE,
            foreground=BLACK
        )
        # Champs de saisie
        self.style.configure(
            "TEntry",
            padding=5
        )
        self.style.configure(
            "Action.TButton",
            background=WHITE,
            foreground=BLACK,
            padding=7,
            font=("Segoe UI", 10)
        )
        self.style.map(
            "Action.TButton",
            background=[
                ("active", "#e6e6e6"),
                ("disabled", "#dddddd")
            ]
        )
        self.style.configure(
            "Zone.Secondary.TLabel",
            background=WHITE,
            foreground="#666666"
        )
        self.style.configure(
            "Zone.TCheckbutton",
            background=WHITE,
            foreground=BLACK,
            font=("Segoe UI", 10)
        )
        self.style.map(
            "Zone.TCheckbutton",
            background=[("active", WHITE)],
            foreground=[("disabled", "#888888")]
        )
        self.build_ui()

    def build_ui(self) -> None:
        # Conteneur général
        frame = ttk.Frame(self, padding=25, style="Fond.TFrame")
        frame.pack(fill="both", expand=True)
        # Titre principal
        ttk.Label(
            frame,
            text="Infolettre Sciences au musée",
            style="Titre.TLabel",
            anchor="center"
        ).pack(fill="x", pady=(5, 25))
        # Numéro et date sur une même ligne
        form = ttk.Frame(frame, style="Fond.TFrame")
        form.pack(fill="x", pady=(0, 18))
        ttk.Label(
            form,
            text="Numéro de l'infolettre",
            style="Fond.TLabel"
        ).pack(side="left", padx=(0, 8))
        ttk.Entry(
            form,
            textvariable=self.edition_var,
            width=8
        ).pack(side="left", padx=(0, 25))
        ttk.Label(
            form,
            text="Date de publication",
            style="Fond.TLabel"
        ).pack(side="left", padx=(0, 8))
        ttk.Entry(
            form,
            textvariable=self.date_var,
            width=25
        ).pack(side="left")
        # Boutons de choix du mode
        buttons = ttk.Frame(frame, style="Fond.TFrame")
        buttons.pack(fill="x", pady=(0, 22))
        self.create_button = ttk.Button(
            buttons,
            text="Créer",
            command=self.show_create,
            style="Action.TButton"
        )
        self.create_button.pack(
            side="left", expand=True, fill="x", padx=(0, 8)
        )
        self.generate_button = ttk.Button(
            buttons,
            text="Générer",
            command=self.show_generate,
            style="Action.TButton"
        )
        self.generate_button.pack(
            side="left", expand=True, fill="x", padx=(8, 0)
        )
        # Deuxième zone : son contenu changera selon le choix
        self.zone2 = ttk.Frame(
            frame,
            padding=18,
            style="Zone.TFrame"
        )
        self.zone2.pack(fill="both", expand=True)
        ttk.Label(
            self.zone2,
            text="Choisis « Créer » ou « Générer » pour commencer.",
            font=("Segoe UI", 11),
            style="Zone.TLabel"
        ).pack(pady=25)

    def clear_zone2(self) -> None:
        for widget in self.zone2.winfo_children():
            widget.destroy()

    def charger_rubriques(self) -> list[str]:
        """Lit les noms des rubriques dans le CSV de la racine."""

        fichier = Path(__file__).resolve().parent / "rubriques.csv"
        with fichier.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as f:
            lecteur = csv.DictReader(f, delimiter=";")
            if not lecteur.fieldnames or "nom" not in lecteur.fieldnames:
                raise ValueError(
                    "Le fichier rubriques.csv doit contenir "
                    "une colonne 'nom'."
                )
            rubriques = [
                ligne["nom"].strip()
                for ligne in lecteur
                if ligne.get("nom") and ligne["nom"].strip()
            ]
        return rubriques
    
    def verifier_entete_creation(self) -> bool:
        numero = self.edition_var.get().strip()
        date = self.date_var.get().strip()

        if not numero:
            messagebox.showerror(
                "Numéro manquant",
                "Merci d'indiquer le numéro de l'infolettre."
            )
            return False

        if not date:
            messagebox.showerror(
                "Date manquante",
                "Merci d'indiquer la date de publication."
            )
            return False

        try:
            numero_int = int(numero)
            if numero_int <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Numéro incorrect",
                "Le numéro doit être un entier positif."
            )
            return False

        dossier = ARCHIVES_DIR / f"Infolettre_{int(numero):02d}"

        if dossier.exists():
            messagebox.showerror(
                "Numéro déjà utilisé",
                f"Le dossier {dossier.name} est déjà présent."
            )
            return False

        return True

    def show_create(self) -> None:

        if not self.verifier_entete_creation():
            return

        self.generate_button.configure(state="disabled")
        self.clear_zone2()

        # Liste des rubriques déjà sélectionnées
        self.rubriques_choisies = []

        try:
            self.rubriques_disponibles = self.charger_rubriques()

        except (FileNotFoundError, ValueError, csv.Error, OSError) as erreur:
            ttk.Label(
                self.zone2,
                text=f"Impossible de charger les rubriques : {erreur}",
                foreground="#cc0000",
                style="Zone.TLabel"
            ).pack(anchor="w", pady=5)
            return

        if not self.rubriques_disponibles:
            ttk.Label(
                self.zone2,
                text="Aucune rubrique disponible.",
                style="Zone.TLabel"
            ).pack(anchor="w", pady=5)
            return

        self.afficher_rubrique()
    
    def show_generate(self) -> None:
        """Recherche l'archive et affiche son récapitulatif."""

        numero = self.edition_var.get().strip()
        date = self.date_var.get().strip()
        if not numero:
            messagebox.showerror(
                "Numéro manquant",
                "Merci d'indiquer le numéro de l'infolettre."
            )
            return

        if not date:
            messagebox.showerror(
                "Date manquante",
                "Merci d'indiquer la date de publication."
            )
            return
        try:
            numero = int(numero)
            if numero <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Numéro incorrect",
                "Le numéro doit être un entier positif."
            )
            return
        dossier = ARCHIVES_DIR / f"Infolettre_{numero:02d}"

        if not dossier.exists():
            messagebox.showerror(
                "Archive introuvable",
                f"Le dossier {dossier.name} n'existe pas."
            )
            return

        fichier_rubriques = dossier / "rubriques.csv"
        fichier_contenus = dossier / "contenus.csv"

        if not fichier_rubriques.exists() or not fichier_contenus.exists():
            messagebox.showerror(
                "Archive incomplète",
                "Les fichiers CSV nécessaires sont absents."
            )
            return

        # Lecture des CSV
        with fichier_rubriques.open(
            "r", encoding="utf-8-sig", newline=""
        ) as f:
            rubriques = list(csv.DictReader(f, delimiter=";"))

        with fichier_contenus.open(
            "r", encoding="utf-8-sig", newline=""
        ) as f:
            articles = list(csv.DictReader(f, delimiter=";"))

        self.generate_button.configure(state="disabled")
        self.create_button.configure(state="disabled")
        self.clear_zone2()

        self.afficher_recapitulatif_generation(
            numero, date, rubriques, articles
        )

    def afficher_rubrique(self) -> None:
        self.clear_zone2()

        numero = len(self.rubriques_choisies) + 1

        ttk.Label(
            self.zone2,
            text="Préparer une nouvelle infolettre",
            font=("Segoe UI", 13, "bold"),
            style="Zone.TLabel",
            anchor="center"
        ).pack(fill="x", pady=(0, 20))

        ttk.Label(
            self.zone2,
            text=f"Rubrique {numero}",
            font=("Segoe UI", 10, "bold"),
            style="Zone.TLabel"
        ).pack(anchor="w", pady=(5, 5))

        deja_choisies = [
            choix["rubrique"]
            for choix in self.rubriques_choisies
        ]

        disponibles = [
            rubrique
            for rubrique in self.rubriques_disponibles
            if rubrique not in deja_choisies
        ]

        self.rubrique_var = tk.StringVar()

        self.rubrique_combo = ttk.Combobox(
            self.zone2,
            textvariable=self.rubrique_var,
            values=disponibles,
            state="readonly",
            width=40
        )

        self.rubrique_combo.pack(
            anchor="w",
            fill="x",
            pady=(0, 15)
        )

        self.rubrique_combo.current(0)

        ttk.Label(
            self.zone2,
            text="Nombre d'articles",
            style="Zone.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        self.nombre_articles_var = tk.StringVar()

        ttk.Entry(
            self.zone2,
            textvariable=self.nombre_articles_var,
            width=10
        ).pack(anchor="w", pady=(0, 15))

        self.erreur_var = tk.StringVar()

        ttk.Label(
            self.zone2,
            textvariable=self.erreur_var,
            foreground="#cc0000",
            style="Zone.TLabel"
        ).pack(anchor="w")

        # Boutons
        boutons = ttk.Frame(
            self.zone2,
            style="Zone.TFrame"
        )
        boutons.pack(fill="x", pady=(20, 0))

        self.ajouter_button = ttk.Button(
            boutons,
            text="Ajouter une rubrique",
            command=self.ajouter_rubrique
        )
        self.ajouter_button.pack(
            side="left",
            expand=True,
            fill="x",
            padx=(0, 8)
        )

        ttk.Button(
            boutons,
            text="Terminer la sélection",
            command=self.terminer_selection
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=(8, 0)
        )
        
        ttk.Button(
            boutons,
            text="Retour au choix",
            command=self.return_to_choice
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=(8, 0)
        )

        # Plus aucune rubrique disponible
        if len(disponibles) == 1:
            self.ajouter_button.configure(state="disabled")

    def enregistrer_rubrique(self) -> bool:
        rubrique = self.rubrique_var.get()
        nombre = self.nombre_articles_var.get().strip()

        if not rubrique:
            self.erreur_var.set("Choisis une rubrique.")
            return False

        try:
            nombre = int(nombre)
            if nombre <= 0:
                raise ValueError
        except ValueError:
            self.erreur_var.set(
                "Indique un nombre d'articles supérieur à zéro."
            )
            return False

        self.rubriques_choisies.append({
            "rubrique": rubrique,
            "nombre_articles": nombre
        })

        return True

    def ajouter_rubrique(self) -> None:
        if self.enregistrer_rubrique():
            self.afficher_rubrique()

    def terminer_selection(self) -> None:

        nombre = self.nombre_articles_var.get().strip()

        # Si un nombre est renseigné, on enregistre la rubrique courante
        if nombre:
            if not self.enregistrer_rubrique():
                return

        # Si aucune rubrique n'a encore été sélectionnée, il faut obligatoirement en enregistrer une.
        elif not self.rubriques_choisies:
            if not self.enregistrer_rubrique():
                return

        self.afficher_informations_articles()

    def afficher_informations_articles(self) -> None:
        """Prépare la liste des articles à renseigner."""

        self.articles_a_saisir = []

        for choix in self.rubriques_choisies:
            for numero in range(choix["nombre_articles"]):
                self.articles_a_saisir.append({
                    "rubrique": choix["rubrique"],
                    "fichier": (
                        f"article{len(self.articles_a_saisir) + 1}.html"
                    )
                })

        self.articles_saisis = []
        self.article_courant = 0

        self.afficher_formulaire_article()

    def afficher_formulaire_article(self,indice_modification: int | None = None) -> None:
        """Affiche le formulaire de saisie ou de modification."""

        self.clear_zone2()
        # Déterminer si l'on crée ou modifie un article
        if indice_modification is None:
            article = self.articles_a_saisir[self.article_courant]
            numero = self.article_courant + 1
            total = len(self.articles_a_saisir)

            titre_formulaire = f"Article {numero} sur {total}"

        else:
            article = self.articles_saisis[indice_modification]

            numero = indice_modification + 1

            titre_formulaire = (
                f"Modification de l'article {numero}"
            )
        self.zone2.columnconfigure(1, weight=1)
        ttk.Label(
            self.zone2,
            text=titre_formulaire,
            font=("Segoe UI", 13, "bold"),
            style="Zone.TLabel",
            anchor="center"
        ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 5))

        ttk.Label(
            self.zone2,
            text=article["rubrique"],
            font=("Segoe UI", 10, "bold"),
            style="Zone.TLabel"
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 12))

        self.champs_article = {}

        champs = [
            ("Titre", "titre", True),
            ("Sous-titre", "sous_titre", False),
            ("Moment", "moment", False),
            ("Informations", "informations", False),
            ("Illustration", "image", True),
            ("Lien vers l'image", "lien_image", False),
            ("Lien du bouton", "lien_bouton", True),
            ("Libellé du bouton", "libelle_bouton", False),
        ]

        ligne = 2
        
        for libelle, nom, obligatoire in champs:
            etiquette = ttk.Label(
                self.zone2,
                text=libelle,
                font=("Segoe UI", 9, "bold" if obligatoire else "normal"),
                style="Zone.TLabel"
            )
            etiquette.grid(
                row=ligne,
                column=0,
                sticky="w",
                padx=(0, 10),
                pady=4
            )

            variable = tk.StringVar()
            # Préremplir les champs lors d'une modification
            if indice_modification is not None:
                variable.set(article.get(nom, ""))
            champ = ttk.Entry(
                self.zone2,
                textvariable=variable
            )
            champ.grid(
                row=ligne,
                column=1,
                sticky="ew",
                pady=4
            )

            self.champs_article[nom] = variable
            ligne += 1

        # Message d'erreur
        self.erreur_article_var = tk.StringVar()

        ttk.Label(
            self.zone2,
            textvariable=self.erreur_article_var,
            foreground="#cc0000",
            style="Zone.TLabel"
        ).grid(
            row=ligne,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(5, 0)
        )

        ligne += 1

        # Bouton de validation
        ttk.Button(
            self.zone2,
            text="Valider l'article",
            command=self.valider_article,
            style="Action.TButton"
        ).grid(
            row=ligne,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(12, 0)
        )

    def valider_article(self) -> None:
        """Enregistre un nouvel article ou une modification."""

        donnees = {
            nom: variable.get().strip()
            for nom, variable in self.champs_article.items()
        }

        obligatoires = [
            "titre",
            "image",
            "lien",
            "libelle_lien"
        ]

        for champ in obligatoires:
            if not donnees[champ]:
                self.erreur_article_var.set(
                    "Merci de renseigner tous les champs obligatoires."
                )
                return

        # CAS 1 : modification d'articles existants
        if getattr(self, "mode_modification", False):

            index = self.indice_article_modifie
            article_original = self.articles_saisis[index]

            # Conserver la rubrique et le nom du fichier
            donnees["rubrique"] = article_original["rubrique"]
            donnees["fichier"] = article_original["fichier"]

            # Remplacer l'ancien article par le nouveau
            self.articles_saisis[index] = donnees

            # Passer à l'article suivant à modifier
            self.position_modification += 1

            if self.position_modification < len(
                self.articles_selectionnes_a_modifier
            ):
                self.indice_article_modifie = (
                    self.articles_selectionnes_a_modifier[
                        self.position_modification
                    ]
                )

                self.afficher_formulaire_article(
                    self.indice_article_modifie
                )

            else:
                # Toutes les modifications sont terminées
                self.mode_modification = False
                self.afficher_recapitulatif_articles()

            return

        # CAS 2 : création d'un nouvel article
        article = self.articles_a_saisir[self.article_courant]

        donnees["rubrique"] = article["rubrique"]
        donnees["fichier"] = article["fichier"]

        self.articles_saisis.append(donnees)

        self.article_courant += 1

        if self.article_courant < len(self.articles_a_saisir):
            self.afficher_formulaire_article()
        else:
            self.afficher_recapitulatif_articles()

    def afficher_recapitulatif_articles(self) -> None:
        """Affiche le récapitulatif de l'infolettre."""

        self.clear_zone2()

        # Titre fixe
        numero = int(self.edition_var.get())

        ttk.Label(
            self.zone2,
            text=f"Récapitulatif de l'infolettre {numero:02d}",
            font=("Segoe UI", 13, "bold"),
            style="Zone.TLabel",
            anchor="center"
        ).pack(fill="x", pady=(0, 15))

        # Zone défilante
        zone_liste = ttk.Frame(
            self.zone2,
            style="Zone.TFrame"
        )
        zone_liste.pack(fill="both", expand=True)

        zone_liste.grid_rowconfigure(0, weight=1)
        zone_liste.grid_columnconfigure(0, weight=1)

        canvas = tk.Canvas(
            zone_liste,
            background=WHITE,
            highlightthickness=0,
            borderwidth=0
        )
        canvas.grid(row=0, column=0, sticky="nsew")

        ascenseur = ttk.Scrollbar(
            zone_liste,
            orient="vertical",
            command=canvas.yview
        )
        ascenseur.grid(row=0, column=1, sticky="ns")

        canvas.configure(
            yscrollcommand=ascenseur.set
        )

        # Cadre contenant les rubriques et les articles
        contenu = ttk.Frame(
            canvas,
            style="Zone.TFrame"
        )

        fenetre = canvas.create_window(
            (0, 0),
            window=contenu,
            anchor="nw"
        )

        # Mise à jour de la zone de défilement
        def actualiser_zone(event=None):
            canvas.configure(
                scrollregion=canvas.bbox("all")
            )

        contenu.bind(
            "<Configure>",
            actualiser_zone
        )

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                fenetre,
                width=event.width
            )
        )

        # Variables des cases à cocher
        self.articles_a_modifier = {}

        # Affichage des rubriques et des articles
        for choix in self.rubriques_choisies:

            ttk.Label(
                contenu,
                text=choix["rubrique"],
                font=("Segoe UI", 10, "bold"),
                style="Zone.TLabel"
            ).pack(anchor="w", pady=(14, 6))

            for index, article in enumerate(self.articles_saisis):

                if article["rubrique"] == choix["rubrique"]:

                    ligne = ttk.Frame(
                        contenu,
                        style="Zone.TFrame"
                    )
                    ligne.pack(
                        fill="x",
                        pady=4,
                        padx=(10, 0)
                    )

                    variable = tk.BooleanVar(value=False)
                    self.articles_a_modifier[index] = variable

                    ttk.Checkbutton(
                        ligne,
                        variable=variable,
                        command=self.actualiser_bouton_modification,
                        style="Zone.TCheckbutton"
                    ).pack(side="left", padx=(5, 8))

                    ttk.Label(
                        ligne,
                        text=f"{index + 1}. {article['titre']}",
                        style="Zone.TLabel"
                    ).pack(side="left", anchor="w")

        # Boutons fixes en bas
        boutons = ttk.Frame(
            self.zone2,
            style="Zone.TFrame"
        )
        boutons.pack(fill="x", pady=(12, 0))

        self.modifier_button = ttk.Button(
            boutons,
            text="Modifier les articles sélectionnés",
            command=self.modifier_articles_selectionnes,
            style="Action.TButton",
            state="disabled"
        )
        self.modifier_button.pack(side="left")

        ttk.Button(
            boutons,
            text="Valider l'infolettre",
            command=self.valider_saisie_finale,
            style="Action.TButton"
        ).pack(side="right")

    def actualiser_bouton_modification(self) -> None:
        """Active le bouton si au moins un article est sélectionné."""

        selection = any(
            variable.get()
            for variable in self.articles_a_modifier.values()
        )

        self.modifier_button.configure(
            state="normal" if selection else "disabled"
        )

    def modifier_articles_selectionnes(self) -> None:
        """Prépare la modification des articles sélectionnés."""
        indices = sorted(
            index
            for index, variable in self.articles_a_modifier.items()
            if variable.get()
        )

        if not indices:
            messagebox.showinfo(
                "Modification",
                "Coche au moins un article à modifier."
            )
            return
        self.articles_selectionnes_a_modifier = indices
        self.position_modification = 0
        self.mode_modification = True

        self.indice_article_modifie = indices[0]

        self.afficher_formulaire_article(
            self.indice_article_modifie
        )
    
    def valider_saisie_finale(self) -> None:
        """Crée le dossier d'archive et enregistre les données."""

        numero = int(self.edition_var.get().strip())
        nom_dossier = f"Infolettre_{numero:02d}"
        dossier = ARCHIVES_DIR / nom_dossier

        # Vérifier que le dossier n'existe pas déjà
        if dossier.exists():
            messagebox.showerror(
                "Archive existante",
                f"Le dossier {nom_dossier} existe déjà."
            )
            return

        try:
            # Créer le dossier d'archive
            dossier.mkdir(parents=True)

            # -------------------------------------------------
            # 1. Enregistrer rubriques.csv
            # -------------------------------------------------

            fichier_rubriques = PROJECT_DIR / "rubriques.csv"

            with fichier_rubriques.open(
                "r", encoding="utf-8-sig", newline=""
            ) as f:
                lecteur = csv.DictReader(f, delimiter=";")
                champs_rubriques = lecteur.fieldnames
                rubriques_source = list(lecteur)

            rubriques_par_nom = {
                ligne["nom"]: ligne
                for ligne in rubriques_source
            }

            rubriques_a_enregistrer = []

            for ordre, choix in enumerate(
                self.rubriques_choisies, start=1
            ):
                nom = choix["rubrique"]
                ligne = dict(rubriques_par_nom[nom])
                ligne["ordre"] = str(ordre)
                rubriques_a_enregistrer.append(ligne)

            with (dossier / "rubriques.csv").open(
                "w", encoding="utf-8-sig", newline=""
            ) as f:
                ecrivain = csv.DictWriter(
                    f,
                    fieldnames=champs_rubriques,
                    delimiter=";"
                )
                ecrivain.writeheader()
                ecrivain.writerows(rubriques_a_enregistrer)

            # -------------------------------------------------
            # 2. Enregistrer contenus.csv
            # -------------------------------------------------

            champs_contenus = CONTENT_FIELDS

            compteur_articles = {}
            contenus_a_enregistrer = []

            for article in self.articles_saisis:

                rubrique = article["rubrique"]

                compteur_articles[rubrique] = (
                    compteur_articles.get(rubrique, 0) + 1
                )

                ligne = {
                    champ: article.get(champ, "")
                    for champ in champs_contenus
                }

                ligne["ordre"] = str(compteur_articles[rubrique])

                contenus_a_enregistrer.append(ligne)

            with (dossier / "contenus.csv").open(
                "w", encoding="utf-8-sig", newline=""
            ) as f:
                ecrivain = csv.DictWriter(
                    f,
                    fieldnames=champs_contenus,
                    delimiter=";"
                )
                ecrivain.writeheader()
                ecrivain.writerows(contenus_a_enregistrer)

            # -------------------------------------------------
            # 3. Créer les fichiers HTML vides
            # -------------------------------------------------

            (dossier / "introduction.html").write_text(
                "<p></p>",
                encoding="utf-8"
            )

            for article in self.articles_saisis:
                (dossier / article["fichier"]).write_text(
                    "<p></p>",
                    encoding="utf-8"
                )

            # -------------------------------------------------
            # 3 bis. Créer le dossier images uniquement si nécessaire
            # -------------------------------------------------

            contenus_csv = read_csv_file(dossier / "contenus.csv")
            images_locales = any(
                image and not image.lower().startswith(
                    ("http://", "https://", "data:", "cid:")
                )
                for image in (article.get("image", "").strip()
                              for article in contenus_csv)
            )

            if images_locales:
                (dossier / "images").mkdir()

            messagebox.showinfo(
                "Infolettre enregistrée",
                f"L'infolettre {numero:02d} a bien été créée.\n\n"
                f"Les fichiers sont disponibles dans :\n{dossier}"
            )

        except Exception as erreur:
            messagebox.showerror(
                "Erreur d'enregistrement",
                f"Une erreur est survenue :\n\n{erreur}"
            )
        
    def afficher_recapitulatif_generation(
        self,
        numero: int,
        date: str,
        rubriques: list[dict],
        articles: list[dict]
    ) -> None:
        """Affiche le contenu de l'archive avant génération."""

        self.clear_zone2()

        ttk.Label(
            self.zone2,
            text=f"Récapitulatif de l'infolettre {numero:02d}",
            font=("Segoe UI", 13, "bold"),
            style="Zone.TLabel",
            anchor="center"
        ).pack(fill="x", pady=(0, 5))

        ttk.Label(
            self.zone2,
            text=f"Date de publication : {date}",
            style="Zone.TLabel"
        ).pack(anchor="center", pady=(0, 15))

        # Zone défilante
        conteneur = ttk.Frame(self.zone2, style="Zone.TFrame")
        conteneur.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            conteneur,
            background=WHITE,
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            conteneur,
            orient="vertical",
            command=canvas.yview
        )

        contenu = ttk.Frame(canvas, style="Zone.TFrame")

        contenu.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.create_window(
            (0, 0),
            window=contenu,
            anchor="nw"
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Affichage des rubriques et de leurs articles
        for rubrique in rubriques:
            nom = rubrique["nom"]

            ttk.Label(
                contenu,
                text=nom,
                font=("Segoe UI", 10, "bold"),
                style="Zone.TLabel"
            ).pack(anchor="w", pady=(10, 3))

            for index, article in enumerate(articles, start=1):
                if article["rubrique"] == nom:
                    ttk.Label(
                        contenu,
                        text=f"    {index}. {article['titre']}",
                        style="Zone.TLabel"
                    ).pack(anchor="w", pady=2)

        # Boutons
        boutons = ttk.Frame(self.zone2, style="Zone.TFrame")
        boutons.pack(fill="x", pady=(15, 0))

        ttk.Button(
            boutons,
            text="Générer l'infolettre",
            command=self.lancer_generation,
            style="Action.TButton"
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        ttk.Button(
            boutons,
            text="Retour au choix",
            command=self.return_to_choice
        ).pack(side="right", padx=(5, 0))

    def return_to_choice(self) -> None:
        """Revient à l'écran de choix initial."""

        self.clear_zone2()

        self.create_button.configure(state="normal")
        self.generate_button.configure(state="normal")

        ttk.Label(
            self.zone2,
            text="Choisis « Créer » ou « Générer » pour commencer.",
            font=("Segoe UI", 11),
            style="Zone.TLabel"
        ).pack(pady=25)

    def lancer_generation(self) -> None:
        """Génère le HTML, le PDF, prépare Outlook et propose la publication."""

        numero = self.edition_var.get().strip()
        date = self.date_var.get().strip()

        # 1. Génération du HTML et du PDF
        try:
            fichier_html = generate_html(numero, date)
            fichier_pdf = generate_pdf(fichier_html, numero)

        except Exception as erreur:
            messagebox.showerror(
                "Erreur de génération",
                f"La génération de l'infolettre a échoué :\n\n{erreur}"
            )
            return

        # 2. Préparation du brouillon Outlook
        erreur_outlook = None

        try:
            prepare_outlook_draft(fichier_html, numero)

        except Exception as erreur:
            erreur_outlook = erreur

        # 3. Bilan de la génération
        message = (
            f"L'infolettre {int(numero):02d} a été générée.\n\n"
            f"Fichiers créés :\n"
            f"- {fichier_html.name}\n"
            f"- {fichier_pdf.name}\n\n"
        )

        if erreur_outlook:
            message += (
                "Attention : le brouillon Outlook n'a pas pu être préparé.\n"
                f"Erreur : {erreur_outlook}"
            )
        else:
            message += "Le brouillon Outlook est également prêt."

        messagebox.showinfo("Génération terminée", message)

        # 4. Proposition de publication sur Free
        publier = messagebox.askyesno(
            "Publication sur Free",
            f"Souhaites-tu publier l'infolettre {int(numero):02d} "
            "sur ton site Free ?"
        )

        if not publier:
            return

        # 5. Publication FTP
        try:
            publier_free(fichier_html, numero)

        except Exception as erreur:
            messagebox.showerror(
                "Erreur de publication",
                f"La publication sur Free a échoué :\n\n{erreur}"
            )
            return

        # 6. Confirmation de publication
        url = f"{URL_SITE}/Infolettre_{int(numero):02d}/infolettre.html"

        messagebox.showinfo(
            "Publication terminée",
            f"L'infolettre {int(numero):02d} est maintenant publiée !\n\n"
            f"Adresse web :\n{url}"
        )

if __name__ == "__main__":
    NewsletterApp().mainloop()