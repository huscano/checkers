import gi 
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk
from .Game import Game
from .Config import Config
import webbrowser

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
            game.board_display.refresh_display()
            dialog.destroy()
            return game
        else:
            dialog.destroy()
            return None
        
    def help_game(parent_window):
        help_text = (
            "How to play Checkers:\n\n"
            "1. Click on a square to select a piece.\n"
            "2. Click on the square where you want to move the piece.\n"
            "3. To capture an opponent's piece, jump over it to an empty square.\n"
            "4. The game ends when one player has no pieces left or cannot make a move etc..\n"
            "5. Queens can move and capture in both directions.\n"
            "6. You can find the official rules at the link below.\n"
        )

        help_dialog = Gtk.MessageDialog(
            transient_for=parent_window,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.CLOSE,
            text="Help",
        )
        help_dialog.format_secondary_text(help_text)
        help_dialog.add_button("Open Rules", Gtk.ResponseType.OK)

        response = help_dialog.run()
        if response == Gtk.ResponseType.OK:
            webbrowser.open("http://www.ffjd.fr/Web/index.php?page=reglesdujeu")

        help_dialog.destroy()
        
    
