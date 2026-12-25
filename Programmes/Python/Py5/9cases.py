# Jeu de logique qui change les points noirs en blancs et inversement
# Le but du jeu est de remplir le damier de 9 cases avec des points noirs sauf dans la case centrale

import py5
from random import randint

# règles de changement
changer = [[0,1,3,4],[0,1,2],[1,2,4,5],
           [0,3,6],[1,3,4,5,7],[2,5,8],
           [3,4,6,7],[6,7,8],[4,5,7,8]]

# état initial du jeu : 0 = blanc, 1 = noir
jeu = [randint(0,1) for _ in range(9)]

def posX(i):
    return 100 + 100 * (i % 3)

def posY(i):
    return 100 + 100 * (i // 3)

def afficher(jeu):
    py5.background(240)

    # grille
    py5.stroke(0)
    for i in range(4):
        py5.line(100, 100+100*i, 400-100, 100+100*i)
        py5.line(100+100*i, 100, 100+100*i, 400-100)

    # cercles
    py5.no_stroke()
    for i in range(9):
        coul = (0, 0, 0) if jeu[i] == 1 else (255, 255, 255)
        py5.fill(*coul)
        py5.circle(posX(i), posY(i), 80)

def jouer(i):
    global jeu
    for v in changer[i]:
        jeu[v] = 1 - jeu[v]

def gagner(jeu):
    return jeu == [1, 1, 1,
                   1, 0, 1,
                   1, 1, 1]

def settings():
    py5.size(400, 400)

def setup():
    py5.stroke_weight(2)

def draw():
    afficher(jeu)
    if gagner(jeu):
        py5.fill(0)
        py5.text_align(py5.CENTER, py5.CENTER)
        py5.text_size(32)
        py5.text('GAGNÉ !', 200, 200)
        py5.no_loop()

def mouse_pressed(e):
    global jeu
    x, y = e.get_x(), e.get_y()
    for i in range(9):
        if py5.dist(x, y, posX(i), posY(i)) < 40:
            jouer(i)

py5.run_sketch()