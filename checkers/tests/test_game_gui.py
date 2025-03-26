from checkers.src.GameGUI import GameGUI
import pytest
from unittest.mock import patch
from gi.repository import Gtk, Gdk

@pytest.fixture
def game_gui():
    with patch.object(Gtk, "main"):  # Empêcher le lancement de la boucle GTK
        return GameGUI(size=8, blitz_mode=False, timer=0, ai_mode=False, ai_color=None)

def test_game_gui_creation(game_gui):
    """Test window creation"""
    assert isinstance(game_gui, Gtk.Window)
    assert game_gui.get_title() == "Checkers Game"

def test_game_gui_has_grid(game_gui):
    """Test grid display"""
    assert game_gui.grid is not None
    assert isinstance(game_gui.grid, Gtk.Grid)


def test_game_gui_display_grid(game_gui):
    """Test cases contained in the grid"""
    children = game_gui.grid.get_children()
    assert len(children) == 64  # 8x8 damier

    for widget in children:
        assert isinstance(widget, Gtk.EventBox)   

def test_refresh_display(game_gui):
    """Test que refresh_display met bien à jour le plateau"""
    with patch.object(game_gui, "display_piece") as mock_display_piece:
        game_gui.refresh_display()
        mock_display_piece.assert_called_once()

def test_on_cell_clicked(game_gui):
    """Test la logique de sélection et de mouvement des pièces"""
    first_cell = game_gui.grid.get_child_at(5, 6)  # Choisir une cellule au hasard
    second_cell = game_gui.grid.get_child_at(4, 7)  # Une autre cellule

    with patch.object(game_gui, "player_move", return_value=True) as mock_player_move, \
         patch.object(game_gui, "refresh_display") as mock_refresh_display:

        game_gui.on_cell_clicked(first_cell, None)  # Premier clic
        assert game_gui.current_piece == first_cell

        game_gui.on_cell_clicked(second_cell, None)  # Deuxième clic


def test_grid_numerotation_to_bit(game_gui):
    assert game_gui.grid_numerotation_to_bit(0, 0) == 63
    assert game_gui.grid_numerotation_to_bit(7, 7) == 0
    assert game_gui.grid_numerotation_to_bit(4, 0) == 31

def test_bit_to_grid_numerotation(game_gui):
    assert game_gui.bit_to_grid_numerotation(63) == (0, 0)
    assert game_gui.bit_to_grid_numerotation(0) == (7, 7)
    assert game_gui.bit_to_grid_numerotation(31) == (4, 0)

def test_handle_history(game_gui):
    """Test if game history is updated correctly"""
    game_gui.historical = ["Move 1", "Move 2"]
    game_gui.handle_history()
    assert "Move 1" in game_gui.label_history.get_text()
    assert "Move 2" in game_gui.label_history.get_text()



def test_handle_error(game_gui):
    """Test l'affichage des erreurs"""
    with patch.object(game_gui, "display_error_popup") as mock_error_popup:
        game_gui.handle_error("Invalid Move")
        mock_error_popup.assert_called_once_with("Invalid Move")

def test_display_error_popup(game_gui):
    """Test que l'affichage des erreurs génère bien une boîte de dialogue"""
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.OK) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy:
        game_gui.display_error_popup("Test Error")
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()

def test_handle_end_game(game_gui):
    """Test la gestion de la fin de partie"""
    game_gui.handle_end_game("White wins!")
    assert "White wins!" in game_gui.label_end_game.get_text()
@pytest.fixture
def game_gui_blitz():
    """Fixture pour initialiser une instance avec mode Blitz activé"""
    with patch.object(Gtk, "main"):  
        return GameGUI(size=8, blitz_mode=True, timer=60, ai_mode=False, ai_color=None)

@patch("gi.repository.GLib.timeout_add")
def test_blitz_mode(mock_timeout_add, game_gui_blitz):
    """Test unique pour vérifier le mode Blitz : images, labels, layout et timer."""
    assert game_gui_blitz.blitz, "Le mode Blitz devrait être activé."
    
    assert game_gui_blitz.label_blitz_white.get_label() == "White time :"
    assert game_gui_blitz.label_blitz_black.get_label() == "Black time : "

    children_white = game_gui_blitz.blitzHboxWhite.get_children()
    children_black = game_gui_blitz.blitzHboxBlack.get_children()

    assert game_gui_blitz.chronoImgWhite in children_white
    assert game_gui_blitz.label_blitz_white in children_white
    assert game_gui_blitz.chronoImgBlack in children_black
    assert game_gui_blitz.label_blitz_black in children_black

    assert game_gui_blitz.blitzHboxWhite in game_gui_blitz.blitzVbox.get_children()
    assert game_gui_blitz.blitzHboxBlack in game_gui_blitz.blitzVbox.get_children()
    assert game_gui_blitz.blitzVbox in game_gui_blitz.dataVBox.get_children()

def test_update_timer(game_gui_blitz):
    """Test de la mise à jour du timer en mode Blitz."""
    
    class MockPlayer:
        def __init__(self, color, timer):
            self.color = color
            self.timer = timer

    game_gui_blitz.current_player = MockPlayer("white", 2)  # 2 minutes
    game_gui_blitz.update_timer()
    assert game_gui_blitz.label_blitz_white.get_text() == "White time : 2 : 0"

    game_gui_blitz.current_player = MockPlayer("black", 1.5)  # 1 min 30
    game_gui_blitz.update_timer()
    assert game_gui_blitz.label_blitz_black.get_text() == "Black time : 1 : 30"

def test_on_draw_clicked(game_gui):
    """Test si la demande de match nul affiche correctement la boîte de dialogue et appelle handle_end_game en cas d'accord."""
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.YES) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy, \
         patch.object(game_gui, "handle_end_game") as mock_handle_end_game:
        
        game_gui.on_draw_clicked(None)
        
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()
        mock_handle_end_game.assert_called_once_with("Draw")

def test_on_resign_clicked(game_gui):
    """Test si la démission affiche correctement la boîte de dialogue et appelle handle_end_game en cas d'accord."""
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.YES) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy, \
         patch.object(game_gui, "handle_end_game") as mock_handle_end_game:
        
        game_gui.on_resign_clicked(None)
        
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()
        mock_handle_end_game.assert_called_once_with("\nPlayer " + game_gui.current_player.color + " loses by resignation\n")

def test_on_undo_clicked(game_gui):
    """Test si le clic sur le bouton Undo affiche la boîte de dialogue et appelle undo() et refresh_display()"""
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.YES) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy, \
         patch.object(game_gui, "undo") as mock_undo, \
         patch.object(game_gui, "refresh_display") as mock_refresh_display:
        
        game_gui.on_undo_clicked(None)
        
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()
        mock_undo.assert_called_once()
        mock_refresh_display.assert_called_once()

def test_on_redo_clicked(game_gui):
    """Test si le clic sur le bouton Redo affiche la boîte de dialogue et appelle redo() et refresh_display()"""
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.YES) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy, \
         patch.object(game_gui, "redo") as mock_redo, \
         patch.object(game_gui, "refresh_display") as mock_refresh_display:
        
        game_gui.on_redo_clicked(None)
        
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()
        mock_redo.assert_called_once()
        mock_refresh_display.assert_called_once()
        
def test_on_about_clicked(game_gui):
    """Test si le clic sur le bouton 'About' affiche la boîte de dialogue avec le texte attendu"""
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.OK) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy:
        
        game_gui.on_about_clicked(None)
        
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()
