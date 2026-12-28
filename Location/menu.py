import os
from datetime import datetime
import pandas as pd
import tkinter as tk
from tkinter import ttk, messagebox
import warnings

from core.quittance import generer_quittances_depuis_df
from core.charges import generer_charges_depuis_df

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

# =====================================================
# DONNÉES DYNAMIQUES (DÉTECTION DES ONGLETS ANNÉES)
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.path.join(BASE_DIR, "data", "locations.xlsx")

def lister_onglets_annees():
    """Récupère tous les onglets dont le nom est une année (ex: '2026', '2027')."""
    xl = pd.ExcelFile(EXCEL_PATH)
    annees = sorted([s for s in xl.sheet_names if str(s).strip().isdigit()])
    return annees

ONGLETS_ANNEES = lister_onglets_annees()
ANNEE_SYSTEME = str(datetime.now().year)
ANNEE_DEFAUT = ANNEE_SYSTEME if ANNEE_SYSTEME in ONGLETS_ANNEES else ONGLETS_ANNEES[-1]

def charger_donnees(annee):
    df_loc = pd.read_excel(
        EXCEL_PATH,
        sheet_name=str(annee),
        usecols="C:AP",
        header=2,
        na_values=["NA", "-", "N/A", ""]
    )
    # Nettoyage des espaces dans les noms de colonnes
    df_loc.columns = [str(c).strip() for c in df_loc.columns]
    
    df_loc = df_loc.dropna(subset=["NOM1"])
    df_loc["NOM1"] = df_loc["NOM1"].astype(str).str.strip().str.upper()
    df_loc["Prénom1"] = df_loc["Prénom1"].fillna("").astype(str).str.strip().str.title()
    return df_loc

# =====================================================
# INTERFACE
# =====================================================

fenetre = tk.Tk()
fenetre.title("Gestion locative")
fenetre.geometry("650x700")

zone_doc = tk.Frame(fenetre)
zone_traitement = tk.Frame(fenetre)
zone_contenu = tk.Frame(fenetre)
zone_info = tk.Frame(fenetre)
zone_valider = tk.Frame(fenetre)

for z in (
    zone_doc,
    zone_traitement,
    zone_contenu,
    zone_info
):
    z.pack(expand=True)

zone_valider.pack(
    side="bottom",
    pady=20
)

TITRE = {
    "font": ("Arial", 13, "bold"),
    "fg": "#003366"
}

dates_paiement = {}

# =====================================================
# VARIABLE DU CHOIX D'ENVOI
# =====================================================

envoyer_locataire = tk.StringVar(value="")
envoyer_tous_locataires = tk.BooleanVar(value=False)

# =====================================================
# OUTILS D’AFFICHAGE
# =====================================================

def masquer_zones():
    frame_traitement.pack_forget()
    frame_locataire.pack_forget()
    frame_quittance.pack_forget()
    frame_envoi.pack_forget()
    frame_envoi_tous.pack_forget()
    frame_annee.pack_forget()
    bouton_valider.pack_forget()
    envoyer_locataire.set("")
    envoyer_tous_locataires.set(False)
     
def afficher_valider():
    bouton_valider.pack(
        in_=zone_valider
    )

def maj_liste_locataires(event=None):
    """Met à jour la liste déroulante des locataires selon l'année sélectionnée."""
    annee_sel = combo_annee.get().strip()
    if annee_sel in ONGLETS_ANNEES:
        df_tmp = charger_donnees(annee_sel)
        locataires = (
            df_tmp[["NOM1", "Prénom1"]]
            .drop_duplicates()
            .apply(lambda r: f"{r['NOM1']} {r['Prénom1']}".strip(), axis=1)
            .tolist()
        )
        combo_locataire["values"] = locataires
        combo_locataire.set("")

# =====================================================
# AFFICHAGE DU TYPE DE DOCUMENT
# =====================================================

def afficher_document(event=None):
    masquer_zones()
    if combo_document.get() == "Quittance de loyer":
        frame_quittance.pack(
            in_=zone_contenu
        )
        creer_champs_quittance()
        afficher_valider()
    else:
        frame_traitement.pack(
            in_=zone_traitement
        )

# =====================================================
# AFFICHAGE DU TYPE DE TRAITEMENT
# =====================================================

def afficher_traitement(event=None):
    frame_locataire.pack_forget()
    frame_envoi.pack_forget()
    frame_envoi_tous.pack_forget()
    frame_annee.pack_forget()
    bouton_valider.pack_forget()
    envoyer_locataire.set("")

    if combo_traitement.get() == "Tous les locataires":
        frame_envoi_tous.pack(
            in_=zone_traitement,
            pady=(15, 0)
        )
        frame_annee.pack(
            in_=zone_info,
            pady=5
        )
        afficher_valider()
    else:
        frame_annee.pack(
            in_=zone_info,
            pady=5
        )
        frame_locataire.pack(
            in_=zone_contenu
        )

