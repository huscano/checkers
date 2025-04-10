"""GameEventsHandler module"""
from abc import abstractmethod
import os
import gi

gi.require_version("Gtk", "3.0")  # pylint: disable=C0413
from gi.repository import Gtk, GLib  # pylint: disable=C0413
from .GUITools import GUITools  # pylint: disable=C0413
from .Config import Config  # pylint: disable=C0413
from .Game import Game  # pylint: disable=C0413


class GameEventsHandler(Gtk.Window, Game):
    """Class to handle game events and GUI interactions."""

    def on_new_game(self, _widget: Gtk.Widget):
        """Start a new game.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        GUITools.settings_game(self)
        GUITools.new_game(self, self.__class__)

    def on_load_game(self, _widget: Gtk.Widget):
        """Load a game from a file.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        game = GUITools.load_game_from_file(self, self.__class__)
        if game is not None:
            self.hide()
            self.destroy()
            Gtk.main_quit()
            game.run()

    def on_save_game(self, _widget: Gtk.Widget):
        """Save the current game to a file.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        dialog = Gtk.FileChooserDialog(
            title=Config._("Save Game"),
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
            filename = os.path.splitext(os.path.basename(path))[0]
            self.save_game(filename, save_historical=True)
        dialog.destroy()

    def on_save_game_hist(self, _widget: Gtk.Widget):
        """Save the game history to a file.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        dialog = Gtk.FileChooserDialog(
            title=Config._("Save Game History"),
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
            filename = os.path.splitext(os.path.basename(path))[0]
            self.save_historical(filename)
        dialog.destroy()

    def on_help(self, _widget: Gtk.Widget):
        """Display help information.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        GUITools.help_game(self)

    def on_quit_game(self, _widget=None):
        """Handle the quit game event.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        if self.blitz:
            self.current_player.end_timer()
        self.destroy()
        Gtk.main_quit()

    def on_menu_quit(self, _widget: Gtk.Widget):
        """Handle the quit menu event.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        self.destroy()

    def on_resign_clicked(self, _widget: Gtk.Widget):
        """Handle the resign event.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=Config._("Resign"),
        )
        dialog.format_secondary_text(
            Config._("Player %s do you want to resign ?") % Config._(self.current_player.color)
        )
        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.handle_end_game(
                Config._("Player %s loose by resignation") % Config._(self.current_player.color)
            )

    def on_draw_clicked(self, _widget: Gtk.Widget):
        """Handle the draw event.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        text = Config._("Player %s propose a draw") % Config._(self.current_player.color)
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=text,
        )
        opponent = "white" if self.current_player.color == "black" else "black"
        dialog.format_secondary_text(
            Config._("Player %s do you accept the draw ?") % Config._(opponent)
        )
        response = dialog.run()
        dialog.destroy()
        if response == Gtk.ResponseType.YES:
            self.handle_end_game(Config._("Draw"))

    def on_hint_clicked(self, _widget: Gtk.Widget):
        """Handle the hint event.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        self.display_hint()

    def on_about_clicked(self, _widget: Gtk.Widget):
        """Display information about the game.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=Config._("About"),
        )
        dialog.format_secondary_markup(
            """<b>CHECKERS GAME</b>\n\n<b>AUTHORS :</b> <tt>Nolan Boillot,
            Maxime Guillon, Damien Lubet, Yanis Mahdi, Hussein Sayegh</tt>\n\n
            <b>VERSION</b> 1.0\n\n<b>LAST RELEASE</b> 10/04/25"""
        )
        dialog.run()
        dialog.destroy()

    def on_undo_clicked(self, _widget: Gtk.Widget):
        """Handle the undo event.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=Config._("Confirm Undo"),
        )
        dialog.format_secondary_text(
            Config._("Are you sure you want to undo your last move ?")
        )
        response = dialog.run()
        dialog.destroy()
        if response == Gtk.ResponseType.YES:
            self.undo()
            if self.current_player.is_ai:
                self.undo()
            self.board_display.remove_last_move_highlight()
            self.board_display.refresh_display()

    def on_redo_clicked(self, _widget: Gtk.Widget):
        """Handle the redo event.

        :param _widget: Widget that triggered the event.
        :type _widget: Gtk.Widget
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=Config._("Confirm Redo"),
        )
        dialog.format_secondary_text(
            Config._("Are you sure you want to redo your last move ?")
        )
        response = dialog.run()
        dialog.destroy()
        if response == Gtk.ResponseType.YES:
            self.redo()
            self.board_display.remove_last_move_highlight()
            self.board_display.refresh_display()
            GLib.timeout_add(1000, self.board_display.play_ai_turns)

    def display_hint(self):
        """Display a hint for the current player."""

    @abstractmethod
    def handle_error(self, message: str):
        """
        Abstract method that must be implemented by child classes to display errors

        :param message: The error message to display
        :type message: str
        """

    @abstractmethod
    def handle_history(self, message: str):
        """
        Abstract method that must be implemented by child classes to display history
        """

    @abstractmethod
    def handle_end_game(self, message: str):
        """
        Abstract method that must be implemented by child classes to display history
        """
