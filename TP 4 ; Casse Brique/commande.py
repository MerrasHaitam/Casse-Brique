import tkinter as tk

class Commande:
    def __init__(self, root):
        # les touches :
        self.key_left = False # aucune touche n'est encore pressée 
        self.key_right = False
        self.key_up = False

        def on_left_press(event): # on passe automatiquement un objet event quand l’événement se produit
            self.set_key("left", True) # voir la méthode set_key () "line 33"
        def on_left_release(event):
            self.set_key("left", False)

        def on_right_press(event):
            self.set_key("right", True)
        def on_right_release(event):
            self.set_key("right", False)

        def on_up_press(event):
            self.set_key("up", True)
        def on_up_release(event):
            self.set_key("up", False)

        # chaque fois une touche est presse la valeur du touche devient True
        root.bind("<Left>", on_left_press) 
        root.bind("<KeyRelease-Left>", on_left_release)
        root.bind("<Right>", on_right_press)
        root.bind("<KeyRelease-Right>", on_right_release)
        root.bind("<Up>", on_up_press)
        root.bind("<KeyRelease-Up>", on_up_release)

    def set_key(self, key, val):
        if key == "left": self.key_left = val
        if key == "right": self.key_right = val
        if key == "up": self.key_up = val