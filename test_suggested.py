"""El perfil sugerido es opcional y no modifica los archivos del usuario."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import app
from config_model import entries,values
from initial_settings import initial_settings

class SuggestedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt=app.QApplication.instance() or app.QApplication([])

    def test_template_is_portable_and_visible(self):
        text=app.SUGGESTED.read_text()
        keys={k for k,_ in entries(text)}
        self.assertFalse(keys & {'gpu_list','pci_dev','font_file','font_file_text','fps_limit','fps_limit_method','vsync','gl_vsync','blacklist','output_folder','exec','toggle_hud','toggle_logging'})
        self.assertNotIn('/home/',text)
        self.assertEqual(values(text,'no_display'),['0'])
        self.assertEqual(values(text,'graphs'),['gpu_load','cpu_load'])
        self.assertEqual(values(text,'table_columns'),['3'])

    def test_select_edit_and_save_never_changes_global_or_template(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);global_file=root/'MangoHud.conf';profiles=root/'profiles'
            global_file.write_bytes(b'# Personal\nfps\nfont_size=19\n')
            snapshot=root/'initial.conf';initial=initial_settings(global_file,snapshot)
            template=app.SUGGESTED.read_bytes()
            with patch.object(app,'GLOBAL',global_file),patch.object(app,'PROFILES',profiles):
                w=app.Editor(global_file,initial_text=initial)
                self.assertEqual(w.path,global_file)
                w.profiles.setCurrentIndex(w.profiles.findData(str(app.SUGGESTED)))
                self.assertEqual(w.path,app.SUGGESTED)
                self.assertTrue(w.save_button.isEnabled());self.assertFalse(w.delete_button.isEnabled())
                self.assertFalse(profiles.exists())
                w.raw.setPlainText(w.text()+'# Mi copia\n')
                with patch.object(app.QInputDialog,'getText',return_value=('',False)):w.save()
                self.assertFalse(profiles.exists())
                with patch.object(app.QInputDialog,'getText',return_value=('Mi perfil',True)):w.save()
                self.assertEqual(w.path,profiles/'Mi perfil.conf')
                self.assertIn('# Mi copia',w.path.read_text())
                self.assertEqual(global_file.read_text(),initial)
                self.assertEqual(snapshot.read_text(),initial)
                self.assertEqual(app.SUGGESTED.read_bytes(),template)
                w.hide();w.deleteLater();self.qt.processEvents()

    def test_existing_profile_is_preserved_when_replace_declined(self):
        with tempfile.TemporaryDirectory() as temp:
            profiles=Path(temp)/'profiles';profiles.mkdir();target=profiles/'Existing.conf';target.write_text('fps\n')
            with patch.object(app,'PROFILES',profiles):
                w=app.Editor(app.SUGGESTED)
                with patch.object(app.QInputDialog,'getText',return_value=('Existing',True)),patch.object(app.QMessageBox,'question',return_value=app.QMessageBox.No):w.save()
                self.assertEqual(target.read_text(),'fps\n')
                self.assertEqual(w.path,app.SUGGESTED)
                w.hide();w.deleteLater();self.qt.processEvents()

if __name__=='__main__':unittest.main()
