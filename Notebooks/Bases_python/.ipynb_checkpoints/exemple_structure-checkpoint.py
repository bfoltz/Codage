" Nom du programme Python "
	###############################################
	# Calcul du volume d'une boule de rayon donné #
	###############################################

" Importation des modules "

from math import pi # Importation de pi du module math

" Définition locale des fonctions "

def volume_boule(rayon) :
	# Fonction qui calcule le volume d'une boule de rayon donné
		return 4/3*pi*rayon**3

" Corps principal du programme "

r = float(input("Entrer le rayon de la boule (en cm) : "))
print("Le volume de cette boule est",volume_boule(r),"cm3")