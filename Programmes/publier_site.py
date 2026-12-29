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

SCRIPT_DIR = Path(__file__).resolve().parent
LOCAL_DIR = SCRIPT_DIR.parent / "WWW"
STATE_FILE = SCRIPT_DIR / ".deploy_state.json"

IGNORE = {
    ".git",
    ".vscode",
    "__pycache__",
    "publier_site.py",
    ".deploy_state.json",
}

# Dossiers sur Free à ne jamais supprimer (même s'ils sont absents de WWW/)
PROTECTED_PREFIXES = ("infolettre_", "stats", "cgi-bin")


def est_protege(chemin_relatif: str) -> bool:
    """Vérifie si le chemin appartient à un dossier protégé sur le serveur."""
    return any(
        part.lower().startswith(PROTECTED_PREFIXES)
        for part in Path(chemin_relatif).parts
    )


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


def publier_site(forcer_tout: bool = False) -> None:
    """Synchronise les ajouts, modifications et suppressions de WWW/ vers Free."""
    if not LOCAL_DIR.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {LOCAL_DIR}")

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

    if not fichiers_a_envoyer and not fichiers_a_supprimer:
        print("Aucun fichier modifié ou supprimé. Le site est déjà à jour !")
        return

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

        ftp.quit()
        sauvegarder_etat(nouvel_etat)
        print(
            f"\nPublication terminée : {len(fichiers_a_envoyer)} envoyé(s), "
            f"{len(fichiers_a_supprimer)} supprimé(s) sur http://{identifiant}.free.fr"
        )

    except Exception:
        try:
            ftp.close()
        except Exception:
            pass
        raise


if __name__ == "__main__":
    publier_site(forcer_tout=False)
