"""Regresiones de edición manual e instalación aislada del usuario real."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import app
from preview import table_preview

ROOT = Path(__file__).parent

class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = app.QApplication.instance() or app.QApplication([])

    def test_nonfinite_numbers_do_not_break_preview(self):
        for value in ('nan', 'inf', '-inf', '1e999', '1e308', 'invalid'):
            with self.subTest(value=value):
                text = '\n'.join(key+'='+value for key in ('font_size','table_columns','cellpadding_y','round_corners','background_alpha'))+'\nfps\n'
                table_preview(text)
                with tempfile.TemporaryDirectory() as temp:
                    p=Path(temp)/'test.conf';p.write_text(text)
                    w=app.Editor(p)
                    self.assertEqual(w.text(),text)
                    w.hide();w.deleteLater();self.qt.processEvents()

    def test_close_cancel_preserves_draft(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'test.conf';p.write_text('fps\n')
            w=app.Editor(p);w.show();w.raw.setPlainText('ram\n')
            with patch.object(app.QMessageBox,'question',return_value=app.QMessageBox.Cancel):
                self.assertFalse(w.close())
            self.assertEqual(p.read_text(),'fps\n')
            self.assertEqual(w.text(),'ram\n')
            with patch.object(app.QMessageBox,'question',return_value=app.QMessageBox.Discard):
                self.assertTrue(w.close())
            w.deleteLater();self.qt.processEvents()

    def test_install_update_uninstall_preserves_user_data(self):
        with tempfile.TemporaryDirectory(prefix='mhp home ') as temp:
            home=Path(temp);data=home/'data with spaces';config=home/'config'
            env=dict(os.environ,HOME=temp,XDG_DATA_HOME=str(data),XDG_CONFIG_HOME=str(config),QT_QPA_PLATFORM='offscreen')
            personal=config/'MangoHud/profiles/Personal.conf';personal.parent.mkdir(parents=True);personal.write_text('fps\n')
            def run(action):
                return subprocess.run([sys.executable,str(ROOT/'install.py'),action],env=env,capture_output=True,text=True,check=True)
            run('install')
            import shutil
            validator=shutil.which('desktop-file-validate')
            if validator:
                subprocess.run([validator,str(data/'applications/mangohud-panel.desktop')],check=True,capture_output=True)
            launcher=home/'bin/mangohud-panel'
            self.assertTrue(os.access(launcher,os.X_OK))
            runtime=data/'mangohud-panel'
            self.assertTrue((runtime/'assets/mangohud-panel.svg').exists())
            script='import sys;sys.path.insert(0,sys.argv[1]);from app import QApplication, Editor, GLOBAL; q=QApplication([]);w=Editor();assert w.demo_choice.currentData()=="glxgears"'
            subprocess.run([sys.executable,'-c',script,str(runtime)],env=env,check=True,capture_output=True)
            run('install')
            self.assertTrue(any((data/'mangohud-panel-install-backups').iterdir()))
            modified=runtime/'defaults.conf';modified.write_text('ram\n')
            run('uninstall')
            self.assertFalse(launcher.exists())
            self.assertEqual(modified.read_text(),'ram\n')
            self.assertEqual(personal.read_text(),'fps\n')
            self.assertFalse((config/'MangoHud/MangoHud.conf').exists())

if __name__=='__main__':unittest.main()
