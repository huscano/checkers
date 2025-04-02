import os
import sys
import argparse
from src.GameConsole import GameConsole
from src.Config import Config
from src.Game import Game
from src.AIPlayer import AIPlayer
from src.MainMenu import MainMenu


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

    # Load the default params from .chekersrc
    Config.load_config()    
    setup_config(args)

    game = create_game(args)
    if game is None:
        print_help()
        sys.exit(EXIT_FAILURE)
    if args.ai:
        ai_option(args, game)
    game.run()
    sys.exit(EXIT_SUCCESS)

def ai_option(args: argparse.Namespace, game: Game):
    """Set up the AI options for the game.

    :param args: arguments passed to the program
    :type args: argparse.Namespace
    :param game: game object
    :type game: Game
    """    
    if args.ai_mode:
        if args.ai == "W":
            game.Player1.set_ai_mode(args.ai_mode)
        elif args.ai == "B":
            game.Player2.set_ai_mode(args.ai_mode)
        else:
            game.Player1.set_ai_mode(args.ai_mode)
            game.Player2.set_ai_mode(args.ai_mode)
    
    #ISH57
    if args.ai_depth:
        if args.ai == "W":
            game.Player1.depth = args.ai_depth
        elif args.ai == "B":
            game.Player2.depth = args.ai_depth
        else:
            game.Player1.depth = args.ai_depth
            game.Player2.depth = args.ai_depth

    #ISH58/59
    if args.ai_heuristic:
        if args.ai == "W":
            game.Player1.set_ai_heuristic(args.ai_heuristic)
        elif args.ai == "B":
            game.Player2.set_ai_heuristic(args.ai_heuristic)
        else:
            game.Player1.set_ai_heuristic(args.ai_heuristic)
            game.Player2.set_ai_heuristic(args.ai_heuristic)

    #ISH60
    if args.ai_time:
        if args.ai == "W":
            game.Player1.time = args.ai_time
        elif args.ai == "B":
            game.Player2.time = args.ai_time
        else:
            game.Player1.time = args.ai_time
            game.Player2.time = args.ai_time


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
    size = Config.size
    blitz = Config.blitz
    time = Config.time
    ai = False
    ai_color = Config.ai_color

    if ai_color is not None:
        ai = True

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

    if args.gui:
        return MainMenu()
    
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
    parser.add_argument("-a", "--ai", type=str, choices=["W", "B", "A"], help="To play against AI (W, B ou A).")
    parser.add_argument("--ai-mode", type=str, choices=["ab", "mcts"], help="AI mode (alpha-beta, montecarlo, etc...)")                                                                      #ISH55/56
    parser.add_argument("--ai-depth", type=int, help="Search depth for the algorithm.")                                                                                                    #ISH57
    parser.add_argument("--ai-heuristic", type=str, choices=["simple", "advanced", "aggressive", "defensive"], help="Choose heuristic (simple, advanced, aggressive, defensive, etc...)")        #ISH55
    parser.add_argument("--ai-time", type=int, help="Time limit for the algorithm.")                                                                                                       #ISH60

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
  -h, --help                Print the help and exit the program
  -V, --version             Print the version and exit the program
  -v, --verbose             Enable verbose
  -d, --debug               Enable debug
  -s, --size SIZE           Give the board size you want between 8, 10 or 12. Default size of the board is 8
  -b, --blitz               Enable Blitz mode
  -t, --time TIME           Limit time for blitz mode (in minutes, 30 by default), you need to use the blitz mode to use this option
  -c, --contest FILE        In Development - Launch Contest mode with filename
  -a, --ai[=COLOR]          In Development - To play against AI (W, B or A)
  --ai-mode MODE            In Development - AI mode (alpha-beta, montecarlo, etc...)                              #ISH55/56
  --ai-depth DEPTH          In Development - Search depth for the algorithm                                        #ISH57
  --ai-heuristic HEURISTIC  In Development - Choose heuristic (simple, advanced, aggressive, defensive, etc...)    #ISH58
  --ai-time TIME            In Development - Time limit for the algorithm                                          #ISH60
  -g, --gui                 Launch game in GUI mode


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
    