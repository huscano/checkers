import sys
import argparse
import src.Config as Config
import src.Game as Game
import src.Board as Board

EXIT_SUCCESS = 0
EXIT_FAILURE = 1

def main():
    args = parse_args()
    size = 8
    # Verify the order of the arguments
    # Should be: [OPTIONS] [FILENAME]
    if args.filename:
        if len(sys.argv) > 2 and sys.argv[-1] != args.filename:
            print("Error: The filename must be the last argument.", file=sys.stderr)
            sys.exit(EXIT_FAILURE)
    

    if args.help:
        print_help()
        sys.exit(EXIT_SUCCESS)
    
    if args.version:
        get_version()
        sys.exit(EXIT_SUCCESS)    

    if args.verbose:
        Config.set_verbose(True)
        print("Verbose mode activated")

    if args.debug:
        Config.set_debug(True)
        print("Debug mode activated")


    if args.size:
        #TODO: Implement Size config
        size = args.size
        if(Config.verbose):
            print("Board size set to:", args.size)


    if args.blitz:
        #TODO: Implement Blitz
        print("Blitz mode is in development")
        if(Config.verbose):
            print("Blitz mode activated")
        if args.time:
            if(Config.verbose):
                print("Verbose: With time limit set:", args.time)

    if args.time and not args.blitz:
            print("Error: -t/--time can only be used with -b/--blitz", file=sys.stderr)
    
    if args.contest:
        #TODO: Implement AI
        print("Contest mode is in development")
        print("Contest:", args.contest)
    
    if args.ai:
        #TODO: Implement AI
        print("AI mode is in development")

    if args.filename:
        if(Config.verbose):
            print("Verbose: Load game from file:", args.filename)
    
    print("Launch the game")
    board = Board(size)
    board.display_board()
    sys.exit(EXIT_SUCCESS)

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
  -s, --size SIZE      In Development - Give the board size you want between 8, 10 or 12. Default size of the board is 8
  -b, --blitz          In Development - Enable Blitz mode
  -t, --time TIME      In Development - Limit time for blitz mode (in minutes, 30 by default), you need to use the blitz mode to use this option
  -c, --contest FILE   In Development - Launch Contest mode with filename
  -a, --ai[=COLOR]     In Development - To play against AI (W, B or A)

FILENAME :
  Load a game from a save file
"""
    )

# Get the version of the program
def get_version():
    from src import __version__
    print(f"Checkers version {__version__}")



if __name__ == "__main__":
    main()
    