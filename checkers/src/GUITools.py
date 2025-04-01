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
        parent_window.destroy() # Close the parent window
        game.run()

    def load_game_from_file(parent_window, gameClass):
        dialog = Gtk.FileChooserDialog(
            title=Config._("Select a game file"),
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
        help_text = (Config._(
            "How to play Checkers:\n\n"
            "1. Click on a square to select a piece.\n"
            "2. Click on the square where you want to move the piece.\n"
            "3. To capture an opponent's piece, jump over it to an empty square.\n"
            "4. The game ends when one player has no pieces left or cannot make a move etc..\n"
            "5. Queens can move and capture in both directions.\n"
            "6. You can find the official rules at the link below.\n")
        )

        help_dialog = Gtk.MessageDialog(
            transient_for=parent_window,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.CLOSE,
            text="Help",
        )
        help_dialog.format_secondary_text(help_text)
        help_dialog.add_button(Config._("Open rules"), Gtk.ResponseType.OK)

        response = help_dialog.run()
        if response == Gtk.ResponseType.OK:
            webbrowser.open("http://www.ffjd.fr/Web/index.php?page=reglesdujeu")

        help_dialog.destroy()
        
    def settings_game(parent_window):
        dialog = Gtk.Dialog(
            title=Config._("Game Settings"),
            transient_for=parent_window,
            flags=0,
            buttons=(
                Gtk.STOCK_CANCEL,
                Gtk.ResponseType.CANCEL,
                Gtk.STOCK_OK,
                Gtk.ResponseType.OK,
            ),
        )

        dialog.set_default_size(400, 300)  # Increase the size of the settings window

        box = dialog.get_content_area()

        # Size setting
        size_label = Gtk.Label(label=Config._("Board Size:"))
        size_combo = Gtk.ComboBoxText()
        for size in [8, 10, 12]:
            size_combo.append_text(str(size))
        size_combo.set_active_id(str(Config.size))
        box.add(size_label)
        box.add(size_combo)

        # Blitz setting
        blitz_label = Gtk.Label(label=Config._("Blitz Mode:"))
        blitz_combo = Gtk.ComboBoxText()
        blitz_combo.append_text(Config._("True"))
        blitz_combo.append_text(Config._("False"))
        blitz_combo.set_active_id(str(Config.blitz))
        box.add(blitz_label)
        box.add(blitz_combo)

        # Time setting
        time_label = Gtk.Label(label=Config._("Time (minutes):"))
        time_combo = Gtk.ComboBoxText()
        for time in [10, 20, 30]:
            time_combo.append_text(str(time))
        time_combo.set_active_id(str(Config.time))
        box.add(time_label)
        box.add(time_combo)

        # AI Color setting
        ai_color_label = Gtk.Label(label=Config._("AI Color (W/B/A/None):"))
        ai_color_combo = Gtk.ComboBoxText()
        for color in ["W", "B","A", "None"]:
            ai_color_combo.append_text(color)
        ai_color_combo.set_active_id(Config.ai_color if Config.ai_color else "None")
        box.add(ai_color_label)
        box.add(ai_color_combo)

        box.show_all()

        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            try:
                size_text = size_combo.get_active_text()
                if size_text is None:
                    size_text = str(Config.size)
                size = int(size_text)
                Config.size = size

                blitz_text = blitz_combo.get_active_text()
                if blitz_text is None:
                    blitz_text = str(Config.blitz)
                blitz = blitz_text.lower() in ["true", "vrai"]
                Config.blitz = blitz

                time_text = time_combo.get_active_text()
                if time_text is None:
                    time_text = str(Config.time)
                time = int(time_text)
                Config.time = time

                ai_color = ai_color_combo.get_active_text()
                if ai_color is None:
                    ai_color = Config.ai_color if Config.ai_color else "None"
                if ai_color in ["W", "B","A", "None"]:
                    Config.ai_color = None if ai_color == "None" else ai_color
                else:
                    raise ValueError(Config._("Invalid AI color"))

            except ValueError as e:
                error_dialog = Gtk.MessageDialog(
                    transient_for=parent_window,
                    flags=0,
                    message_type=Gtk.MessageType.ERROR,
                    buttons=Gtk.ButtonsType.CLOSE,
                    text=Config._("Invalid input"),
                )
                error_dialog.format_secondary_text(str(e))
                error_dialog.run()
                error_dialog.destroy()

        dialog.destroy()