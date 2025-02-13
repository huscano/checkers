from checkers.src.Game import Game, AIPlayer, Player

import pytest
import io
import sys

@pytest.fixture
def game():
    return Game(8, False, None, False, None)

def test_initialize_game(game): 
    assert game.game_state["historical"] == [] 

    for key, value in game.game_state.items(): 
        if key != "historical":
            assert value is None 

def test_add_game_state(game):
    game.add_game_state(cur_player=1,
                        bitboard_white_pawn="0xAA55AA0000000000",
                        bitboard_black_pawn="0x00000000000000AA55AA",
                        bitboard_white_queen="0x0000000000000000",
                        bitboard_black_queen="0x0000000000000000",
                        historical =[])
    
    assert game.game_state["current_player"] == 1
    assert game.game_state["time_J1"] == None
    assert game.game_state["time_J2"] == None
    assert game.game_state["bitboard_white_pawn"] == "0xAA55AA0000000000"
    assert game.game_state["bitboard_black_pawn"] == "0x00000000000000AA55AA"
    assert game.game_state["bitboard_white_queen"] == "0x0000000000000000"
    assert game.game_state["bitboard_black_queen"] == "0x0000000000000000"
    assert game.game_state["historical"] == []

@pytest.fixture
def game_ai_white():
    return Game(8, False, None, True, "W")

@pytest.fixture
def game_ai_black():
    return Game(8, False, None, True, "B")

@pytest.fixture
def game_ai_any():
    return Game(8, False, None, True, "A")

@pytest.fixture
def game_blitz():
    return Game(8, True, 5, False, None)

def test_initialize_ai_player_white(game_ai_white):
    assert isinstance(game_ai_white.Player1, AIPlayer)
    assert isinstance(game_ai_white.Player2, Player)
    assert game_ai_white.Player1.color == "white"
    assert game_ai_white.Player2.color == "black"

def test_initialize_ai_player_black(game_ai_black):
    assert isinstance(game_ai_black.Player1, Player)
    assert isinstance(game_ai_black.Player2, AIPlayer)
    assert game_ai_black.Player1.color == "white"
    assert game_ai_black.Player2.color == "black"

def test_initialize_ai_player_any(game_ai_any):
    assert isinstance(game_ai_any.Player1, Player)
    assert isinstance(game_ai_any.Player2, AIPlayer)
    assert game_ai_any.Player1.color == "white"
    assert game_ai_any.Player2.color == "black"

def test_print_game_state(game_blitz):
    game_blitz.print_game_state()
    assert True
