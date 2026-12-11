"""Primer arranque, conservación de la copia inicial y borradores sin archivo."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import app
from config_model import save_config
from initial_settings import initial_settings, neutral_settings, config_home, default_log_folder

class InitialSettingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt=app.QApplication.instance() or app.QApplication([])

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
        self.environment=patch.dict(os.environ,{'XDG_CONFIG_HOME':str(self.root)})
        self.environment.start()
        self.global_file=self.root/'MangoHud/MangoHud.conf'
        self.snapshot=self.root/'mangohud-panel/initial.conf'

    def tearDown(self):
        self.environment.stop()
        self.temp.cleanup()

    def test_snapshot_is_exact_and_never_replaced(self):
        self.global_file.parent.mkdir()
        original=b'# Personal\r\nfont_size=31\r\ngraphs=gpu_load\r\ngraphs=cpu_load\r\n'
        self.global_file.write_bytes(original)
        self.assertEqual(initial_settings(self.global_file,self.snapshot).encode(),original)
        self.assertEqual(self.snapshot.read_bytes(),original)
        self.assertEqual(self.global_file.read_bytes(),original)
        self.global_file.write_text('fps\n')
        self.assertEqual(initial_settings(self.global_file,self.snapshot).encode(),original)
        self.assertEqual(self.global_file.read_text(),'fps\n')
        self.assertEqual(self.snapshot.stat().st_mode & 0o777,0o600)

    def test_absent_configuration_stays_absent_until_save(self):
        initial=initial_settings(self.global_file,self.snapshot)
        self.assertEqual(initial,neutral_settings())
        self.assertFalse(self.global_file.exists())
        with patch.object(app,'GLOBAL',self.global_file),patch.object(app,'PROFILES',self.global_file.parent/'profiles'):
            editor=app.Editor(self.global_file,initial_text=initial)
            self.assertEqual(editor.text(),initial)
            self.assertIsNone(editor.original)
            self.assertFalse(self.global_file.exists())
            with patch.object(app.QMessageBox,'information'):
                editor.save()
            self.assertTrue(self.global_file.exists())
            self.assertTrue((self.root/'MangoHud/logs').is_dir())
            self.assertFalse(editor.dirty())
            self.assertEqual(self.snapshot.read_text(),initial)
            editor.hide();editor.deleteLater();self.qt.processEvents()
        self.global_file.write_text('font_size=36\n')
        self.assertEqual(initial_settings(self.global_file,self.snapshot),initial)

    def test_restore_initial_is_only_a_draft_even_in_a_profile(self):
        self.global_file.parent.mkdir();self.global_file.write_text('font_size=30\n')
        initial=initial_settings(self.global_file,self.snapshot)
        profile=self.root/'profile.conf';profile.write_text('font_size=18\n')
        editor=app.Editor(profile,initial_text=initial)
        with patch.object(app.QMessageBox,'question',return_value=app.QMessageBox.Yes):editor.defaults()
        self.assertEqual(editor.text(),initial)
        self.assertEqual(profile.read_text(),'font_size=18\n')
        self.assertEqual(self.global_file.read_text(),'font_size=30\n')
        self.assertTrue(editor.dirty())
        editor.hide();editor.deleteLater();self.qt.processEvents()

    def test_default_log_folder_and_existing_path(self):
        self.assertEqual(default_log_folder(),self.root/'MangoHud/logs')
        self.assertIn('output_folder='+str(self.root/'MangoHud/logs'),neutral_settings())
        self.global_file.parent.mkdir()
        original='fps\noutput_folder=/custom/logs\n'
        self.global_file.write_text(original)
        self.assertEqual(initial_settings(self.global_file,self.snapshot),original)
        self.assertEqual(self.global_file.read_text(),original)

    def test_empty_configuration_is_not_treated_as_missing(self):
        self.global_file.parent.mkdir();self.global_file.write_bytes(b'')
        self.assertEqual(initial_settings(self.global_file,self.snapshot),'')
        self.assertEqual(self.snapshot.read_bytes(),b'')

    def test_unreadable_content_does_not_get_replaced_with_neutral(self):
        self.global_file.parent.mkdir();self.global_file.write_bytes(b'\xff')
        with self.assertRaises(UnicodeError):initial_settings(self.global_file,self.snapshot)
        self.assertFalse(self.snapshot.exists())
        self.assertEqual(self.global_file.read_bytes(),b'\xff')

    def test_users_and_xdg_directories_are_independent(self):
        with patch.dict(os.environ,{'XDG_CONFIG_HOME':str(self.root)}):self.assertEqual(config_home(),self.root)
        with patch.dict(os.environ,{'XDG_CONFIG_HOME':'relative'}):self.assertEqual(config_home(),Path.home()/'.config')
        for name,settings in [('a','fps\n'),('b','ram\n')]:
            cfg=self.root/name/'MangoHud.conf';cfg.parent.mkdir();cfg.write_text(settings)
            self.assertEqual(initial_settings(cfg,self.root/name/'initial.conf'),settings)

if __name__=='__main__':unittest.main()
