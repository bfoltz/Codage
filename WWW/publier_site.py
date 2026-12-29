# -*- coding: utf-8 -*-
import ftplib
import hashlib
import json
import ssl
from pathlib import Path
import tkinter as tk
from tkinter import simpledialog
import keyring

FTP_HOST = "ftpperso.free.fr"
FTP_PORT = 21
KEYRING_SERVICE = "Site_Perso_Free"

LOCAL_DIR = Path(__file__).resolve().parent
STATE_FILE = LOCAL_DIR / ".deploy_state.json"
IGNORE = {
    ".git",
    ".vscode",
    "__pycache__",
    "publier_site.py",
    ".deploy_state.json",
}


def obtenir_identifiants_ftp() -> tuple[str, str] | None:
    """Récupère les identifiants FTP depuis Windows."""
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


def publier_site(forcer_tout: bool = False) -> None:
    """Envoie uniquement les fichiers nouveaux ou modifiés sur Free."""
    ancien_etat = {} if forcer_tout else charger_etat()
    nouvel_etat: dict[str, str] = {}
    fichiers_a_envoyer: list[Path] = []

    # 1. Analyse locale ultra-rapide avant même de se connecter à Free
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

    if not fichiers_a_envoyer:
        print("Aucun fichier modifié détecté. Le site est déjà à jour !")
        return

    # 2. Connexion FTP uniquement s'il y a quelque chose à envoyer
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

        for fichier in fichiers_a_envoyer:
            rel_path = fichier.relative_to(LOCAL_DIR)
            # Crée et entre dans les sous-dossiers si nécessaire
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

        ftp.quit()
        sauvegarder_etat(nouvel_etat)
        print(
            f"\n{len(fichiers_a_envoyer)} fichier(s) publié(s) avec succès sur http://{identifiant}.free.fr"
        )

    except Exception:
        try:
            ftp.close()
        except Exception:
            pass
        raise


if __name__ == "__main__":
    # Passe forcer_tout=True si tu veux tout renvoyer un jour
    publier_site(forcer_tout=False)
