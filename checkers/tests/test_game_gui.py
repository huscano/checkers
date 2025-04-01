from checkers.src.GameGUI import GameGUI
from checkers.src.AIPlayer import AIPlayer
import pytest
from unittest.mock import patch
from gi.repository import Gtk, Gdk

@pytest.fixture
def game_gui():
    with patch.object(Gtk, "main"):
        return GameGUI(size=8, blitz_mode=False, timer=0, ai_mode=False, ai_color=None)

def test_game_gui_creation(game_gui):
    assert isinstance(game_gui, Gtk.Window)
    assert game_gui.get_title() == "Checkers Game"

def test_game_gui_has_grid(game_gui):
    assert game_gui.grid is not None
    assert isinstance(game_gui.grid, Gtk.Grid)

def test_game_gui_display_grid(game_gui):
    children = game_gui.grid.get_children()
    assert len(children) == 64  # 8x8
    for widget in children:
        assert isinstance(widget, Gtk.EventBox)

def test_refresh_display(game_gui):
    with patch.object(game_gui.board_display, "refresh_display") as mock_refresh, \
         patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.OK) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy:

        game_gui.handle_error("Erreur")

        mock_refresh.assert_called_once()
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()


def test_on_cell_clicked(game_gui):
    """Test la logique de sélection et de mouvement des pièces"""
    first_cell = game_gui.grid.get_child_at(5, 6)
    second_cell = game_gui.grid.get_child_at(4, 7)

    with patch.object(game_gui.board_display, "does_belong_to_current_player", side_effect=[True, False]), \
         patch.object(game_gui.board_display, "refresh_display") as mock_refresh_display, \
         patch.object(game_gui, "player_move", return_value=True) as mock_player_move:

        game_gui.board_display.on_cell_clicked(first_cell, None)  # sélection de la pièce
        assert game_gui.current_piece == first_cell

        game_gui.board_display.on_cell_clicked(second_cell, None)  # tentative de déplacement

        mock_player_move.assert_called_once()
        mock_refresh_display.assert_called_once()


def test_grid_numerotation_to_bit(game_gui):
    assert game_gui.board_display.grid_numerotation_to_bit(0, 0) == 63
    assert game_gui.board_display.grid_numerotation_to_bit(7, 7) == 0
    assert game_gui.board_display.grid_numerotation_to_bit(4, 0) == 31

def test_bit_to_grid_numerotation(game_gui):
    assert game_gui.board_display.bit_to_grid_numerotation(63) == (0, 0)
    assert game_gui.board_display.bit_to_grid_numerotation(0) == (7, 7)
    assert game_gui.board_display.bit_to_grid_numerotation(31) == (4, 0)

def test_handle_history(game_gui):
    game_gui.historical = ["Move 1", "Move 2"]
    game_gui.handle_history()
    assert "Move 1" in game_gui.label_history.get_text()
    assert "Move 2" in game_gui.label_history.get_text()

def test_handle_error(game_gui):
    """Test l'affichage des erreurs"""
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.OK) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy, \
         patch.object(game_gui.board_display, "refresh_display") as mock_refresh_display:

        game_gui.handle_error("Erreur")

        mock_run.assert_called_once()
        mock_destroy.assert_called_once()
        mock_refresh_display.assert_called_once()

def test_display_error_popup(game_gui):
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.OK) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy:
        game_gui.board_display.display_error_popup("Test Error")
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()

def test_handle_end_game(game_gui):
    game_gui.handle_end_game("White wins!")
    assert "White wins!" in game_gui.label_end_game.get_text()

@pytest.fixture
def game_gui_blitz():
    with patch.object(Gtk, "main"):
        return GameGUI(size=8, blitz_mode=True, timer=60, ai_mode=False, ai_color=None)

