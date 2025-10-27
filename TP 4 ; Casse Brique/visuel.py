import tkinter as tk

class Visuel:
    def __init__(self, root, width=1040, height=700):
        self.root = root
        self.width = width
        self.height = height
        self.canvas = tk.Canvas(root, width=width, height=height, bg="black")
        self.canvas.pack()
        # les objets n'existe pas au depart :
        self.raquette_id = None
        self.balle_id = None
        self.briques_ids = []
        self.score_text = None
        self.vies_text = None
        self.niveau_text = None

    # avant de creer un objet on verife si il existe deja 
    # le block try except est pour dire : essaye de faire ça , si ça plante, continue sans arrêter le jeu

    def create_raquette(self, x, y, largeur, hauteur, couleur="white"):
        if self.raquette_id: 
            try: 
                self.canvas.delete(self.raquette_id)
            except Exception:
                pass
        self.raquette_id = self.canvas.create_rectangle(x, y, x + largeur, y + hauteur, fill=couleur)

    def create_balle(self, x, y, rayon, couleur="red"):
        if self.balle_id:
            try:
                self.canvas.delete(self.balle_id)
            except Exception:
                pass
        self.balle_id = self.canvas.create_oval(x - rayon, y - rayon, x + rayon, y + rayon, fill=couleur)

    def create_brique(self, x, y, largeur, hauteur, couleur="blue"):
        b_id = self.canvas.create_rectangle(x, y, x + largeur, y + hauteur, fill=couleur)
        self.briques_ids.append(b_id)
        return b_id

    # translation de vecteur vx*ex + vy*ey
    def move_balle(self, vx, vy):
        if self.balle_id:
            self.canvas.move(self.balle_id, vx, vy)

    def move_raquette(self, dx):
        if not self.raquette_id:
            return # on peut pas deplacer la raqutte si il n'existe pas
        coords = self.canvas.coords(self.raquette_id) # voir la methode coords() ligne 60
        if not coords or len(coords) < 4: # le cas de []
            return
        
        # empêcher la raquette de dépasser les bord
        if coords[0] + dx < 0: dx = -coords[0]
        if coords[2] + dx > self.width: dx = self.width - coords[2]

        self.canvas.move(self.raquette_id, dx, 0)

    def coords(self, item):
        try:
            return self.canvas.coords(item) if item else []
        except Exception:
            return []

    def set_coords(self, item, coords):
        # Aide pour définir le tableau de coordonnées [x1,y1,x2,y2] pour un élément (utilisé pour restaurer la position précédente).
        if item and coords and len(coords) >= 4:
            try:
                self.canvas.coords(item, coords)
            except Exception:
                pass

    def delete(self, item):
        if item:
            try:
                self.canvas.delete(item)
            except Exception:
                pass

    def update_color(self, item, color):
        if item:
            try:
                self.canvas.itemconfig(item, fill=color)
            except Exception:
                pass
    #score/vies
    def display_texts(self, score, vies, niveau):
        for txt in (self.score_text, self.vies_text, self.niveau_text):
            if txt:
                try:
                    self.canvas.delete(txt)
                except Exception:
                    pass
        self.score_text = self.canvas.create_text(50, 20, text=f"Score: {score}", fill="white", font=("Arial", 16), anchor="w")
        self.vies_text = self.canvas.create_text(990, 20, text=f"Vies: {vies}", fill="white", font=("Arial", 16), anchor="e")
        self.niveau_text = self.canvas.create_text(self.width // 2, 50, text=f"Niveau {niveau}", fill="white", font=("Arial", 18), anchor="center")