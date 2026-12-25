import pygame
from random import randint

class Balle :
    def __init__(self, image, center) :
        # image est l'adresse de l'image de la balle.
        # center est un tuple de deux entiers donannt la position du centre de la balle lors de sa création.

        self.image = pygame.image.load(image).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.vitesse = randint(1,5) # la vitesse est un nombre entier aléatoire entre 1 et 5

    def affiche(self, fenetre) :
        # Affichage de l'image
        fenetre.blit(self.image, self.rect)

    def deplace(self) :
        # Déplacement de la balle
        self.rect = self.rect.move(0,self.vitesse)

    def collision(self, targetRect) :
        # Gestion des collisions avec le joueur
        return self.rect.colliderect(targetRect)