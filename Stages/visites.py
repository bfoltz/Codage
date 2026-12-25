# =====================================================
# IMPORTS
# =====================================================

# Bibliothèque standard
import html
import os
import re
import shutil
import subprocess
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import filedialog, messagebox, ttk

# Bibliothèques externes
import openpyxl
import win32com.client

# =====================================================
# CONFIGURATION GÉNÉRALE
# =====================================================

# -----------------------------------------------------
# Chemins des dossiers et fichiers
# -----------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Dossiers principaux
MODELE_DIR = os.path.join(BASE_DIR, "Modeles")
STAGIAIRES_DIR = os.path.join(BASE_DIR, "Stagiaires")
# Fichiers
MODELE_LATEX = os.path.join(MODELE_DIR, "ecrit_conseil.tex")
FICHIER_ENVIRONNEMENTS = os.path.join(MODELE_DIR, "environnements.tex")
EXCEL_PATH = os.path.join(BASE_DIR, "stagiaires.xlsx")

# -----------------------------------------------------
# Paramètres du classeur Excel
# -----------------------------------------------------

FIRST_DATA_ROW = 3

# -----------------------------------------------------
# Correspondance des colonnes Excel
# -----------------------------------------------------

COL_STUDENT_CIVILITY = 1    # A : Civilité du stagiaire
COL_SURNAME = 2             # B : Nom d'usage
COL_FIRST_NAME = 3          # C : Prénom
COL_GROUP = 4               # D : Groupe
COL_STUDENT_EMAIL = 6       # F : Mail UPEC du stagiaire
COL_SCHOOL_NAME = 7         # G : Nom de l'établissement
COL_SCHOOL_CITY = 8         # H : Commune de l'établissement
COL_SCHOOL_CLASS = 9        # I : Classe
COL_SCHOOL_ADDRESS = 11     # K : Adresse de l'établissement
COL_SCHOOL_EMAIL = 12       # L : Mail académique de l'établissement
COL_PEMF_CIVILITY = 13      # M : Civilité du PEMF
COL_PEMF_NAME = 14          # N : Nom du PEMF
COL_PEMF_FIRST_NAME = 15    # O : Prénom du PEMF
COL_PEMF_EMAIL = 17         # Q : Mail académique du PEMF
COL_FIRST_VISIT_DATE = 18   # R : Date de première visite
COL_SECOND_VISIT_DATE = 19  # S : Date de seconde visite
COL_THIRD_VISIT_DATE = 20   # T : Date de troisième visite

# =====================================================
# COMPÉTENCES PROFESSIONNELLES
# =====================================================

COMPETENCES = [
    ("C1", "Faire partager les valeurs de la République"),
    ("C2", "Inscrire son action dans le cadre des principes fondamentaux du système éducatif et du cadre réglementaire de l'école"),
    ("C3", "Connaître les élèves et les processus d'apprentissage"),
    ("C4", "Prendre en compte la diversité des élèves"),
    ("C5", "Accompagner les élèves dans leur parcours de formation"),
    ("C6", "Agir en éducateur responsable et selon des principes éthiques"),
    ("C7", "Maîtriser la langue française à des fins de communication"),
    ("C8", "Utiliser une langue vivante étrangère dans les situations exigées par son métier"),
    ("C9", "Intégrer les éléments de la culture numérique nécessaires à l'exercice de son métier"),
    ("C10", "Coopérer au sein d'une équipe"),
    ("C11", "Contribuer à l'action de la communauté éducative"),
    ("C12", "Coopérer avec les parents d'élèves"),
    ("C13", "Coopérer avec les partenaires de l'école"),
    ("C14", "S'engager dans une démarche individuelle et collective de développement professionnel"),
    ("P1", "Maîtriser les savoirs disciplinaires et leur didactique"),
    ("P2", "Maîtriser la langue française dans le cadre de son enseignement"),
    ("P3", "Construire, mettre en œuvre et animer des situations d'enseignement et d'apprentissage prenant en compte la diversité des élèves"),
    ("P4", "Organiser et assurer un mode de fonctionnement du groupe favorisant l'apprentissage et la socialisation des élèves"),
    ("P5", "Évaluer les progrès et les acquisitions des élèves"),
]

LIBELLES_COMPETENCES = [
    f"{code} — {intitule}"
    for code, intitule in COMPETENCES
]

CODES_COMPETENCES = {
    f"{code} — {intitule}": code
    for code, intitule in COMPETENCES
}

# =====================================================
# FONCTIONS UTILITAIRES
# =====================================================

def cell_text(value):
    """Convertit une valeur Excel en texte nettoyé."""
    return str(value).strip() if value is not None else ""

def valid_email(value):
    """Contrôle sommairement la forme d'une adresse électronique."""
    text = cell_text(value)
    return text if "@" in text and " " not in text else ""

def load_people():
    """Lit les stagiaires et conserve leur ligne Excel pour l'enregistrement."""
    if not os.path.isfile(EXCEL_PATH):
        raise FileNotFoundError(
            "Le fichier stagiaires.xlsx est introuvable.\n\n"
            "Placez-le dans le même dossier que visite.py."
        )
    wb = openpyxl.load_workbook(
        EXCEL_PATH,
        data_only=True,
        read_only=True
    )
    try:
        ws = wb.active
        people = []
        for row in range(FIRST_DATA_ROW, ws.max_row + 1):
            surname = cell_text(ws.cell(row, COL_SURNAME).value)
            first_name = cell_text(ws.cell(row, COL_FIRST_NAME).value)
            group = cell_text(ws.cell(row, COL_GROUP).value)
            if not surname and not first_name:
                continue
            label = f"{surname} {first_name}".strip()
            if group:
                label += f" — {group}"
            people.append({
                "label": label,
                "student_civility": cell_text(ws.cell(row, COL_STUDENT_CIVILITY).value),
                "pemf_civility": cell_text(ws.cell(row, COL_PEMF_CIVILITY).value),
                "surname": surname,
                "first_name": first_name,
                "group": group,
                "student_email": valid_email(ws.cell(row, COL_STUDENT_EMAIL).value),
                "school_name": cell_text(ws.cell(row, COL_SCHOOL_NAME).value),
                "school_city": cell_text(ws.cell(row, COL_SCHOOL_CITY).value),
                "school_class": cell_text(ws.cell(row, COL_SCHOOL_CLASS).value),
                "school_address": cell_text(ws.cell(row, COL_SCHOOL_ADDRESS).value),
                "school_email": valid_email(ws.cell(row, COL_SCHOOL_EMAIL).value),
                "pemf_name": cell_text(ws.cell(row, COL_PEMF_NAME).value),
                "pemf_first_name": cell_text(ws.cell(row, COL_PEMF_FIRST_NAME).value),
                "pemf_email": valid_email(ws.cell(row, COL_PEMF_EMAIL).value),
                "excel_row": row,
            })
        sheet_name = ws.title
    finally:
        wb.close()
    if not people:
        raise ValueError(
            "Aucun stagiaire n'a été trouvé dans la feuille active.\n"
            "Le programme attend les données à partir de la ligne 3."
        )
    return people, sheet_name

