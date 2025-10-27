import tkinter as tk
from tkinter import simpledialog
import random
from collections import deque
from visuel import Visuel
from commande import Commande


class Logic:
    def __init__(self, root):
        self.root = root
        self.commande = Commande(root)
        self.visuel = None
        self.raquette_largeur = 120
        self.raquette_hauteur = 15
        self.balle_rayon = 10
        self.balle_vx = 6
        self.balle_vy = -6
        self.briques_hp = []

        # Niveaux = pile (stack) -> pop() -> 1, puis 2, puis 3
        self.levels = [3, 2, 1]
        self.current_level = 0

        self.vies = 3
        self.score = 0

        # High scores = file (queue) de taille 3
        self.high_scores = deque([("Yosr", 100), ("Haitam", 80), ("megaball", 50)], maxlen=3)

        self.raquette_factor = 1
        self.paused = False
        self.has_powerup = False  # powerup vert (activable avec ↑)
        self.main_menu() # on lance le jeu on affichant le Menu principal

    # ---------------- MENU PRINCIPAL ----------------
    def main_menu(self):
        self.clear_root() # si le menu est appele apres pause , voir ligne 391
        frame = tk.Frame(self.root, bg="black")
        frame.pack(fill="both", expand=True)
        tk.Button(frame, text="Jouer", font=("Arial", 24), width=15, height=2, command=self.start_game).pack(pady=30) # ligne 72
        tk.Button(frame, text="Menu", font=("Arial", 24), width=15, height=2, command=self.sub_menu).pack(pady=30) #ligne 45
        tk.Button(frame, text="Quitter", font=("Arial", 24), width=15, height=2, command=self.root.destroy).pack(pady=30)

    def sub_menu(self): 
        self.clear_root()
        frame = tk.Frame(self.root, bg="black")
        frame.pack(fill="both", expand=True)
        tk.Button(frame, text="Meilleurs score", font=("Arial", 24), width=20, command=self.show_high_scores).pack(pady=20) # ligne 53
        tk.Button(frame, text="Boutons", font=("Arial", 24), width=20, command=self.show_controls).pack(pady=20) # ligne 62
        tk.Button(frame, text="Retour au menu principale", font=("Arial", 24), width=20, command=self.main_menu).pack(pady=20) 

    def show_high_scores(self):
        self.clear_root()
        frame = tk.Frame(self.root, bg="black")
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="High Scores (queue)", font=("Arial", 24), bg="black", fg="white").pack(pady=20)
        for name, score in list(self.high_scores):
            tk.Label(frame, text=f"{name}: {score}", font=("Arial", 18), bg="black", fg="white").pack()
        tk.Button(frame, text="Retour", font=("Arial", 18), command=self.sub_menu).pack(pady=20)

    def show_controls(self):
        self.clear_root()
        frame = tk.Frame(self.root, bg="black")
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="Touches de contrôle :", font=("Arial", 24), bg="black", fg="white").pack(pady=20)
        tk.Label(frame, text="← : Gauche | → : Droite", font=("Arial", 18), bg="black", fg="white").pack()
        tk.Label(frame, text="↑ : Power-up (La raquette devient plus grande en cliquant sur ↑ lorsque la raquette est verte)", font=("Arial", 18), bg="black", fg="white").pack(pady=10)
        tk.Button(frame, text="Retour", font=("Arial", 18), command=self.sub_menu).pack(pady=20)

    # ---------------- JEU ----------------
    def start_game(self):
        self.clear_root()
        self.visuel = Visuel(self.root)
        self.score = 0
        self.vies = 3

        # Réinitialiser la pile des niveaux pour recommencer
        self.levels = [3, 2, 1]
        self.current_level = 0

        self.raquette_factor = 1
        self.balle_vx = 6
        self.balle_vy = -6
        self.has_powerup = False
        self.next_level()
        self.add_pause_button()
        self.game_loop() # ligne 187

    # ---------------- PAUSE ----------------
    def add_pause_button(self):
        self.pause_btn = tk.Button(self.visuel.root, text="||", font=("Arial", 12), command=self.pause_game) # ligne 95
        self.visuel.canvas.create_window(self.visuel.width // 2, 20, window=self.pause_btn) 

    def pause_game(self):
        self.paused = True
        try:
            self.pause_btn.destroy() # on detruit le buton apres l'appel pour eviter le glitch de double clique qui garde le menu pause en permanant
        except Exception:
            pass
        self.pause_frame = tk.Frame(self.visuel.canvas, bg="gray", bd=5)
        self.pause_frame.place(relx=0.5, rely=0.5, anchor="center")
        tk.Button(self.pause_frame, text="Retour au jeu", font=("Arial", 16), width=20, command=self.resume_game).pack(pady=10) # ligne 106
        tk.Button(self.pause_frame, text="Retour au menu", font=("Arial", 16), width=20, command=self.main_menu_from_pause).pack(pady=10) # ligne 114

    def resume_game(self):
        self.paused = False
        try:
            self.pause_frame.destroy()
        except Exception:
            pass
        self.add_pause_button()

    def main_menu_from_pause(self):
        self.paused = False
        self.clear_root()
        self.main_menu()

    # ---------------- NIVEAUX (pile) ----------------
    def next_level(self):
        # si la pile vide alors on a gagné 
        if not self.levels:
            self.game_won()
            return

        # Pop un niveau depuis la pile (LIFO)
        self.current_level = self.levels.pop()  # avec [3,2,1] on obtient 1 puis 2 puis 3

        # Supprimer d'éventuelles briques restantes du canvas (sécurité)
        if self.visuel:
            for b_id in list(self.visuel.briques_ids):
                if b_id:
                    try:
                        self.visuel.delete(b_id)
                    except Exception:
                        pass
            self.visuel.briques_ids.clear()

        # reset powerups at new level
        self.has_powerup = False
        self.raquette_factor = 1

        # créer raquette/balle/briques pour le nouveau niveau
        self.create_raquette()
        self.create_balle()
        self.create_briques()
        self.visuel.display_texts(self.score, self.vies, self.current_level)

    def create_raquette(self):
        if self.visuel and self.visuel.raquette_id:
            coords = self.visuel.coords(self.visuel.raquette_id)
            if coords and len(coords) >= 4:
                cx = (coords[0] + coords[2]) / 2
                new_width = self.raquette_largeur * self.raquette_factor
                x = max(0, min(self.visuel.width - new_width, cx - new_width / 2))
                y = self.visuel.height - self.raquette_hauteur - 30
                self.visuel.create_raquette(x, y, new_width, self.raquette_hauteur, "white")
                return
        x = (self.visuel.width - self.raquette_largeur * self.raquette_factor) / 2
        y = self.visuel.height - self.raquette_hauteur - 30
        self.visuel.create_raquette(x, y, self.raquette_largeur * self.raquette_factor, self.raquette_hauteur, "white")

    def create_balle(self):
        x = self.visuel.width / 2
        y = self.visuel.height - self.raquette_hauteur - 50
        self.visuel.create_balle(x, y, self.balle_rayon)
        # reset velocities to defaults
        self.balle_vx = 6 if self.balle_vx >= 0 else -6
        self.balle_vy = -6

    def create_briques(self):
        self.visuel.briques_ids = []
        self.briques_hp = []
        lignes, colonnes, espace, marge_top = 4, 10, 5, 100
        largeur = (self.visuel.width - (colonnes + 1) * espace) / colonnes
        hauteur = 30
        total = lignes * colonnes
        # HP = numéro du niveau (niveau1=1 hit, niveau2=2 hits, niveau3=3 hits) hit = colision brique/balle
        self.briques_hp = [self.current_level] * total
        for i in range(lignes):
            for j in range(colonnes):
                x = espace + j * (largeur + espace)
                y = marge_top + i * (hauteur + espace)
                self.visuel.create_brique(x, y, largeur, hauteur)

    # ---------------- BOUCLE PRINCIPALE ----------------
    def game_loop(self):
        if self.paused:
            self.root.after(20, self.game_loop)
            return

        if not self.visuel or not self.visuel.balle_id:
            if self.visuel:
                self.visuel.display_texts(self.score, self.vies, self.current_level)
            self.root.after(20, self.game_loop)
            return

        if self.commande.key_left: self.visuel.move_raquette(-15)
        if self.commande.key_right: self.visuel.move_raquette(15)

        dx, dy = self.balle_vx, self.balle_vy
        steps = int(max(abs(dx), abs(dy), 1))
        step_x, step_y = dx / steps, dy / steps

        # We'll use previous coordinates to restore the ball if a collision is detected.
        for _ in range(steps):
            # store previous coords BEFORE moving
            prev_coords = self.visuel.coords(self.visuel.balle_id)

            # move the ball a micro-step
            self.visuel.move_balle(step_x, step_y)
            bx_coords = self.visuel.coords(self.visuel.balle_id)
            if not bx_coords or len(bx_coords) < 4:
                break
            bx1, by1, bx2, by2 = bx_coords

            # collision murs
            if bx1 <= 0 or bx2 >= self.visuel.width:
                # restore previous pos, invert vx and stop further micro-steps this frame
                if prev_coords:
                    self.visuel.set_coords(self.visuel.balle_id, prev_coords)
                self.balle_vx *= -1
                break

            if by1 <= 0:
                if prev_coords:
                    self.visuel.set_coords(self.visuel.balle_id, prev_coords)
                self.balle_vy *= -1
                break

            if by2 >= self.visuel.height:
                # ball lost
                self.vies -= 1
                if self.vies <= 0:
                    # check queue insert before game_over
                    self.try_add_to_queue_if_best()
                    self.game_over()
                    return
                else:
                    self.create_raquette()
                    self.create_balle()
                    break

            # Raquette collision
            rx_coords = self.visuel.coords(self.visuel.raquette_id)
            if rx_coords and len(rx_coords) >= 4:
                rx1, ry1, rx2, ry2 = rx_coords
                if bx2 >= rx1 and bx1 <= rx2 and by2 >= ry1 and by1 <= ry2:
                    # restore previous pos, invert vy, handle powerup and stop micro-steps
                    if prev_coords:
                        self.visuel.set_coords(self.visuel.balle_id, prev_coords)
                    self.balle_vy *= -1

                    # activation powerup via ↑ si disponible
                    if self.has_powerup and self.commande.key_up:
                        self.raquette_factor = 1.5
                        self.create_raquette()
                        self.visuel.update_color(self.visuel.raquette_id, "yellow")
                        self.root.after(8000, self.reset_raquette)
                        self.has_powerup = False
                    else:
                        # spawn très rare d'un powerup (visuel vert = ramassé)
                        if (not self.has_powerup) and random.random() < 0.02:
                            self.has_powerup = True
                            self.visuel.update_color(self.visuel.raquette_id, "green")
                            self.root.after(10000, self.clear_powerup_visual)
                        else:
                            if random.random() < 0.01:
                                self.visuel.update_color(self.visuel.raquette_id, "green")
                                self.root.after(500, self.reset_raquette)
                    break

            # Briques : NO penetration. On restore prev pos and invert vy after updating HP so ball can't be inside multiple bricks.
            bx, by = (bx1 + bx2) / 2, (by1 + by2) / 2
            collided_brick = False
            for idx, b_id in enumerate(list(self.visuel.briques_ids)):
                if not b_id:
                    continue
                coords_b = self.visuel.coords(b_id)
                if not coords_b or len(coords_b) < 4:
                    continue
                x1, y1, x2, y2 = coords_b
                if x1 <= bx <= x2 and y1 <= by <= y2:
                    collided_brick = True
                    # restore prev position to avoid being inside the brick
                    if prev_coords:
                        self.visuel.set_coords(self.visuel.balle_id, prev_coords)
                    # hit the brick: decrement HP, delete if zero, add score
                    if idx < len(self.briques_hp):
                        self.briques_hp[idx] -= 1
                        if self.briques_hp[idx] <= 0:
                            self.visuel.delete(b_id)
                            self.visuel.briques_ids[idx] = None
                            self.briques_hp[idx] = 0
                            self.score += 10
                    # always invert vertical velocity (no penetration behavior)
                    self.balle_vy *= -1
                    break
            if collided_brick:
                # stop processing further micro-steps this frame
                break

        # Fin niveau
        if self.briques_hp and all(hp == 0 for hp in self.briques_hp):
            try:
                if self.visuel and self.visuel.balle_id:
                    self.visuel.delete(self.visuel.balle_id)
                    self.visuel.balle_id = None
            except Exception:
                pass
            self.root.after(800, self.next_level)
            if self.visuel:
                self.visuel.display_texts(self.score, self.vies, self.current_level)

        self.visuel.display_texts(self.score, self.vies, self.current_level)
        self.root.after(20, self.game_loop)

    def clear_powerup_visual(self):
        if self.has_powerup:
            try:
                self.visuel.update_color(self.visuel.raquette_id, "green")
            except Exception:
                pass
        else:
            try:
                self.visuel.update_color(self.visuel.raquette_id, "white")
            except Exception:
                pass

    def reset_raquette(self):
        self.raquette_factor = 1
        try:
            self.create_raquette()
            self.visuel.update_color(self.visuel.raquette_id, "white")
        except Exception:
            pass

    # ---------------- FIN DU JEU ----------------
    def game_over(self):
        self.clear_root()
        frame = tk.Frame(self.root, bg="black")
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="Jeu Terminé", font=("Arial", 24), bg="black", fg="white").pack(pady=20)
        tk.Label(frame, text=f"Score: {self.score}", font=("Arial", 18), bg="black", fg="white").pack(pady=5)
        tk.Button(frame, text="Réessayer", font=("Arial", 18), width=20, command=self.start_game).pack(pady=10)
        tk.Button(frame, text="Retour au menu", font=("Arial", 18), width=20, command=self.main_menu).pack(pady=10)

    def game_won(self):
        # À la victoire on demande le nom et on l'ajoute en tête de la file (appendleft)
        try:
            name = simpledialog.askstring("Bravo !", "Quel est ton nom ?", parent=self.root)
            if not name:
                name = "Anonyme"
            self.high_scores.appendleft((name, self.score))
        except Exception:
            pass

        self.clear_root()
        frame = tk.Frame(self.root, bg="black")
        frame.pack(fill="both", expand=True)
        tk.Label(frame, text="Bien joué ! Vous avez terminé le jeu 🎉", font=("Arial", 24), bg="black", fg="white").pack(pady=20)
        tk.Label(frame, text=f"Score: {self.score}", font=("Arial", 20), bg="black", fg="white").pack(pady=10)
        # afficher high scores mis à jour
        sub = tk.Frame(frame, bg="black")
        sub.pack(pady=10)
        tk.Label(sub, text="Classement (meilleur → plus ancien)", font=("Arial", 16), bg="black", fg="white").pack()
        for name, sc in list(self.high_scores):
            tk.Label(sub, text=f"{name}: {sc}", font=("Arial", 14), bg="black", fg="white").pack()
        tk.Button(frame, text="Retour au menu", font=("Arial", 18), width=20, command=self.main_menu).pack(pady=10)

    def try_add_to_queue_if_best(self):
        
        #Ajoute le score en tête de la file si self.score >= meilleur score actuel.
        #Utilisé avant game_over lors d'une défaite.
        try:
            if len(self.high_scores) == 0:
                add = True
            else:
                best_score = self.high_scores[0][1]
                add = (self.score >= best_score)

            if add:
                name = simpledialog.askstring("Nouveau meilleur score !!", "Quel est ton nom :", parent=self.root)
                if not name:
                    name = "Anonyme"
                self.high_scores.appendleft((name, self.score))
        except Exception:
            pass

   
    def clear_root(self):
        for widget in self.root.winfo_children():
            try:
                widget.destroy()
            except Exception:
                pass