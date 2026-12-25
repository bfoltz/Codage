##################
# NOMBRE MYSTÈRE #
##################

###########################
# Importation des modules :

import random as rd

##############
# Constantes :

bas=1
haut=100

################################
# Initialisation des variables :

nombre = rd.randint(bas,haut)
essai = 0
fin = False

#######################
# Programme principal :

while not fin :
    choix = int(input("Entre un nombre entre "+str(bas)+" et "+str(haut)+" ?"))
    essai += 1
    if choix > nombre :
        print("Ton nombre est trop grand")
    elif choix < nombre :
        print("Ton nombre est trop petit")
    else :
        if essai > 1 :
            terminaison="essais"
        else:
            terminaison="essai"
        print("Tu as gagné en",essai,terminaison)
        fin = True