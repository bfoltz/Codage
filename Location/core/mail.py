import os
import smtplib
from email.message import EmailMessage

# =====================================================
# CONFIGURATION SMTP
# =====================================================

SMTP_SERVEUR = "smtp.gmail.com"
SMTP_PORT = 587

EMAIL_EXPEDITEUR = "location.foltz@gmail.com"
EMAIL_MOT_DE_PASSE = os.environ.get("SMTP_PASSWORD")

EMAIL_CCI = [
    "jeanpierre.foltz@gmail.com",
    "b.foltz@filor-avocats.com"
]

# =====================================================
# ENVOI EMAIL AVEC PDF
# =====================================================

def envoyer_mail(destinataires, sujet, contenu, fichier_pdf):
    """
    Envoie un email avec pièce jointe PDF
    """
    
    # -------------------------------------------------
    # NORMALISATION DU DESTINATAIRE
    # -------------------------------------------------

    if isinstance(destinataires, str):
        destinataires = [destinataires]
    
    # Suppression éventuelle des valeurs vides
    destinataires = [
        email.strip()
        for email in destinataires
        if email and email.strip()
    ]

    if not destinataires:
        raise ValueError("Aucun destinataire valide.")

    # -------------------------------------------------
    # CRÉATION DU MESSAGE
    # -------------------------------------------------

    msg = EmailMessage()
    msg["From"] = EMAIL_EXPEDITEUR
    msg["To"] = ", ".join(destinataires)
    msg["Subject"] = sujet
    msg["Bcc"] = ", ".join(EMAIL_CCI)

    msg.set_content(contenu)

    # -------------------------------------------------
    # PIÈCE JOINTE
    # -------------------------------------------------

    with open(fichier_pdf, "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="application",
            subtype="pdf",
            filename=os.path.basename(fichier_pdf)
        )

    # -------------------------------------------------
    # ENVOI
    # -------------------------------------------------

    with smtplib.SMTP(SMTP_SERVEUR, SMTP_PORT) as serveur:
        serveur.starttls()
        serveur.login(
            EMAIL_EXPEDITEUR,
            EMAIL_MOT_DE_PASSE
        )
        serveur.send_message(msg)