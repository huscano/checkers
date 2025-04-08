import os
import gettext
import logging

class Config:
    
    logger = logging.getLogger("Checkers")
    logger.setLevel(logging.WARNING) 
    console_handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    console_handler.setFormatter(formatter)
    if not logger.hasHandlers():  
        logger.addHandler(console_handler)

    
    verbose = False
    debug = False

    _ = lambda x: x
    
    # Default parameters (without .checkersrc file)
    lang = "en"
    size = 8
    blitz = False
    time = 30
    ai_color = None
    ai_mode = "minimax"
    ai_depth = 3
    ai_heuristic = "simple"
    ai_time = 5
    ai_level = "medium"
    contest = None

    test = "untest"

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
                    if int(value) not in [8,10,12]:
                        print("Invalid size, choose from (8, 10, 12)")
                        return
                    else:
                        cls.size = int(value)
                elif key == "blitz":
                    if value not in ["True","False"]:
                        print("Blitz must be True or False")
                        return
                    else:
                        cls.blitz = True if value == "True" else False
                elif key == "time":
                    if int(value) <= 0:
                        print("Time can not be negative or equal to 0")
                        return
                    else:
                        cls.time = int(value)
                elif key == "ai_color":
                    if value not in ["W","B","A","None"]:
                        print("Ai color must be W, B, A or None")
                        return
                    else:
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
                elif key == "lang":
                    if value not in ["en", "fr", "es"]:
                        print("Language not recognized")
                        return
                    else:
                        cls.default_lang = value
                        cls.set_language(value)
    @classmethod
    def set_language(cls, lang_code=None):
        """
        Set the language for the game.
        """
        if lang_code is None:
            lang_code = cls.default_lang  # Use default language if none is provided

        if lang_code == "en":
            cls._ = lambda x: x
            return
        
        base_dir = os.path.abspath(os.path.dirname(__file__))
        
        lang_dir = os.path.join(base_dir, '..', 'lang')
        
        translator = gettext.translation("checkers", lang_dir, languages=[lang_code])
        translator.install()

        cls._ = translator.gettext