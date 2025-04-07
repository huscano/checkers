import pytest
from unittest.mock import mock_open, patch
from checkers.src.Game import Game
from checkers.src.File import File
from checkers.tests.test_board import board
from checkers.tests.test_game import game


def test_save_default_game():
    game = Game(8, False, None, False, None)
    mock_file = mock_open()
    with patch("builtins.open", mock_file):
        game.save_game("test", False)
    mock_file.assert_called_once_with("saves/test.txt", "w", encoding="utf-8")
    handle = mock_file()
    handle.write.assert_called()
    written_data = "".join(call.args[0] for call in handle.write.call_args_list)
    assert "# Save File\n" in written_data
    assert "white # Current player" in written_data
    assert "Board :" in written_data
    board = game.Board.generate_board_display()
    for row in board:
        assert " ".join(row) in written_data, f"Row {row} not found in written data"
    assert "# End of Board\n" in written_data


@pytest.mark.parametrize("size", [8, 10, 12])
def test_save_game_with_size(size):
    game = Game(size, False, None, False, None)
    mock_file = mock_open()
    with patch("builtins.open", mock_file):
        game.save_game("test", False)
    mock_file.assert_called_once_with("saves/test.txt", "w", encoding="utf-8")
    handle = mock_file()
    handle.write.assert_called()
    written_data = "".join(call.args[0] for call in handle.write.call_args_list)
    # Check that the board has the correct number of lines
    board_lines = written_data.splitlines()
    board_start_index = (
        board_lines.index("Board :") + 1
    )  # Index of the first line after "Board :"
    board_end_index = board_lines.index(
        "# End of Board"
    )  # Index of the line "# End of Board"
    board_from_file = board_lines[board_start_index:board_end_index]
    assert (
        len(board_from_file) == size
    ), f"Expected {size} lines for the board, but got {len(board_from_file)}"


def test_save_blitz_game():
    game = Game(8, True, 60, False, None)
    mock_file = mock_open()
    with patch("builtins.open", mock_file):
        game.save_game("test", False)
    mock_file.assert_called_once_with("saves/test.txt", "w", encoding="utf-8")
    handle = mock_file()
    handle.write.assert_called()
    written_data = "".join(call.args[0] for call in handle.write.call_args_list)
    assert "# Save File\n" in written_data
    assert "white # Current player" in written_data
    assert "# Blitz mode\n" in written_data
    assert "60 # Timer of Player1\n" in written_data
    assert "60 # Timer of Player2\n" in written_data
    assert "Board :" in written_data
    board = game.Board.generate_board_display()
    for row in board:
        assert " ".join(row) in written_data, f"Row {row} not found in written data"
    assert "# End of Board\n" in written_data


@pytest.mark.parametrize("ai_mode, ai_color", [(True, "W"), (True, "B"), (True, "A")])
def test_save_ai_game(ai_mode, ai_color):
    game = Game(8, False, None, ai_mode, ai_color)
    mock_file = mock_open()
    with patch("builtins.open", mock_file):
        game.save_game("test", False)
    mock_file.assert_called_once_with("saves/test.txt", "w", encoding="utf-8")
    handle = mock_file()
    handle.write.assert_called()
    written_data = "".join(call.args[0] for call in handle.write.call_args_list)
    assert "# Save File\n" in written_data
    assert "white # Current player" in written_data
    assert "# AI mode\n" in written_data
    assert f"{ai_color} # AI color\n" in written_data
    assert "Board :" in written_data
    board = game.Board.generate_board_display()
    for row in board:
        assert " ".join(row) in written_data, f"Row {row} not found in written data"
    assert "# End of Board\n" in written_data


def test_load_default_game():
    game = Game.load_game("tests/Tests_save/valid_save/default_game.txt", Game)
    assert game is not None
    assert game.Board.size == 8
    assert game.blitz == False
    assert game.ai_mode == False
    assert game.current_player.color == "white"
    assert game.Player1.timer == game.Player2.timer == None
    board = game.Board.generate_board_display()
    default_game = Game(8, False, None, False, None)
    default_board = default_game.Board.generate_board_display()
    assert board == default_board


def test_load_blitz_game():
    game = Game.load_game("tests/Tests_save/valid_save/blitz_game.txt", Game)
    assert game is not None
    assert game.Board.size == 8
    assert game.blitz == True
    assert game.Player1.timer == 29
    assert game.Player2.timer == 17
    assert game.current_player.color == "black"


