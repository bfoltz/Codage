import os
import pandas as pd
import tkinter as tk
from tkinter import ttk, messagebox
import warnings

from core.quittance import generer_quittances_depuis_df
from core.charges import generer_charges_depuis_df

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

# =====================================================
# DONNÉES
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.path.join(BASE_DIR, "data", "locations.xlsx")

df = pd.read_excel(
    EXCEL_PATH,
    sheet_name="Récapitulatif",
    usecols="C:AJ",
    header=2,
    na_values=["NA", "-", "N/A"]
)

df = df.dropna(subset=["NOM1"])

df["NOM1"] = df["NOM1"].str.strip().str.upper()
df["Prénom1"] = df["Prénom1"].str.strip().str.title()

df_quittance = (
    df[df["Quittance"] == "Oui"]
    .sort_values(["NOM1", "Prénom1"])
)

LISTE_LOCATAIRES = (
    df[["NOM1", "Prénom1"]]
    .drop_duplicates()
    .apply(
        lambda r: f"{r['NOM1']} {r['Prénom1']}",
        axis=1
    )
    .tolist()
)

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
    # Réinitialisation du choix d'envoi
    envoyer_locataire.set("")
    envoyer_tous_locataires.set(False)
     
def afficher_valider():
    bouton_valider.pack(
        in_=zone_valider
    )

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

    # -------------------------------------------------
    # TOUS LES LOCATAIRES
    # -------------------------------------------------

    if combo_traitement.get() == "Tous les locataires":
        frame_envoi_tous.pack(
            in_=zone_traitement,
            pady=(15,0)
        )
        frame_annee.pack(
            in_=zone_info,
            pady=5
        )
        afficher_valider()

    # -------------------------------------------------
    # UN LOCATAIRE
    # -------------------------------------------------

    else:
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
    frame_annee.pack_forget()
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
# AFFICHAGE DE L'ANNÉE
# =====================================================

def afficher_annee():
    if envoyer_locataire.get() == "":
        return
    frame_annee.pack(
        in_=zone_info
    )
    afficher_valider()

# =====================================================
# QUITTANCES
# =====================================================

def creer_champs_quittance():
    for w in scrollable_frame.winfo_children():
        w.destroy()
    dates_paiement.clear()
    for _, row in df_quittance.iterrows():
        nom = f"{row['NOM1']} {row['Prénom1']}"
        ligne = tk.Frame(
            scrollable_frame
        )
        ligne.pack(
            fill="x",
            pady=3
        )
        tk.Label(
            ligne,
            text=nom,
            width=28,
            anchor="w"
        ).pack(
            side="left"
        )
        entry = tk.Entry(
            ligne,
            width=15
        )
        entry.pack(
            side="left",
            padx=5
        )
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
        for nom, entry in dates_paiement.items():
            date = entry.get().strip()
            if not date:
                messagebox.showerror(
                    "Erreur",
                    "Toutes les dates doivent être saisies."
                )
                return
            nom1, prenom1 = nom.split(
                " ",
                1
            )
            row = df_quittance[
                (df_quittance["NOM1"] == nom1) &
                (df_quittance["Prénom1"] == prenom1)
            ].iloc[0].copy()
            row["date_paiement"] = date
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

    annee = entry_annee.get().strip()
    if not annee.isdigit():
        messagebox.showerror(
            "Erreur",
            "Année invalide."
        )
        return

    # =================================================
    # SÉLECTION DES LOCATAIRES
    # =================================================

    if combo_traitement.get() == "Tous les locataires":
        df_sel = df
        envoyer = envoyer_tous_locataires.get()
    else:
        nom = combo_locataire.get()
        if not nom:
            messagebox.showerror(
                "Erreur",
                "Veuillez sélectionner un locataire."
            )
            return
        # Vérification du choix d'envoi
        if envoyer_locataire.get() == "":
            messagebox.showerror(
                "Erreur",
                "Veuillez choisir si le récapitulatif "
                "doit être envoyé au locataire."
            )
            return
        nom1, prenom1 = nom.split(
            " ",
            1
        )
        df_sel = df[
            (df["NOM1"] == nom1) &
            (df["Prénom1"] == prenom1)
        ]
        # Conversion du choix en booléen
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
        f"Régularisation générée.\n\n"
        f"✅ {nb_pdf} PDF créés\n"
        f"📧 {nb_mails} courriels envoyés"
    )

# =====================================================
# WIDGETS
# =====================================================

# =====================================================
# TYPE DE DOCUMENT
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

# =====================================================
# TYPE DE TRAITEMENT
# =====================================================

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

# =====================================================
# LOCATAIRE
# =====================================================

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
    values=LISTE_LOCATAIRES,
    state="readonly",
    width=30
)
combo_locataire.pack()
combo_locataire.bind(
    "<<ComboboxSelected>>",
    afficher_choix_envoi
)

# =====================================================
# CHOIX D'ENVOI
# =====================================================

frame_envoi = tk.Frame(
    frame_locataire
)
radio_oui = ttk.Radiobutton(
    frame_envoi,
    text="Envoyer au locataire",
    variable=envoyer_locataire,
    value="oui",
    command=afficher_annee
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
    command=afficher_annee
)
radio_non.pack(
    anchor="w",
    pady=2
)

# =====================================================
# QUITTANCE
# =====================================================

frame_quittance = tk.Frame(
    zone_contenu
)
canvas = tk.Canvas(
    frame_quittance,
    height=260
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

# =====================================================
# ANNÉE
# =====================================================

frame_annee = tk.Frame(
    zone_info
)
tk.Label(
    frame_annee,
    text="ANNÉE",
    **TITRE
).pack()
entry_annee = tk.Entry(
    frame_annee,
    width=10
)
entry_annee.pack()

# =====================================================
# BOUTON VALIDER
# =====================================================

bouton_valider = tk.Button(
    fenetre,
    text="VALIDER",
    font=("Arial", 14),
    width=18,
    command=valider
)

# =====================================================
# LANCEMENT
# =====================================================

fenetre.mainloop()