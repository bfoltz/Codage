import os
import pandas as pd
from datetime import datetime
from jinja2 import Environment, FileSystemLoader
import pdfkit

from .outils import (
    jour_fr,
    mois_en_lettres,
    montant_fr,
    locataire_complet,
    adresse_complete,
    chemin_signature,
    valeur_effective,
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
# GÉNÉRATION DES RÉCAPITULATIFS DE CHARGES
# =====================================================

def generer_charges_depuis_df(df, annee, envoyer_locataire=False):
    """
    Génère les PDF de régularisation des charges
    et envoie les courriels si l'adresse est fournie.

    Retourne :
        (nb_pdf, nb_mails)
    """
    nb_pdf = 0
    nb_mails = 0

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    dossier_pdf = os.path.join(BASE_DIR, "output", "Charges")
    os.makedirs(dossier_pdf, exist_ok=True)

    env = Environment(
        loader=FileSystemLoader(os.path.join(BASE_DIR, "templates"))
    )
    template = env.get_template("charges.html")

    annee = int(annee)

    for _, row in df.iterrows():

        # -------------------------------------------------
        # PÉRIODE DE LOCATION SUR L'ANNÉE
        # -------------------------------------------------
        debut = datetime(annee, 1, 1)
        fin = datetime(annee, 12, 31)

        if pd.notna(row.get("Date entrée")):
            d = pd.to_datetime(row["Date entrée"])
            if d.year == annee:
                debut = d

        if pd.notna(row.get("Date sortie")):
            d = pd.to_datetime(row["Date sortie"])
            if d.year == annee:
                fin = d
                
        date_sortie_absente = pd.isna(row.get("Date sortie"))

        # -------------------------------------------------
        # RÉGULARISATION
        # -------------------------------------------------
        regul = float(row["Régularisation"])

        if regul >= 0:
            bilan = "À rembourser"
            formule = (
                f"Je vous ferai parvenir un virement d'un montant de "
                f"{montant_fr(regul)} euro{'s' if regul > 1 else ''}, "
                f"correspondant au trop-perçu pour l'année {annee}."
            )
        else:
            regul = abs(regul)
            bilan = "Dû"
            formule = (
                f"Merci de bien vouloir me régler la somme de "
                f"{montant_fr(regul)} euro{'s' if regul > 1 else ''}, "
                f"correspondant aux charges dues pour l'année {annee}."
            )

        # -------------------------------------------------
        # NOUVELLES PROVISIONS (ANNÉE SUIVANTE)
        # -------------------------------------------------
        if pd.notna(row.get("Nouvelles avances")):
            nouvel_appel = "Le nouveau montant de vos provisions pour charges est de "
            nouvelles_avances = montant_fr(row["Nouvelles avances"])
        else:
            nouvel_appel = "Sans changement"
            nouvelles_avances = montant_fr(
                valeur_effective(row, "Avances 1", "Avances 2")
            )

        # -------------------------------------------------
        # CONTEXTE JINJA2
        # -------------------------------------------------
        contexte = {
            "locataire": locataire_complet(row),
            "adresse": adresse_complete(row),
            "periode": (
                f"du {jour_fr(debut.day)} {mois_en_lettres(debut)} {annee} "
                f"au {jour_fr(fin.day)} {mois_en_lettres(fin)} {annee}"
            ),
            "date_actuelle": datetime.now().strftime("%d/%m/%Y"),
            "recettes": montant_fr(row["Recettes"]),
            "EDF": montant_fr(row["Part EDF"]),
            "chauffage": montant_fr(row["Chauffage"]) if pd.notna(row["Chauffage"]) else "0,00",
            "levees": int(row["Levées"]) if pd.notna(row["Levées"]) else 0,
            "part_incitative": montant_fr(row["Part incitative"]) if pd.notna(row["Part incitative"]) else "0,00",
            "part_fixe": montant_fr(row["Part fixe"]) if pd.notna(row["Part fixe"]) else "0,00",
            "OM": montant_fr(row["Part OM"]),
            "charges": montant_fr(row["Dépenses"]),
            "régularisation": montant_fr(row["Régularisation"]),
            "bilan": bilan,
            "formule": formule,
            "nouvel_appel": nouvel_appel,
            "nouvelles_avances": nouvelles_avances,
            "afficher_nouvelles_provisions": date_sortie_absente,
            "signature": chemin_signature()
        }

        # -------------------------------------------------
        # GÉNÉRATION PDF
        # -------------------------------------------------
        html = template.render(contexte)

        nom_pdf = f"Charges_{row['NOM1']}_{row['Prénom1']}_{annee}.pdf"
        chemin_pdf = os.path.join(dossier_pdf, nom_pdf)

        pdfkit.from_string(html, chemin_pdf, options=PDF_OPTIONS)
        nb_pdf += 1

        # -------------------------------------------------
        # ENVOI MAIL
        # -------------------------------------------------
        
        if envoyer_locataire and email_valide(row):
            destinataires = [row["Courriel"]]
            sujet = "Votre régularisation de charges"
        else:
            destinataires = ["location.foltz@gmail.com"]
            sujet = "POUR INFO : Votre régularisation de charges"
        envoyer_mail(
            destinataires=destinataires,
            sujet=sujet,
            contenu=(
                f"{locataire_complet(row)},\n\n"
                f"Veuillez trouver ci-joint votre récapitulatif "
                f"des charges pour l'année {annee}.\n\n"
                "Bien cordialement,\n\n"
                "Jean-Pierre Foltz\nLe propriétaire"
            ),
            fichier_pdf=chemin_pdf
        )
        nb_mails += 1

    return nb_pdf, nb_mails