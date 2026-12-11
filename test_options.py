"""Verificación de opciones 0.8.4 sin modificar configuraciones personales."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import tempfile
import unittest
from pathlib import Path
from app import QApplication, Editor, SCHEMA
from i18n import tr
from config_model import values, save_config

class OptionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.path=Path(self.temp.name)/'prueba.conf'
        self.source='# Mi comentario\nram_temp\nfont_scale=1.17\ngraphs=gpu_load\ngraphs=cpu_load\nopcion_futura=conservar\n'
        self.path.write_text(self.source)
        self.editor=Editor(self.path)

    def tearDown(self):
        self.editor.hide()
        self.editor.deleteLater()
        self.app.processEvents()
        self.temp.cleanup()

    def test_loading_preserves_custom_values_and_repeated_lines(self):
        self.assertEqual(self.editor.text(),self.source)
        self.assertFalse(self.editor.dirty())
        self.assertEqual(self.editor.controls['font_scale'][1].currentData(),'1.17')
        self.assertEqual(self.path.read_text(),self.source)

    def test_explicit_off_and_vulkan_mode_survive_save(self):
        self.editor.controls['ram_temp'][0].setChecked(False)
        enabled,combo,_=self.editor.controls['vulkan_present_mode']
        enabled.setChecked(True)
        combo.setCurrentIndex(combo.findData('mailbox'))
        text=self.editor.checked_text()
        self.assertEqual(values(text,'ram_temp'),['0'])
        self.assertEqual(values(text,'vulkan_present_mode'),['mailbox'])
        self.assertEqual(values(text,'graphs'),['gpu_load','cpu_load'])
        save_config(self.path,text,self.source.encode())
        self.editor.load(self.path)
        self.assertFalse(self.editor.controls['ram_temp'][0].isChecked())
        self.assertEqual(self.editor.controls['vulkan_present_mode'][1].currentData(),'mailbox')

    def test_new_numeric_and_shortcut_controls_are_presets(self):
        for key in ('font_scale','font_size_secondary','autostart_log','fps_sampling_period',
                    'reset_fps_metrics','toggle_fps_limit','vulkan_present_mode','text_outline_color'):
            _,widget,kind=self.editor.controls[key]
            self.assertEqual(kind,'choice')
            self.assertFalse(widget.isEditable())
        self.assertNotIn('cgroup_mem',self.editor.controls)
        self.assertNotIn('cpu_max_core_load',self.editor.controls)
        self.assertNotIn('benchmark_percentiles',self.editor.controls)
        self.assertEqual(list(SCHEMA)[:3],[tr('Appearance'),tr('Metrics'),tr('Layout')])

if __name__=='__main__':unittest.main()
