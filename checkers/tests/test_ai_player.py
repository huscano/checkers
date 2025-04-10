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

def test_evaluate_board_endgame():
    game = Game(8, False, False, True, "W")
    aiPlayer: AIPlayer = game.Player1

    game.Board.black_pawns = 0b00000001
    game.Board.black_queens = 0b00000010
    game.Board.white_pawns = 0b00000100
    game.Board.white_queens = 0b00001000
    game.Board.legal_moves = lambda color: [(17, 24), (19, 26)] if color == "white" else [(24, 17)]
    game.Board.count_isolated_pawns = lambda color: 1 if color == "white" else 2
    game.Board.pawns_near_promotion = lambda color: 1 if color == "white" else 0

    score = aiPlayer.evaluate_board_endgame(game)
    expected_score = (1 * (1 - 1) +  
                      5 * (1 - 1) + 
                      2 * (2 - 1) +   
                      -1 * (1 - 2) +  
                      3 * (1 - 0))  
    assert score == expected_score, f"Expected score {expected_score}, but got {score}"
