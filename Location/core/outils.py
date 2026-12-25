"""
Fonctions utilitaires communes au projet :
- formats français
- gestion des valeurs effectives
- validation email
"""

import os
import pandas as pd
from datetime import date, datetime
import calendar


# =====================================================
# FORMATS FRANÇAIS DES DATES
# =====================================================

def jour_fr(jour: int) -> str:
    return "1er" if jour == 1 else str(jour)


def mois_en_lettres(date_obj):
    mois = [
        "", "janvier", "février", "mars", "avril", "mai", "juin",
        "juillet", "août", "septembre", "octobre", "novembre", "décembre"
    ]
    return mois[date_obj.month]


# ======================================================
# TITRE DE LA QUITTANCE
# ======================================================

def titre_quittance(date_paiement):
    """
    Retourne le titre : 'de mois année'
    """
    mois = mois_en_lettres(date_paiement)
    annee = date_paiement.year

    if mois[0] in ("a", "e", "i", "o", "u", "y"):
        return f"d’{mois} {annee}"
    else:
        return f"de {mois} {annee}"


# ======================================================
# DATE DE LA QUITTANCE
# ======================================================

def date_du_jour_fr():
    """
    Retourne la date du jour en français 
    """
    aujourd_hui = date.today()
    return (
        f"le {jour_fr(aujourd_hui.day)} "
        f"{mois_en_lettres(aujourd_hui)} "
        f"{aujourd_hui.year}"
    )


# =====================================================
# PÉRIODE DE LOCATION
# =====================================================

def periode_quittance_fr(date_paiement, date_entree, date_sortie):
    """
    Calcule la période de location à afficher sur la quittance.

    Règle :
    - date d'entrée dans le mois de la quittance :
        début = date d'entrée
    - date de sortie dans le mois de la quittance :
        fin = date de sortie
    - sinon :
        début = 1er du mois
        fin = dernier jour du mois
    """

    annee = date_paiement.year
    mois = date_paiement.month

    # Dernier jour du mois
    dernier_jour = calendar.monthrange(annee, mois)[1]

    # Début par défaut : 1er du mois
    jour_debut = 1
    jour_fin = dernier_jour

    # -------------------------------------------------
    # DATE D'ENTRÉE
    # -------------------------------------------------
    if pd.notna(date_entree):
        try:
            entree = pd.to_datetime(date_entree, dayfirst=True)

            if entree.year == annee and entree.month == mois:
                jour_debut = entree.day

        except Exception:
            pass

    # -------------------------------------------------
    # DATE DE SORTIE
    # -------------------------------------------------
    if pd.notna(date_sortie):
        try:
            sortie = pd.to_datetime(date_sortie, dayfirst=True)

            if sortie.year == annee and sortie.month == mois:
                jour_fin = sortie.day

        except Exception:
            pass

    debut_str = (
        f"{jour_fr(jour_debut)} "
        f"{mois_en_lettres(date_paiement)} "
        f"{annee}"
    )

    fin_str = (
        f"{jour_fr(jour_fin)} "
        f"{mois_en_lettres(date_paiement)} "
        f"{annee}"
    )
    
    return f"du {debut_str} au {fin_str}"

# =====================================================
# VALEUR EFFECTIVE (montant / avances)
# =====================================================

def valeur_effective(row, champ_defaut, champ_prioritaire):
    """
    Retourne la valeur du champ prioritaire si elle existe,
    sinon celle du champ par défaut.
    """
    v = row.get(champ_prioritaire)
    if pd.notna(v):
        return float(v)
    return float(row.get(champ_defaut, 0))


# =====================================================
# FORMATS FRANÇAIS – MONTANTS
# =====================================================

def montant_fr(valeur):
    """
    Formate un nombre au format français : 1234.5 → '1 234,50'
    """
    try:
        return f"{float(valeur):,.2f}".replace(",", " ").replace(".", ",")
    except (TypeError, ValueError):
        return "0,00"


# =====================================================
# MONTANT DU PAIEMENT EN LETTRES
# =====================================================

UNITS = [
    "zéro", "un", "deux", "trois", "quatre", "cinq", "six",
    "sept", "huit", "neuf", "dix", "onze", "douze", "treize",
    "quatorze", "quinze", "seize"
]

TENS = [
    "", "", "vingt", "trente", "quarante",
    "cinquante", "soixante", "soixante",
    "quatre-vingt", "quatre-vingt"
]

def nombre_en_lettres(n):
    if n < 17:
        return UNITS[n]
    if n < 20:
        return "dix-" + UNITS[n - 10]
    if n < 100:
        dizaine, unite = divmod(n, 10)
        sep = "-" if unite else ""
        if dizaine == 7 or dizaine == 9:
            return TENS[dizaine] + "-" + nombre_en_lettres(10 + unite)
        if unite == 1 and dizaine not in (8,):
            return TENS[dizaine] + "-et-un"
        return TENS[dizaine] + sep + nombre_en_lettres(unite) if unite else TENS[dizaine]
    if n < 1000:
        centaine, reste = divmod(n, 100)
        if centaine == 1:
            base = "cent"
        else:
            base = UNITS[centaine] + " cent"
        if reste == 0 and centaine > 1:
            return base + "s"
        return base if reste == 0 else base + " " + nombre_en_lettres(reste)
    if n < 1000000:
        milliers, reste = divmod(n, 1000)
        if milliers == 1:
            base = "mille"
        else:
            base = nombre_en_lettres(milliers) + " mille"
        return base if reste == 0 else base + " " + nombre_en_lettres(reste)

def montant_en_lettres(valeur):
    valeur = round(float(valeur), 2)
    euros = int(valeur)
    centimes = round((valeur - euros) * 100)

    texte = nombre_en_lettres(euros)
    texte += " euro" if euros == 1 else " euros"
    
    if valeur <= 0:
        return "zéro euro"

    if centimes:
        texte += " et " + nombre_en_lettres(centimes)
        texte += " centime" if centimes == 1 else " centimes"

    return texte


# =====================================================
# LOCATAIRE
# =====================================================

def locataire_complet(row):
    """
    Civilité1 Prénom1 NOM1
    [+ Civilité2 Prénom2 NOM2 si présent]
    """
    loc = f"{row['Civilité1']} {row['Prénom1']} {row['NOM1']}"

    if pd.notna(row.get("NOM2")) and str(row["NOM2"]).strip():
        loc += f" et {row['Civilité2']} {row['Prénom2']} {row['NOM2']}"

    return loc


# =====================================================
# ADRESSE
# =====================================================

def adresse_complete(row):
    adresse = f"{row['Adresse']}"
    if str(row.get("Logement", "")).strip() != "Maison":
        adresse += f" - {row['Logement']}"
    return adresse


# =====================================================
# SIGNATURE (wkhtmltopdf)
# =====================================================

def chemin_signature():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(base_dir, "assets", "signature.jpg")
    return "file:///" + path.replace("\\", "/")


# =====================================================
# EMAIL VALIDE
# =====================================================

def email_valide(row):
    """
    Vérifie qu'un courriel existe et est exploitable
    """
    if "Courriel" not in row:
        return False

    email = str(row["Courriel"]).strip().lower()
    return email not in ("", "nan", "n/a") and "@" in email