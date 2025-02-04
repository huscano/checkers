from checkers.src.Game import Game

import pytest

@pytest.fixture
def game():
    return Game()

def test_initialize_game(game): 
    assert game.game_state["historical"] == [] 

    for key, value in game.game_state.items(): 
        if key != "historical":
            assert value is None 