def get_visit_directory(person, visit_number):
    """Construit le chemin du dossier correspondant à une visite."""
    student_folder = f"{person['surname']}_{person['first_name']}"
    return os.path.join(
        STAGIAIRES_DIR,
        student_folder,
        f"visite_{visit_number}"
    )

def get_visit_date(personne, visit_number):
    """Récupère dans Excel la date correspondant au numéro de visite."""
    colonnes_dates = {
        "1": COL_FIRST_VISIT_DATE,
        "2": COL_SECOND_VISIT_DATE,
        "3": COL_THIRD_VISIT_DATE
    }
    colonne = colonnes_dates.get(str(visit_number))
    if colonne is None:
        return ""
    classeur = openpyxl.load_workbook(
        EXCEL_PATH,
        data_only=True,
        read_only=True
    )
    try:
        feuille = classeur.active
        valeur = feuille.cell(
            row=personne["excel_row"],
            column=colonne
        ).value
    finally:
        classeur.close()
    if isinstance(valeur, datetime):
        return valeur.strftime("%d/%m/%Y")
    return cell_text(valeur)

def generer_donnees_visite(personne, numero_visite, dossier_visite):
    """Crée le fichier donnees_visite.tex s'il n'existe pas."""
    fichier_donnees = os.path.join(
        dossier_visite,
        "donnees_visite.tex"
    )
    # Si le fichier existe déjà, on ne le modifie pas.
    if os.path.exists(fichier_donnees):
        return
    # -------------------------------------------------
    # Récupération des informations depuis Excel
    # -------------------------------------------------
    date_visite = get_visit_date(personne, numero_visite)
    # -------------------------------------------------
    # Modèle du fichier LaTeX
    # -------------------------------------------------
    modele = r"""
    % =====================================================
    % Informations générales sur la visite
    % =====================================================
    \newcommand{\NumeroVisite}{}
    \newcommand{\DateVisite}{}
    \newcommand{\NomStagiaire}{}
    \newcommand{\Ecole}{}
    \newcommand{\Classe}{}
    \newcommand{\NomTuteur}{}

    % =====================================================
    % Environnement
    % =====================================================
    \newcommand{\NombreEleves}{}
    \newcommand{\CahierJournal}{}
    \newcommand{\EmploiDuTemps}{}
    \newcommand{\Programmation}{}
    \newcommand{\FicheSequence}{}
    \newcommand{\FicheSeance}{}
    \newcommand{\Affichages}{}
    \newcommand{\Environnement}{}

    % =====================================================
    % Axes d'analyse
    % =====================================================
    \newcommand{\CodeCompetenceAxeUn}{}
    \newcommand{\CodeCompetenceAxeDeux}{}"""
    # -------------------------------------------------
    # Remplacement des informations générales
    # -------------------------------------------------
    remplacements = {
        r"\newcommand{\NumeroVisite}{}":
            rf"\newcommand{{\NumeroVisite}}{{{numero_visite}}}",
        r"\newcommand{\DateVisite}{}":
            rf"\newcommand{{\DateVisite}}{{{date_visite}}}",
        r"\newcommand{\NomStagiaire}{}":
            rf"\newcommand{{\NomStagiaire}}{{{personne['first_name']} {personne['surname']}}}",
        r"\newcommand{\Ecole}{}":
            rf"\newcommand{{\Ecole}}{{{personne['school_name']}}}",
        r"\newcommand{\Classe}{}":
            rf"\newcommand{{\Classe}}{{{personne['school_class']}}}",
        r"\newcommand{\NomTuteur}{}":
            rf"\newcommand{{\NomTuteur}}{{{personne['pemf_first_name']} {personne['pemf_name']}}}",
    }
    for ancien, nouveau in remplacements.items():
        modele = modele.replace(ancien, nouveau)
    # -------------------------------------------------
    # Création du fichier
    # -------------------------------------------------
    with open(fichier_donnees, "w", encoding="utf-8") as fichier:
        fichier.write(modele)

def enregistrer_competences(dossier_visite, code_axe_un, code_axe_deux):
    """Enregistre les deux compétences sélectionnées dans le fichier LaTeX."""
    fichier_donnees = os.path.join(
        dossier_visite,
        "donnees_visite.tex"
    )
    if not os.path.isfile(fichier_donnees):
        raise FileNotFoundError(
            f"Fichier de données introuvable :\n{fichier_donnees}"
        )
    with open(fichier_donnees, "r", encoding="utf-8") as fichier:
        contenu = fichier.read()
    variables = {
        "CodeCompetenceAxeUn": code_axe_un,
        "CodeCompetenceAxeDeux": code_axe_deux,
    }
    for nom, code in variables.items():
        motif = rf"\\newcommand\{{\\{nom}\}}\{{[^}}]*\}}"
        remplacement = rf"\newcommand{{\{nom}}}{{{code}}}"

        if re.search(motif, contenu):
            contenu = re.sub(
                motif,
                lambda match, texte=remplacement: texte,
                contenu
            )
        else:
            contenu += f"\n{remplacement}\n"
    with open(fichier_donnees, "w", encoding="utf-8") as fichier:
        fichier.write(contenu)

