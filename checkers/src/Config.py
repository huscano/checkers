import os

class Config:
    verbose = False
    debug = False

    # Default parameters (without .checkersrc file)
    size = 8
    blitz = False
    time = 30
    ai_color = None
    ai_mode = "minimax"
    ai_depth = 3
    ai_heuristic = "default"
    ai_time = 5
    ai_level = "medium"
    contest = None

    @classmethod
    def set_verbose(cls, value: bool):
        """Enable or disable verbose mode."""
        cls.verbose = value

    @classmethod
    def set_debug(cls, value: bool):
        """Enable or disable debug mode."""
        cls.debug = value

    @classmethod
    def load_config(cls, filename=".checkersrc"):
        """
        Load configuration values from a file without using configparser.

        The function reads a configuration file line by line, ignoring empty lines
        and comments (lines starting with #). If a recognized key is found, its
        corresponding value is assigned to the class attribute.

        :param filename: The name of the configuration file to load (default: ".checkersrc").
        :type filename: str
        """
        if not os.path.exists(filename):
            return  # Do nothing if the file does not exist

        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue  # Skip empty lines and comments
                
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()

                if key == "size":
                    cls.size = int(value)
                elif key == "blitz":
                    cls.blitz = True if value == "True" else False
                elif key == "time":
                    cls.time = int(value)
                elif key == "ai_color":
                    cls.ai_color = None if value == "None" else value
                elif key == "ai-mode":
                    cls.ai_mode = value
                elif key == "ai-depth":
                    cls.ai_depth = int(value)
                elif key == "ai-heuristic":
                    cls.ai_heuristic = value
                elif key == "ai-time":
                    cls.ai_time = int(value)
                elif key == "ai-level":
                    cls.ai_level = value
