import argparse

def parse_args():
    parser = argparse.ArgumentParser(
        prog="checkers",
        description="Checkers game",
        add_help=False,
    )

    # General options
    parser.add_argument("-h", "--help", action="store_true", help="Print the help and exit the program.")
    parser.add_argument("-V", "--version", action="store_true", help="Print the version and exit the program.")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose.")
    parser.add_argument("-d", "--debug", action="store_true", help="Enable debug.")
    
    # Game options
    parser.add_argument("-s", "--size", type=int, choices=[8, 10, 12], help="Board size (8, 10 or 12).")
    parser.add_argument("-b", "--blitz", action="store_true", help="Enable blitz mode.")
    parser.add_argument("-t", "--time", type=int, help="Limit time for blitz mode (in minutes).")
    parser.add_argument("-c", "--contest", type=str, help="Launch Contest mode with filename.")

    # AI options
    parser.add_argument("-a", "--ai", nargs="?", type=str, help="To play against AI (W, B ou A).")

    # Filename
    parser.add_argument("filename", nargs="?", type=str, help="Load a game from a save file")

    return parser.parse_args()


# Print the help message for the program
def print_help():
    print(
        """
Usage : checkers [OPTIONS] [FILENAME]

Options :
  -h, --help           Print the help and exit the program
  -V, --version        Print the version and exit the program
  -v, --verbose        Enable verbose
  -d, --debug          Enable debug
  -s, --size SIZE      Give the board size you want between 8, 10 or 12. Default size of the board is 8
  -b, --blitz          Enable Blitz mode
  -t, --time TIME      Limit time for blitz mode (in minutes, 30 by default), you need to use the blitz mode to use this option
  -c, --contest FILE   Launch Contest mode with filename
  -a, --ai[=COLOR]     To play against AI (W, B or A)

FILENAME :
  Load a game from a save file
"""
    )

# Get the version of the program
def get_version():
    from checkers import __version__
    return __version__