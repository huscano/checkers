from gi.repository import Gtk, Gdk, GLib
from typing import Tuple, Optional

from ..Config import Config
from ..AIPlayer import AIPlayer


class BoardDisplay:
    def __init__(self, gui):
        self.gui = gui
        GLib.idle_add(self.check_and_start_ai)

    def check_and_start_ai(self):
        """
        Verify if the current player is an AI and start the AI turn.
        """
        if isinstance(self.gui.current_player, AIPlayer):
            GLib.timeout_add(100, self.play_ai_turns)
        return False

    def display_grid(self):
        """
        Displays the grid based on the game state
        """
        self.gui.disable_click_on_grid = False
        self.gui.game_menu.set_sensitive(True)
        cell_size = 70  # un peu plus grand pour effet visuel

        for row in range(self.gui.Board.size):
            for col in range(self.gui.Board.size):
                event_box = Gtk.EventBox()
                event_box.set_size_request(cell_size, cell_size)
                event_box.set_hexpand(True)
                event_box.set_vexpand(True)

                # Style checkerboard
                style_context = event_box.get_style_context()
                if (row + col) % 2 == 0:
                    style_context.add_class("white-cell")
                else:
                    style_context.add_class("black-cell")

                event_box.add_events(Gdk.EventMask.BUTTON_RELEASE_MASK)
                event_box.connect("button-release-event", self.on_cell_clicked)

                # Ajout d’un conteneur pour centrer les pièces
                piece_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
                piece_box.set_halign(Gtk.Align.CENTER)
                piece_box.set_valign(Gtk.Align.CENTER)
                piece_box.set_name("piece-container")
                event_box.add(piece_box)

                self.gui.grid.attach(event_box, col, row, 1, 1)

        self.display_piece()

    def display_piece(self):
        """
        Displays pieces based on bitboards, each piece is shown as an image
        """
        board = self.gui.Board
        size = board.size
        bitboard_white_pawn = format(board.white_pawns, f"0{size * size}b")
        bitboard_black_pawn = format(board.black_pawns, f"0{size * size}b")
        bitboard_white_queen = format(board.white_queens, f"0{size * size}b")
        bitboard_black_queen = format(board.black_queens, f"0{size * size}b")

        for i in range(size * size):
            row = i // size
            col = i % size
            event_box = self.gui.grid.get_child_at(col, row)
            piece_box = event_box.get_children()[0]  # Le Box dans EventBox

            for child in piece_box.get_children():
                piece_box.remove(child)

            if bitboard_white_pawn[i] == "1":
                image = Gtk.Image.new_from_file(self.gui.white_pawn_img)
                image.set_pixel_size(40)
                image.get_style_context().add_class("piece-image")
                piece_box.add(image)

            elif bitboard_black_pawn[i] == "1":
                image = Gtk.Image.new_from_file(self.gui.black_pawn_img)
                image.set_pixel_size(40)
                image.get_style_context().add_class("piece-image")
                piece_box.add(image)

            elif bitboard_white_queen[i] == "1":
                image = Gtk.Image.new_from_file(self.gui.white_queen_img)
                image.set_pixel_size(45)
                image.get_style_context().add_class("piece-image queen")
                piece_box.add(image)

            elif bitboard_black_queen[i] == "1":
                image = Gtk.Image.new_from_file(self.gui.black_queen_img)
                image.set_pixel_size(45)
                image.get_style_context().add_class("piece-image queen")
                piece_box.add(image)

    def refresh_display(self):
        """
        Refresh the display of the board
        """
        for row in range(self.gui.Board.size):
            for col in range(self.gui.Board.size):
                cell = self.gui.grid.get_child_at(col, row)
                for child in cell.get_children():
                    if isinstance(child, Gtk.Image):
                        cell.remove(child)

        self.display_piece()
        self.gui.remove_highlight()
        self.gui.handle_history()
        self.gui.label_player_turn.set_markup(
            Config._("<b> Player Turn : </b> %s")
            % Config._(self.gui.current_player.color)
        )
        self.gui.show_all()

    def highlight_cell(self, row: int, col: int):
        """
        Highlight a cell and show possible moves.
        :param row: row of the cell
        :param col: column of the cell
        """
        self.gui.current_piece.get_style_context().add_class("selected-cell")

        legal_moves = self.gui.Board.legal_moves(self.gui.current_player.color)
        display_moves = []

        from_pos = self.grid_numerotation_to_bit(row, col)
        for move, _ in legal_moves:
            if move[0] == from_pos:
                for i in range(1, len(move)):
                    manoury_move = self.gui.Board.bit_position_to_manoury(move[i])
                    display_moves.append(manoury_move)

        for move in display_moves:
            if isinstance(move, tuple):
                move = move[1]

            to_pos = self.gui.Board.manoury_to_bit_position(int(move))
            to_row, to_col = self.bit_to_grid_numerotation(to_pos)

            cell = self.gui.grid.get_child_at(to_col, to_row)
            cell.get_style_context().add_class("move-option")

    def highlight_last_move(
        self, from_row: int, from_col: int, to_row: int, to_col: int
    ):
        """
        Surligne la case de départ et la case d'arrivée du dernier coup,
        en s'appuyant sur la même logique que highlight_cell.
        """
        from_cell = self.gui.grid.get_child_at(from_col, from_row)
        if from_cell:
            from_cell.get_style_context().add_class("last-move")

        to_cell = self.gui.grid.get_child_at(to_col, to_row)
        if to_cell:
            to_cell.get_style_context().add_class("last-move")

    def remove_last_move_highlight(self):
        """
        Remove the 'last-move' style class from all cells on the board.
        """
        for row in range(self.gui.Board.size):
            for col in range(self.gui.Board.size):
                cell = self.gui.grid.get_child_at(col, row)
                if cell:
                    cell.get_style_context().remove_class("last-move")

    def display_error_popup(self, message: str):
        """
        Shows a popup window with an error message.
        :param message: the error message to display
        """
        dialog = Gtk.MessageDialog(
            transient_for=self.gui,
            flags=0,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text="Error",
        )
        dialog.format_secondary_markup(
            Config._("<span foreground='red'><b>❌ %s</b></span>") % message
        )
        dialog.run()
        dialog.destroy()

    def does_belong_to_current_player(self, row: int, col: int) -> bool:
        """
        Checks if the piece at the given position belongs to the current player.
        :param row: row of the piece
        :param col: column of the piece
        :return: True if the piece belongs to the current player, False otherwise
        """
        bit_position = self.grid_numerotation_to_bit(row, col)
        if self.gui.current_player.color == "white":
            ally = self.gui.Board.white_pawns | self.gui.Board.white_queens
        else:
            ally = self.gui.Board.black_pawns | self.gui.Board.black_queens
        return (ally & (1 << bit_position)) != 0

    def grid_numerotation_to_bit(self, row: int, col: int) -> int:
        """
        Converts (row, col) to Manoury notation bit index.
        :param row: row of the cell
        :param col: column of the cell
        :return: the bit index according to Manoury notation
        """
        return (self.gui.Board.size * self.gui.Board.size - 1) - (
            (row * self.gui.Board.size) + col
        )

    def bit_to_grid_numerotation(self, bit: int) -> Tuple[int, int]:
        """
        Converts a bit index to (row, col) according to Manoury notation.
        :param bit: the bit index according to Manoury notation
        :return: (row, col) of the cell
        """
        row = (
            self.gui.Board.size * self.gui.Board.size - 1 - bit
        ) // self.gui.Board.size
        col = (
            self.gui.Board.size * self.gui.Board.size - 1 - bit
        ) % self.gui.Board.size
        return row, col

    def get_widget_position(self, widget: Gtk.Widget) -> Optional[Tuple[int, int]]:
        """
        Finds the (row, col) position of a widget in the grid.
        :param widget: the widget to find
        :return: the (row, col) position of the widget
        """
        for row in range(self.gui.Board.size):
            for col in range(self.gui.Board.size):
                cell = self.gui.grid.get_child_at(col, row)
                if cell == widget:
                    return row, col
        return None

    def on_cell_clicked(self, widget: Gtk.Widget, event: Gdk.EventButton):
        """
        Handles a cell click.
        :param widget: the widget clicked
        :param event: the event of the click (unusued)
        """
        if self.gui.disable_click_on_grid:
            return

        if self.gui.current_piece is None:
            self.gui.current_piece = widget
            pos = self.get_widget_position(widget)
            if pos is None:
                return
            row, col = pos
            if not self.gui.board_display.does_belong_to_current_player(row, col):
                self.gui.clear_data()
                return

            self.remove_last_move_highlight()
            self.gui.board_display.refresh_display()
            self.gui.board_display.highlight_cell(row, col)
            self.gui.move_data["from_row"] = row
            self.gui.move_data["from_col"] = col

        # Second click
        else:
            new_row, new_col = self.get_widget_position(widget)
            if self.gui.board_display.does_belong_to_current_player(new_row, new_col):
                self.gui.board_display.refresh_display()
                self.gui.current_piece = widget
                self.highlight_cell(new_row, new_col)
                self.gui.move_data["from_row"] = new_row
                self.gui.move_data["from_col"] = new_col
                return

            if not self.gui.player_move(
                self.gui.board_display.grid_numerotation_to_bit(
                    self.gui.move_data["from_row"], self.gui.move_data["from_col"]
                ),
                self.gui.board_display.grid_numerotation_to_bit(new_row, new_col),
            ):
                self.gui.current_piece.get_style_context().remove_class("selected-cell")
                self.gui.clear_data()
                return

            self.remove_last_move_highlight()
            self.gui.board_display.refresh_display()
            self.highlight_last_move(
                self.gui.move_data["from_row"],
                self.gui.move_data["from_col"],
                new_row,
                new_col,
            )
            self.gui.clear_data()

            self.gui.check_end_game()
            if self.gui.check_end_game() is not None:
                self.gui.handle_end_game(self.gui.end_message)
                return
            GLib.timeout_add(1000, self.play_ai_turns)

    def play_ai_turns(self):
        """
        Continuously checks if the current player is an AI and makes it play.
        """
        if isinstance(self.gui.current_player, AIPlayer):
            game = self.gui
            ai = game.current_player

            move = ai.get_best_move(game)
            if move:
                from_pos, to_pos = move[0], move[-1]
                self.gui.player_move(from_pos, to_pos)
                self.remove_last_move_highlight()
                self.refresh_display()
                row_from, col_from = self.bit_to_grid_numerotation(from_pos)
                row_to, col_to = self.bit_to_grid_numerotation(to_pos)
                self.highlight_last_move(row_from, col_from, row_to, col_to)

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

    def highlight_hint(self, row: int, col: int):
        """
        Highlights a hint cell.
        :param row: row of the hint cell
        :param col: column of the hint cell
        """
        self.gui.remove_highlight()
        self.gui.current_piece.get_style_context().add_class("selected-cell")
        cell = self.gui.grid.get_child_at(col, row)
        cell.get_style_context().add_class("hint-cell")
