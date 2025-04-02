import os
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk
from .GUITools import GUITools
from .Config import Config

class GameEventsHandler:
    def on_new_game(self, widget: Gtk.Widget):
        GUITools.settings_game(self)
        GUITools.new_game(self, self.__class__)

    def on_load_game(self, widget: Gtk.Widget):
        game = GUITools.load_game_from_file(self, self.__class__)
        if game:
            self.hide()
            self.destroy()
            Gtk.main_quit()
            game.run()

        else:
            self.board_display.display_error_popup(Config._("An error occurred while loading the game."))

    def on_save_game(self, widget: Gtk.Widget):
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

    def on_save_game_hist(self, widget: Gtk.Widget):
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

    def on_help(self, widget: Gtk.Widget):
        GUITools.help_game(self)

    def on_quit_game(self, widget=None):
        if self.blitz:
            self.current_player.end_timer()
        self.destroy()
        Gtk.main_quit()

    def on_menu_quit(self, widget: Gtk.Widget):
        self.destroy()

    def on_resign_clicked(self, widget: Gtk.Widget):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=Config._("Resign"),
        )
        dialog.format_secondary_text(Config._("Player %s do you want to resign ?") % self.current_player.color)
        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.handle_end_game(Config._("Player %s loose by resignation") % self.current_player.color)

    def on_draw_clicked(self, widget: Gtk.Widget):
        text = Config._("Player %s propose a draw") % self.current_player.color
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=text,
        )
        opponent = "white" if self.current_player.color == "black" else "black"
        dialog.format_secondary_text(Config._("Player %s do you accept the draw ?") % opponent)
        response = dialog.run()
        dialog.destroy()
        if response == Gtk.ResponseType.YES:
            self.handle_end_game(Config._("Draw"))

    def on_hint_clicked(self, widget: Gtk.Widget):
        self.display_hint()
        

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
        dialog.run()
        dialog.destroy()

    def on_undo_clicked(self, widget: Gtk.Widget):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=Config._("Confirm Undo"),
        )
        dialog.format_secondary_text(Config._("Are you sure you want to undo your last move ?"))
        response = dialog.run()
        dialog.destroy()
        if response == Gtk.ResponseType.YES:
            self.undo()
            self.board_display.refresh_display()

    def on_redo_clicked(self, widget: Gtk.Widget):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=Config._("Confirm Redo"),
        )
        dialog.format_secondary_text(Config._("Are you sure you want to redo your last move ?"))
        response = dialog.run()
        dialog.destroy()
        if response == Gtk.ResponseType.YES:
            self.redo()
            self.board_display.refresh_display()