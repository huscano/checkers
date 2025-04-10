venv:
	@ python install_venv.py

install:
	@ pip install -e ./

exe:
	@ pyinstaller --onefile --name checkers --add-data "src:src"  --add-data "assets:assets" --add-data "lang:lang" --hidden-import=gi --hidden-import=gi.repository.Gtk --hidden-import=webbrowser Main.py

