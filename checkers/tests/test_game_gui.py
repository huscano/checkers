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

def test_button_clicks(game_gui):
    """Test button click handlers"""
    with patch.object(game_gui, 'undo') as mock_undo, \
         patch.object(Gtk.MessageDialog, 'run', return_value=Gtk.ResponseType.YES):
        game_gui.on_undo_clicked(None)
        mock_undo.assert_called_once()
    
    with patch.object(game_gui, 'redo') as mock_redo, \
         patch.object(Gtk.MessageDialog, 'run', return_value=Gtk.ResponseType.YES):
        game_gui.on_redo_clicked(None)
        mock_redo.assert_called_once()

def test_on_cell_clicked(game_gui):
    """Test la logique de sélection et de mouvement des pièces"""
    first_cell = game_gui.grid.get_child_at(5, 6)  # Choisir une cellule au hasard
    second_cell = game_gui.grid.get_child_at(4, 7)  # Une autre cellule

    with patch.object(game_gui, "player_move", return_value=True) as mock_player_move, \
         patch.object(game_gui, "refresh_display") as mock_refresh_display, \
         patch.object(game_gui, "clear_data") as mock_clear_data:

        game_gui.on_cell_clicked(first_cell, None)  # Premier clic
        assert game_gui.current_piece == first_cell
        assert game_gui.move_data["from_row"] == 6
        assert game_gui.move_data["from_col"] == 5

        game_gui.on_cell_clicked(second_cell, None)  # Deuxième clic
        mock_player_move.assert_called_once_with(
            game_gui.grid_numerotation_to_bit(6, 5),
            game_gui.grid_numerotation_to_bit(7, 4)
        )
        mock_refresh_display.assert_called_once()
        mock_clear_data.assert_called_once()
        assert game_gui.current_piece is None  # Vérifier que la sélection est réinitialisée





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



