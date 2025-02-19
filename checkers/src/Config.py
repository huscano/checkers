import os

class Config:
    verbose = False
    debug = False

    # .chekersrc
    
    # Do not change (Default params without .checkersrc)
    size = 8
    blitz = False
    time = 30
    ai_color = None
    ai_mode = "minimax"
    ai_depth = 3
    ai_heuristic = "default"
    ai_time = 5
    ai_level = "medium"

    @classmethod
    def set_verbose(cls, value: bool):
        cls.verbose = value

    @classmethod
    def set_debug(cls, value: bool):
        cls.debug = value


    @classmethod
    def load_config(cls, filename=".checkersrc"):
        """Charge les valeurs par défaut du fichier de configuration sans utiliser configparser."""
        if not os.path.exists(filename):
            return  # Ne fait rien si le fichier n'existe pas

        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue  # Ignore les lignes vides et les commentaires
                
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
