from .Game import Game
import gi
import os

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GdkPixbuf

class GameGUI(Gtk.Window, Game):
    def __init__(self, size: int, blitz_mode: bool, timer: int, ai_mode: bool, ai_color: str):
        Game.__init__(self, size, blitz_mode, timer, ai_mode, ai_color)
        Gtk.Window.__init__(self, title="Checkers Game")

        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(b"""
            .white-cell { background-color: #ececec; }
            .black-cell { background-color: #323232; }
        """)

        self.white_pawn_img = os.path.join(os.path.dirname(__file__), "../assets/white_pawn.png")
        self.black_pawn_img = os.path.join(os.path.dirname(__file__), "../assets/black_pawn.png")
        self.white_queen_img = os.path.join(os.path.dirname(__file__), "../assets/white_queen.png")
        self.black_queen_img = os.path.join(os.path.dirname(__file__), "../assets/black_queen.png")

        Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(),
        css_provider,
        Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )


        self.connect("destroy", Gtk.main_quit)

        self.grid = Gtk.Grid() 

        self.display_grid()

        self.add(self.grid)
        self.show_all()

    def run(self):
        """
        Use to show the graphic window
        """
        Gtk.main()


    def display_grid(self):
        """
        Display the grid depending on the current game state
        """
        cell_size = 60

        for row in range(self.Board.size):
            for col in range(self.Board.size):

                overlay = Gtk.Overlay()
                frame = Gtk.Frame()
                frame.set_size_request(cell_size, cell_size)

                if (row + col) % 2 == 0:
                    frame.get_style_context().add_class("white-cell")
                else:
                    frame.get_style_context().add_class("black-cell")

                overlay.add(frame)
                self.grid.attach(overlay, col, row, 1, 1)  

        self.display_piece()



    def display_piece(self):   

        bitboard_white = format(self.Board.white_pawns, f'0{self.Board.size*self.Board.size}b') 
        bitboard_black = format(self.Board.black_pawns, f'0{self.Board.size*self.Board.size}b') 

        for index, i in enumerate(bitboard_white):
            if i == '1':
                row = index // self.Board.size
                col = index % self.Board.size

                image = Gtk.Image.new_from_file(self.white_pawn_img)
                
                child = self.grid.get_child_at(col, row)
                child.add_overlay(image)

        for index, i in enumerate(bitboard_black):
            if i == '1':
                row = index // self.Board.size
                col = index % self.Board.size

                image = Gtk.Image.new_from_file(self.black_pawn_img)
                
                child = self.grid.get_child_at(col, row)
                child.add_overlay(image)



        