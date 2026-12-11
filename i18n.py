"""Idioma de la interfaz: español para locales españoles; inglés por defecto."""
import json
import os
from pathlib import Path


def language(environment=None):
    env=os.environ if environment is None else environment
    # LC_ALL prevalece sobre LC_MESSAGES y LANG; C/POSIX conserva el inglés.
    locale=env.get('LC_ALL') or env.get('LC_MESSAGES') or env.get('LANG') or 'C'
    if locale.split('.')[0].upper() in ('C','POSIX'):
        return 'en'
    preferred=env.get('LANGUAGE','').split(':')[0] or locale
    return 'es' if preferred.lower().replace('-','_').split('_')[0].split('.')[0]=='es' else 'en'


LANGUAGE=language()
SPANISH=json.loads((Path(__file__).parent/'locales/es.json').read_text(encoding='utf-8'))


def tr(message):
    return SPANISH.get(message,message) if LANGUAGE=='es' else message


def install_qt_translations(app):
    from PySide6.QtCore import QLibraryInfo, QTranslator, QLocale
    # Fijar también el idioma de los botones y diálogos estándar de Qt.
    QLocale.setDefault(QLocale('es' if LANGUAGE=='es' else 'en_US'))
    if LANGUAGE=='es':
        translator=QTranslator(app)
        if translator.load('qtbase_es',QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
            app.installTranslator(translator)
            app._mhp_qt_translator=translator
