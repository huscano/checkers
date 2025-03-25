from .Game import Game
from .Config import Config

class GUITools:

    def new_game(parent_window, GameClass):
        """
        Crée et lance une nouvelle partie en fermant la fenêtre précédente.
        """
        parent_window.hide()
        game = GameClass(
            Config.size,
            Config.blitz,
            Config.time,
            Config.ai_color is not None,
            Config.ai_color
        )
        #parent_window.destroy()
        game.run()

    def load_game_from_file(parent_window, gameClass):
        from gi.repository import Gtk

        dialog = Gtk.FileChooserDialog(
            title="Select a save file",
            parent=parent_window,
            action=Gtk.FileChooserAction.OPEN,
            buttons=(
                Gtk.STOCK_CANCEL,
                Gtk.ResponseType.CANCEL,
                Gtk.STOCK_OPEN,
                Gtk.ResponseType.OK,
            ),
        )

        dialog.set_current_folder("tests/Tests_save")
        filter_text = Gtk.FileFilter()
        filter_text.set_name("Text files")
        filter_text.add_pattern("*.txt")
        dialog.add_filter(filter_text)

        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            filename = dialog.get_filename()
            game = Game.load_game(filename, gameClass)
            game.refresh_display()
            dialog.destroy()
            return game
        else:
            dialog.destroy()
            return None
