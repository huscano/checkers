from .Game import Game
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk

class GameGUI(Gtk.Window, Game):
    def __init__(self, size: int, blitz_mode: bool, timer: int, ai_mode: bool, ai_color: str):
        Game.__init__(self, size, blitz_mode, timer, ai_mode, ai_color)
        Gtk.Window.__init__(self, title="Checkers Game")


        self.connect("destroy", Gtk.main_quit)

        self.grid = Gtk.Grid() 

        self.display_grid()

        self.add(self.grid)
        self.show_all()

    def run(self):
        Gtk.main()


    def display_grid(self):
        """Affiche le damier en ajoutant des zones de dessin pour chaque case."""
        cell_size = 60  # Taille d'une cellule
        size = 8

        for row in range(self.Board.size):
            for col in range(self.Board.size):
                frame = Gtk.Frame()
                frame.set_size_request(cell_size, cell_size)
                
                if (row + col) % 2 == 0:
                    frame.modify_bg(Gtk.StateType.NORMAL, Gdk.color_parse("#ececec"))
                else:
                    frame.modify_bg(Gtk.StateType.NORMAL, Gdk.color_parse("#323232"))

                self.grid.attach(frame, col, row, 1, 1)

