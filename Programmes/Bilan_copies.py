import os
import tkinter as tk
from tkinter import filedialog
import pandas as pd
from docx import Document
from docx.shared import Pt

# 1. Ouverture d'une fenêtre pour sélectionner le fichier Excel
root = tk.Tk()
root.withdraw()
root.attributes('-topmost', True)

chemin_excel = filedialog.askopenfilename(
    title="Sélectionnez le fichier Excel des corrections",
    filetypes=[("Fichiers Excel", "*.xlsx *.xls"), ("Tous les fichiers", "*.*")]
)

if not chemin_excel:
    print("Aucun fichier sélectionné. Opération annulée.")
    exit()

# Création du nom de fichier dynamique : "NomDuFichier_bilans.docx" dans le même dossier
dossier_excel = os.path.dirname(chemin_excel)
nom_base_excel = os.path.splitext(os.path.basename(chemin_excel))[0]
chemin_sortie = os.path.join(dossier_excel, f"{nom_base_excel}_bilans.docx")

df = pd.read_excel(chemin_excel, sheet_name=0, header=None)

# 2. Indices des colonnes correspondant aux totaux
cols = {
    'copie': 0,         # Colonne A : "Copie 1"
    'exo1': 5,          # Colonne F : Total Exo 1 (/7)
    'exo2': 8,          # Colonne I : Total Exo 2 (/6)
    'exo3': 14,         # Colonne O : Total Exo 3 (/5)
    'exo4': 17,         # Colonne R : Total Exo 4 (/8.5)
    'exo5': 24,         # Colonne Y : Total Exo 5 (/6.5)
    'exo6': 30,         # Colonne AE : Total Exo 6 (/8)
    'total40': 31,      # Colonne AF : Total sur 40
    'total20': 32,      # Colonne AG : Total sur 20
    'appreciation': 33, # Colonne AH : Appréciation
    'commentaire': 34   # Colonne AI : Commentaires
}

def fmt(val):
    if pd.isna(val):
        return "0"
    if isinstance(val, (int, float)):
        return f"{val:g}".replace('.', ',')
    return str(val).strip().replace('.', ',')

# Initialisation du document Word
doc = Document()

# Style de base propre (Calibri ou Arial 11pt)
style_normal = doc.styles['Normal']
style_normal.font.name = 'Calibri'
style_normal.font.size = Pt(11)

compteur = 0

# 3. Parcourir les lignes des copies
for i in range(4, len(df)):
    nom_copie = str(df.iloc[i, cols['copie']]).strip()
    
    if not nom_copie.startswith("Copie"):
        break
        
    appreciation = df.iloc[i, cols['appreciation']]
    commentaire = df.iloc[i, cols['commentaire']]
    
    # Ignorer les copies non corrigées
    if pd.isna(appreciation) or str(appreciation).strip() == "":
        continue

    compteur += 1
    numero_copie = nom_copie.replace("Copie", "").strip()

    # Paragraphe 1 : Titre de la copie et détail des notes
    p_entete = doc.add_paragraph()
    p_entete.paragraph_format.space_after = Pt(4)
    
    run_titre = p_entete.add_run(f"COPIE N° {numero_copie} :\n")
    run_titre.bold = True
    run_titre.font.size = Pt(12)
    
    texte_notes = (
        f"Note : {fmt(df.iloc[i, cols['total20']])}/20 — "
        f"(Exo 1 : {fmt(df.iloc[i, cols['exo1']])}/7 | "
        f"Exo 2 : {fmt(df.iloc[i, cols['exo2']])}/6 | "
        f"Exo 3 : {fmt(df.iloc[i, cols['exo3']])}/5 | "
        f"Exo 4 : {fmt(df.iloc[i, cols['exo4']])}/8,5 | "
        f"Exo 5 : {fmt(df.iloc[i, cols['exo5']])}/6,5 | "
        f"Exo 6 : {fmt(df.iloc[i, cols['exo6']])}/8 | "
        f"Total : {fmt(df.iloc[i, cols['total40']])}/40)"
    )
    p_entete.add_run(texte_notes)

    # Paragraphe 2 : Appréciation en gras + saut de ligne + Commentaire
    p_app = doc.add_paragraph()
    p_app.paragraph_format.space_after = Pt(8)
    
    run_app = p_app.add_run(str(appreciation).strip())
    run_app.bold = True
    
    if not pd.isna(commentaire) and str(commentaire).strip() != "":
        p_app.add_run(f"\n{str(commentaire).strip()}")

    # Paragraphe 3 : Ligne blanche + séparateur
    p_sep = doc.add_paragraph()
    p_sep.paragraph_format.space_before = Pt(6)
    p_sep.paragraph_format.space_after = Pt(12)
    p_sep.add_run("-" * 65)

# 4. Sauvegarde du fichier Word
doc.save(chemin_sortie)

print(f"Terminé ! {compteur} bilans ont été générés dans :\n{chemin_sortie}")
