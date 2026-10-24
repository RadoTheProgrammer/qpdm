How to build:

```
# Créer un environnement virtuel
python -m venv .venv

# L'activer sous Windows
.venv\Scripts\activate

# Installer uniquement les dépendances déclarées
python -m pip install -r requirements.txt

# Installer PyInstaller dans cet environnement
python -m pip install pyinstaller

# Générer l'exécutable
python -m PyInstaller --onefile --console --add-data "assets:assets" --collect-all pyogrio main.py
```