# =====================================================
# AFFICHAGE DU CHOIX D'ENVOI
# =====================================================

def afficher_choix_envoi(event=None):
    if not combo_locataire.get():
        return
    frame_envoi.pack(
        fill="x",
        pady=(10, 0)
    )
    bouton_valider.pack_forget()
    envoyer_locataire.set("")

# =====================================================
# ENVOI À TOUS LES LOCATAIRES
# =====================================================

frame_envoi_tous = tk.Frame(
    zone_traitement
)

check_envoi_tous = ttk.Checkbutton(
    frame_envoi_tous,
    text="Envoyer aux locataires",
    variable=envoyer_tous_locataires
)

check_envoi_tous.pack(
    anchor="w"
)

# =====================================================
# QUITTANCES
# =====================================================

def creer_champs_quittance():
    for w in scrollable_frame.winfo_children():
        w.destroy()
    dates_paiement.clear()
    scrollable_frame.columnconfigure(0, minsize=220)
    scrollable_frame.columnconfigure(1, minsize=160)
    # En-tête au-dessus des zones de saisie
    tk.Label(
        scrollable_frame,
        text="Locataire",
        anchor="w",
        font=("Arial", 10, "bold"),
        fg="#003366"
    ).grid(row=0, column=0, sticky="w", padx=(12, 0), pady=(5, 8))
    tk.Label(
        scrollable_frame,
        text="Date de paiement\n(JJ/MM/AAAA)",
        justify="center",
        font=("Arial", 10, "bold"),
        fg="#003366"
    ).grid(row=0, column=1, pady=(5, 8))
    df_courant = charger_donnees(ANNEE_DEFAUT)
    df_quittance = (
        df_courant[df_courant["Quittance"] == "Oui"]
        .sort_values(["NOM1", "Prénom1"])
    )
    for idx, (_, row) in enumerate(df_quittance.iterrows(), start=1):
        nom = f"{row['NOM1']} {row['Prénom1']}".strip()

        tk.Label(
            scrollable_frame,
            text=nom,
            anchor="w"
        ).grid(row=idx, column=0, sticky="w", padx=(12, 0), pady=3)

        entry = tk.Entry(
            scrollable_frame,
            width=15,
            justify="center"
        )
        entry.grid(row=idx, column=1, pady=3)
        dates_paiement[nom] = entry

# =====================================================
# VALIDATION
# =====================================================

def valider():

    # =================================================
    # QUITTANCE DE LOYER
    # =================================================

    if combo_document.get() == "Quittance de loyer":
        data = []
        cache_df_quittance = {}

        for nom, entry in dates_paiement.items():
            date_str = entry.get().strip()
            if not date_str:
                messagebox.showerror(
                    "Erreur",
                    "Toutes les dates doivent être saisies."
                )
                return
            try:
                dt_paiement = datetime.strptime(date_str, "%d/%m/%Y")
            except ValueError:
                messagebox.showerror(
                    "Erreur",
                    f"Format de date invalide pour {nom} : '{date_str}'.\nAttendu : jj/mm/aaaa"
                )
                return

            annee_paiement = str(dt_paiement.year)
            if annee_paiement not in ONGLETS_ANNEES:
                messagebox.showerror(
                    "Erreur",
                    f"L'onglet '{annee_paiement}' correspondant à la date {date_str} n'existe pas dans Excel."
                )
                return

            if annee_paiement not in cache_df_quittance:
                df_an = charger_donnees(annee_paiement)
                cache_df_quittance[annee_paiement] = df_an[df_an["Quittance"] == "Oui"]

            df_q_an = cache_df_quittance[annee_paiement]
            parts = nom.split(" ", 1)
            nom1 = parts[0]
            prenom1 = parts[1] if len(parts) > 1 else ""

            match = df_q_an[
                (df_q_an["NOM1"] == nom1) &
                (df_q_an["Prénom1"] == prenom1)
            ]
            if match.empty:
                messagebox.showerror(
                    "Erreur",
                    f"Locataire {nom} introuvable (avec Quittance = Oui) dans l'onglet {annee_paiement}."
                )
                return

            row = match.iloc[0].copy()
            row["date_paiement"] = date_str
            data.append(row)

        nb_pdf, nb_mails = generer_quittances_depuis_df(
            pd.DataFrame(data)
        )
        messagebox.showinfo(
            "Succès",
            f"Quittances générées.\n\n"
            f"✅ {nb_pdf} PDF créés\n"
            f"📧 {nb_mails} courriels envoyés"
        )
        return

    # =================================================
    # RÉGULARISATION DES CHARGES
    # =================================================

    annee = combo_annee.get().strip()
    if annee not in ONGLETS_ANNEES:
        messagebox.showerror(
            "Erreur",
            f"L'onglet '{annee}' n'existe pas dans le fichier Excel."
        )
        return

    df_annee = charger_donnees(annee)

    # =================================================
    # SÉLECTION DES LOCATAIRES
    # =================================================

    if combo_traitement.get() == "Tous les locataires":
        df_sel = df_annee
        envoyer = envoyer_tous_locataires.get()
    else:
        nom = combo_locataire.get()
        if not nom:
            messagebox.showerror(
                "Erreur",
                "Veuillez sélectionner un locataire."
            )
            return
        if envoyer_locataire.get() == "":
            messagebox.showerror(
                "Erreur",
                "Veuillez choisir si le récapitulatif "
                "doit être envoyé au locataire."
            )
            return
        parts = nom.split(" ", 1)
        nom1 = parts[0]
        prenom1 = parts[1] if len(parts) > 1 else ""
        df_sel = df_annee[
            (df_annee["NOM1"] == nom1) &
            (df_annee["Prénom1"] == prenom1)
        ]
        envoyer = (
            envoyer_locataire.get() == "oui"
        )

    # =================================================
    # GÉNÉRATION DE LA RÉGULARISATION
    # =================================================

    nb_pdf, nb_mails = generer_charges_depuis_df(
        df_sel,
        annee,
        envoyer_locataire=envoyer
    )

    # =================================================
    # MESSAGE DE FIN
    # =================================================

    messagebox.showinfo(
        "Succès",
        f"Régularisation {annee} générée.\n\n"
        f"✅ {nb_pdf} PDF créés\n"
        f"📧 {nb_mails} courriels envoyés"
    )

