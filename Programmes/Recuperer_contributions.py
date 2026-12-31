# -*- coding: utf-8 -*-
from datetime import datetime
import ftplib
import io
import ssl
from pathlib import Path
import tkinter as tk
from tkinter import simpledialog
import keyring

FTP_HOST = "ftpperso.free.fr"
FTP_PORT = 21
KEYRING_SERVICE = "Site_Perso_Free"
FICHIER_DISTANT = "contributions_recues.txt"

SCRIPT_DIR = Path(__file__).resolve().parent
ARCHIVE_LOCALE = SCRIPT_DIR / "contributions_archive.txt"


def obtenir_identifiants_ftp() -> tuple[str, str] | None:
    """Récupère les identifiants FTP déjà enregistrés dans Windows."""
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


def recuperer_contributions(vider_apres_lecture: bool = False) -> None:
    """Télécharge et affiche les propositions ou signalements reçus sur Free."""
    identifiants = obtenir_identifiants_ftp()
    if identifiants is None:
        raise RuntimeError("Connexion annulée : identifiants non renseignés.")

    identifiant, mot_de_passe = identifiants
    ftp = ftplib.FTP_TLS(context=ssl.create_default_context())

    try:
        ftp.connect(FTP_HOST, FTP_PORT, timeout=30)
        ftp.auth()
        ftp.login(identifiant, mot_de_passe)
        ftp.prot_p()
        ftp.set_pasv(True)
        ftp.cwd("/")

        tampon = io.BytesIO()
        try:
            ftp.retrbinary(f"RETR {FICHIER_DISTANT}", tampon.write)
        except ftplib.error_perm:
            print("Aucune contribution reçue pour le moment (fichier absent sur Free).")
            ftp.quit()
            return

        contenu = tampon.getvalue().decode("utf-8", errors="replace").strip()

        if not contenu:
            print("Le fichier sur Free est vide : aucun nouveau message.")
            ftp.quit()
            return

        print("\n" + "=" * 65)
        print("NOUVELLES CONTRIBUTIONS / SIGNALEMENTS REÇUS :")
        print("=" * 65 + "\n")
        print(contenu)

        # Sauvegarde locale dans d:\Codage\Programmes\contributions_archive.txt
        horodatage = datetime.now().strftime("%d/%m/%Y à %H:%M")
        with ARCHIVE_LOCALE.open("a", encoding="utf-8") as f:
            f.write(f"--- Récupéré le {horodatage} ---\n{contenu}\n\n")
        print(f"Messages archivés localement dans : {ARCHIVE_LOCALE}")

        if vider_apres_lecture:
            ftp.storbinary(f"STOR {FICHIER_DISTANT}", io.BytesIO(b""))
            print("Fichier distant vidé sur Free (prêt pour les prochains messages).")

        ftp.quit()

    except Exception:
        try:
            ftp.close()
        except Exception:
            pass
        raise


if __name__ == "__main__":
    recuperer_contributions(vider_apres_lecture=True)
