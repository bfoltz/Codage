from manim import *

class MonPremierCercle(Scene):
    def construct(self):
        cercle = Circle(color=BLUE, fill_opacity=0.5)
        self.play(Create(cercle))
        self.wait(1)