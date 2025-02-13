"""A test case to check the chechers module"""

import pytest
import subprocess # To run the program
from checkers.src import __version__

def test_option_order():
    result = subprocess.run(["python", "Main.py", "Filename", "-v", "-d"], capture_output=True)
    assert "Error: The filename must be the last argument." in result.stderr.decode()
    assert result.returncode == 1
    result = subprocess.run(["python", "Main.py", "-v", "Filename", "-d"], capture_output=True)
    assert "Error: The filename must be the last argument." in result.stderr.decode()
    assert result.returncode == 1
    result = subprocess.run(["python", "Main.py", "-v", "-d", "Filename"], capture_output=True)
    assert "Verbose mode activated" in result.stdout.decode()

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