# =====================================================
# WIDGETS
# =====================================================

frame_doc = tk.Frame(
    zone_doc
)
frame_doc.pack()
tk.Label(
    frame_doc,
    text="TYPE DE DOCUMENT",
    **TITRE
).pack()
combo_document = ttk.Combobox(
    frame_doc,
    values=[
        "Quittance de loyer",
        "Régularisation des charges"
    ],
    state="readonly",
    width=35
)
combo_document.pack()
combo_document.bind(
    "<<ComboboxSelected>>",
    afficher_document
)

frame_traitement = tk.Frame(
    zone_traitement
)
tk.Label(
    frame_traitement,
    text="TYPE DE TRAITEMENT",
    **TITRE
).pack()
combo_traitement = ttk.Combobox(
    frame_traitement,
    values=[
        "Un locataire",
        "Tous les locataires"
    ],
    state="readonly",
    width=30
)
combo_traitement.pack()
combo_traitement.bind(
    "<<ComboboxSelected>>",
    afficher_traitement
)

frame_locataire = tk.Frame(
    zone_contenu
)
tk.Label(
    frame_locataire,
    text="LOCATAIRE",
    **TITRE
).pack()
combo_locataire = ttk.Combobox(
    frame_locataire,
    values=[],
    state="readonly",
    width=30
)
combo_locataire.pack()
combo_locataire.bind(
    "<<ComboboxSelected>>",
    afficher_choix_envoi
)

frame_envoi = tk.Frame(
    frame_locataire
)
radio_oui = ttk.Radiobutton(
    frame_envoi,
    text="Envoyer au locataire",
    variable=envoyer_locataire,
    value="oui",
    command=afficher_valider
)
radio_oui.pack(
    anchor="w",
    pady=2
)
radio_non = ttk.Radiobutton(
    frame_envoi,
    text="Ne pas envoyer au locataire",
    variable=envoyer_locataire,
    value="non",
    command=afficher_valider
)
radio_non.pack(
    anchor="w",
    pady=2
)

frame_quittance = tk.Frame(
    zone_contenu,
    bd=1,
    relief="solid"
)
canvas = tk.Canvas(
    frame_quittance,
    width=390,
    height=260,
    highlightthickness=0
)
scrollbar = ttk.Scrollbar(
    frame_quittance,
    orient="vertical",
    command=canvas.yview
)
scrollable_frame = tk.Frame(
    canvas
)
scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)
canvas.create_window(
    (0, 0),
    window=scrollable_frame,
    anchor="nw"
)
canvas.configure(
    yscrollcommand=scrollbar.set
)
canvas.pack(
    side="left",
    fill="both",
    expand=True
)
scrollbar.pack(
    side="right",
    fill="y"
)

frame_annee = tk.Frame(
    zone_info
)
tk.Label(
    frame_annee,
    text="ANNÉE",
    **TITRE
).pack()
combo_annee = ttk.Combobox(
    frame_annee,
    values=ONGLETS_ANNEES,
    state="readonly",
    width=10
)
combo_annee.set(ANNEE_DEFAUT)
combo_annee.pack()
combo_annee.bind(
    "<<ComboboxSelected>>",
    maj_liste_locataires
)

# Initialise la liste des locataires pour l'année par défaut
maj_liste_locataires()

bouton_valider = tk.Button(
    fenetre,
    text="VALIDER",
    font=("Arial", 14),
    width=18,
    command=valider
)

fenetre.mainloop()
