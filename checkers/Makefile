venv:
	@ python venv.py

install:
	@ pip install -e ./

exe:
	@ pyinstaller --onefile --name checkers --add-data "src:src" Main.py
