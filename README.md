# Projet de Programmation

Ce dépôt contient trois répertoires importants:

- `<project_name>/`: Code source du projet.

- `reports/preliminary`: Code LaTeX du rapport préliminaire.
- `reports/final`: Code LaTeX du rapport final.


# Installation

## Prérequis

Avant d'installer le projet, assurez-vous d'avoir :
- **Python** installé (version 3.x recommandée). Vous pouvez vérifier votre version avec :
  ```sh
  python --version
  ```
- **pip** installé (le gestionnaire de paquets Python). Vérifiez avec :
  ```sh
  pip --version
  ```
- **virtualenv** (optionnel mais recommandé) :
  ```sh
  pip install virtualenv
  ```


## Étapes d'installation

Mettez-vous dans le répertoire checkers-1/checkers

### 1. Créer et activer un environnement virtuel

Créer et activer un environnement virtuel (Il vous créera l'environnement virtuel si il n'a pas déjà été créer puis l'activera.):
```sh
make venv
```

### 2. Installer les dépendances

Installer les dépendances à partir du fichier `pyproject.toml`:
```sh
make install
```

### 3. Lancer le projet

Lancer le projet:
```sh
python Main.py
```

Vous pouvez afficher l'aide d'utilisation du projet avec:
```sh
python Main.py -h
python Main.py --help
```
