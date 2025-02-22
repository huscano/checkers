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
        """
        Display pieces by reading bitboards, each pieces are symbolized using an image
        """ 
        bitboard_white_pawn = format(self.Board.white_pawns, f'0{self.Board.size*self.Board.size}b') 
        bitboard_black_pawn = format(self.Board.black_pawns, f'0{self.Board.size*self.Board.size}b') 
        bitboard_white_queen = format(self.Board.white_queens, f'0{self.Board.size*self.Board.size}b') 
        bitboard_black_queen = format(self.Board.black_queens, f'0{self.Board.size*self.Board.size}b') 

        for i in range(self.Board.size*self.Board.size):
            row = i // self.Board.size
            col = i % self.Board.size
            child = self.grid.get_child_at(col, row)
            
            if bitboard_white_pawn[i] == '1':                         
                child.add_overlay(Gtk.Image.new_from_file(self.white_pawn_img))

            if bitboard_black_pawn[i] == '1':                         
                child.add_overlay(Gtk.Image.new_from_file(self.black_pawn_img))
            
            if bitboard_white_queen[i] == '1':                         
                child.add_overlay(Gtk.Image.new_from_file(self.white_queen_img))
            
            if bitboard_black_queen[i] == '1':                         
                child.add_overlay(Gtk.Image.new_from_file(self.black_queen_img))



        