import tkinter

def nul():
    message_label.config(text="Match nul !")
    desactiver_boutons()
    bouton_rejouer.grid(row=3, column=0, columnspan=3)

def gagner():
    global gagnant
    if gagnant is False:
        gagnant = True
        message_label.config(text=f"Joueur {joueur_courant} a gagné !")
        desactiver_boutons()
        bouton_rejouer.grid(row=3, column=0, columnspan=3)

def changer_joueur():
    global joueur_courant
    joueur_courant = "O" if joueur_courant == "X" else "X"

def coche_victoire(lig_choisie, col_choisie):
    compteur = 0
    # Détecter la victoire horizontale
    for i in range(3):
        if boutons[i][lig_choisie]['text'] == joueur_courant:
            compteur += 1
    if compteur == 3:
        gagner()
        return
    
    compteur = 0
    # Détecter la victoire verticale
    for i in range(3):
        if boutons[col_choisie][i]['text'] == joueur_courant:
            compteur += 1
    if compteur == 3:
        gagner()
        return
    
    compteur = 0
    # Détecter la victoire diagonale
    for i in range(3):
        if boutons[i][i]['text'] == joueur_courant:
            compteur += 1
    if compteur == 3:
        gagner()
        return
    
    compteur = 0
    # Détecter la victoire diagonale inversée
    for i in range(3):
        if boutons[2-i][i]['text'] == joueur_courant:
            compteur += 1
    if compteur == 3:
        gagner()
        return
    
    # Vérifier le match nul
    if gagnant is False:
        compteur = 0
        for col in range(3):
            for row in range(3):
                if boutons[col][row]["text"] in ["X", "O"]:
                    compteur += 1
        if compteur == 9:
            nul()

def place_symbole(ligne, colonne):
    if gagnant:  # empêcher de jouer après une victoire
        return
    bouton_choisi = boutons[colonne][ligne]
    if bouton_choisi["text"] == '':
        bouton_choisi.config(text=joueur_courant)
        coche_victoire(ligne, colonne)
        changer_joueur()

def desactiver_boutons():
    """Désactiver tous les boutons de la grille"""
    for col in range(3):
        for row in range(3):
            boutons[col][row].config(state="disabled")

def reset_game():
    """Réinitialiser la partie"""
    global joueur_courant, gagnant
    joueur_courant = "X"
    gagnant = False
    message_label.config(text="")
    bouton_rejouer.grid_forget()
    
    for col in range(3):
        for row in range(3):
            boutons[col][row].config(text="", state="normal")

# Créer une grille
def grille():
    for colonne in range(3):
        boutons_en_colonne = []
        for ligne in range(3):
            bouton = tkinter.Button(
                fenetre, font=("Arial", 50),
                width=5, height=3,
                command=lambda r=ligne, c=colonne: place_symbole(r, c)
            )
            bouton.grid(row=ligne, column=colonne)
            boutons_en_colonne.append(bouton)
        boutons.append(boutons_en_colonne)

# Initialisation
boutons = []
joueur_courant = "X"
gagnant = False

# Fenêtre du jeu
fenetre = tkinter.Tk()
fenetre.title("Morpion")
fenetre.minsize(500, 500)

# Message de victoire / nul
message_label = tkinter.Label(fenetre, text="", font=("Arial", 20))
message_label.grid(row=4, column=0, columnspan=3)

# Bouton rejouer (invisible au début)
bouton_rejouer = tkinter.Button(fenetre, text="Rejouer", font=("Arial", 16), command=reset_game)

grille()
fenetre.mainloop()