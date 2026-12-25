import tkinter as tk
import random

# -----------------------------
# Paramètres
# -----------------------------
LARGEUR = 800
HAUTEUR = 500

TAILLE_BALLE = 20
VITESSE_BALLE = 5

LARGEUR_RAQUETTE = 15
HAUTEUR_RAQUETTE = 100
VITESSE_RAQUETTE = 20

# -----------------------------
# Fenêtre
# -----------------------------
fenetre = tk.Tk()
fenetre.title("Pong Solitaire")

canvas = tk.Canvas(
    fenetre,
    width=LARGEUR,
    height=HAUTEUR,
    bg="black"
)
canvas.pack()

# -----------------------------
# Score
# -----------------------------
score = 0
vies = 3

texte_score = canvas.create_text(
    LARGEUR // 2,
    25,
    text=f"Score : {score}",
    fill="white",
    font=("Arial", 18, "bold")
)

texte_vies = canvas.create_text(
    LARGEUR // 2,
    55,
    text=f"Vies : {vies}",
    fill="orange",
    font=("Arial", 16, "bold")
)

# -----------------------------
# Balle
# -----------------------------
balle = canvas.create_rectangle(
    LARGEUR // 2,
    HAUTEUR // 2,
    LARGEUR // 2 + TAILLE_BALLE,
    HAUTEUR // 2 + TAILLE_BALLE,
    fill="white"
)

def reinitialiser_balle():
    global dx, dy

    canvas.coords(
        balle,
        LARGEUR // 2,
        HAUTEUR // 2,
        LARGEUR // 2 + TAILLE_BALLE,
        HAUTEUR // 2 + TAILLE_BALLE
    )

dx = random.choice([-VITESSE_BALLE, VITESSE_BALLE])
dy = random.choice([-VITESSE_BALLE, VITESSE_BALLE])

# -----------------------------
# Raquette
# -----------------------------
raquette = canvas.create_rectangle(
    LARGEUR - 40,
    HAUTEUR // 2 - HAUTEUR_RAQUETTE // 2,
    LARGEUR - 40 + LARGEUR_RAQUETTE,
    HAUTEUR // 2 + HAUTEUR_RAQUETTE // 2,
    fill="cyan"
)

# -----------------------------
# Contrôles
# -----------------------------
def monter(event):
    x1, y1, x2, y2 = canvas.coords(raquette)

    if y1 > 0:
        canvas.move(raquette, 0, -VITESSE_RAQUETTE)


def descendre(event):
    x1, y1, x2, y2 = canvas.coords(raquette)

    if y2 < HAUTEUR:
        canvas.move(raquette, 0, VITESSE_RAQUETTE)


fenetre.bind("<Up>", monter)
fenetre.bind("<Down>", descendre)

# -----------------------------
# Fin de partie
# -----------------------------
jeu_termine = False


def game_over():
    global jeu_termine

    jeu_termine = True

    canvas.create_text(
        LARGEUR // 2,
        HAUTEUR // 2,
        text="GAME OVER",
        fill="red",
        font=("Arial", 36, "bold")
    )

    canvas.create_text(
        LARGEUR // 2,
        HAUTEUR // 2 + 50,
        text=f"Score final : {score}",
        fill="white",
        font=("Arial", 20)
    )

    canvas.create_text(
        LARGEUR // 2,
        HAUTEUR // 2 + 90,
        text="Appuyez sur Échap pour quitter",
        fill="yellow",
        font=("Arial", 14)
    )

# -----------------------------
# Boucle du jeu
# -----------------------------
def animer():
    global dx, dy, score, vies

    if jeu_termine:
        return

    canvas.move(balle, dx, dy)

    x1, y1, x2, y2 = canvas.coords(balle)

    # Rebond haut/bas
    if y1 <= 0 or y2 >= HAUTEUR:
        dy = -dy

    # Rebond à gauche
    if x1 <= 0:
        dx = -dx

    # Collision avec la raquette
    bx1, by1, bx2, by2 = canvas.coords(balle)
    rx1, ry1, rx2, ry2 = canvas.coords(raquette)

    collision = (
        bx2 >= rx1 and
        bx1 <= rx2 and
        by2 >= ry1 and
        by1 <= ry2
    )

    if collision and dx > 0:
        dx = -dx

        score += 1
        canvas.itemconfig(
            texte_score,
            text=f"Score : {score}"
        )

        # Petit effet d'accélération
        if abs(dx) < 15:
            dx *= 1.05
            dy *= 1.05

    # Balle sortie à droite
    if x2 > LARGEUR:
        vies -= 1

        canvas.itemconfig(
            texte_vies,
            text=f"Vies : {vies}"
        )

        if vies <= 0:
            game_over()
            return

        reinitialiser_balle()

    fenetre.after(16, animer)


animer()

fenetre.mainloop()