from typing import Optional, Tuple
import gi
import os
from .Game import Game
from .GUITools import GUITools

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib


class GameGUI(Gtk.Window, Game):

    def __init__(
        self, size: int, blitz_mode: bool, timer: int, ai_mode: bool, ai_color: str
    ):
        Game.__init__(self, size, blitz_mode, timer, ai_mode, ai_color)
        Gtk.Window.__init__(self, title="Checkers Game")

        # self.set_default_size(1050, 100)
        self.move_data = {"from_row": None, "from_col": None}
        self.set_position(Gtk.WindowPosition.CENTER)

        self.disable_click_on_grid = True

        # Load CSS for styling
        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(
            b"""
            .white-cell { background-color: #ececec; }
            .black-cell { background-color: #323232; }
            .selected-cell { background-color: #FFD700; }
            .move-option { background-color: #006400; }
                                    
            button:hover {
                background: shade(@theme_bg_color, 0.9);
            }
        """
        )

        # Paths to piece images
        self.white_pawn_img = os.path.join(
            os.path.dirname(__file__), "../assets/white_pawn.png"
        )
        self.black_pawn_img = os.path.join(
            os.path.dirname(__file__), "../assets/black_pawn.png"
        )
        self.white_queen_img = os.path.join(
            os.path.dirname(__file__), "../assets/white_queen.png"
        )
        self.black_queen_img = os.path.join(
            os.path.dirname(__file__), "../assets/black_queen.png"
        )

        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        # Main horizontal container (for board and sidebar)
        self.mainHBox = Gtk.Box(spacing=10)
        self.mainHBox.set_hexpand(True)
        self.mainHBox.set_vexpand(True)

        # Sidebar (information, buttons, etc.)
        self.dataVBox = Gtk.Box(spacing=1, orientation=Gtk.Orientation.VERTICAL)
        self.dataVBox.set_size_request(200, 400)
        self.dataVBox.set_hexpand(True)
        self.dataVBox.set_vexpand(True)

        self.connect("destroy", self.on_quit_game)

        self.label_player_turn = Gtk.Label()
        self.label_player_turn.set_markup(
            f"<b>Player Turn : </b>  {self.current_player.color}"
        )
        self.label_player_turn.set_xalign(0.1)
        self.label_player_turn.set_yalign(0.1)
        self.label_player_turn.set_hexpand(True)

        self.label_history = Gtk.Label()
        self.label_history.set_markup(f"<b>Game History : </b> \n")
        self.label_history.set_xalign(0.1)
        self.label_history.set_yalign(0.1)
        self.label_history.set_hexpand(True)
        self.label_history.set_line_wrap(True)

        # Create board grid
        self.grid = Gtk.Grid()
        self.grid.set_hexpand(True)
        self.grid.set_vexpand(True)

        # Create responsive menu bar
        self.create_menu()

        self.current_piece = None
        self.label_end_game = Gtk.Label()

        if self.blitz:
            self.chrono = os.path.join(
                os.path.dirname(__file__), "../assets/chrono.png"
            )
            self.chronoImgBlack = Gtk.Image.new_from_file(self.chrono)
            self.chronoImgWhite = Gtk.Image.new_from_file(self.chrono)

            self.blitzVbox = Gtk.Box(spacing=5, orientation=Gtk.Orientation.VERTICAL)

            self.blitzHboxWhite = Gtk.Box(spacing=1)
            self.blitzHboxBlack = Gtk.Box(spacing=1)

            self.label_blitz_white = Gtk.Label(label="White time :")
            self.label_blitz_black = Gtk.Label(label="Black time : ")

            self.blitzHboxWhite.pack_start(self.chronoImgWhite, False, False, 0)
            self.blitzHboxWhite.pack_start(self.label_blitz_white, False, False, 0)

            self.blitzHboxBlack.pack_start(self.chronoImgBlack, False, False, 0)
            self.blitzHboxBlack.pack_start(self.label_blitz_black, False, False, 0)

            self.blitzVbox.pack_start(self.blitzHboxWhite, False, False, 0)
            self.blitzVbox.pack_start(self.blitzHboxBlack, False, False, 0)
            self.dataVBox.pack_start(self.blitzVbox, True, True, 0)

            GLib.timeout_add(1000, self.update_timer)

        self.dataVBox.pack_start(self.label_player_turn, True, True, 0)
        self.dataVBox.pack_start(self.label_history, True, True, 0)
        self.grid = Gtk.Grid()

        self.mainHBox.pack_start(self.grid, True, True, 0)
        self.mainHBox.pack_start(self.dataVBox, True, True, 0)

        self.display_grid()

        self.add(self.mainHBox)
        self.current_piece = None
        self.show_all()

    def run(self):
        """
        Displays the GUI window
        """
        if self.blitz:
            self.current_player.start_timer()
        self.show_all()

    def display_grid(self):
        """
        Displays the grid based on the game state
        """
        self.disable_click_on_grid = False
        self.game_menu.set_sensitive(True)
        cell_size = 60

        for row in range(self.Board.size):
            for col in range(self.Board.size):
                event_box = Gtk.EventBox()
                event_box.set_size_request(cell_size, cell_size)
                event_box.set_hexpand(True)
                event_box.set_vexpand(True)

                if (row + col) % 2 == 0:
                    event_box.get_style_context().add_class("white-cell")
                else:
                    event_box.get_style_context().add_class("black-cell")

                event_box.add_events(Gdk.EventMask.BUTTON_RELEASE_MASK)
                event_box.connect("button-release-event", self.on_cell_clicked)
                self.grid.attach(event_box, col, row, 1, 1)

        self.display_piece()

    def display_piece(self):
        """
        Displays pieces based on bitboards, each piece is shown as an image
        """
        bitboard_white_pawn = format(
            self.Board.white_pawns, f"0{self.Board.size*self.Board.size}b"
        )
        bitboard_black_pawn = format(
            self.Board.black_pawns, f"0{self.Board.size*self.Board.size}b"
        )
        bitboard_white_queen = format(
            self.Board.white_queens, f"0{self.Board.size*self.Board.size}b"
        )
        bitboard_black_queen = format(
            self.Board.black_queens, f"0{self.Board.size*self.Board.size}b"
        )

        for i in range(self.Board.size * self.Board.size):
            row = i // self.Board.size
            col = i % self.Board.size
            child = self.grid.get_child_at(col, row)

            if bitboard_white_pawn[i] == "1":
                image = Gtk.Image.new_from_file(self.white_pawn_img)
                child.add(image)

            if bitboard_black_pawn[i] == "1":
                image = Gtk.Image.new_from_file(self.black_pawn_img)
                child.add(image)

            if bitboard_white_queen[i] == "1":
                image = Gtk.Image.new_from_file(self.white_queen_img)
                child.add(image)

            if bitboard_black_queen[i] == "1":
                image = Gtk.Image.new_from_file(self.black_queen_img)
                child.add(image)

    def get_widget_position(self, widget: Gtk.Widget) -> Optional[Tuple[int, int]]:
        """
        Finds the (row, col) position of a widget in the grid.
        """
        for row in range(self.Board.size):
            for col in range(self.Board.size):
                cell = self.grid.get_child_at(col, row)
                if cell == widget:
                    return row, col
        return None

    def on_cell_clicked(self, widget: Gtk.Widget, event: Gdk.EventButton):
        """
        Handles a cell click.
        """
        if self.disable_click_on_grid:
            return

        if self.current_piece is None:
            self.current_piece = widget
            pos = self.get_widget_position(widget)
            if pos is None:
                return
            row, col = pos
            if not self.does_belong_to_current_player(row, col):
                self.clear_data()
                return

            self.highlight_cell(row, col)
            self.move_data["from_row"] = row
            self.move_data["from_col"] = col

        # Second click
        else:
            new_row, new_col = self.get_widget_position(widget)
            if self.does_belong_to_current_player(new_row, new_col):
                self.refresh_display()
                self.current_piece = widget
                self.highlight_cell(new_row, new_col)
                self.move_data["from_row"] = new_row
                self.move_data["from_col"] = new_col
                return

            if not self.player_move(
                self.grid_numerotation_to_bit(
                    self.move_data["from_row"], self.move_data["from_col"]
                ),
                self.grid_numerotation_to_bit(new_row, new_col),
            ):
                self.current_piece.get_style_context().remove_class("selected-cell")
                self.clear_data()
                return

            self.refresh_display()
            self.clear_data()

            self.check_end_game()

    def clear_data(self):
        """
        Resets the selected piece data.
        """
        self.current_piece = None
        self.move_data["from_row"] = None
        self.move_data["from_col"] = None

    def refresh_display(self):
        """
        Refreshes the board by clearing and redrawing pieces.
        """
        for row in range(self.Board.size):
            for col in range(self.Board.size):
                cell = self.grid.get_child_at(col, row)
                for child in cell.get_children():
                    if isinstance(child, Gtk.Image):
                        cell.remove(child)

        self.display_piece()
        self.remove_highlight()
        self.handle_history()
        self.label_player_turn.set_markup(
            f"<b>Player Turn : </b>  {self.current_player.color}"
        )
        self.show_all()

        self.label_player_turn.set_markup(
            f"<b>Player Turn : </b>  {self.current_player.color}"
        )
        self.show_all()

    def highlight_cell(self, row: int, col: int):
        """
        Highlight a cell
        """
        self.current_piece.get_style_context().add_class("selected-cell")

        legal_moves = self.Board.legal_moves(self.current_player.color)
        display_moves = []

        from_pos = self.grid_numerotation_to_bit(row, col)
        for move, _ in legal_moves:

            if move[0] == from_pos:
                for i in range(1, len(move)):
                    manoury_move = self.Board.bit_position_to_manoury(move[i])
                    display_moves.append(manoury_move)
        print(display_moves)

        for move in display_moves:
            if isinstance(move, tuple):
                move = move[1]

            to_pos = self.Board.manoury_to_bit_position(int(move))
            to_row, to_col = self.bit_to_grid_numerotation(to_pos)

            cell = self.grid.get_child_at(to_col, to_row)
            cell.get_style_context().add_class("move-option")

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

    def does_belong_to_current_player(self, row: int, col: int) -> bool:
        """
        Checks if the piece at the given position belongs to the current player.
        """
        bit_position = self.grid_numerotation_to_bit(row, col)
        if self.current_player.color == "white":
            ally = self.Board.white_pawns | self.Board.white_queens
        else:
            ally = self.Board.black_pawns | self.Board.black_queens
        return (ally & (1 << bit_position)) != 0

    def grid_numerotation_to_bit(self, row: int, col: int) -> int:
        """
        Converts (row, col) to Manoury notation bit index.
        """
        return (self.Board.size * self.Board.size - 1) - ((row * self.Board.size) + col)

    def bit_to_grid_numerotation(self, bit: int) -> Tuple[int, int]:
        """
        Converts a bit index to (row, col) according to Manoury notation.
        """
        row = (self.Board.size * self.Board.size - 1 - bit) // self.Board.size
        col = (self.Board.size * self.Board.size - 1 - bit) % self.Board.size
        return row, col

    def handle_error(self, message: str):
        """
        Displays an error message in a popup.
        """
        self.display_error_popup(message)
        self.refresh_display()

    def display_error_popup(self, message: str):
        """
        Shows a popup window with an error message.
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text="Error",
        )
        dialog.format_secondary_markup(
            f'<span foreground="red"><b>❌ {message}</b></span>'
        )
        dialog.run()
        dialog.destroy()

    def handle_history(self):
        """
        Displays the move history in the dedicated label.
        """
        string_history = ""
        for move in self.historical:
            string_history += move + "\n"
        self.label_history.set_markup(f"<b>Game History : </b> \n {string_history}")
        self.label_history.show_all()

    def on_undo_clicked(self, widget: Gtk.Widget):
        """
        Handles the Undo button event.
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Confirm Undo",
        )
        dialog.format_secondary_text("Are you sure you want to undo your last move?")
        response = dialog.run()
        dialog.destroy()
        if response != Gtk.ResponseType.YES:
            return
        self.undo()
        self.refresh_display()

    def on_redo_clicked(self, widget: Gtk.Widget):
        """
        Handles the Redo button event.
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Confirm Redo",
        )
        dialog.format_secondary_text("Are you sure you want to redo your last move?")
        response = dialog.run()
        dialog.destroy()
        if response != Gtk.ResponseType.YES:
            return
        self.redo()
        self.refresh_display()

    def create_menu(self):
        """
        Creates the menu bar with 'New Game', 'Load Game', 'Save Game', 'Quit', 'Help', and 'Settings'
        """
        menubar = Gtk.MenuBar()

        file_menu = Gtk.Menu()
        file_item = Gtk.MenuItem(label="File")
        file_item.set_submenu(file_menu)

        new_game_item = Gtk.MenuItem(label="New Game")
        new_game_item.connect("activate", self.on_new_game)
        file_menu.append(new_game_item)

        load_game_item = Gtk.MenuItem(label="Load Game")
        load_game_item.connect("activate", self.on_load_game)
        file_menu.append(load_game_item)

        save_game_item = Gtk.MenuItem(label="Save Game")
        save_game_item.connect("activate", self.on_save_game)
        file_menu.append(save_game_item)

        quit_game_item = Gtk.MenuItem(label="Quit")
        quit_game_item.connect("activate", self.on_menu_quit)
        file_menu.append(quit_game_item)

        help_menu = Gtk.Menu()
        help_item = Gtk.MenuItem(label="Help")
        help_item.set_submenu(help_menu)

        help_content_item = Gtk.MenuItem(label="Help")
        help_content_item.connect("activate", self.on_help)
        help_menu.append(help_content_item)

        settings_item = Gtk.MenuItem(label="Settings")
        settings_item.connect("activate", self.on_settings)
        help_menu.append(settings_item)

        # Game Menu
        self.game_menu = Gtk.Menu()
        game_item = Gtk.MenuItem(label="Game")
        game_item.set_submenu(self.game_menu)

        undo_item = Gtk.MenuItem(label="Undo")
        undo_item.connect("activate", self.on_undo_clicked)
        self.game_menu.append(undo_item)

        redo_item = Gtk.MenuItem(label="Redo")
        redo_item.connect("activate", self.on_redo_clicked)
        self.game_menu.append(redo_item)

        hint_item = Gtk.MenuItem(label="Hint")
        hint_item.connect("activate", self.on_hint_clicked)
        self.game_menu.append(hint_item)

        draw_item = Gtk.MenuItem(label="Draw")
        draw_item.connect("activate", self.on_draw_clicked)
        self.game_menu.append(draw_item)

        resign_item = Gtk.MenuItem(label="Resign")
        resign_item.connect("activate", self.on_resign_clicked)
        self.game_menu.append(resign_item)

        # About Menu
        about_menu = Gtk.Menu()
        about_item = Gtk.MenuItem(label="About")
        about_item.set_submenu(about_menu)

        about_content_item = Gtk.MenuItem(label="About")
        about_content_item.connect("activate", self.on_about_clicked)
        about_menu.append(about_content_item)

        menubar.append(file_item)
        menubar.append(help_item)
        menubar.append(game_item)
        menubar.append(about_item)

        vbox_main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        vbox_main.set_hexpand(True)
        vbox_main.set_vexpand(True)
        vbox_main.pack_start(menubar, False, False, 0)
        vbox_main.pack_start(self.mainHBox, True, True, 0)

        self.add(vbox_main)

    def on_new_game(self, widget: Gtk.Widget):
        """
        Handles the 'New Game' event
        """
        GUITools.new_game(self, GameGUI)

    def on_load_game(self, widget: Gtk.Widget):
        """
        Handles the 'Load Game' event
        """
        game = GUITools.load_game_from_file(self, GameGUI)
        if game:
            self.hide()
            self.delete_window()
            game.run()
        else:
            self.display_error_popup("An error occurred while loading the game.")

    def on_save_game(self, widget: Gtk.Widget):
        """
        Handles the 'Save Game' event.
        Prompts the user for a filename and saves the current game state.
        """
        dialog = Gtk.FileChooserDialog(
            title="Save Game",
            parent=self,
            action=Gtk.FileChooserAction.SAVE,
            buttons=(
                Gtk.STOCK_CANCEL,
                Gtk.ResponseType.CANCEL,
                Gtk.STOCK_SAVE,
                Gtk.ResponseType.OK,
            ),
        )
        dialog.set_do_overwrite_confirmation(True)

        dialog.set_current_folder("saves")
        filter_text = Gtk.FileFilter()
        filter_text.set_name("Text files")
        filter_text.add_mime_type("text/plain")
        dialog.add_filter(filter_text)

        response = dialog.run()

        if response == Gtk.ResponseType.OK:
            path = dialog.get_filename()
            filename = os.path.splitext(os.path.basename(path))[0]  # enlève extension
            self.save_game(filename, save_historical=True)  # Appel à Game.save_game
        dialog.destroy()

    def on_help(self, widget: Gtk.Widget):
        """
        Handles the 'Help' event
        """
        # Implement help dialog logic here
        pass

    def on_settings(self, widget: Gtk.Widget):
        """
        Handles the 'Settings' event
        """
        # Implement settings dialog logic here
        pass

    def on_quit_game(self, widget=None):
        if self.blitz:
            self.current_player.end_timer()
        self.destroy()
        Gtk.main_quit()

    def on_menu_quit(self, widget: Gtk.Widget):
        self.destroy()

    def handle_end_game(self, message: str):
        self.disable_click_on_grid = True
        self.game_menu.set_sensitive(False)

        for child in self.dataVBox.get_children():
            child.destroy()
        self.dataVBox.pack_start(self.label_end_game, True, True, 0)
        self.label_end_game.set_markup(
            f'<b><span font="40">GAME OVER</span> \n{message}</b>'
        )
        self.label_end_game.show_all()

    def update_timer(self):
        seconds = self.current_player.timer * 60
        minutes = seconds // 60
        seconds = seconds % 60

        if self.current_player.color == "white":
            self.label_blitz_white.set_text(
                "White time : " + str(int(minutes)) + " : " + str(int(seconds))
            )

        if self.current_player.color == "black":
            self.label_blitz_black.set_text(
                "Black time : " + str(int(minutes)) + " : " + str(int(seconds))
            )

        return True

    def on_resign_clicked(self, widget: Gtk.Widget):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="RESIGN",
        )
        dialog.format_secondary_text(
            f"Player {self.current_player.color} do you want to resign ?"
        )
        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.handle_end_game(
                f"\nPlayer {self.current_player.color} loses by resignation\n"
            )
            return

    def on_draw_clicked(self, widget: Gtk.Widget):
        text = f"\n Player {self.current_player.color} want a draw"
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=text,
        )
        if self.current_player.color == "white":
            opponent = "black"
        else:
            opponent = "white"

        dialog.format_secondary_text(f"Player {opponent} do you want to accept draw ?")
        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.handle_end_game(f"Draw")
            return

    def on_hint_clicked(self, widget: Gtk.Widget):
        # TODO implement hint
        pass

    def on_about_clicked(self, widget: Gtk.Widget):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text="About",
        )

        dialog.format_secondary_markup(
            """<b>CHECKERS GAME</b>\n\n<b>AUTHORS :</b> <tt>Nolan Boillot, Maxime Guillon, Damien Lubet, Yanis Mahdi, Hussein Sayegh</tt>\n\n<b>VERSION</b> 1.0\n\n<b>LAST RELEASE</b> 10/04/25"""
        )
        response = dialog.run()
        dialog.destroy()