def personnaliser_modele_latex(fichier_tex, dossier_visite):
    """Insère les chemins propres à la visite dans le modèle LaTeX."""
    dossier_latex = dossier_visite.replace("\\", "/")
    remplacement = (
        rf"\def\DossierVisite{{{dossier_latex}}}" + "\n"
        +"\t"+rf"\input{{\DossierVisite/donnees_visite.tex}}"
    )
    marqueur = "% Remplacer par Python"
    with open(fichier_tex, "r", encoding="utf-8") as fichier:
        contenu = fichier.read()
    contenu = contenu.replace(
        "% Remplacer par Python",
        remplacement
    )
    with open(fichier_tex, "w", encoding="utf-8") as fichier:
        fichier.write(contenu)

# =====================================================
# INITIALISATION ET CONSTRUCTION DE L'INTERFACE
# =====================================================
    
class MailerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Suivi des visites de stage")
        self.root.geometry("760x600")
        self.root.minsize(500, 500)
        self.people = []
        self.selected_person = None
        self.person_choice = tk.StringVar()
        self.etape = tk.StringVar(value="")
        self.visit_date = tk.StringVar()
        self.period = tk.StringVar(value="matin")
        self.request_math_lesson = tk.BooleanVar(value=True)
        self.request_meeting = tk.BooleanVar(value=False)
        self.attachment_path = None
        self.attachment_name = tk.StringVar(value="Aucun fichier sélectionné")
        self.preparing = False
        # Mise à jour automatique de l'affichage des boutons en cas de saisie.
        self.visit_date.trace_add("write", self.actualiser_etat_boutons)
        self.etape.trace_add("write", self.actualiser_etat_boutons)
        # Interface
        outer = ttk.Frame(root, padding=16)
        outer.pack(fill="both", expand=True)
        ttk.Label(
            outer, text="Suivi des visites de stage",
            font=("Segoe UI", 16, "bold"), anchor="center"
        ).pack(fill="x", pady=(0, 12))
        # Liste des stagiaires
        person_frame = ttk.LabelFrame(outer, text="1. Choisissez un stagiaire :", padding=10)
        person_frame.pack(fill="x", pady=(0, 3))
        self.person_combo = ttk.Combobox(
            person_frame, textvariable=self.person_choice, state="readonly"
        )
        self.person_combo.pack(fill="x")
        self.person_combo.bind("<<ComboboxSelected>>", self.afficher_suite)
        # Cette partie reste masquée tant qu'aucun stagiaire n'est sélectionné.
        self.suite_frame = ttk.Frame(outer)
        self.suite_frame.pack(fill="x", expand=False, anchor="nw")
        self.suite_frame.pack_forget()
        # Choix de l'étape du suivi
        type_frame = ttk.LabelFrame(
            self.suite_frame,
            text="2. Étape du suivi de visite",
            padding=10
        )
        type_frame.pack(fill="x", pady=(0, 3))
        ttk.Radiobutton(
            type_frame,
            text="Courrier 1 — Préparation de la visite",
            variable=self.etape,
            value="1",
            command=self.afficher_champs_courrier
        ).pack(anchor="w")
        ttk.Radiobutton(
            type_frame,
            text="Courrier 2 — Rappel de l'écrit réflexif",
            variable=self.etape,
            value="2",
            command=self.afficher_champs_courrier
        ).pack(anchor="w")
        ttk.Radiobutton(
            type_frame,
            text="Écrit conseil — Création et compilation du PDF",
            variable=self.etape,
            value="3",
            command=self.afficher_champs_courrier
        ).pack(anchor="w")
        ttk.Radiobutton(
            type_frame,
            text="Courrier 3 — Transmission de l'écrit conseil",
            variable=self.etape,
            value="4",
            command=self.afficher_champs_courrier
        ).pack(anchor="w")
        self.fields_frame = ttk.Frame(self.suite_frame)
        self.fields_frame.pack(fill="x", expand=True)
        self.fields_frame.pack_forget()
        # Courrier 1 : la date saisie est enregistrée dans la première cellule libre de R, S ou T.
        self.courrier1_frame = ttk.Frame(self.fields_frame)
        date_frame = ttk.LabelFrame(self.courrier1_frame, text="3. Date de visite", padding=10)
        date_frame.pack(fill="x", pady=(0, 6))
        date_row = ttk.Frame(date_frame)
        date_row.pack(fill="x")
        ttk.Label(date_row, text="Date (JJ/MM/AAAA) :").pack(side="left")
        ttk.Entry(date_row, textvariable=self.visit_date, width=16).pack(side="left", padx=(8, 16))
        ttk.Label(date_row, text="Période :").pack(side="left")
        ttk.Combobox(
            date_row, textvariable=self.period, values=("matin", "après-midi"),
            state="readonly", width=14
        ).pack(side="left", padx=8)
        ttk.Checkbutton(
            date_frame, text="Demander une séance de mathématiques",
            variable=self.request_math_lesson
        ).pack(anchor="w", pady=(8, 0))
        # Courrier 2 : rappel de l'écrit réflexif
        self.courrier_reflexif_frame = ttk.Frame(self.fields_frame)
        reflexif_frame = ttk.LabelFrame(
            self.courrier_reflexif_frame,
            text="3. Rappel de l'écrit réflexif",
            padding=10
        )
        reflexif_frame.pack(fill="x", pady=(0, 6))
        reflexif_row = ttk.Frame(reflexif_frame)
        reflexif_row.pack(fill="x")
        ttk.Label(
            reflexif_row,
            text="Visite concernée :"
        ).pack(side="left")
        self.reflexif_visit_number = tk.StringVar(value="1")
        self.reflexif_visit_combo = ttk.Combobox(
            reflexif_row,
            textvariable=self.reflexif_visit_number,
            values=("1", "2", "3"),
            state="readonly",
            width=8
        )
        self.reflexif_visit_combo.pack(side="left", padx=8)
        # Écrit conseil : création et compilation du PDF
        self.ecrit_conseil_frame = ttk.Frame(self.fields_frame)
        ecrit_frame = ttk.LabelFrame(
            self.ecrit_conseil_frame,
            text="3. Création de l'écrit conseil",
            padding=10
        )
        ecrit_frame.pack(fill="x", pady=(0, 6))
        # Sélection de la visite
        visit_row = ttk.Frame(ecrit_frame)
        visit_row.pack(fill="x", pady=(0, 10))
        ttk.Label(visit_row, text="Visite :").pack(side="left")
        self.visit_number = tk.StringVar(value="1")
        self.visit_combo = ttk.Combobox(
            visit_row,
            textvariable=self.visit_number,
            values=("1", "2", "3"),
            state="readonly",
            width=8
        )
        self.visit_combo.pack(side="left", padx=8)
        # -------------------------------------------------
        # Sélection des compétences professionnelles
        # -------------------------------------------------
        self.competence_axe_un = tk.StringVar()
        self.competence_axe_deux = tk.StringVar()
        self.competence_axe_un.trace_add(
            "write", self.actualiser_etat_boutons
        )
        self.competence_axe_deux.trace_add(
            "write", self.actualiser_etat_boutons
        )
        competences_frame = ttk.LabelFrame(
            ecrit_frame,
            text="Compétences professionnelles retenues",
            padding=10
        )
        competences_frame.pack(fill="x", pady=(0, 10))
        # Axe 1
        ttk.Label(
            competences_frame,
            text="Axe 1 :"
        ).pack(anchor="w")
        self.competence_combo_axe_un = ttk.Combobox(
            competences_frame,
            textvariable=self.competence_axe_un,
            values=LIBELLES_COMPETENCES,
            state="readonly"
        )
        self.competence_combo_axe_un.pack(fill="x", pady=(3, 8))
        # Axe 2
        ttk.Label(
            competences_frame,
            text="Axe 2 :"
        ).pack(anchor="w")
        self.competence_combo_axe_deux = ttk.Combobox(
            competences_frame,
            textvariable=self.competence_axe_deux,
            values=LIBELLES_COMPETENCES,
            state="readonly"
        )
        self.competence_combo_axe_deux.pack(fill="x", pady=(3, 0))
        # Courrier 2 : la pièce jointe est sélectionnée parmi les fichiers.
        self.courrier2_frame = ttk.Frame(self.fields_frame)
        attachment_frame = ttk.LabelFrame(
            self.courrier2_frame,
            text="3. Écrit conseil",
            padding=10
        )
        attachment_frame.pack(fill="x", pady=(0, 6))
        ttk.Checkbutton(
            attachment_frame,
            text="Proposer un rendez-vous à l’INSPÉ ou par téléphone",
            variable=self.request_meeting
        ).pack(anchor="w", pady=(0, 8))
        ttk.Button(
            attachment_frame,
            text="Choisir l’écrit conseil…",
            command=self.choisir_piece_jointe
        ).pack(anchor="w")
        ttk.Label(
            attachment_frame,
            textvariable=self.attachment_name,
            wraplength=680
        ).pack(anchor="w", pady=(5, 0))
        # Message d'état
        self.status = ttk.Label(self.suite_frame, text="", wraplength=710, foreground="red")
        # Bouton de validation
        self.buttons_frame = ttk.Frame(self.suite_frame)
        self.action_button = ttk.Button(
            self.buttons_frame,
            text="",
            command=self.valider_etape
        )
        self.action_button.pack(side="right") 
        self.reload_people()
        
    # -----------------------------------------------------
    # GESTION DE L'AFFICHAGE ET DES INTERACTIONS
    # -----------------------------------------------------
    
    def afficher_suite(self, event=None):
        """Affiche les choix après sélection du stagiaire."""
        index = self.person_combo.current()
        if not 0 <= index < len(self.people):
            self.selected_person = None
            self.suite_frame.pack_forget()
            return
        self.selected_person = self.people[index]
        self.competence_axe_un.set("")
        self.competence_axe_deux.set("")
        self.etape.set("")
        self.visit_date.set("")
        self.reflexif_visit_number.set("1")
        self.attachment_path = None
        self.attachment_name.set("Aucun fichier sélectionné")
        self.suite_frame.pack(fill="x", expand=False, anchor="nw", pady=0)
        self.afficher_champs_courrier()

    def afficher_champs_courrier(self):
        """Affiche seulement les champs utiles au courrier choisi."""
        self.fields_frame.pack_forget()
        self.courrier1_frame.pack_forget()
        self.courrier_reflexif_frame.pack_forget()
        self.ecrit_conseil_frame.pack_forget()
        self.courrier2_frame.pack_forget()
        kind = self.etape.get()
        if kind in ("1", "2", "3", "4"):
            self.fields_frame.pack(fill="x", expand=False)
        if kind == "1":
            self.courrier1_frame.pack(fill="x")
        elif kind == "2":
            self.courrier_reflexif_frame.pack(fill="x")
        elif kind == "3":
            self.ecrit_conseil_frame.pack(fill="x")
        elif kind == "4":
            self.courrier2_frame.pack(fill="x")
        self.actualiser_etat_boutons()

    def actualiser_etat_boutons(self, *_args):
        """N'affiche les boutons que si les champs requis sont prêts."""
        ready = False
        kind = self.etape.get()
        no_date_slot = False
        erreur_excel = None
        if self.selected_person and kind == "1":
            # Vérifie d'abord le format de la date.
            try:
                datetime.strptime(self.visit_date.get().strip(), "%d/%m/%Y")
            except ValueError:
                ready = False
            else:
                # Puis vérifie la disponibilité d'une cellule dans Excel.
                try:
                    ready = self.date_slot_available(self.selected_person)
                    no_date_slot = not ready
                except Exception as exc:
                    erreur_excel = str(exc)
        elif self.selected_person and kind == "2":
            # Le rappel de l'écrit réflexif ne nécessite
            # aucune saisie supplémentaire.
            ready = True
        elif self.selected_person and kind == "3":
            ready = bool(
                self.competence_axe_un.get()
                and self.competence_axe_deux.get()
            )
        elif self.selected_person and kind == "4":
            ready = bool(
                self.attachment_path
                and os.path.isfile(self.attachment_path)
            )
        # Réinitialise l'affichage avant de le reconstruire.
        self.buttons_frame.pack_forget()
        self.status.pack_forget()
        if erreur_excel:
            self.status.config(
                text=f"Impossible de vérifier les dates dans Excel : {erreur_excel}",
                foreground="red"
            )
            self.status.pack(anchor="w", pady=(5, 0))
        elif no_date_slot:
            self.status.config(
                text=(
                    "Les trois dates de visite sont déjà renseignées dans Excel. "
                    "Vérifiez le classeur avant de préparer un nouveau courrier."
                ),
                foreground="red"
            )
            self.status.pack(anchor="w", pady=(5, 0))
        elif ready:
            self.status.config(text="", foreground="red")
            libelles = {
                "1": "Préparer le mail",
                "2": "Préparer le mail",
                "3": "Préparer l'écrit conseil",
                "4": "Préparer le mail"
            }
            self.action_button.config(text=libelles.get(kind, "Valider"))
            self.buttons_frame.pack(
                fill="x",
                side="bottom",
                pady=(8, 0)
            )

    def valider_etape(self):
        """Lance l'action correspondant à l'étape sélectionnée."""
        kind = self.etape.get()
        if kind == "1":
            self.prepare_email()
        elif kind == "2":
            self.prepare_email_reflexif()
        elif kind == "3":
            self.generer_ecrit_conseil()
        elif kind == "4":
            self.prepare_email()
         
    # -----------------------------------------------------
    # GESTION DES DONNÉES EXCEL
    # -----------------------------------------------------

    def reload_people(self):
        """Charge les noms depuis le classeur Excel."""
        try:
            self.people, _sheet_name = load_people()
            self.person_combo["values"] = [p["label"] for p in self.people]
            self.person_combo.set("")
            self.person_choice.set("")
            self.selected_person = None
        except Exception as exc:
            self.people = []
            self.selected_person = None
            self.person_combo["values"] = []
            self.person_combo.set("")
            self.person_choice.set("")
            messagebox.showerror("Erreur de chargement", str(exc))  
       
    def date_slot_available(self, personne):
        """Vérifie qu'au moins une des trois cellules de date est libre."""
        wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True, read_only=True)
        try:
            ws = wb.active
            row = personne["excel_row"]
            colonnes = (
                COL_FIRST_VISIT_DATE,
                COL_SECOND_VISIT_DATE,
                COL_THIRD_VISIT_DATE,
            )
            return any(
                ws.cell(row=row, column=column).value in (None, "")
                for column in colonnes
            )
        finally:
            wb.close()

    def enregistrer_date_visite(self, personne, date_obj):
        """Enregistre la date dans la première cellule libre de R, S ou T."""
        wb = openpyxl.load_workbook(EXCEL_PATH)
        try:
            ws = wb.active
            row = personne["excel_row"]
            colonnes = [
                COL_FIRST_VISIT_DATE,
                COL_SECOND_VISIT_DATE,
                COL_THIRD_VISIT_DATE,
            ]
            for column in colonnes:
                cell = ws.cell(row=row, column=column)
                if cell.value in (None, ""):
                    cell.value = date_obj.date()
                    cell.number_format = "dd/mm/yyyy"
                    wb.save(EXCEL_PATH)
                    return
            raise ValueError(
                "Les trois dates de visite sont déjà renseignées dans Excel."
                "Aucune date n'a été remplacée."
            )
        finally:
            wb.close()

    # -----------------------------------------------------
    # GESTION DES FICHIERS ET DES ÉCRITS CONSEILS
    # -----------------------------------------------------
    
    def choisir_piece_jointe(self):
        """Choisit le fichier d'écrit conseil obligatoire pour le courrier 2."""
        personne = self.selected_person
        visit_number = self.visit_number.get()
        if not personne or not visit_number:
            messagebox.showwarning(
                "Écrit conseil",
                "Veuillez d'abord sélectionner un stagiaire et un numéro de visite."
            )
            return
        dossier_visite = get_visit_directory(
            personne,
            visit_number
        )
        chemin = filedialog.askopenfilename(
            title="Choisir l’écrit conseil",
            initialdir=dossier_visite,
            filetypes=[
                ("Documents Word et PDF", "*.doc *.docx *.pdf"),
                ("Tous les fichiers", "*.*")
            ]
        )
        if chemin:
            self.attachment_path = chemin
            self.attachment_name.set(os.path.basename(chemin))
        self.actualiser_etat_boutons()
         
    def generer_ecrit_conseil(self):
        """Prépare le fichier LaTeX de l'écrit conseil."""
        personne = self.selected_person
        if not personne:
            messagebox.showwarning(
                "Écrit conseil",
                "Veuillez d'abord sélectionner un stagiaire."
            )
            return
        visit_number = self.visit_number.get()
        if not visit_number:
            messagebox.showwarning(
                "Écrit conseil",
                "Veuillez sélectionner un numéro de visite."
            )
            return
        # Vérification des compétences sélectionnées
        libelle_axe_un = self.competence_axe_un.get()
        libelle_axe_deux = self.competence_axe_deux.get()
        if not libelle_axe_un or not libelle_axe_deux:
            messagebox.showwarning(
                "Compétences manquantes",
                "Veuillez sélectionner une compétence pour chacun des deux axes."
            )
            return
        code_axe_un = CODES_COMPETENCES[libelle_axe_un]
        code_axe_deux = CODES_COMPETENCES[libelle_axe_deux]
        dossier_visite = get_visit_directory(
            personne,
            visit_number
        )
        try:
            os.makedirs(dossier_visite, exist_ok=True)
            # Copie des fichiers de travail depuis le modèle
            for nom_fichier in ("observations.tex", "analyse.tex"):
                fichier_modele = os.path.join(MODELE_DIR, nom_fichier)
                fichier_destination = os.path.join(dossier_visite, nom_fichier)

                if os.path.isfile(fichier_modele) and not os.path.exists(fichier_destination):
                    shutil.copy2(fichier_modele, fichier_destination)
            fichier_tex = os.path.join(
                dossier_visite,
                "ecrit_conseil.tex"
            )
            # Création du fichier à partir du modèle
            if not os.path.exists(fichier_tex):
                if not os.path.isfile(MODELE_LATEX):
                    raise FileNotFoundError(
                        f"Modèle LaTeX introuvable :\n{MODELE_LATEX}"
                    )
                shutil.copy2(MODELE_LATEX, fichier_tex)
                personnaliser_modele_latex(
                    fichier_tex,
                    dossier_visite
                )
            else:
                messagebox.showinfo(
                    "Fichier existant",
                    "Un fichier existe déjà pour cette visite. Rien ne sera modifié."
                )
            # Création ou actualisation des données administratives
            generer_donnees_visite(
                personne,
                visit_number,
                dossier_visite
            )
            enregistrer_competences(
                dossier_visite,
                code_axe_un,
                code_axe_deux
            )
            os.startfile(fichier_tex)
            # Retour à l'écran initial
            self.reinitialiser_formulaire()
        except Exception as e:
            messagebox.showerror(
                "Erreur",
                f"Impossible de préparer l'écrit conseil.\n\n{e}"
            )
        
    # -----------------------------------------------------
    # GESTION DE LA DATE LIMITE D'ENVOI DE L'ÉCRIT RÉFLEXIF
    # -----------------------------------------------------
    
    def calculer_date_limite_reflexif(self, personne, visit_number):
        """Calcule le dimanche correspondant ou suivant les 15 jours après la visite."""

        date_visite = get_visit_date(personne, visit_number)

        if not date_visite:
            raise ValueError(
                f"La date de la visite {visit_number} n'est pas renseignée dans Excel."
            )

        date_visite = datetime.strptime(date_visite, "%d/%m/%Y")
        date_limite = date_visite + timedelta(days=15)

        jours_avant_dimanche = (6 - date_limite.weekday()) % 7
        date_limite += timedelta(days=jours_avant_dimanche)

        return date_limite

    def prepare_email_reflexif(self):
        """Prépare le brouillon Outlook de rappel de l'écrit réflexif."""
        if self.preparing:
            return
        if not self.people:
            messagebox.showwarning(
                "Fichier Excel indisponible",
                "Impossible de lire stagiaires.xlsx. Vérifiez que le fichier est accessible."
            )
            return
        if not self.selected_person:
            messagebox.showwarning(
                "Stagiaire manquant",
                "Sélectionnez un stagiaire dans la liste."
            )
            return
        p = self.selected_person
        if not p["student_email"]:
            messagebox.showerror(
                "Adresse manquante",
                "L'adresse Mail UPEC de ce stagiaire est absente ou invalide."
            )
            return
        visit_number = self.reflexif_visit_number.get()
        if not visit_number:
            messagebox.showwarning(
                "Visite manquante",
                "Veuillez sélectionner un numéro de visite."
            )
            return
        # Calcul de la date limite indicative.
        try:
            date_limite = self.calculer_date_limite_reflexif(
                p,
                visit_number
            )
            date_limite_text = date_limite.strftime("%d/%m/%Y")
        except Exception as exc:
            messagebox.showerror(
                "Date de visite indisponible",
                f"Impossible de calculer la date limite.\n\n{exc}"
            )
            return
        subject = "Rappel – Écrit réflexif à la suite de la visite"
        greeting = f"Bonjour {html.escape(p['first_name'])},"
        body_html = f"""
        <p>{greeting}</p>
        <p>
        À la suite de ma visite dans votre classe, je vous rappelle que vous devez me transmettre votre écrit réflexif dans un délai de 15 jours suivant la visite (Au plus tard le
        <strong>{date_limite_text}</strong>).
        </p>
        <p>
        <strong>Important :</strong> l'évaluation porte sur votre capacité à analyser la séance observée et à faire évoluer votre pratique professionnelle, en aucun cas sur le déroulement de celle-ci.
        </p>
        <p>
        Votre écrit, de <strong>2 pages maximum (hors annexes)</strong>, sera organisé autour des éléments suivants :
        </p>
        <p><strong>1. Analyse de la séance (4 points)</strong></p>
        <ul>
            <li>Comparer ce qui avait été anticipé et ce qui s'est réellement déroulé.</li>
            <li>Formuler des hypothèses pour expliquer les éventuels écarts observés.</li>
        </ul>
        <p><strong>2. Appropriation des préconisations (3 points)</strong></p>
        <ul>
            <li>Présenter les ajustements déjà apportés à votre pratique.</li>
            <li>Préciser ceux que vous envisagez de mettre en œuvre à la suite des échanges.</li>
        </ul>
        <p><strong>3. Questionnements professionnels (2 points)</strong></p>
        <ul>
            <li>Faire apparaître les questions que cette séance et l'entretien ont pu susciter dans votre réflexion professionnelle.</li>
        </ul>
        <p><strong>4. Qualité de l'écrit (1 point)</strong></p>
        <ul>
            <li>Veiller à la clarté de la présentation, à la structuration du propos et à l'orthographe.</li>
        </ul>
        <p>Vous pourrez choisir un axe de réflexion parmi les points abordés lors de notre entretien : un geste professionnel, un moment d'apprentissage ou toute autre dimension de la séance qui vous semble mériter une analyse approfondie.</p>
        <p>À la réception de votre écrit réflexif, je vous transmettrai à mon tour mon écrit conseil, qui viendra compléter les échanges engagés à la suite de la visite.</p>
        <p>Je reste bien entendu disponible si vous souhaitez des renseignements complémentaires ou si vous avez besoin d'un accompagnement dans la rédaction de cet écrit.</p>
        <p>Bien cordialement,</p>
        """
        self.preparing = True
        self.action_button.config(state="disabled")
        try:
            outlook = win32com.client.Dispatch("Outlook.Application")
            mail = outlook.CreateItem(0)
            # Le stagiaire est le seul destinataire.
            nom_stagiaire = (
                f'{p["first_name"]} {p["surname"]}'.strip()
            )
            mail.To = self.formater_destinataire(
                nom_stagiaire,
                p["student_email"]
            )
            # La PEMF reçoit le message en copie.
            pemf_nom = (
                f'{p["pemf_first_name"]} {p["pemf_name"]}'.strip()
            )
            mail.CC = self.formater_destinataire(
                pemf_nom,
                p["pemf_email"]
            )
            mail.BCC = ""
            mail.Subject = subject
            # Affiche le message pour récupérer la signature Outlook.
            mail.Display()
            signature_html = mail.HTMLBody or ""
            # Insère le texte du courrier avant la signature.
            mail.HTMLBody = re.sub(
                r"(<body\b[^>]*>)",
                lambda match: match.group(1) + body_html.strip(),
                signature_html,
                count=1,
                flags=re.IGNORECASE
            )
            mail.Save()
            # Réinitialise le formulaire après la préparation.
            self.reinitialiser_formulaire()

            # Affiche le message de confirmation.
            self.status.config(
                text=(
                    "Message ouvert dans Outlook. "
                    "Vérifiez le contenu avant l'envoi."
                ),
                foreground="red"
            )
            self.status.pack()
        except Exception as exc:
            messagebox.showerror(
                "Impossible d'ouvrir Outlook",
                "Outlook n'a pas pu préparer le message.\n\n"
                "Vérifiez qu'Outlook classique est installé et configuré.\n\n"
                f"Détail : {exc}"
            )
        finally:
            self.preparing = False
            self.action_button.config(state="normal")
    
    # -----------------------------------------------------
    # GESTION DES COURRIELS ET RENDEZ-VOUS OUTLOOK
    # -----------------------------------------------------
    
    def prepare_email(self):
        """Vérifie les données puis ouvre un brouillon Outlook."""
        # Évite les doubles clics pendant la préparation du message.
        if self.preparing:
            return
        if not self.people:
            messagebox.showwarning(
                "Fichier Excel indisponible",
                "Impossible de lire stagiaires.xlsx. Vérifiez que le fichier est dans le même dossier que le programme, puis relancez celui-ci."
            )
            return
        if not self.selected_person:
            messagebox.showwarning(
                "Stagiaire manquant",
                "Sélectionnez un stagiaire dans la liste."
            )
            return
        p = self.selected_person
        kind = self.etape.get()
        if kind not in {"1", "4"}:
            messagebox.showwarning(
                "Courrier manquant",
                "Choisissez le type de courrier."
            )
            return
        if not p["student_email"]:
            messagebox.showerror(
                "Adresse manquante",
                "L'adresse Mail UPEC de ce stagiaire est absente ou invalide."
            )
            return
        if not p["pemf_email"]:
            messagebox.showerror(
                "Adresse manquante",
                "L'adresse académique du PEMF est absente ou invalide."
            )
            return
        date_obj = None
        if kind == "1":
            if not p["school_email"]:
                messagebox.showerror(
                    "Adresse manquante",
                    "L'adresse académique de l'établissement est absente ou invalide."
                )
                return
            try:
                date_obj = datetime.strptime(
                    self.visit_date.get().strip(), "%d/%m/%Y"
                )
                date_text = date_obj.strftime("%d/%m/%Y")
            except ValueError:
                messagebox.showerror(
                    "Date à vérifier",
                    "Saisissez une date valide au format JJ/MM/AAAA."
                )
                return
            # Vérifie qu'une cellule de date est encore disponible.
            try:
                if not self.date_slot_available(p):
                    messagebox.showerror(
                        "Dates déjà renseignées",
                        "Les trois dates de visite sont déjà renseignées dans Excel."
                    )
                    return
            except Exception as exc:
                messagebox.showerror(
                    "Lecture Excel impossible",
                    f"Impossible de vérifier les dates dans Excel.\n\n{exc}"
                )
                return
            subject = (
                f"Visite de formation – {p['first_name']} {p['surname']}"
            )
            greeting = f"Bonjour {html.escape(p['first_name'])},"
            liberation = (
                "libérée"
                if self.is_female(p["student_civility"])
                else "libéré"
            )
            math_request = (
                "<li>Prévoir explicitement une séance de mathématiques avant la récréation, afin que je puisse observer votre pratique et vous proposer des pistes de réflexion adaptées  à l'activité mathématique des élèves ;</li>"
                if self.request_math_lesson.get()
                else ""
            )
            math_prep = (
                "en particulier celle de la séance de mathématiques, "
                if self.request_math_lesson.get()
                else ""
            )
            body_html = f"""
            <p>{greeting}</p>
            <p>Je vous informe que je viendrai vous rendre visite le <strong>{date_text} {html.escape(self.period.get())}</strong>.</p>
            <p>Je vous invite à vous organiser avec vos collègues afin d'être {liberation} de vos obligations de service durant la récréation, pour que nous puissions prendre un court temps d'échange à l'issue de l'observation.</p>
            <p>Je vous remercie de bien vouloir :</p>
            <ul>
                {math_request}
                <li>M'adresser avant la visite les documents suivants :
                    <ul>
                        <li>Votre emploi du temps de la journée (photocopie du cahier journal) ;</li>
                        <li>Vos fiches de préparation, {math_prep} ainsi que leur place dans les séquences en cours ;</li>
                        <li>Tout autre document que vous jugerez utile au suivi de cette visite.</li>
                    </ul>
                </li>
            </ul>
            <p>Je vous remercie par avance pour ces éléments.</p>
            <p>Bien cordialement,</p>
            """
        else:
            # La pièce jointe est obligatoire pour le courrier 3.
            if (
                not self.attachment_path
                or not os.path.isfile(self.attachment_path)
            ):
                messagebox.showerror(
                    "Pièce jointe manquante",
                    "Choisissez l'écrit conseil à joindre avant de préparer le message Outlook."
                )
                return
            subject = (
                f"Écrit conseil à la suite de la visite – "
                f"{p['first_name']} {p['surname']}"
            )
            greeting = f"Bonjour {html.escape(p['first_name'])},"
            if self.is_male(p["pemf_civility"]):
                tutorat = "tuteur"
            elif self.is_female(p["pemf_civility"]):
                tutorat = "tutrice"
            else:
                tutorat = "tuteur ou tutrice"
            rendez_vous = (
                "<br>Pour vous y aider, je vous propose que nous convenions d'un rendez-vous à l'INSPÉ ou par téléphone, selon vos disponibilités."
                if self.request_meeting.get()
                else ""
            )
            body_html = f"""
            <p>{greeting}</p>
            <p>À la suite de notre visite, je vous invite à prendre connaissance de l'écrit conseil joint à ce message.<br>
            Je vous remercie de prendre un temps pour le lire et réfléchir aux adaptations qu'il pourrait vous conduire à envisager dans votre pratique.
            {rendez_vous}</p>
            <p>Je transmets également ce document à votre {tutorat} de la DSDEN, afin d'assurer la continuité entre les visites et les conseils qui vous sont proposés.<br>
            Si vous le souhaitez, vous pouvez utiliser la fonction « Répondre à tous » pour nous faire part de votre réflexion.</p>
            <p>Bien cordialement,</p>
            """
        self.preparing = True
        self.action_button.config(state="disabled")
        try:
            outlook = win32com.client.Dispatch("Outlook.Application")
            mail = outlook.CreateItem(0)
            # Destinataire principal : le stagiaire.
            nom_stagiaire = f'{p["first_name"]} {p["surname"]}'.strip()
            mail.To = self.formater_destinataire(
                nom_stagiaire, p["student_email"]
            )
            # Destinataires en copie.
            pemf_nom = (
                f'{p["pemf_first_name"]} {p["pemf_name"]}'.strip()
            )
            pemf_destinataire = self.formater_destinataire(
                pemf_nom, p["pemf_email"]
            )
            if kind == "1":
                ecole_nom = p["school_name"].strip()
                ecole_ville = p["school_city"].strip()
                nom_ecole = f"École {ecole_nom}" if ecole_nom else "Établissement"
                if ecole_ville:
                    nom_ecole += f" – {ecole_ville}"
                ecole_destinataire = self.formater_destinataire(
                    nom_ecole, p["school_email"]
                )
                mail.CC = "; ".join(
                    [ecole_destinataire, pemf_destinataire]
                )
            else:
                mail.CC = pemf_destinataire
            mail.Subject = subject
            # Affiche le message pour récupérer la signature Outlook.
            mail.Display()
            signature_html = mail.HTMLBody or ""
            # Insère le texte du courrier avant la signature.
            mail.HTMLBody = re.sub(
                r"(<body\b[^>]*>)",
                lambda match: match.group(1) + body_html.strip(),
                signature_html,
                count=1,
                flags=re.IGNORECASE
            )
            # Ajoute la pièce jointe pour le courrier 3.
            if kind == "4":
                if (
                    not self.attachment_path
                    or not os.path.isfile(self.attachment_path)
                ):
                    messagebox.showerror(
                        "Pièce jointe manquante",
                        "Le fichier choisi n'est plus accessible. "
                        "Sélectionnez à nouveau l'écrit conseil."
                    )
                    mail.Close(1)  # Ferme le brouillon sans l'enregistrer.
                    return
                mail.Attachments.Add(self.attachment_path)
            mail.Save()
            # Enregistre la date et crée le rendez-vous pour le courrier 1.
            if kind == "1":
                try:
                    self.enregistrer_date_visite(p, date_obj)
                except Exception as exc:
                    messagebox.showerror(
                        "Enregistrement Excel impossible",
                        "Le brouillon Outlook a été préparé, mais la date n'a pas pu être enregistrée dans Excel.\n\n"
                        "Vérifiez que le fichier stagiaires.xlsx n'est pas verrouillé ou inaccessible.\n\n"
                        f"Détail : {exc}"
                    )
                    return
                self.creer_rendez_vous(p, date_obj)
            self.status.config(
                text=(
                    "Message ouvert dans Outlook. Vérifiez les destinataires et le contenu avant l'envoi."
                ),
                foreground="red"
            )
            # Réinitialise le formulaire après la préparation réussie.
            self.reinitialiser_formulaire()
        except Exception as exc:
            messagebox.showerror(
                "Impossible d'ouvrir Outlook",
                "Outlook n'a pas pu préparer le message.\n\n"
                "Vérifiez qu'Outlook classique est installé et configuré.\n\n"
                f"Détail : {exc}"
            )
        finally:
            self.preparing = False
            self.action_button.config(state="normal")
    
    def creer_rendez_vous(self, personne, date_obj):
        """Crée et enregistre le rendez-vous de visite dans Outlook."""
        try:
            # Détermine les horaires à partir de la période choisie.
            if self.period.get() == "matin":
                heure_debut, heure_fin = "08:30", "11:00"
            else:
                heure_debut, heure_fin = "13:30", "16:00"
            debut = date_obj.replace(
                hour=int(heure_debut[:2]), minute=int(heure_debut[3:]), second=0, microsecond=0
            )
            fin = date_obj.replace(
                hour=int(heure_fin[:2]), minute=int(heure_fin[3:]), second=0, microsecond=0
            )
            # Connexion à Outlook classique.
            outlook = win32com.client.Dispatch("Outlook.Application")
            rendez_vous = outlook.CreateItem(1)
            rendez_vous.Subject = (
                f"Visite de {personne['first_name']} {personne['surname']}"
            )
            rendez_vous.Start = debut.strftime("%d/%m/%Y %H:%M")
            rendez_vous.End = fin.strftime("%d/%m/%Y %H:%M")
            rendez_vous.Location = personne["school_address"]
            rendez_vous.Save()
        except Exception as exc:
            messagebox.showerror(
                "Rendez-vous Outlook",
                "Le brouillon du courriel a été préparé, mais le "
                "rendez-vous n'a pas pu être créé dans Outlook.\n\n"
                f"Détail : {exc}"
            )

    # =====================================================
    # FONCTIONS DE MISE EN FORME
    # =====================================================

    @staticmethod
    def is_female(civility):
        value = civility.strip().lower().replace(".", "")
        return value in {"madame", "mme"} or value.startswith("madame ")

    @staticmethod
    def is_male(civility):
        value = civility.strip().lower().replace(".", "")
        return value in {"monsieur", "m."} or value.startswith("monsieur ")
    
    @staticmethod
    def formater_destinataire(nom_affiche, email):
        """Associe un nom d'affichage à une adresse électronique."""
        if not email:
            return ""
        if nom_affiche.strip():
            return f'"{nom_affiche.strip()}" <{email}>'
        return email

    # =====================================================
    # RÉINITIALISATION DU FORMULAIRE
    # =====================================================
       
    def reinitialiser_formulaire(self):
        """Réinitialise les champs pour préparer un autre courrier."""
        # Efface la sélection du stagiaire et les champs associés.
        self.person_choice.set("")
        self.person_combo.set("")
        self.selected_person = None
        # Réinitialise le type de suivi
        self.etape.set("")
        # Réinitialise les champs de visite.
        self.visit_date.set("")
        self.period.set("matin")
        self.visit_number.set("1")
        self.reflexif_visit_number.set("1")
        # Réinitialise les compétences
        self.competence_axe_un.set("")
        self.competence_axe_deux.set("")
        # Rétablit les cases à cocher par défaut.
        self.request_math_lesson.set(True)
        self.request_meeting.set(False)
        # Efface la pièce jointe sélectionnée.
        self.attachment_path = None
        self.attachment_name.set("Aucun fichier sélectionné")
        # Masque les champs, les messages et les boutons.
        self.fields_frame.pack_forget()
        self.suite_frame.pack_forget()
        self.status.pack_forget()
        self.buttons_frame.pack_forget()
        # Replace le curseur sur la liste des stagiaires.
        self.person_combo.focus_set()

if __name__ == "__main__":
    root = tk.Tk()
    app = MailerApp(root)
    root.mainloop()