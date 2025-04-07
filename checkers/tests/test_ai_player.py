from checkers.src.AIPlayer import AIPlayer
import pytest
from checkers.src.Game import Game


def test_get_best_move():
    game = Game(8, False, False, True, "W")
    aiPlayer: AIPlayer = game.Player1
    best_move = aiPlayer.get_best_move(game)
    assert best_move in [
        [17, 24],
        [17, 26],
        [19, 26],
        [19, 28],
        [21, 28],
        [21, 30],
        [23, 30],
    ]


def test_get_best_move_with_alphabeta():
    game = Game(8, False, False, True, "W")
    aiPlayer: AIPlayer = game.Player1
    best_move = aiPlayer.get_best_move_with_alphabeta(game)
    assert best_move in [
        [17, 24],
        [17, 26],
        [19, 26],
        [19, 28],
        [21, 28],
        [21, 30],
        [23, 30],
    ]


def test_evaluate_board_simple():
    game = Game(8, False, False, True, "A")
    aiPlayer: AIPlayer = game.Player1
    score = aiPlayer.evaluate_board_simple(game)
    assert score == 0
    game.player_move(24, 20)
    aiPlayer = game.Player2
    score = aiPlayer.evaluate_board_simple(game)
    assert score == 0, f"Expected score 0 for default board, but got {score}"


def test_evaluate_board_advanced():
    game = Game(8, False, False, True, "A")
    aiPlayer: AIPlayer = game.Player1
    score = aiPlayer.evaluate_board_advanced(game)
    assert score == 0, f"Expected score 0 for default board, but got {score}"
    game.player_move(24, 20)
    aiPlayer = game.Player2
    score = aiPlayer.evaluate_board_advanced(game)
    assert score == 0, f"Expected score 0 for default board, but got {score}"


def test_print_player_info(capsys):
    aiPlayer = AIPlayer("white", 3)
    aiPlayer.print_player_info()
    captured = capsys.readouterr()
    assert "AI Player white with timer: 3\n" in captured.out
