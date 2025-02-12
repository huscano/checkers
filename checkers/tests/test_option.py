"""A test case to check the chechers module"""

from unittest import result
import pytest
import sys
import os
import subprocess # To run the program
from checkers.src import __version__
from checkers.src.AIPlayer import AIPlayer
from checkers.src.Player import Player

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from checkers.Main import create_game # type: ignore
from argparse import Namespace

def test_option_order():
    result = subprocess.run(["python", "Main.py", "Filename", "-v", "-d"], capture_output=True)
    assert "Error: The filename must be the last argument." in result.stderr.decode()
    assert result.returncode == 1
    result = subprocess.run(["python", "Main.py", "-v", "Filename", "-d"], capture_output=True)
    assert "Error: The filename must be the last argument." in result.stderr.decode()
    assert result.returncode == 1
    result = subprocess.run(["python", "Main.py", "-s 10", "-d", "Filename"], capture_output=True)
    assert "Debug mode activated" in result.stdout.decode()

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

def test_verbose():
    result = subprocess.run(["python", "Main.py", "-v"], capture_output=True)
    assert "Verbose mode activated" in result.stdout.decode()
    result = subprocess.run(["python", "Main.py", "--verbose"], capture_output=True)
    assert "Verbose mode activated" in result.stdout.decode()
    result = subprocess.run(["python", "Main.py"], capture_output=True)
    assert "Verbose mode activated" not in result.stdout.decode()

def test_debug():
    result = subprocess.run(["python", "Main.py", "-d"], capture_output=True)
    assert "Debug mode activated" in result.stdout.decode()
    result = subprocess.run(["python", "Main.py", "--debug"], capture_output=True)
    assert "Debug mode activated" in result.stdout.decode()
    result = subprocess.run(["python", "Main.py"], capture_output=True)
    assert "Debug mode activated" not in result.stdout.decode()

def test_create_default_game():
    args = Namespace(size=None, blitz=False, time=None, contest=None, ai=None, filename=None, verbose=False, debug=False)
    game = create_game(args)
    assert game.Board.size == 8
    assert game.blitz == False
    assert game.ai_mode == False

def test_create_game_size_option():
    args = Namespace(size=10, blitz=False, time=None, contest=None, ai=None, filename=None, verbose=False, debug=False)
    game = create_game(args)
    assert game.Board.size == 10
    args = Namespace(size=12, blitz=False, time=None, contest=None, ai=None, filename=None, verbose=False, debug=False)
    game = create_game(args)
    assert game.Board.size == 12
    
def test_create_game_blitz_option():
    args = Namespace(size=None, blitz=True, time=None, contest=None, ai=None, filename=None, verbose=False, debug=False)
    game = create_game(args)
    assert game.blitz == True
    assert game.Player1.timer == game.Player2.timer == 30
    
def test_create_game_blitz_with_time_option():
    args = Namespace(size=None, blitz=True, time=10, contest=None, ai=None, filename=None, verbose=False, debug=False)
    game = create_game(args)
    assert game.blitz == True
    assert game.Player1.timer == game.Player2.timer == 10

def test_create_game_without_blitz_with_time_option(capsys):
    args = Namespace(size=None, blitz=False, time=10, contest=None, ai=None, filename=None, verbose=False, debug=False)
    game = create_game(args)

    captured = capsys.readouterr()  # Capture the output
    assert "Error: -t/--time can only be used with -b/--blitz" in captured.err
    assert game.blitz == False
    assert game.Player1.timer == game.Player2.timer == None

def test_create_game_ai_option():
    # AI is set to white color
    args = Namespace(size=None, blitz=False, time=None, contest=None, ai="W", filename=None, verbose=False, debug=False)
    game = create_game(args)
    assert game.ai_mode == True
    assert type(game.Player1).__name__ == "AIPlayer" and game.Player1.color == "white"
    assert type(game.Player2).__name__ == "Player" and game.Player2.color == "black"


    # AI is set to black color
    args = Namespace(size=None, blitz=False, time=None, contest=None, ai="B", filename=None, verbose=False, debug=False)
    game = create_game(args)
    assert game.ai_mode == True
    assert type(game.Player2).__name__ == "AIPlayer" and game.Player2.color == "black"
    assert type(game.Player1).__name__ == "Player" and game.Player1.color == "white"

    # AI is set to the 2 colors
    args = Namespace(size=None, blitz=False, time=None, contest=None, ai="A", filename=None, verbose=False, debug=False)
    game = create_game(args)
    assert game.ai_mode == True
    assert type(game.Player1).__name__ == "AIPlayer" and game.Player1.color == "white"
    assert type(game.Player2).__name__ == "AIPlayer" and game.Player2.color == "black"

def test_create_game_ai_option_error(capsys):
    args = Namespace(size=None, blitz=False, time=None, contest=None, ai="C", filename=None, verbose=False, debug=False)
    with pytest.raises(SystemExit) as excinfo:
        game = create_game(args)
    assert excinfo.value.code == 1
    captured = capsys.readouterr()  # Capture the output
    assert "Error: AI color must be W, B or A" in captured.err

def test_duplicate_option():
    result = subprocess.run(["python", "Main.py", "-v", "-v"], capture_output=True)
    assert "Error: Argument --verbose is duplicated." in result.stderr.decode()
    assert result.returncode == 1
    result = subprocess.run(["python", "Main.py", "-d", "--debug"], capture_output=True)
    assert "Error: Argument --debug is duplicated." in result.stderr.decode()
    assert result.returncode == 1