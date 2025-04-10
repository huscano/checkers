"""A test case to check the chechers module"""

import pytest
import sys
import os
import subprocess  # To run the program
import logging
from checkers.src import __version__

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)  # Add the parent directory to the path
from src.Config import Config
from checkers.Main import create_game, setup_config, ai_option  # type: ignore
from argparse import Namespace


@pytest.fixture(autouse=True)
def reset_config():
    Config.set_verbose(False)
    Config.set_debug(False)


def test_duplicate_option():
    result = subprocess.run(["python", "Main.py", "-v", "-v"], capture_output=True)
    assert "Error: Argument --verbose is duplicated." in result.stderr.decode()
    assert result.returncode == 1
    result = subprocess.run(["python", "Main.py", "-d", "--debug"], capture_output=True)
    assert "Error: Argument --debug is duplicated." in result.stderr.decode()
    assert result.returncode == 1


def test_option_file():
    result = subprocess.run(
        ["python", "Main.py", "Filename", "-v", "-d"], capture_output=True
    )
    assert (
        "Error: The filename must not be accompanied by any other arguments."
        in result.stderr.decode()
    )
    assert result.returncode == 1
    result = subprocess.run(["python", "Main.py", "Filename"], capture_output=True)
    assert result.returncode == 1
    result = subprocess.run(
        ["python", "Main.py", "-s", "10", "-c", "Filename"], capture_output=True
    )
    assert (
        "Error: The contest mode must not be accompanied by any other arguments."
        in result.stderr.decode()
    )
    assert result.returncode == 1
    result = subprocess.run(
        ["python", "Main.py", "-c", "Filename"], capture_output=True
    )
    assert result.returncode == 1


def test_help():
    result = subprocess.run(["python", "Main.py", "-h"], capture_output=True)
    assert "Usage : checkers [OPTIONS] [FILENAME]" in result.stdout.decode()
    assert result.returncode == 0
    result = subprocess.run(["python", "Main.py", "--help"], capture_output=True)
    assert "Usage : checkers [OPTIONS] [FILENAME]" in result.stdout.decode()
    assert result.returncode == 0
    result = subprocess.run(["python", "Main.py"], capture_output=True)
    assert "Usage : checkers [OPTIONS] [FILENAME]" not in result.stdout.decode()


def test_version():
    result = subprocess.run(["python", "Main.py", "-V"], capture_output=True)
    assert __version__ in result.stdout.decode()
    assert result.returncode == 0
    result = subprocess.run(["python", "Main.py", "--version"], capture_output=True)
    assert __version__ in result.stdout.decode()
    assert result.returncode == 0
    result = subprocess.run(["python", "Main.py"], capture_output=True)
    assert __version__ not in result.stdout.decode()


def test_no_verbose_and_debug():
    args = Namespace(verbose=False, debug=False)
    setup_config(args)
    assert Config.logger.level == logging.WARNING


def test_verbose():
    args = Namespace(verbose=True, debug=False)
    setup_config(args)
    assert Config.logger.level == logging.INFO


def test_debug():
    args = Namespace(verbose=False, debug=True)
    setup_config(args)
    assert Config.logger.level == logging.DEBUG


def test_verbose_and_debug():
    args = Namespace(verbose=True, debug=True)
    setup_config(args)
    assert Config.logger.level == logging.DEBUG


def test_create_default_game():
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai=None,
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    assert game.Board.size == 8
    assert game.blitz == False
    assert game.ai_mode == False


