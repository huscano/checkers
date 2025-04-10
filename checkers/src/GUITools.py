"""
GUITools Module

This module provides utility functions and classes for managing the graphical user interface (GUI)
of the checkers game. It includes methods for creating new games, loading saved games, displaying
help dialogs, and configuring game settings.
"""
import webbrowser
import gi
from gi.repository import Gtk
from .Game import Game
from .Config import Config

gi.require_version("Gtk", "3.0")


class GUITools:
    """
    The GUITools class provides utility methods for managing the graphical user interface (GUI)
    of the checkers game. It includes methods for creating new games, loading saved games,
    displaying help dialogs, and configuring game settings.

    Methods:
        - new_game: Creates and starts a new game.
        - load_game_from_file: Loads a game from a file.
        - help_game: Displays a help dialog with game instructions.
        - settings_game: Opens a settings dialog for configuring game options.
    """

    @staticmethod
    def new_game(parent_window: Gtk.Window, GameClass):
        """
        Crée et lance une nouvelle partie en fermant la fenêtre précédente.
        """
        parent_window.hide()
        game = GameClass(
            Config.size,
            Config.blitz,
            Config.time,
            Config.ai_color is not None,
            Config.ai_color,
        )
        parent_window.destroy()
        game.run()

    @staticmethod
    def load_game_from_file(parent_window, gameClass):
        """
        Load a game from a file using a file chooser dialog.
        :param parent_window: The parent window for the file chooser dialog.
        :param gameClass: The class of the game to be loaded.
        :return: The loaded game object or None if loading failed.
        """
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

        dialog.set_current_folder("saves/")
        filter_text = Gtk.FileFilter()
        filter_text.set_name("Text files")
        filter_text.add_pattern("*.txt")
        dialog.add_filter(filter_text)

        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            filename = dialog.get_filename()
            try:
                game = Game.load_game(filename, gameClass)
                game.board_display.refresh_display()
                dialog.destroy()
                return game

            except (FileNotFoundError, ValueError, OSError, RuntimeError) as error:
                error_message = Config._("An error occurred: %s") % str(error)
            except Exception as error:
                error_message = Config._("An unexpected error occurred: %s") % str(
                    error
                )
                print(f"Unexpected error: {error}")

            # Handle the error and show a message dialog
            error_dialog = Gtk.MessageDialog(
                transient_for=parent_window,
                flags=0,
                message_type=Gtk.MessageType.ERROR,
                buttons=Gtk.ButtonsType.CLOSE,
                text=Config._("Error loading game"),
            )
            error_dialog.format_secondary_text(
                Config._("The selected file is not valid: %s") % str(error_message)
            )
            error_dialog.run()
            error_dialog.destroy()
            dialog.destroy()
            return None

        dialog.destroy()
        return None

    @staticmethod
    def help_game(parent_window):
        """
        Display a help dialog with game instructions and an option to open the official rules.
        :param parent_window: The parent window for the help dialog.
        """
        help_text = Config._(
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
        help_dialog.add_button(Config._("Open rules"), Gtk.ResponseType.OK)

        response = help_dialog.run()
        if response == Gtk.ResponseType.OK:
            webbrowser.open("http://www.ffjd.fr/Web/index.php?page=reglesdujeu")

        help_dialog.destroy()

    @staticmethod
    def settings_game(parent_window):
        """
        Open a settings dialog for configuring game options.
        :param parent_window: The parent window for the settings dialog.
        """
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
        sizes = [8, 10, 12]
        for size in sizes:
            size_combo.append_text(str(size))
        if Config.size in sizes:
            size_combo.set_active(sizes.index(Config.size))
        else:
            size_combo.set_active(0)  # fallback

        size_combo.set_active_id(str(Config.size))
        box.add(size_label)
        box.add(size_combo)

        # Blitz setting
        blitz_label = Gtk.Label(label=Config._("Blitz Mode:"))
        blitz_combo = Gtk.ComboBoxText()
        blitz_combo.append_text("True")
        blitz_combo.append_text("False")
        blitz_combo.set_active(0 if Config.blitz else 1)

        box.add(blitz_label)
        box.add(blitz_combo)

        # Time setting
        time_label = Gtk.Label(label=Config._("Time (minutes):"))
        time_combo = Gtk.ComboBoxText()
        times = [10, 20, 30]
        for time_value in times:
            time_combo.append_text(str(time_value))
        if Config.time in times:
            time_combo.set_active(times.index(Config.time))
        else:
            time_combo.set_active(0)

        box.add(time_label)
        box.add(time_combo)

        # AI Color setting
        ai_color_label = Gtk.Label(label=Config._("AI Color (W/B/A/None):"))
        ai_color_combo = Gtk.ComboBoxText()

        ai_colors = ["W", "B", "A", "None"]
        for color in ai_colors:
            ai_color_combo.append_text(color)

        default_color = Config.ai_color if Config.ai_color else "None"
        if default_color in ai_colors:
            ai_color_combo.set_active(ai_colors.index(default_color))
        else:
            ai_color_combo.set_active(3)  # "None"

        ai_color_combo.set_active_id(Config.ai_color if Config.ai_color else "None")
        box.add(ai_color_label)
        box.add(ai_color_combo)

        # Heuristic setting
        heuristic_label = Gtk.Label(label=Config._("AI Heuristic:"))
        heuristic_combo = Gtk.ComboBoxText()

        heuristics = ["simple", "advanced"]
        for heuristic_value in heuristics:
            heuristic_combo.append_text(heuristic_value)

        default_heuristic = Config.ai_heuristic if Config.ai_heuristic else "simple"
        if default_heuristic in heuristics:
            heuristic_combo.set_active(heuristics.index(default_heuristic))
        heuristic_combo.set_active_id(Config.ai_heuristic)

        box.add(heuristic_label)
        box.add(heuristic_combo)

        # AI Mode setting
        ai_mode_label = Gtk.Label(label=Config._("AI Mode:"))
        ai_mode_combo = Gtk.ComboBoxText()

        ai_modes = ["minimax", "alpha-beta"]
        for mode in ai_modes:
            ai_mode_combo.append_text(mode)

        default_ai_mode = Config.ai_mode if Config.ai_mode else "minimax"
        if default_ai_mode in ai_modes:
            ai_mode_combo.set_active(ai_modes.index(default_ai_mode))
        ai_mode_combo.set_active_id(Config.ai_mode)

        box.add(ai_mode_label)
        box.add(ai_mode_combo)

        # AI Depth setting
        ai_depth_label = Gtk.Label(label=Config._("AI Depth:"))
        ai_depth_combo = Gtk.ComboBoxText()
        ai_depths = [1, 2, 3, 4, 5, 6, 7]
        for depth in ai_depths:
            ai_depth_combo.append_text(str(depth))

        default_ai_depth = Config.ai_depth if Config.ai_depth else 3
        if default_ai_depth in ai_depths:
            ai_depth_combo.set_active(ai_depths.index(default_ai_depth))
        ai_depth_combo.set_active_id(str(Config.ai_depth))

        box.add(ai_depth_label)
        box.add(ai_depth_combo)

        # Language setting
        lang_label = Gtk.Label(label=Config._("Language:"))
        lang_combo = Gtk.ComboBoxText()
        languages = ["en", "fr", "es"]
        for lang in languages:
            lang_combo.append_text(lang)

        default_lang = Config.default_lang if hasattr(Config, "default_lang") else "en"
        if default_lang in languages:
            lang_combo.set_active(languages.index(default_lang))
        else:
            lang_combo.set_active(0)

        box.add(lang_label)
        box.add(lang_combo)

        box.show_all()

        # Show the dialog and wait for a response
        response = dialog.run()

        if response == Gtk.ResponseType.OK:  # if the user clicked OK
            # Get the selected values from the combo boxes
            try:
                # Size
                size_text = size_combo.get_active_text()
                if size_text is None:
                    size_text = str(Config.size)
                size = int(size_text)
                Config.size = size

                # Blitz
                blitz_text = blitz_combo.get_active_text()
                if blitz_text is None:
                    blitz_text = str(Config.blitz)
                blitz = blitz_text.lower() in ["true", "vrai"]
                Config.blitz = blitz

                # Time
                time_text = time_combo.get_active_text()
                if time_text is None:
                    time_text = str(Config.time)
                time = int(time_text)
                Config.time = time

                # AI Color
                ai_color = ai_color_combo.get_active_text()
                if ai_color is None:
                    ai_color = Config.ai_color if Config.ai_color else "None"
                if ai_color in ["W", "B", "A", "None"]:
                    Config.ai_color = None if ai_color == "None" else ai_color
                else:
                    raise ValueError(Config._("Invalid AI color"))

                # AI Heuristic
                heuristic_choice = heuristic_combo.get_active_text()
                if heuristic_choice in heuristics:
                    Config.ai_heuristic = heuristic_choice
                else:
                    raise ValueError(Config._("Invalid heuristic"))

                # AI Mode
                ai_mode_choice = ai_mode_combo.get_active_text()
                if ai_mode_choice in ai_modes:
                    Config.ai_mode = ai_mode_choice
                else:
                    raise ValueError(Config._("Invalid AI mode"))

                # AI Depth
                depth_text = ai_depth_combo.get_active_text()
                if depth_text is None:
                    depth_text = str(Config.ai_depth)
                depth = int(depth_text)
                Config.ai_depth = depth

                # Language
                lang_choice = lang_combo.get_active_text()
                if lang_choice in languages:
                    Config.default_lang = lang_choice
                    Config.set_language(lang_choice)
                else:
                    raise ValueError(Config._("Invalid language"))

            except ValueError as error:
                error_dialog = Gtk.MessageDialog(
                    transient_for=parent_window,
                    flags=0,
                    message_type=Gtk.MessageType.ERROR,
                    buttons=Gtk.ButtonsType.CLOSE,
                    text=Config._("Invalid input"),
                )
                error_dialog.format_secondary_text(str(error))
                error_dialog.run()
                error_dialog.destroy()

        dialog.destroy()  # Close the settings dialog
