from checkers.src.Game import Game

import pytest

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