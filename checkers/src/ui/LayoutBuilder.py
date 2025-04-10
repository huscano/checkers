from gi.repository import Gtk
from ..Config import Config


class LayoutBuilder:
    @staticmethod
    def create_menu(gui):
        """
        Create a modern-style menu bar
        """
        menubar = Gtk.MenuBar()

        # === File Menu ===
        file_menu = Gtk.Menu()
        file_item = Gtk.MenuItem(label=Config._("File"))
        file_item.set_submenu(file_menu)

        def icon_item(label, icon_name, callback, style_class="menu-button"):
            item = Gtk.ImageMenuItem.new_with_label(Config._(label))
            item.set_image(Gtk.Image.new_from_icon_name(icon_name, Gtk.IconSize.MENU))
            item.connect("activate", callback)
            item.get_style_context().add_class(style_class)
            return item

        file_menu.append(icon_item("New Game", "document-new", gui.on_new_game))
        file_menu.append(icon_item("Load Game", "document-open", gui.on_load_game))
        file_menu.append(icon_item("Save Game", "document-save", gui.on_save_game))
        file_menu.append(
            icon_item("Save Game History", "document-save-as", gui.on_save_game_hist)
        )
        file_menu.append(Gtk.SeparatorMenuItem())
        file_menu.append(icon_item("Quit", "application-exit", gui.on_menu_quit))

        # === Game Menu ===
        gui.game_menu = Gtk.Menu()
        game_item = Gtk.MenuItem(label=Config._("Game"))
        game_item.set_submenu(gui.game_menu)

        gui.game_menu.append(icon_item("Undo", "edit-undo", gui.on_undo_clicked))
        gui.game_menu.append(icon_item("Redo", "edit-redo", gui.on_redo_clicked))
        gui.game_menu.append(
            icon_item("Hint", "dialog-information", gui.on_hint_clicked)
        )
        gui.game_menu.append(icon_item("Draw", "insert-image", gui.on_draw_clicked))
        gui.game_menu.append(icon_item("Resign", "user-offline", gui.on_resign_clicked))

        # === Help Menu ===
        help_menu = Gtk.Menu()
        help_item = Gtk.MenuItem(label=Config._("Help"))
        help_item.set_submenu(help_menu)
        help_menu.append(icon_item("Help", "help-contents", gui.on_help))

        # === About Menu ===
        about_menu = Gtk.Menu()
        about_item = Gtk.MenuItem(label=Config._("About"))
        about_item.set_submenu(about_menu)
        about_menu.append(icon_item("About", "help-about", gui.on_about_clicked))

        # === Assemble Menus ===
        menubar.append(file_item)
        menubar.append(game_item)
        menubar.append(help_item)
        menubar.append(about_item)

        return menubar
