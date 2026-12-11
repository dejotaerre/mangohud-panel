"""Captura inicial por usuario, independiente de los archivos instalados."""
import os
import tempfile
from pathlib import Path


def config_home():
    value=os.environ.get('XDG_CONFIG_HOME','')
    return Path(value) if value and Path(value).is_absolute() else Path.home()/'.config'


def default_log_folder():
    return config_home()/'MangoHud/logs'


def neutral_settings():
    text=(Path(__file__).parent/'defaults.conf').read_text(encoding='utf-8')
    return text.rstrip('\n')+'\noutput_folder='+str(default_log_folder())+'\n'


def initial_settings(global_file, snapshot):
    snapshot=Path(snapshot)
    try:
        return snapshot.read_bytes().decode('utf-8')
    except FileNotFoundError:
        pass
    try:
        data=Path(global_file).read_bytes()
    except FileNotFoundError:
        data=neutral_settings().encode('utf-8')
    data.decode('utf-8')
    snapshot.parent.mkdir(parents=True,exist_ok=True)
    fd,temporary=tempfile.mkstemp(prefix='.initial-',dir=snapshot.parent)
    try:
        with os.fdopen(fd,'wb') as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        # Publicar una copia completa sin sobrescribir la de otro arranque simultáneo.
        try:
            os.link(temporary,snapshot)
        except FileExistsError:
            pass
    finally:
        os.unlink(temporary)
    return snapshot.read_bytes().decode('utf-8')
