# Projet de Programmation

Ce dépôt contient trois répertoires importants :

- `<project_name>/` : Code source du projet.
- `reports/preliminary/` : Code LaTeX du rapport préliminaire.
- `reports/final/` : Code LaTeX du rapport final.

---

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

Placez-vous dans le répertoire `checkers-1/checkers`.

### 1. Créer et activer un environnement virtuel

Créer et activer un environnement virtuel (il sera créé s’il n’existe pas déjà, puis activé) :
```sh
make venv
```

### 2. Installer les dépendances

Installer les dépendances à partir du fichier `pyproject.toml` :
```sh
make install
```

### 3. Lancer le projet

Lancer le projet :
```sh
python Main.py
```

Vous pouvez afficher l'aide d'utilisation du projet avec :
```sh
python Main.py -h
python Main.py --help
```

---

# Création d’un exécutable

Pour créer un exécutable de votre application, vous pouvez utiliser **PyInstaller**. Suivez ces étapes :

### 1. Installer PyInstaller

Dans votre environnement virtuel :
```sh
pip install pyinstaller
```

### 2. Générer l’exécutable

Exécutez la commande suivante pour créer un exécutable unique à partir de `Main.py` :
```sh
make exe
```

### 3. Lancer l’exécutable

Vous pouvez maintenant lancer l’exécutable `checkers` :
```sh
./dist/checkers
```

Afficher l'aide :
```sh
./dist/checkers -h
./dist/checkers --help
```

---

# Gestion des traductions

Le projet utilise `gettext` pour gérer les traductions.

### Modifier ou ajouter des traductions

Rendez-vous dans le dossier correspondant à la langue concernée :

- Français : `lang/fr/LC_MESSAGES/`
- Espagnol : `lang/es/LC_MESSAGES/`

Modifiez le fichier `.po` existant (ex. `checkers.po`) avec un éditeur compatible `gettext`.

### Compiler les fichiers de traduction

Après modification, compilez le fichier `.po` en `.mo` à l’aide de la commande suivante (à exécuter dans le répertoire contenant le fichier `.po`) :

```sh
msgfmt checkers.po -o checkers.mo
```

---