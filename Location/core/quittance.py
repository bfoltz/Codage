import os
import pandas as pd
from datetime import datetime
from jinja2 import Environment, FileSystemLoader
import pdfkit

from .outils import (
    jour_fr,
    mois_en_lettres,
    titre_quittance,
    date_du_jour_fr,
    periode_quittance_fr,
    valeur_effective,
    montant_fr,
    montant_en_lettres,
    locataire_complet,
    adresse_complete,
    chemin_signature,
    email_valide
)

from .mail import envoyer_mail

# =====================================================
# CONFIGURATION PDF
# =====================================================

PDF_OPTIONS = {
    "encoding": "UTF-8",
    "enable-local-file-access": ""
}

# =====================================================
# GÉNÉRATION DES QUITTANCES DE LOYER
# =====================================================

def generer_quittances_depuis_df(df):
    """
    Génère les quittances de loyer à partir d'un DataFrame
    contenant les dates de paiement.

    Retourne :
        (nb_pdf, nb_mails)
    """
    nb_pdf = 0
    nb_mails = 0

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    dossier_pdf = os.path.join(BASE_DIR, "output", "Quittances")
    os.makedirs(dossier_pdf, exist_ok=True)

    env = Environment(
        loader=FileSystemLoader(os.path.join(BASE_DIR, "templates"))
    )
    template = env.get_template("quittance.html")

    for _, row in df.iterrows():

        # -------------------------------------------------
        # MONTANT & AVANCES EFFECTIFS
        # -------------------------------------------------
        montant = valeur_effective(row, "Montant 1", "Montant 2")
        avances = valeur_effective(row, "Avances 1", "Avances 2")

        date_paiement = datetime.strptime(
            row["date_paiement"], "%d/%m/%Y"
        )
        
        # -------------------------------------------------
        # PÉRIODE DE LOCATION
        # -------------------------------------------------
        periode = periode_quittance_fr(
            date_paiement,
            row.get("Date entrée"),
            row.get("Date sortie")
        )

        # -------------------------------------------------
        # CONTEXTE JINJA2
        # -------------------------------------------------
        contexte = {
            "locataire": locataire_complet(row),
            "adresse": adresse_complete(row),
            "mois": mois_en_lettres(date_paiement),
            "annee": date_paiement.year,
            "date_paiement": date_paiement.strftime("%d/%m/%Y"),
            "date_actuelle": date_du_jour_fr(),
            "periode": periode,
            "titre": titre_quittance(date_paiement),
            "loyer": montant_fr(montant),
            "avances": montant_fr(avances),
            "paiement": montant_fr(montant + avances),
            "paiement_lettres": montant_en_lettres(montant + avances),
            "signature": chemin_signature()
        }

        # -------------------------------------------------
        # GÉNÉRATION PDF
        # -------------------------------------------------
        html = template.render(contexte)

        nom_pdf = (
            f"Quittance_{row['NOM1']}_{row['Prénom1']}_"
            f"{mois_en_lettres(date_paiement)}_{date_paiement.year}.pdf"
        )
        chemin_pdf = os.path.join(dossier_pdf, nom_pdf)

        pdfkit.from_string(html, chemin_pdf, options=PDF_OPTIONS)
        nb_pdf += 1

        # -------------------------------------------------
        # ENVOI MAIL (SI COURRIEL)
        # -------------------------------------------------
        if email_valide(row):
            envoyer_mail(
                destinataires=row["Courriel"],
                sujet="Votre quittance de loyer",
                contenu=(
                    f"{locataire_complet(row)},\n\n"
                    f"Veuillez trouver ci-joint votre quittance de loyer "
                    f"pour le mois de {mois_en_lettres(date_paiement)} "
                    f"{date_paiement.year}.\n\n"
                    "Bien cordialement,\n\n"
                    "Jean-Pierre Foltz\nLe propriétaire"
                ),
                fichier_pdf=chemin_pdf
            )
            nb_mails += 1

    return nb_pdf, nb_mails