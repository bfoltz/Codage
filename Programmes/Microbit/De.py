from microbit import *
import random

# On affiche un petit message de bienvenue au démarrage
display.scroll("PRET", delay=80)

while True:
    # 1. Secouer la carte lance le dé (chiffre de 1 à 6)
    if accelerometer.was_gesture("shake"):
        display.clear()
        sleep(200)
        chiffre = random.randint(1, 6)
        display.show(str(chiffre))

    # 2. Appuyer sur le bouton A affiche la température de la pièce
    elif button_a.was_pressed():
        temp = temperature()
        display.scroll(str(temp) + "C")

    # 3. Appuyer sur le bouton B affiche un smiley content
    elif button_b.was_pressed():
        display.show(Image.HAPPY)