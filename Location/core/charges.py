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

def en_float(val):
    if pd.isna(val) or str(val).strip() == "":
        return 0.0
    return float(str(val).replace(",", "."))

def preparer_contexte(row, annee):
    # Période de location
    debut = datetime(annee, 1, 1)
    fin = datetime(annee, 12, 31)

    if pd.notna(row.get("Date entrée")):
        d = pd.to_datetime(row["Date entrée"], dayfirst=True)
        if d.year == annee:
            debut = d

    sortie_anticipee = False
    if pd.notna(row.get("Date sortie")):
        d = pd.to_datetime(row["Date sortie"], dayfirst=True)
        if d.year == annee:
            fin = d
            sortie_anticipee = True

    date_sortie_absente = pd.isna(row.get("Date sortie"))

    # Régularisation
    regul = en_float(row.get("Régularisation"))
    if regul >= 0:
        bilan = "À rembourser"
        formule = (
            f"Je vous ferai parvenir un virement d'un montant de "
            f"{montant_fr(regul)} euro{'s' if regul > 1 else ''}, "
            f"correspondant au trop-perçu pour l'année {annee}."
        )
    else:
        regul_abs = abs(regul)
        bilan = "Dû"
        formule = (
            f"Merci de bien vouloir me régler la somme de "
            f"{montant_fr(regul_abs)} euro{'s' if regul_abs > 1 else ''}, "
            f"correspondant aux charges dues pour l'année {annee}."
        )

    # Nouvelles provisions
    if pd.notna(row.get("Nouvelles avances")) and str(row.get("Nouvelles avances")).strip() != "":
        nouvel_appel = "Le nouveau montant de vos provisions pour charges est de "
        nouvelles_avances = montant_fr(row["Nouvelles avances"])
    else:
        nouvel_appel = "Sans changement"
        nouvelles_avances = montant_fr(valeur_effective(row, "Avances 1", "Avances 2"))

    # Récupération des montants de charges
    val_edf = en_float(row.get("Électricité"))
    val_chauffage = en_float(row.get("Chauffage"))
    val_part_inc = en_float(row.get("Part incitative"))
    
    # Part fixe (gestion colonne fusionnée)
    val_pf = en_float(row.get("Part fixe"))
    if val_pf == 0.0:
        for col_name in ("Part fixe.1", "Unnamed: 33", "Unnamed: 34"):
            if col_name in row and en_float(row[col_name]) != 0.0:
                val_pf = en_float(row[col_name])
                break

    val_taxes = en_float(row.get("Taxes"))
    est_a_moins_1 = en_float(row.get("Estimation (A-1)"))
    est_a = en_float(row.get("Estimation (A)"))

    return {
        "locataire": locataire_complet(row),
        "adresse": adresse_complete(row),
        "periode": (
            f"du {jour_fr(debut.day)} {mois_en_lettres(debut)} {annee} "
            f"au {jour_fr(fin.day)} {mois_en_lettres(fin)} {annee}"
        ),
        "date_actuelle": datetime.now().strftime("%d/%m/%Y"),
        "recettes": montant_fr(en_float(row.get("Recettes"))),
        "EDF": montant_fr(val_edf),
        "afficher_edf": val_edf != 0,
        "chauffage": montant_fr(val_chauffage),
        "afficher_chauffage": val_chauffage != 0,
        "levees": int(en_float(row.get("Levées"))),
        "part_incitative": montant_fr(val_part_inc),
        "afficher_part_incitative": val_part_inc != 0,
        "part_fixe": montant_fr(val_pf),
        "afficher_part_fixe": val_pf != 0,
        "taxes": montant_fr(val_taxes),
        "afficher_taxes": val_taxes != 0,
        "afficher_bloc_om": (val_part_inc != 0 or val_pf != 0 or val_taxes != 0),
        "estimation_om_a_moins_1": montant_fr(est_a_moins_1),
        "afficher_estimation_a_moins_1": est_a_moins_1 > 0,
        "estimation_om": montant_fr(est_a),
        "afficher_provision_om": sortie_anticipee and est_a > 0,
        "annee": annee,
        "charges": montant_fr(en_float(row.get("Dépenses"))),
        "régularisation": montant_fr(abs(regul)),
        "bilan": bilan,
        "formule": formule,
        "nouvel_appel": nouvel_appel,
        "nouvelles_avances": nouvelles_avances,
        "afficher_nouvelles_provisions": date_sortie_absente,
        "signature": chemin_signature()
    }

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

        # Ignorer les lignes sans locataire ou sans régularisation calculée
        if pd.isna(row.get("NOM1")) or str(row.get("NOM1")).strip() == "":
            continue
        if pd.isna(row.get("Régularisation")) or str(row.get("Régularisation")).strip() == "":
            continue
        contexte = preparer_contexte(row, annee)
        html = template.render(contexte)

        # -------------------------------------------------
        # GÉNÉRATION PDF
        # -------------------------------------------------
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
