import os
import sys

def setup_virtualenv():
    venv_dir = ".venv"
    
    # Vérifie si l'environnement virtuel existe déjà
    if not os.path.exists(venv_dir):
        print("Création de l'environnement virtuel...")
        os.system(f"python3 -m venv {venv_dir}")
    else:
        print("L'environnement virtuel existe déjà.")
    
    # Active l'environnement virtuel
    if sys.platform == "win32":
        activate_script = os.path.join(venv_dir, "Scripts", "activate")
    else:
        activate_script = os.path.join(venv_dir, "bin", "activate")
    
    print(f"Pour activer l'environnement, exécutez : source {activate_script}")

if __name__ == "__main__":
    setup_virtualenv()
