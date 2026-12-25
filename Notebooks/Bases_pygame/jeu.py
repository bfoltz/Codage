import pygame
from pygame.locals import *
from balle import Balle                # Import du fichier balle.py
from random import randint             # Module d'introduction de l'aléatoire

pygame.init()

pygame.key.set_repeat(400,30)          # Fluidifier le déplacement du sprite lors du maintien de la touche enfoncée

# Création de la fenêtre
fenetre = pygame.display.set_mode((640,480))
pygame.display.set_caption("Mon premier jeu")

# Image de fond
fond = pygame.image.load("d:/Codage/Notebooks/Bases_pygame/background.jpg").convert()
fenetre.blit(fond,(0,0))

#Sprite du joueur
joueur = pygame.image.load("d:/Codage/Notebooks/Bases_pygame/joueur.png").convert_alpha() # Rendre l'image png transparente
joueurRect = joueur.get_rect()
joueurRect.topleft = (270,380)

# Liste de stockage des balles pour gérer un nombre de balles inférieur à 10
listeBalles = []

# Attente de l'événement QUIT pour fermer la fenêtre
continuer = True
while continuer :
    # Gestion du nombre de balles à l'écran et de leur apparition aléatoire
    if len(listeBalles)<10 and randint(1,500)<=10 :
        listeBalles.append(Balle('d:/Codage/Notebooks/Bases_pygame/balle.png',(randint(25,455),-25))) 
    for event in pygame.event.get() :
        if event.type == QUIT :
            continuer = False
        if event.type == KEYDOWN :    # Appuyer sur une touche
            if event.key == K_LEFT :  # Choix de la flèche de gauche
                if joueurRect.left>= 10 :
                    joueurRect = joueurRect.move(-10,0)
            if event.key == K_RIGHT : # Choix de la flèche droite
                if joueurRect.right<= 630 :
                    joueurRect = joueurRect.move(10,0)

    fenetre.blit(fond,(0,0))          # Rafraîchir l'affichage pour effacer les traces des positions du sprite
    for ball in listeBalles :
        ball.deplace()
        if ball.rect.top >= 400 :
            listeBalles.remove(ball)  # Disparition des balles après la sortie de l'écran
        else :
            if ball.collision(joueurRect) :
                continuer = False     # Arrêt du jeu suite à la collision d'une balle avec le joueur
            ball.affiche(fenetre)
            
    fenetre.blit(joueur,joueurRect)
    pygame.display.update()           # Mise à jour de l'affichage
    pygame.time.wait(10)              # Ralentir l'apparition des balles

pygame.quit()