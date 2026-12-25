import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from pypdf import PdfWriter

class FusionPDF:
    def __init__(self, root):
        self.root = root
        self.root.title("Fusion de fichiers PDF")
        self.root.geometry("750x600")
        self.root.minsize(600, 400)
        self.dossier = None
        self.entrees = []
        self.creer_interface()

    def creer_interface(self):
        # Titre
        titre = ttk.Label(
            self.root,
            text="Fusion de fichiers PDF",
            font=("Arial", 17, "bold")
        )
        titre.pack(pady=15)
        # Sélection du dossier
        cadre_dossier = ttk.Frame(self.root)
        cadre_dossier.pack(fill="x", padx=20, pady=10)
        ttk.Button(
            cadre_dossier,
            text="Choisir un dossier",
            command=self.choisir_dossier
        ).pack(side="left")
        self.label_dossier = ttk.Label(
            cadre_dossier,
            text="Aucun dossier sélectionné"
        )
        self.label_dossier.pack(side="left", padx=15)
        # Liste des fichiers avec défilement
        cadre_liste = ttk.LabelFrame(
            self.root,
            text="Fichiers PDF et ordre de fusion"
        )
        cadre_liste.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )
        self.canvas = tk.Canvas(cadre_liste)
        scrollbar = ttk.Scrollbar(
            cadre_liste,
            orient="vertical",
            command=self.canvas.yview
        )
        self.contenu = ttk.Frame(self.canvas)
        self.contenu.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.contenu,
            anchor="nw"
        )
        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfigure(
                self.canvas_window,
                width=e.width
            )
        )
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        # Commandes
        cadre_actions = ttk.Frame(self.root)
        cadre_actions.pack(fill="x", padx=20, pady=15)
        self.label_selection = ttk.Label(
            cadre_actions,
            text="Aucun fichier sélectionné"
        )
        self.label_selection.pack(side="left")
        ttk.Button(
            cadre_actions,
            text="Fusionner les PDF",
            command=self.fusionner
        ).pack(side="right")

    def choisir_dossier(self):
        chemin = filedialog.askdirectory(
            title="Choisir le dossier contenant les PDF"
        )
        if not chemin:
            return
        self.dossier = Path(chemin)
        self.label_dossier.config(
            text=str(self.dossier)
        )
        self.afficher_fichiers()

    def afficher_fichiers(self):
        # Nettoyage de la liste précédente
        for widget in self.contenu.winfo_children():
            widget.destroy()

        self.entrees.clear()
        fichiers = sorted(
            f for f in self.dossier.glob("*.pdf")
            if f.name.lower() != "fusion.pdf"
        )
        # En-têtes
        ttk.Label(
            self.contenu,
            text="Nom du fichier",
            font=("Arial", 10, "bold")
        ).grid(row=0, column=0, sticky="w", padx=10, pady=8)
        ttk.Label(
            self.contenu,
            text="Ordre",
            font=("Arial", 10, "bold")
        ).grid(row=0, column=1, padx=20, pady=8)
        if not fichiers:
            ttk.Label(
                self.contenu,
                text="Aucun fichier PDF trouvé."
            ).grid(row=1, column=0, padx=10, pady=15)
        # Une ligne par fichier
        for i, fichier in enumerate(fichiers, start=1):
            ttk.Label(
                self.contenu,
                text=fichier.name
            ).grid(
                row=i,
                column=0,
                sticky="w",
                padx=10,
                pady=5
            )
            entree = ttk.Entry(
                self.contenu,
                width=8,
                justify="center"
            )
            entree.insert(0, "0")
            entree.grid(
                row=i,
                column=1,
                padx=20,
                pady=5
            )
            self.entrees.append((fichier, entree))
        self.label_selection.config(
            text=f"{len(fichiers)} fichier(s) disponible(s)"
        )

    def fusionner(self):
        if not self.dossier or not self.entrees:
            messagebox.showwarning(
                "Attention",
                "Veuillez choisir un dossier contenant des PDF."
            )
            return
        # Récupération des ordres
        selection = []
        try:
            for fichier, entree in self.entrees:
                valeur = entree.get().strip()
                if not valeur.isdigit():
                    raise ValueError(
                        f"Ordre invalide pour {fichier.name}"
                    )
                ordre = int(valeur)
                if ordre < 0:
                    raise ValueError("L'ordre doit être positif.")
                if ordre > 0:
                    selection.append((ordre, fichier))
        except ValueError as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return
        if not selection:
            messagebox.showwarning(
                "Attention",
                "Aucun fichier à fusionner."
            )
            return
        # Vérification des doublons
        numeros = [ordre for ordre, _ in selection]
        if len(numeros) != len(set(numeros)):
            messagebox.showerror(
                "Erreur",
                "Deux fichiers ont le même numéro d'ordre."
            )
            return
        # Vérification de la continuité
        if sorted(numeros) != list(range(1, len(selection) + 1)):
            messagebox.showerror(
                "Erreur",
                "Les numéros doivent se suivre à partir de 1."
            )
            return
        # Tri des fichiers
        selection.sort(key=lambda x: x[0])
        sortie = self.dossier / "fusion.pdf"
        if sortie.exists():
            confirmation = messagebox.askyesno(
                "Fichier existant",
                "fusion.pdf existe déjà.\nVoulez-vous le remplacer ?"
            )
            if not confirmation:
                return
        # Fusion
        writer = PdfWriter()
        try:
            for ordre, fichier in selection:
                print(f"Ajout {ordre} : {fichier.name}")
                writer.append(str(fichier))
            writer.write(str(sortie))
            writer.close()
            messagebox.showinfo(
                "Fusion terminée",
                f"{len(selection)} fichiers fusionnés.\n\n"
                f"Fichier créé :\n{sortie}"
            )
        except Exception as erreur:
            writer.close()
            messagebox.showerror(
                "Erreur de fusion",
                str(erreur)
            )

# Lancement
if __name__ == "__main__":
    root = tk.Tk()
    application = FusionPDF(root)
    root.mainloop()