def test_create_game_size_option():
    args = Namespace(
        size=10,
        blitz=False,
        time=None,
        contest=None,
        ai=None,
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    assert game.Board.size == 10
    args = Namespace(
        size=12,
        blitz=False,
        time=None,
        contest=None,
        ai=None,
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    assert game.Board.size == 12


def test_create_game_blitz_option():
    args = Namespace(
        size=None,
        blitz=True,
        time=None,
        contest=None,
        ai=None,
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    assert game.blitz == True
    assert game.Player1.timer == game.Player2.timer == 30


def test_create_game_blitz_with_time_option():
    args = Namespace(
        size=None,
        blitz=True,
        time=10,
        contest=None,
        ai=None,
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    assert game.blitz == True
    assert game.Player1.timer == game.Player2.timer == 10


def test_create_game_without_blitz_with_time_option(capsys):
    args = Namespace(
        size=None,
        blitz=False,
        time=10,
        contest=None,
        ai=None,
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)

    captured = capsys.readouterr()  # Capture the output
    assert "Error: -t/--time can only be used with -b/--blitz" in captured.err
    assert game.blitz == False
    assert game.Player1.timer == game.Player2.timer == None


def test_create_game_ai_option():
    # AI is set to white color
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai="W",
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    assert game.ai_mode == True
    assert type(game.Player1).__name__ == "AIPlayer" and game.Player1.color == "white"
    assert type(game.Player2).__name__ == "Player" and game.Player2.color == "black"

    # AI is set to black color
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai="B",
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    assert game.ai_mode == True
    assert type(game.Player2).__name__ == "AIPlayer" and game.Player2.color == "black"
    assert type(game.Player1).__name__ == "Player" and game.Player1.color == "white"

    # AI is set to the 2 colors
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai="A",
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    assert game.ai_mode == True
    assert type(game.Player1).__name__ == "AIPlayer" and game.Player1.color == "white"
    assert type(game.Player2).__name__ == "AIPlayer" and game.Player2.color == "black"


def test_create_game_ai_option_error(capsys):
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai="C",
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    with pytest.raises(SystemExit) as excinfo:
        game = create_game(args)
    assert excinfo.value.code == 1
    captured = capsys.readouterr()  # Capture the output
    assert "Error: AI color must be W, B or A" in captured.err


def test_combine_options():
    args = Namespace(
        size=10,
        blitz=True,
        time=10,
        contest=None,
        ai="W",
        filename=None,
        verbose=True,
        debug=True,
        gui=False,
    )
    game = create_game(args)
    assert game.Board.size == 10
    assert game.blitz == True
    assert game.Player1.timer == game.Player2.timer == 10
    assert game.ai_mode == True
    assert type(game.Player1).__name__ == "AIPlayer" and game.Player1.color == "white"
    assert type(game.Player2).__name__ == "Player" and game.Player2.color == "black"


def test_create_game_from_file():
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai=None,
        filename="tests/Tests_save/valid_save/default_game.txt",
        verbose=False,
        debug=False,
    )
    game = create_game(args)
    assert game is not None
    assert game.Board.size == 8
    assert game.blitz == False
    assert game.ai_mode == False
    assert game.Player1.color == "white"
    assert game.Player2.color == "black"
    assert game.current_player.color == "white"
    assert game.Player1.timer == game.Player2.timer == None


def test_create_game_from_nonexistent_file():
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai=None,
        filename="tests/Tests_save/valid_save/nonexistent_file.txt",
        verbose=False,
        debug=False,
    )
    game = create_game(args)
    assert game is None


def test_create_contest_game():
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest="tests/Tests_save/valid_save/default_game.txt",
        ai=None,
        filename=None,
        verbose=False,
        debug=False,
    )
    game = create_game(args)
    assert game is not None
    assert game.contest == True


def test_create_contest_game_from_nonexistent_file():
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest="tests/Tests_save/valid_save/nonexistent_file.txt",
        ai=None,
        filename=None,
        verbose=False,
        debug=False,
    )
    game = create_game(args)
    assert game is None


def test_create_game_from_bad_file():
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai=None,
        filename="tests/Tests_save/invalid_save/ai.txt",
        verbose=False,
        debug=False,
    )
    game = create_game(args)
    assert game is None


def test_create_contest_game_from_bad_file():
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest="tests/Tests_save/invalid_save/ai.txt",
        ai=None,
        filename=None,
        verbose=False,
        debug=False,
    )
    game = create_game(args)
    assert game is None


def test_load_config_and_create_game(tmp_path):
    config_file = tmp_path / ".checkersrc"
    config_content = """size = 10
blitz = True
time = 20
ai_color = W
ai-mode = minimax
ai-depth = 3
ai-heuristic = default
ai-time = 5
ai-level = medium"""

    config_file.write_text(config_content)

    # Load the configuration from the test file
    Config.load_config(str(config_file))

    # Validate expected values (according to the fike .checkersrc)
    assert Config.size == 10
    assert Config.blitz is True
    assert Config.time == 20
    assert Config.ai_color == "W"
    assert Config.ai_mode == "minimax"
    assert Config.ai_depth == 3
    assert Config.ai_heuristic == "default"
    assert Config.ai_time == 5
    assert Config.ai_level == "medium"
    # Create a game instance based on the loaded configuration

    args = Namespace(
        size=Config.size,
        blitz=Config.blitz,
        time=Config.time,
        contest=Config.contest,
        ai=Config.ai_color,
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)

    # Check if the game parameters match the configuration
    assert game.Board.size == 10
    assert game.blitz is True
    assert game.Player1.timer == game.Player2.timer == 20
    assert game.ai_mode is True
    assert game.Player1.color == "white"
    assert game.Player2.color == "black"


def test_load_invalid_config(tmp_path):
    # Create a malformed configuration file
    config_file = tmp_path / ".checkersrc"
    config_content = """size = ten  
blitz = maybe  
time = -5  
ai_color = X 
ai-mode = unknown 
ai-depth = three  
ai-heuristic =  default
ai-time = 5.5  
ai-level = extreme
"""
    config_file.write_text(config_content)

    # Verify that loading the malformed configuration raises an error
    with pytest.raises(ValueError):
        Config.load_config(str(config_file))


def test_ai_option():
    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai="W",
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    args_ai = Namespace(
        ai="W", ai_mode=None, ai_depth=3, ai_heuristic="simple", ai_time=5
    )
    ai_option(args_ai, game)
    assert game.Player1.mode == game.Player1.get_best_move
    assert game.Player1.depth == 3
    assert game.Player1.heuristic == game.Player1.evaluate_board_simple
    assert game.Player1.time == 5

    args = Namespace(
        size=None,
        blitz=False,
        time=None,
        contest=None,
        ai="B",
        filename=None,
        verbose=False,
        debug=False,
        gui=False,
    )
    game = create_game(args)
    args_ai = Namespace(
        ai="B", ai_mode="ab", ai_depth=3, ai_heuristic="advanced", ai_time=5
    )
    ai_option(args_ai, game)
    assert game.Player2.mode == game.Player2.get_best_move_with_alphabeta
    assert game.Player2.depth == 3
    assert game.Player2.heuristic == game.Player2.evaluate_board_advanced
    assert game.Player2.time == 5