@patch("gi.repository.GLib.timeout_add")
def test_blitz_mode(mock_timeout_add, game_gui_blitz):
    assert game_gui_blitz.blitz
    assert game_gui_blitz.label_blitz_white.get_label() == "White time : "
    assert game_gui_blitz.label_blitz_black.get_label() == "Black time : "
    assert game_gui_blitz.chronoImgWhite in game_gui_blitz.blitzHboxWhite.get_children()
    assert game_gui_blitz.label_blitz_white in game_gui_blitz.blitzHboxWhite.get_children()
    assert game_gui_blitz.chronoImgBlack in game_gui_blitz.blitzHboxBlack.get_children()
    assert game_gui_blitz.label_blitz_black in game_gui_blitz.blitzHboxBlack.get_children()
    assert game_gui_blitz.blitzHboxWhite in game_gui_blitz.blitzVbox.get_children()
    assert game_gui_blitz.blitzHboxBlack in game_gui_blitz.blitzVbox.get_children()
    assert game_gui_blitz.blitzVbox in game_gui_blitz.dataVBox.get_children()

def test_update_timer(game_gui_blitz):
    class MockPlayer:
        def __init__(self, color, timer):
            self.color = color
            self.timer = timer

    game_gui_blitz.current_player = MockPlayer("white", 2)
    game_gui_blitz.update_timer()
    assert game_gui_blitz.label_blitz_white.get_text() == "White time : 2 : 0"

    game_gui_blitz.current_player = MockPlayer("black", 1.5)
    game_gui_blitz.update_timer()
    assert game_gui_blitz.label_blitz_black.get_text() == "Black time : 1 : 30"

def test_on_draw_clicked(game_gui):
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.YES) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy, \
         patch.object(game_gui, "handle_end_game") as mock_handle_end_game:
        game_gui.on_draw_clicked(None)
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()
        mock_handle_end_game.assert_called_once_with("Draw")

def test_on_undo_clicked(game_gui):
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.YES) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy, \
         patch.object(game_gui, "undo") as mock_undo, \
         patch.object(game_gui.board_display, "refresh_display") as mock_refresh:
        game_gui.on_undo_clicked(None)
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()
        mock_undo.assert_called_once()
        mock_refresh.assert_called_once()

def test_on_redo_clicked(game_gui):
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.YES) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy, \
         patch.object(game_gui, "redo") as mock_redo, \
         patch.object(game_gui.board_display, "refresh_display") as mock_refresh:
        game_gui.on_redo_clicked(None)
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()
        mock_redo.assert_called_once()
        mock_refresh.assert_called_once()

def test_on_about_clicked(game_gui):
    with patch.object(Gtk.MessageDialog, "run", return_value=Gtk.ResponseType.OK) as mock_run, \
         patch.object(Gtk.MessageDialog, "destroy") as mock_destroy:
        game_gui.on_about_clicked(None)
        mock_run.assert_called_once()
        mock_destroy.assert_called_once()

def test_does_belong_to_current_player(game_gui):
    with patch.object(game_gui.Board, "white_pawns", return_value=1 << 63), \
         patch.object(game_gui.Board, "white_queens", return_value=0):
        assert game_gui.board_display.does_belong_to_current_player(0, 0) is True

def test_display_hint(game_gui):
    with patch("checkers.src.AIPlayer.get_best_move", return_value=(63, 56)) as mock_get_best_move, \
         patch.object(game_gui.board_display, "bit_to_grid_numerotation", side_effect=[(0, 0), (1, 0)]), \
         patch.object(game_gui.grid, "get_child_at") as mock_get_child_at, \
         patch.object(game_gui.board_display, "highlight_cell") as mock_highlight_cell:

        first_cell = game_gui.grid.get_child_at(0, 0)
        second_cell = game_gui.grid.get_child_at(1, 0)

        mock_get_child_at.side_effect = [first_cell, second_cell]

        game_gui.display_hint()

        mock_get_best_move.assert_called_once()

        mock_get_child_at.assert_any_call(0, 0)
        mock_get_child_at.assert_any_call(1, 0)

        mock_highlight_cell.assert_any_call(0, 0, "hint-cell")
        mock_highlight_cell.assert_any_call(1, 0, "hint-cell")


def test_get_widget_position(game_gui):
    mock_widget = Gtk.EventBox()
    with patch.object(game_gui.grid, "get_child_at", return_value=mock_widget):
        assert game_gui.board_display.get_widget_position(mock_widget) is not None
