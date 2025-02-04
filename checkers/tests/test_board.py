from checkers.src import Board
import pytest


def test_white_pawns():
    """Test if white pawns are correctly initialized"""
    board = Bitboard()
    assert board.white_pawns == 0xAA55AA0000000000, "White pawns bitboard is incorrect"

def test_black_pawns():
    """Test if black pawns are correctly initialized"""
    board = Bitboard()
    assert board.black_pawns == 0x00000000000000AA55AA, "Black pawns bitboard is incorrect"