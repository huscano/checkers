import gi
import os
from .Game import Game
from .GameEventsHandler import GameEventsHandler
from .ui.BoardDisplay import BoardDisplay
from .ui.LayoutBuilder import LayoutBuilder
from .Config import Config
from .AIPlayer import AIPlayer

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib


class GameGUI(Gtk.Window, Game, GameEventsHandler):
    def __init__(
        self, size: int, blitz_mode: bool, timer: int, ai_mode: bool, ai_color: str
    ):
        self.size = size
        self.blitz = blitz_mode
        self.timer = timer
        self.ai_mode = ai_mode
        self.ai_color = ai_color

        self._init_game()

        # Apply the ai heuristic & ai_mode to the AI player if it is the current player
        if isinstance(self.current_player, AIPlayer):
            self.current_player.set_ai_heuristic(Config.ai_heuristic)    # Heuristic
            self.current_player.set_ai_mode(Config.ai_mode)           # AI mode
            self.current_player.set_ai_depth(Config.ai_depth)         # AI depth
            
            print("AI heuristic :", self.current_player.heuristic.__name__)
            print("AI mode :", self.current_player.ai_mode.__name__)
            print("AI depth : ", self.current_player.depth)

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
        self.disable_click_on_grid = True
        self.move_data = {"from_row": None, "from_col": None}
        self.current_piece = None
        self.connect("destroy", self.on_quit_game)

    def _init_labels(self):
        self.label_player_turn = Gtk.Label()
        self.label_player_turn.set_markup(
            Config._("<b> Player Turn : </b> %s") % self.current_player.color
        )
        self.label_player_turn.set_xalign(0.1)
        self.label_player_turn.set_yalign(0.1)
        self.label_player_turn.set_hexpand(True)

        self.label_history = Gtk.Label()
        self.label_history.set_markup(Config._("<b>Game History : </b>"))
        self.label_history.set_xalign(0.1)
        self.label_history.set_yalign(0.1)
        self.label_history.set_hexpand(True)
        self.label_history.set_line_wrap(True)

        self.label_end_game = Gtk.Label()

    def _init_layout(self):
        self.mainHBox = Gtk.Box(spacing=10)
        self.mainHBox.set_hexpand(True)
        self.mainHBox.set_vexpand(True)

        self.dataVBox = Gtk.Box(spacing=1, orientation=Gtk.Orientation.VERTICAL)
        self.dataVBox.set_size_request(300, 500)
        self.dataVBox.set_hexpand(True)
        self.dataVBox.set_vexpand(True)

        self.grid = Gtk.Grid()
        self.grid.set_hexpand(True)
        self.grid.set_vexpand(True)

        self.dataVBox.pack_start(self.label_player_turn, True, True, 0)

        self.scrolled = Gtk.ScrolledWindow()
        self.scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.scrolled.add(self.label_history)

        self.dataVBox.pack_start(self.scrolled, True, True, 0)

        self.mainHBox.pack_start(self.grid, True, True, 0)
        self.mainHBox.pack_start(self.dataVBox, True, True, 0)

    def _init_blitz_if_needed(self):
        if not self.blitz:
            return

        self.chronoImgBlack = Gtk.Image.new_from_file(self.chrono)
        self.chronoImgWhite = Gtk.Image.new_from_file(self.chrono)

        self.blitzVbox = Gtk.Box(spacing=5, orientation=Gtk.Orientation.VERTICAL)
        self.blitzHboxWhite = Gtk.Box(spacing=1)
        self.blitzHboxBlack = Gtk.Box(spacing=1)

        self.label_blitz_white = Gtk.Label(label=Config._("White time : "))
        self.label_blitz_black = Gtk.Label(label=Config._("Black time : "))

        self.blitzHboxWhite.pack_start(self.chronoImgWhite, False, False, 0)
        self.blitzHboxWhite.pack_start(self.label_blitz_white, False, False, 0)

        self.blitzHboxBlack.pack_start(self.chronoImgBlack, False, False, 0)
        self.blitzHboxBlack.pack_start(self.label_blitz_black, False, False, 0)

        self.blitzVbox.pack_start(self.blitzHboxWhite, False, False, 0)
        self.blitzVbox.pack_start(self.blitzHboxBlack, False, False, 0)
        self.dataVBox.pack_start(self.blitzVbox, True, True, 0)

        GLib.timeout_add(1000, self.update_timer)

    def _finalize_ui(self):
        self.add(self.mainHBox)
        self.show_all()

    def _setup_board_display(self):
        self.board_display = BoardDisplay(self)
        self.board_display.display_grid()

    def run(self):
        """
        Runs the game.
        """
        if self.blitz:
            self.current_player.start_timer()
        self.show_all()
        Gtk.main()  # Start the main loop

    def clear_data(self):
        """
        Resets the selected piece data.
        """
        self.current_piece = None
        self.move_data["from_row"] = None
        self.move_data["from_col"] = None

    def remove_highlight(self):
        """
        Removes highlights from all cells.
        """
        for row in range(self.Board.size):
            for col in range(self.Board.size):
                cell = self.grid.get_child_at(col, row)
                if cell:
                    cell.get_style_context().remove_class("move-option")
                    cell.get_style_context().remove_class("selected-cell")
                    cell.get_style_context().remove_class("hint-cell")

    def handle_error(self, message: str):
        """
        Displays an error message in a popup.
        """
        self.board_display.display_error_popup(message)
        self.board_display.refresh_display()

    def handle_history(self):
        """
        Displays the move history in the dedicated label.
        """
        string_history = ""
        for move in self.historical:
            string_history += move + "\n"
        self.label_history.set_markup(
            Config._("<b>Game History : </b> \n%s") % string_history
        )
        self.label_history.show_all()

    def create_menu_container(self):
        """
        Creates the menu container.
        """
        menubar = LayoutBuilder.create_menu(self)

        vbox_main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        vbox_main.set_hexpand(True)
        vbox_main.set_vexpand(True)
        vbox_main.pack_start(menubar, False, False, 0)
        vbox_main.pack_start(self.mainHBox, True, True, 0)

        self.add(vbox_main)

    def handle_end_game(self, message: str):
        """
        Handles the end of the game.
        """
        self.disable_click_on_grid = True
        self.game_menu.set_sensitive(False)

        for child in self.dataVBox.get_children():
            child.destroy()
        self.dataVBox.pack_start(self.label_end_game, True, True, 0)
        self.label_end_game.set_markup(Config._("<b>Game Over !</b>\n%s") % message)
        self.label_end_game.show_all()

    def update_timer(self):
        """
        Updates the timer.
        """
        seconds = self.current_player.timer * 60
        minutes = seconds // 60
        seconds = seconds % 60

        if self.current_player.color == "white":
            self.label_blitz_white.set_text(
                Config._("White time : %s") % str(int(minutes))
                + " : "
                + str(int(seconds))
            )

        if self.current_player.color == "black":
            self.label_blitz_black.set_text(
                Config._("Black time : %s") % str(int(minutes))
                + " : "
                + str(int(seconds))
            )

        return True

    def play_ai_turns(self):
        """
        Continuously checks if the current player is an AI and makes it play.
        """
        if isinstance(self.current_player, AIPlayer):
            game = self
            game.blitz = False
            ai = game.current_player

            move = ai.get_best_move(game)
            if move:
                from_pos, to_pos = move[0], move[-1]
                self.player_move(from_pos, to_pos)
                self.refresh_display()
                end = self.gui.check_end_game()
                if end:
                    self.gui.handle_end_game(self.gui.end_message)
                    return False

            else:
                self.gui.check_end_game()
                self.gui.handle_end_game(self.gui.end_message)
                return False

        if self.gui.ai_mode and isinstance(self.gui.current_player, AIPlayer):
            GLib.timeout_add(1000, self.play_ai_turns)
    
        return False
    
    def display_hint(self):
        """
        Displays a hint for the current player
        """
        ai = AIPlayer(self.current_player.color, None)
        move = ai.get_best_move(self)
        
        from_row, from_col = self.board_display.bit_to_grid_numerotation(move[0])
        to_row, to_col = self.board_display.bit_to_grid_numerotation(move[1])

        self.current_piece = self.grid.get_child_at(from_col, from_row)

        #self.board_display.highlight_hint(from_row, from_col)
        self.board_display. highlight_hint(to_row, to_col)
