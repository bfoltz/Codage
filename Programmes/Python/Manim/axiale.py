from manim import *
import numpy as np

class SymetrieAxialeOblique(Scene):
    def construct(self):
        # 1. Création de l'axe oblique (droite passant par deux points)
        point_a = np.array([-3, -2, 0])
        point_b = np.array([3, 2, 0])
        axe = Line(point_a, point_b, color=YELLOW, stroke_width=4)
        label_axe = MathTex("(d)", color=YELLOW).next_to(axe.get_end(), UP)

        # Vecteur directeur de l'axe (indispensable pour la rotation)
        vecteur_axe = point_b - point_a

        # 2. L'objet de départ (Option A : Figure géométrique asymétrique)
        objet_initial = Polygon(
            [-2.5, 1.5, 0], [-1.5, 2.5, 0], [-1.0, 1.0, 0], [-1.8, 0.8, 0],
            color=BLUE, fill_opacity=0.6
        )

        # --- OPTION B : Si vous voulez utiliser une vraie image ---
        # Décommentez les 2 lignes ci-dessous et mettez votre image dans le même dossier
        # objet_initial = ImageMobject("mon_image.png").scale(0.5)
        # objet_initial.move_to([-2, 1.5, 0])

        # Création d'une copie qui va subir la transformation
        objet_symetrique = objet_initial.copy()
        # (Optionnel) On change légèrement sa couleur pour bien la distinguer
        if isinstance(objet_symetrique, VMobject):
            objet_symetrique.set_color(GREEN)

        # 3. Affichage de départ
        self.play(Create(axe), Write(label_axe))
        self.play(FadeIn(objet_initial))
        self.add(objet_symetrique) # On superpose la copie avant de la retourner
        self.wait(1)

        # 4. Animation de la symétrie au ralenti (rotation de 180° = PI autour de l'axe)
        self.play(
            Rotate(
                objet_symetrique,
                angle=PI,              # 180 degrés
                axis=vecteur_axe,      # Rotation autour de la droite oblique
                about_point=point_a,   # Point d'ancrage de l'axe
                rate_func=smooth       # Mouvement fluide
            ),
            run_time=5                 # Durée en secondes (augmentez pour ralentir davantage)
        )
        self.wait(2)