@pytest.mark.parametrize("ai_color", ["W", "B", "A"])
def test_load_ai_game(ai_color):
    game = Game.load_game(f"tests/Tests_save/valid_save/ai_{ai_color}_game.txt", Game)
    assert game is not None
    assert game.Board.size == 8
    assert game.ai_mode == True
    assert game.current_player.color == "black"

    if ai_color == "W":
        assert game.Player1.__class__.__name__ == "AIPlayer"
        assert game.Player2.__class__.__name__ == "Player"
    elif ai_color == "B":
        assert game.Player1.__class__.__name__ == "Player"
        assert game.Player2.__class__.__name__ == "AIPlayer"
    else:
        assert game.Player1.__class__.__name__ == "AIPlayer"
        assert game.Player2.__class__.__name__ == "AIPlayer"
    assert game.Player1.timer == game.Player2.timer == None
    board = game.Board.generate_board_display()
    default_game = Game(8, False, None, True, ai_color)
    default_board = default_game.Board.generate_board_display()
    assert board == default_board


def test_load_invalid_file(capsys):
    game = Game.load_game("tests/Tests_save/invalid_save/currentplayer.txt", Game)
    assert game is None
    captured = capsys.readouterr()
    assert "Error: Invalid current player color in line 2." in captured.err

    game = Game.load_game("tests/Tests_save/invalid_save/short_save.txt", Game)
    assert game is None
    captured = capsys.readouterr()
    assert "Error: File is too short." in captured.err

    game = Game.load_game("tests/Tests_save/invalid_save/not_savefile.txt", Game)
    assert game is None
    captured = capsys.readouterr()
    assert "Error: Save File must start with '# Save File'." in captured.err

    game = Game.load_game("tests/Tests_save/invalid_save/negative_timer.txt", Game)
    assert game is None
    captured = capsys.readouterr()
    index = 3
    assert (
        f"Error: Timers must be greater than 0 at lines {index+1} and {index+2}."
        in captured.err
    )

    game = Game.load_game("tests/Tests_save/invalid_save/notInt_timer.txt", Game)
    assert game is None
    captured = capsys.readouterr()
    index = 3
    assert (
        f"Error: Timers must be integers or float at lines {index+1} and {index+2}."
        in captured.err
    )

    game = Game.load_game("tests/Tests_save/invalid_save/ai.txt", Game)
    assert game is None
    captured = capsys.readouterr()
    index = 4
    assert f"Error: Invalid AI color at line {index}." in captured.err

    game = Game.load_game("tests/Tests_save/invalid_save/invalid_section.txt", Game)
    assert game is None
    captured = capsys.readouterr()
    index = 5
    assert f"Error: Unexpected section/line at line {index}." in captured.err


def test_load_invalid_board(capsys):
    game = Game.load_game("tests/Tests_save/invalid_save/invalid_board_char.txt", Game)
    assert game is None
    captured = capsys.readouterr()
    board_start = 4
    board_end = 11
    assert (
        f"Error: Invalid character in board at lines {board_start} - {board_end}."
        in captured.err
    )

    game = Game.load_game("tests/Tests_save/invalid_save/board_size.txt", Game)
    assert game is None
    captured = capsys.readouterr()
    board_start = 4
    board_end = 12
    assert (
        f"Error: Invalid board size 9 x 9 at lines {board_start} - {board_end}."
        in captured.err
    )
    game = Game.load_game(
        "tests/Tests_save/invalid_save/inconsistent_board_row.txt", Game
    )
    assert game is None
    captured = capsys.readouterr()
    board_start = 4
    board_end = 11
    assert (
        f"Error: Inconsistent board row sizes at lines {board_start} - {board_end}."
        in captured.err
    )


def test_write_save_history():
    historical_data = ["1. W 12-16 B 23-19", "2. W 16-20 B 19-24"]
    game_data = {"historical": historical_data}
    mock_file = mock_open()
    with patch("builtins.open", mock_file):
        File.write_save_history("test_history", game_data)
    mock_file.assert_called_once_with("test_history", "w", encoding="utf-8")
    handle = mock_file()
    handle.write.assert_called()
    written_data = "".join(call.args[0] for call in handle.write.call_args_list)
    assert "# Save File History\n" in written_data
    assert "# Historical\n" in written_data
    for move in historical_data:
        assert move in written_data, f"Move {move} not found in written data"


def test_read_save_history():
    historical_data = [
        "# Save File History",
        "# Historical",
        "1. W 12-16 B 23-19",
        "2. W 16-20 B 19-24",
    ]
    mock_file = mock_open(read_data="\n".join(historical_data))
    with patch("builtins.open", mock_file):
        historical = File.read_save_history("test_history")
    assert (
        historical == historical_data[2:]
    ), f"Expected {historical_data[2:]}, but got {historical}"


def test_valid_history_format():
    valid_history = [
        "# Save File History",
        "# Historical",
        "1. W 12-16 B 23-19",
        "2. W 16-20 B 19-24",
    ]
    invalid_history_short = ["# Save File History", "# Historical"]
    invalid_history_header = ["# Save File", "# Historical", "1. W 12-16 B 23-19"]
    invalid_history_data = ["# Save File History", "# Historical", "1. W 12-16"]

    assert File.valid_history_format(valid_history) == True
    assert File.valid_history_format(invalid_history_short) == False
    assert File.valid_history_format(invalid_history_header) == False
    assert File.valid_history_format(invalid_history_data) == False
