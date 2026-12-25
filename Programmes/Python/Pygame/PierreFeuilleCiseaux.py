import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

import pygame
import random
import sys

# Initialisation
pygame.init()

# Dimensions de la fenêtre
LARGEUR, HAUTEUR = 600, 400
fenetre = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Pierre - Feuille - Ciseaux")

# Chargement des images
images = {
    "pierre": pygame.image.load("images/pierre.png"),
    "feuille": pygame.image.load("images/feuille.png"),
    "ciseaux": pygame.image.load("images/ciseaux.png"),
    "rien": pygame.image.load("images/rien.png")
}

# Redimensionner les images
for key in images:
    images[key] = pygame.transform.scale(images[key], (120, 120))

# Police d’écriture
font = pygame.font.SysFont("arial", 28)

# Variables de jeu
choix_joueur = "rien"
choix_ordi = "rien"
resultat = ""

# Fonction pour déterminer le gagnant
def determiner_gagnant(joueur, ordi):
    if joueur == ordi:
        return "Égalité !"
    elif (joueur == "pierre" and ordi == "ciseaux") or \
         (joueur == "feuille" and ordi == "pierre") or \
         (joueur == "ciseaux" and ordi == "feuille"):
        return "Tu as gagné !"
    else:
        return "Tu as perdu..."

# Boucle principale
clock = pygame.time.Clock()
running = True
while running:
    fenetre.fill((240, 240, 240))

    # Gestion des événements
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:  # Pierre
                choix_joueur = "pierre"
            elif event.key == pygame.K_f:  # Feuille
                choix_joueur = "feuille"
            elif event.key == pygame.K_c:  # Ciseaux
                choix_joueur = "ciseaux"

            if choix_joueur != "rien":
                choix_ordi = random.choice(["pierre", "feuille", "ciseaux"])
                resultat = determiner_gagnant(choix_joueur, choix_ordi)

    # Affichage joueur
    fenetre.blit(images[choix_joueur], (100, 140))
    texte_joueur = font.render("Toi", True, (0, 0, 0))
    fenetre.blit(texte_joueur, (140, 270))

    # Affichage ordinateur
    fenetre.blit(images[choix_ordi], (380, 140))
    texte_ordi = font.render("Ordinateur", True, (0, 0, 0))
    fenetre.blit(texte_ordi, (380, 270))

    # Affichage du résultat
    texte_resultat = font.render(resultat, True, (200, 0, 0))
    fenetre.blit(texte_resultat, (LARGEUR//2 - texte_resultat.get_width()//2, 40))

    # Instructions
    instructions = font.render("Appuie sur P (Pierre), F (Feuille), C (Ciseaux)", True, (0, 0, 128))
    fenetre.blit(instructions, (LARGEUR//2 - instructions.get_width()//2, HAUTEUR - 40))

    # Mise à jour
    pygame.display.flip()
    clock.tick(30)

pygame.quit()
sys.exit()