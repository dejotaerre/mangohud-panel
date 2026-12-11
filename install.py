#!/usr/bin/env python3
"""Instalación por usuario con respaldo; desinstalación sin tocar configuraciones."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

SOURCE = Path(__file__).resolve().parent
MODULES = ('app.py', 'config_model.py', 'defaults.conf', 'suggested.conf', 'i18n.py',
           'initial_settings.py', 'layout_model.py', 'options_084.py',
           'preview.py', 'version.py', 'LICENSE', 'README.md', 'README.es.md')


def data_home():
    value = Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')
    return value if value.is_absolute() else Path.home()/'.local/share'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def desktop_quote(value):
    value = str(value).replace('%', '%%')
    for char in ('\\', '"', '`', '$'):
        value = value.replace(char, '\\'+char)
    return '"'+value+'"'


def refresh(data):
    tool = shutil.which('update-desktop-database')
    if tool:
        subprocess.run([tool, str(data/'applications')], check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def install():
    from PySide6 import QtCore, QtGui, QtWidgets
    data = data_home()
    runtime = data/'mangohud-panel'
    launcher = Path.home()/'bin/mangohud-panel'
    desktop = data/'applications/mangohud-panel.desktop'
    icon = data/'icons/hicolor/scalable/apps/mangohud-panel.svg'
    manifest = runtime/'install-manifest.json'
    files = {runtime/name: (SOURCE/name).read_bytes() for name in MODULES}
    for folder in ('assets', 'locales', 'docs'):
        for source in (SOURCE/folder).rglob('*'):
            if source.is_file():
                files[runtime/source.relative_to(SOURCE)] = source.read_bytes()
    files[launcher] = ('#!/bin/sh\nexec '+shlex.quote(sys.executable)+' '+
                       shlex.quote(str(runtime/'app.py'))+' "$@"\n').encode()
    files[icon] = (SOURCE/'assets/mangohud-panel.svg').read_bytes()
    files[desktop] = ('[Desktop Entry]\nType=Application\nName=MangoHud Panel\n'
        'Comment=Visual MangoHud configuration editor\n'
        'Comment[es]=Editor visual de configuraciones de MangoHud\n'
        'Exec='+desktop_quote(launcher)+'\nIcon='+str(icon)+'\nTerminal=false\n'
        'Categories=Game;\nKeywords=MangoHud;HUD;FPS;GPU;\n'
        'StartupWMClass=mangohud-panel\n').encode()
    # Rechazar destinos enlazados o directorios antes de cambiar archivos.
    for target in [*files, manifest]:
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise RuntimeError('Not a regular installation file: '+str(target))
    backup = data/'mangohud-panel-install-backups'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    for target in [*files, manifest]:
        if target.exists():
            saved = backup/target.relative_to(target.anchor)
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, saved)
    for target, content in files.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    launcher.chmod(0o755)
    manifest.write_text(json.dumps({str(p): digest(p) for p in files}, indent=2)+'\n', encoding='utf-8')
    refresh(data)
    print('Installed: '+str(launcher))
    if backup.exists():
        print('Previous installation backed up: '+str(backup))


def uninstall():
    data = data_home()
    runtime = data/'mangohud-panel'
    manifest = runtime/'install-manifest.json'
    records = json.loads(manifest.read_text(encoding='utf-8'))
    external = {Path.home()/'bin/mangohud-panel',
                data/'applications/mangohud-panel.desktop',
                data/'icons/hicolor/scalable/apps/mangohud-panel.svg'}
    kept = []
    for name, checksum in records.items():
        target = Path(name)
        if target not in external and runtime not in target.parents:
            raise RuntimeError('Unexpected manifest path: '+name)
    for name, checksum in records.items():
        target = Path(name)
        if not target.exists() and not target.is_symlink():
            continue
        if target.is_symlink() or not target.is_file() or digest(target) != checksum:
            kept.append(name)
            continue
        target.unlink()
    if not kept:
        manifest.unlink()
    # No eliminar archivos ajenos, configuraciones, perfiles, registros ni respaldos.
    if runtime.exists():
        for folder in sorted((p for p in runtime.rglob('*') if p.is_dir() and not p.is_symlink()), key=lambda p: len(p.parts), reverse=True):
            if not any(folder.iterdir()):
                folder.rmdir()
        if not any(runtime.iterdir()):
            runtime.rmdir()
    refresh(data)
    print('Uninstalled. User configurations and backups were preserved.')
    if kept:
        print('Modified files preserved:\n'+'\n'.join(kept))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('install', 'uninstall'))
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error('Run as your normal user, without sudo.')
    try:
        (install if args.action == 'install' else uninstall)()
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        print('Error: '+str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
