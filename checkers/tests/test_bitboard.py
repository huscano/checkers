import pytest
from checkers.src.bitboard import Bitboard


@pytest.mark.parametrize(
    "size, expected_mask",
    [
        (8, 0x55AA55AA55AA55AA),
        (10, 0x556AA556AA556AA556AA556AA),
        (12, 0x555AAA555AAA555AAA555AAA555AAA555AAA),
    ],
)
def test_checkers_mask(size, expected_mask):
    mask = Bitboard.checkers_mask(size)
    assert mask == expected_mask, f"Expected mask {expected_mask}, but got {mask}"


@pytest.mark.parametrize("size", [(8), (10), (12)])
def test_pawns_on_black_squares(size):
    mask = Bitboard.checkers_mask(size)
    white_pawns = Bitboard.initialize_pawns(size, "white")
    black_pawns = Bitboard.initialize_pawns(size, "black")

    assert (
        white_pawns & ~mask
    ) == 0, f"Error: White pawns are not on black squares on a {size}x{size} board"
    assert (
        black_pawns & ~mask
    ) == 0, f"Error: Black pawns are not on black squares on a {size}x{size} board"
    assert white_pawns != black_pawns, "Error: White and black pawns overlap"


@pytest.mark.parametrize("size", [(8), (10), (12)])
def test_pawns_good_placement(size):
    white_pawns = Bitboard.initialize_pawns(size, "white")
    black_pawns = Bitboard.initialize_pawns(size, "black")

    for row in range(size):
        for col in range(size):
            if (row + col) % 2 == 1:
                bit_position = row * size + col
                if row < size / 2 - 1:
                    assert (
                        white_pawns & (1 << bit_position) != 0
                    ), f"Error: White pawn missing at position {bit_position}"
                    assert (
                        black_pawns & (1 << bit_position) == 0
                    ), f"Error: Black pawn at position {bit_position} on a {size}x{size} board"
                elif row >= size / 2 + 1:
                    assert (
                        black_pawns & (1 << bit_position) != 0
                    ), f"Error: Black pawn missing at position {bit_position}"
                    assert (
                        white_pawns & (1 << bit_position) == 0
                    ), f"Error: White pawn at position {bit_position} on a {size}x{size} board"


@pytest.fixture
def white_pawns():
    return Bitboard.initialize_pawns(8, "white")


def test_is_empty(white_pawns):
    position_true = 0
    position_false = 1
    assert Bitboard.is_empty(white_pawns, position_true) == True
    assert Bitboard.is_empty(white_pawns, position_false) == False


def test_add_piece(white_pawns):
    position = 0

    assert Bitboard.is_empty(white_pawns, position)
    new_pawns = Bitboard.add_piece(white_pawns, position)
    assert not Bitboard.is_empty(new_pawns, position)


def test_remove_piece(white_pawns):
    position = 0
    new_pawns = Bitboard.add_piece(white_pawns, position)
    assert not Bitboard.is_empty(new_pawns, position)
    new_pawns = Bitboard.remove_piece(new_pawns, position)
    assert Bitboard.is_empty(new_pawns, position)


def test_move_piece(white_pawns):
    from_pos = 1
    to_pos = 0
    assert not Bitboard.is_empty(white_pawns, from_pos) and Bitboard.is_empty(
        white_pawns, to_pos
    )
    new_pawns = Bitboard.move_piece(white_pawns, from_pos, to_pos)
    assert Bitboard.is_empty(new_pawns, from_pos) and not Bitboard.is_empty(
        new_pawns, to_pos
    )


def test_merge_bitboards(white_pawns):
    black_pawns = Bitboard.initialize_pawns(8, "black")
    combined = Bitboard.merge_bitboards(white_pawns, black_pawns)
    assert combined == white_pawns | black_pawns


def test_empty_position(white_pawns):
    assert Bitboard.empty_position(white_pawns, 8) == 0x55AA55AA55000000


def test_empty_neighbors_in_each_direction(white_pawns):
    directions = {
        "NE": [8 - 1],  # 8 = size of the board
        "NW": [8 + 1],
        "SE": [-8 - 1],
        "SW": [-8 + 1],
    }
    black_pawns = Bitboard.initialize_pawns(8, "black")
    black_pawns = Bitboard.move_piece(black_pawns, 62, 26)
    empty_neighbors = Bitboard.empty_neighbors_in_each_direction(
        white_pawns, directions, 8, black_pawns
    )
    assert empty_neighbors["NE"] == 0x51000000
    assert empty_neighbors["NW"] == 0x50000000
    assert empty_neighbors["SE"] == 0x0
    assert empty_neighbors["SW"] == 0x0


def test_ennemy_neighbors(white_pawns):
    black_pawns = Bitboard.initialize_pawns(8, "black")

    directions = {
        "NE": [8 - 1],  # 8 = size of the board
        "NW": [8 + 1],
        "SE": [-8 - 1],
        "SW": [-8 + 1],
    }
    # No ennemy neighbors
    ennemy_neighbors = Bitboard.enemy_neighbors_in_each_direction(
        white_pawns, directions, black_pawns, white_pawns
    )
    for direction, board in ennemy_neighbors.items():
        assert board == 0x0

    # Ennemy neighbors of white pawns
    black_pawns = Bitboard.move_piece(black_pawns, 62, 26)
    ennemy_neighbors = Bitboard.enemy_neighbors_in_each_direction(
        white_pawns, directions, black_pawns, white_pawns
    )
    assert ennemy_neighbors["NE"] == 0x4000000
    assert ennemy_neighbors["NW"] == 0x4000000
    assert ennemy_neighbors["SE"] == 0x0
    assert ennemy_neighbors["SW"] == 0x0

    # Ennemy neighbors of black pawns
    ennemy_neighbors = Bitboard.enemy_neighbors_in_each_direction(
        black_pawns, directions, white_pawns, black_pawns
    )
    assert ennemy_neighbors["NE"] == 0x0
    assert ennemy_neighbors["NW"] == 0x0
    assert ennemy_neighbors["SE"] == 0x20000
    assert ennemy_neighbors["SW"] == 0x80000
