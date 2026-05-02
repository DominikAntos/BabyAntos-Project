import os
import sys
import django

# -- Integracja z Django -----------------------------------------------------
# Dodajemy ścieżkę do głównego katalogu projektu, tam gdzie jest manage.py
sys.path.insert(0, os.path.abspath('../../'))

# Informujemy Sphinxa, gdzie znajdzie ustawienia Django[cite: 10, 12]
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

# Inicjalizacja Django, aby Sphinx mógł czytać modele i widoki
django.setup()

# -- Project information -----------------------------------------------------
project = 'BabyAntos'
copyright = '2026, Dominik Antos'
author = 'Dominik Antos'
release = '01.05.2026'

# -- General configuration ---------------------------------------------------
# Dodajemy niezbędne rozszerzenia dla dokumentacji Pythona
extensions = [
    'sphinx.ext.autodoc',     # Automatycznie generuje dokumentację z docstringów
    'sphinx.ext.napoleon',    # Obsługuje formaty dokumentacji Google/NumPy[cite: 10]
    'sphinx.ext.viewcode',    # Dodaje linki do kodu źródłowego w dokumentacji[cite: 10]
    'sphinx.ext.githubpages', # Przydatne, jeśli będziesz wrzucać to na GitHub
]

templates_path = ['_templates']
exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store']

language = 'pl'

# -- Options for HTML output -------------------------------------------------
# Zmieniamy motyw na 'sphinx_rtd_theme' (Read the Docs), który wygląda o niebo lepiej[cite: 10]
html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static']