"""A test case to check the myproject.hello module"""

import pytest
from checkers.hello import hello

def test_hello(capfd):
    """Test the hello function"""
    hello()
    out, err = capfd.readouterr()
    assert out == "Hello World!\n"
    assert err == ""
