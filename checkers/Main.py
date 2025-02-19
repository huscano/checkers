import os
import sys
import argparse
from src.GameConsole import GameConsole
from src.GameGUI import GameGUI
from src.Config import Config
from src.Game import Game

EXIT_SUCCESS = 0
EXIT_FAILURE = 1

def main():
    """Main function for the program."""
    try:
        args = parse_args()
    except SystemExit:  # If there is an error in the arguments
        print_help()
        sys.exit(EXIT_FAILURE)
    
    # Check that the filename is the only argument used
    if args.filename:
        if len(sys.argv) > 2:
            print("Error: The filename must not be accompanied by any other arguments.", file=sys.stderr)
            print_help()
            sys.exit(EXIT_FAILURE)
    # Same for the contest mode
    if args.contest:
        if len(sys.argv) > 3:
            print("Error: The contest mode must not be accompanied by any other arguments.", file=sys.stderr)
            print_help()
            sys.exit(EXIT_FAILURE)
    
    if args.help:
        print_help()
        sys.exit(EXIT_SUCCESS)
    
    if args.version:
        print_version()
        sys.exit(EXIT_SUCCESS)    

    setup_config(args)
    game = create_game(args)
    if game is None:
        print_help()
        sys.exit(EXIT_FAILURE)
    game.run()
    sys.exit(EXIT_SUCCESS)

def setup_config(args: argparse.Namespace):
    """Setup the configuration with the given arguments."""
    if args.verbose:
        Config.set_verbose(True)
        print("Verbose mode activated")
    
    if args.debug:
        Config.set_debug(True)
        print("Debug mode activated")


def create_game(args: argparse.Namespace):
    """Create a game with the given arguments."""
    if args.filename:
        if(Config.verbose):
            print("Verbose: Load game from file:", args.filename)
        if not os.path.exists(args.filename):
            print("Error: File not found.", file=sys.stderr)
            return None    
        game = GameConsole.load_game(args.filename, GameConsole)
        if game is None:
            return None
        return game
    elif args.contest:
        if(Config.verbose):
            print("Verbose: Contest mode activated from file:", args.contest)
        if not os.path.exists(args.contest):
            print("Error: File not found.", file=sys.stderr)
            return None
        game = GameConsole.load_game(args.contest, GameConsole)
        if game is None:
            return None
        game.contest = True
        return game
    
    # Default values
    size = 8
    blitz = False
    time = 30
    contest = False
    ai = False
    ai_color = "W"

    if args.size:
        size = args.size
        if(Config.verbose):
            print("Verbose: Board size set to:", args.size)
    
    if args.blitz:
        if(Config.verbose):
            print("Verbose: Blitz mode activated")
        blitz = True
        if args.time:
            if(Config.verbose):
                print("Verbose: With time limit set:", args.time)
            time = args.time

    if args.time and not args.blitz:
            print("Error: -t/--time can only be used with -b/--blitz", file=sys.stderr)
    
    if args.ai:
        if(Config.verbose):
            print("Verbose: AI mode activated")
        if args.ai not in ["W", "B", "A"]:
            print("Error: AI color must be W, B or A", file=sys.stderr)
            print_help()
            sys.exit(EXIT_FAILURE)
        ai = True
        ai_color = args.ai
    
    # Load game from file
    if args.filename:
        #TODO: Load game from file
        if(Config.verbose):
            print("Verbose: Load game from file:", args.filename)
        print("Load game from file is in development")

    if args.gui:
        return GameGUI(size, blitz, time, ai, ai_color)

    
    
    return GameConsole(size, blitz, time, ai, ai_color)


def parse_args():
    """Parse the arguments of the program with argparse with some customizations.
       And check if there are duplicated arguments.
    """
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
    parser.add_argument("-a", "--ai", choices=["W", "B", "A"], type=str, help="To play against AI (W, B ou A).")

    # Filename
    parser.add_argument("filename", nargs="?", type=str, help="Load a game from a save file")

    # GUI Mode
    parser.add_argument("-g", "--gui", action="store_true", help="Launch game in gui mode.")



    # Dictionary to map short options to long options
    alias_map = {
        "-h": "--help",
        "-V": "--version",
        "-d": "--debug",
        "-v": "--verbose",
        "-s": "--size",
        "-b": "--blitz",
        "-t": "--time",
        "-c": "--contest",
        "-a": "--ai",
        "-g": "--gui",
    }
    # replace short options by long options
    normalized_args = []
    for arg in sys.argv[1:]:
        if arg in alias_map:
            normalized_args.append(alias_map[arg])  # Remplace -s par --size
        else:
            normalized_args.append(arg)

    # Check if there are duplicated arguments
    seen = set()
    for arg in normalized_args:
        if arg.startswith("--") and arg in seen:
            print(f"Error: Argument {arg} is duplicated.", file=sys.stderr)
            sys.exit(EXIT_FAILURE)
        seen.add(arg)
           
    return parser.parse_args()

def print_help():
    """Print the help of the program."""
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
  -c, --contest FILE   In Development - Launch Contest mode with filename
  -a, --ai[=COLOR]     In Development - To play against AI (W, B or A)
  -g, --gui            Launch game in GUI mode

FILENAME :
  Load a game from a save file
"""
    )

def print_version():
    """Print the version of the program."""
    from src import __version__
    print(f"Checkers version {__version__}")



if __name__ == "__main__":
    main()
    