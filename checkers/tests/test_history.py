import pytest
from checkers.src.Game import Game 
from checkers.src.Board import Board 

def test_history_partial():
    game = Game(10,False,None,False,None)

    #First move 'White'
    from_pos = game.Board.manoury_to_bit_position(31)
    to_pos = game.Board.manoury_to_bit_position(26)
    game.player_move(from_pos,to_pos) # white player plays "31-26"
    
    assert game.historical == ["1. W 31-26"]
    
def test_history_illegal_move():
    game = Game(10,False,None,False,None)

    #First move 'White' (Valid move)    
    from_pos = game.Board.manoury_to_bit_position(35)
    to_pos = game.Board.manoury_to_bit_position(30)
    game.player_move(from_pos,to_pos) # white player plays "35-30"
    
    #Illegal move
    from_pos = game.Board.manoury_to_bit_position(11)
    to_pos = game.Board.manoury_to_bit_position(16)
    game.player_move(from_pos,to_pos) # white player plays "11-16"
    
    assert game.historical == ["1. W 35-30"]
    

def test_history_with_moves():
    game = Game(10,False,None,False,None)

    #First move 'White'
    from_pos = game.Board.manoury_to_bit_position(31)
    to_pos = game.Board.manoury_to_bit_position(26)
    game.player_move(from_pos,to_pos) # white player plays "31-26"

    #Second move 'Black'
    from_pos = game.Board.manoury_to_bit_position(16)
    to_pos = game.Board.manoury_to_bit_position(21)
    game.player_move(from_pos,to_pos) # black player plays "16-21"

    #Third move 'White'
    from_pos = game.Board.manoury_to_bit_position(33)
    to_pos = game.Board.manoury_to_bit_position(28)
    game.player_move(from_pos,to_pos) # white player plays "33-28"

    #Third move 'Black'
    from_pos = game.Board.manoury_to_bit_position(19)
    to_pos = game.Board.manoury_to_bit_position(24)
    game.player_move(from_pos,to_pos) # black player plays "19-24"

    assert len(game.historical) == 2
    assert game.historical[0] == "1. W 31-26 B 16-21"
    assert game.historical[1] == "2. W 33-28 B 19-24"
    










    
