"""
GameGUI.py
This module contains the GameGUI class, which represents the graphical user interface
(GUI) for the Checkers game.
It provides methods to initialize the game GUI, load images, set up the game board,
handle game events, and manage the game state.
"""

import os
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib
from .Game import Game
from .GameEventsHandler import GameEventsHandler
from .ui.BoardDisplay import BoardDisplay
from .ui.LayoutBuilder import LayoutBuilder
from .Config import Config
from .AIPlayer import AIPlayer


class GameGUI(GameEventsHandler):
    """
    Class to handle the graphical user interface (GUI) for the Checkers game.
    This class inherits from GameEventsHandler and provides methods to
    initialize the game GUI, load images, set up the game board,
    handle game events, and manage the game state.
    """

    def __init__(
        self, size: int, blitz_mode: bool, timer: int, ai_mode: bool, ai_color: str
    ):
        self.size = size
        self.blitz = blitz_mode
        self.timer = timer
        self.ai_mode = ai_mode
        self.ai_color = ai_color

        self.disable_click_on_grid = True
        self.current_piece = None
        self.move_data = {"from_row": None, "from_col": None}

        self._init_game()

        if isinstance(self.current_player, AIPlayer):
            self.current_player.set_ai_heuristic(Config.ai_heuristic)
            self.current_player.set_ai_mode(Config.ai_mode)
            self.current_player.set_ai_depth(Config.ai_depth)

        self._load_css_style()
        self._load_images()
        self._init_labels()
        self._init_layout()
        self._init_blitz_if_needed()
        self.create_menu_container()
        self._setup_board_display()
        self._finalize_ui()

    def _load_css_style(self):
        css_provider = Gtk.CssProvider()
        css_path = os.path.join(os.path.dirname(__file__), "../assets/style.css")
        css_provider.load_from_path(css_path)

        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

    def _load_images(self):
        base_path = os.path.join(os.path.dirname(__file__), "../assets")
        self.white_pawn_img = os.path.join(base_path, "white_pawn.png")
        self.black_pawn_img = os.path.join(base_path, "black_pawn.png")
        self.white_queen_img = os.path.join(base_path, "white_queen.png")
        self.black_queen_img = os.path.join(base_path, "black_queen.png")
        if self.blitz:
            self.chrono = os.path.join(base_path, "chrono.png")

    def _init_game(self):
        Game.__init__(
            self, self.size, self.blitz, self.timer, self.ai_mode, self.ai_color
        )
        Gtk.Window.__init__(self, title=Config._("Checkers Game"))
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_default_size(1200, 900)
        self.set_resizable(False)
        self.disable_click_on_grid = True
        self.move_data = {"from_row": None, "from_col": None}
        self.current_piece = None
        self.connect("destroy", self.on_quit_game)

    def _init_labels(self):
        self.label_player_turn = Gtk.Label()
        translated_color = Config._(self.current_player.color)
        self.label_player_turn.set_markup(
            Config._("<b> Player Turn : </b> %s") % translated_color
        )

        self.label_player_turn.set_xalign(0)
        self.label_player_turn.set_margin_top(10)
        self.label_player_turn.set_margin_bottom(10)
        self.label_player_turn.set_name(Config._("player-turn-label"))

        self.label_history = Gtk.Label()
        self.label_history.set_markup(Config._("<b>Game History:</b>"))
        self.label_history.set_xalign(0)
        self.label_history.set_line_wrap(True)
        self.label_history.set_margin_top(10)
        self.label_history.set_margin_bottom(10)
        self.label_history.set_name("history-label")

        self.label_end_game = Gtk.Label()
        self.label_end_game.set_justify(Gtk.Justification.CENTER)
        self.label_end_game.set_name("endgame-label")

    def _init_layout(self):
        self.main_hbox = Gtk.Box(spacing=10)
        self.main_hbox.set_hexpand(True)
        self.main_hbox.set_vexpand(True)
        self.main_hbox.set_margin_top(10)
        self.main_hbox.set_margin_bottom(10)
        self.main_hbox.set_margin_start(10)
        self.main_hbox.set_margin_end(10)

        self.data_vbox = Gtk.Box(spacing=10, orientation=Gtk.Orientation.VERTICAL)
        self.data_vbox.set_size_request(300, 500)
        self.data_vbox.set_name("sidebar")

        self.grid_frame = Gtk.Frame()
        self.grid_frame.set_shadow_type(Gtk.ShadowType.IN)
        self.grid = Gtk.Grid()
        self.grid.set_hexpand(True)
        self.grid.set_vexpand(True)
        self.grid.set_row_spacing(2)
        self.grid.set_column_spacing(2)
        self.grid.set_name("game-grid")
        self.grid_frame.add(self.grid)

        self.data_vbox.pack_start(self.label_player_turn, False, False, 0)

        self.scrolled = Gtk.ScrolledWindow()
        self.scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.scrolled.set_vexpand(True)
        self.scrolled.add(self.label_history)
        self.scrolled.set_name("history-box")

        self.data_vbox.pack_start(self.scrolled, True, True, 0)

        self.main_hbox.pack_start(self.grid_frame, True, True, 0)
        self.main_hbox.pack_start(self.data_vbox, False, False, 0)

    def _init_blitz_if_needed(self):
        if not self.blitz:
            return

        self.chrono_img_black = Gtk.Image.new_from_file(self.chrono)
        self.chrono_img_white = Gtk.Image.new_from_file(self.chrono)

        self.blitz_vbox = Gtk.Box(spacing=5, orientation=Gtk.Orientation.VERTICAL)
        self.blitz_hbox_white = Gtk.Box(spacing=5)
        self.blitz_hbox_black = Gtk.Box(spacing=5)

        self.label_blitz_white = Gtk.Label(label=Config._("White time : "))
        self.label_blitz_black = Gtk.Label(label=Config._("Black time : "))

        self.blitz_hbox_white.pack_start(self.chrono_img_white, False, False, 0)
        self.blitz_hbox_white.pack_start(self.label_blitz_white, False, False, 0)

        self.blitz_hbox_black.pack_start(self.chrono_img_black, False, False, 0)
        self.blitz_hbox_black.pack_start(self.label_blitz_black, False, False, 0)

        self.blitz_vbox.pack_start(self.blitz_hbox_white, False, False, 0)
        self.blitz_vbox.pack_start(self.blitz_hbox_black, False, False, 0)
        self.data_vbox.pack_start(self.blitz_vbox, False, False, 0)

        GLib.timeout_add(1000, self.update_timer)

    def _finalize_ui(self):
        self.board_display.refresh_display()
        self.show_all()

    def _setup_board_display(self):
        self.board_display = BoardDisplay(self)
        self.board_display.display_grid()

    def run(self):
        """
        Run the game GUI.
        This method initializes the game GUI and starts the GTK main loop.
        It sets up the game board, initializes the menu, and starts the event loop.
        """
        if self.blitz:
            self.current_player.start_timer()
        self.show_all()
        Gtk.main()

    def clear_data(self):
        """
        Clear the data of the game GUI.
        This method resets the current player, current piece,
        move data, and removes all highlights from the grid.
        """
        self.current_piece = None
        self.move_data["from_row"] = None
        self.move_data["from_col"] = None

    def remove_highlight(self):
        """
        Remove all highlights from the grid.
        This method iterates through all cells in the grid and removes
        the highlight styles from each cell.
        """
        for row in range(self.Board.size):
            for col in range(self.Board.size):
                cell = self.grid.get_child_at(col, row)
                if cell:
                    cell.get_style_context().remove_class("move-option")
                    cell.get_style_context().remove_class("selected-cell")
                    cell.get_style_context().remove_class("hint-cell")

    def handle_error(self, message: str):
        self.board_display.display_error_popup(message)
        self.board_display.refresh_display()

    def handle_history(self):
        string_history = ""
        for move in self.historical:
            string_history += move + "\n"
        self.label_history.set_markup(
            Config._("<b>Game History : </b> \n%s") % string_history
        )
        self.label_history.show_all()

    def create_menu_container(self):
        """
        Create the menu container for the game GUI.
        This method sets up the menu bar and adds it to the main layout.
        """
        menubar = LayoutBuilder.create_menu(self)
        vbox_main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        vbox_main.set_hexpand(True)
        vbox_main.set_vexpand(True)
        vbox_main.pack_start(menubar, False, False, 0)
        vbox_main.pack_start(self.main_hbox, True, True, 0)
        self.add(vbox_main)

    def handle_end_game(self, message: str):
        self.disable_click_on_grid = True
        self.game_menu.set_sensitive(False)
        for child in self.data_vbox.get_children():
            child.destroy()
        self.data_vbox.pack_start(self.label_end_game, True, True, 0)
        self.label_end_game.set_markup(Config._("<b>Game Over !</b>\n%s") % message)
        self.label_end_game.show_all()

    def update_timer(self):
        """
        Update the timer for the current player.
        This method calculates the remaining time for the current player
        and updates the corresponding label.
        """
        seconds = self.current_player.timer * 60
        minutes = seconds // 60
        seconds = seconds % 60

        if self.current_player.color == "white":
            self.label_blitz_white.set_text(
                Config._("White time : %s") % f"{int(minutes)} : {int(seconds)}"
            )

        if self.current_player.color == "black":
            self.label_blitz_black.set_text(
                Config._("Black time : %s") % f"{int(minutes)} : {int(seconds)}"
            )

        return True

    def display_hint(self):
        ai_player = AIPlayer(self.current_player.color, None)
        move = ai_player.get_best_move(self)
        from_row, from_col = self.board_display.bit_to_grid_numerotation(move[0])
        to_row, to_col = self.board_display.bit_to_grid_numerotation(move[1])
        self.current_piece = self.grid.get_child_at(from_col, from_row)
        self.board_display.highlight_hint(to_row, to_col)
