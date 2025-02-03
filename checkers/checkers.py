import sys
from checkers import checkers_args
from checkers import config

EXIT_SUCCESS = 0
EXIT_FAILURE = 1

def main():
  
    args = checkers_args.parse_args()
    
    # Verify the order of the arguments
    # Should be: [OPTIONS] [FILENAME]
    if args.filename:
        if len(sys.argv) > 2 and sys.argv[-1] != args.filename:
            print("Error: The filename must be the last argument.", file=sys.stderr)
            sys.exit(EXIT_FAILURE)
    

    if args.help:
        checkers_args.print_help()
        sys.exit(EXIT_SUCCESS)
    
    if args.version:
        checkers_args.get_version()
        sys.exit(EXIT_SUCCESS)    

    if args.verbose:
        config.set_verbose(True)
        print("Verbose mode activated")

    if args.debug:
        config.set_debug(True)
        print("Debug mode activated")


    if args.size:
        print("Size config is in development")
        if(config.verbose):
            print("Board size set to:", args.size)


    if args.blitz:
        
        print("Blitz mode is in development")
        if(config.verbose):
            print("Blitz mode activated")
        if args.time:
            if(config.verbose):
                print("With time limit set:", args.time)

    if args.time and not args.blitz:
            print("Error: -t/--time can only be used with -b/--blitz", file=sys.stderr)
    
    if args.contest:
        print("Contest mode is in development")
        print("Contest:", args.contest)
    
    if args.ai:
        print("Contest mode is in development")
        print("AI:", args.ai)
    
    if args.filename:
        print("Filename: Work in progress")
        if(config.verbose):
            print("Load game from file:", args.filename)
    
    print("Launch the game")
    sys.exit(EXIT_SUCCESS)


if __name__ == "__main__":
    main()
