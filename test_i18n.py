"""Pruebas de idioma, traducciones y conservación del formato de MangoHud."""
import ast
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from i18n import language, SPANISH

ROOT=Path(__file__).parent

class LanguageTests(unittest.TestCase):
    def test_locale_precedence_and_fallback(self):
        for env,expected in [({},'en'),({'LANG':'es_UY.UTF-8'},'es'),
            ({'LANG':'es-ES'},'es'),({'LANG':'en_US.UTF-8'},'en'),
            ({'LANG':'fr_FR.UTF-8'},'en'),({'LANG':'es_ES','LC_MESSAGES':'en_US'},'en'),
            ({'LANG':'en_US','LC_ALL':'es_MX.UTF-8'},'es'),
            ({'LC_ALL':'C','LANGUAGE':'es'},'en'),({'LANG':'C.UTF-8','LANGUAGE':'es'},'en'),
            ({'LANG':'en_US','LANGUAGE':'es:en'},'es'),({'LANG':'es_UY','LANGUAGE':'de:es'},'en')]:
            with self.subTest(env=env):self.assertEqual(language(env),expected)

    def test_all_messages_have_spanish_translation(self):
        for file in ('app.py','options_084.py','preview.py','layout_model.py','config_model.py'):
            for node in ast.walk(ast.parse((ROOT/file).read_text())):
                if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='tr':
                    self.assertIsInstance(node.args[0],ast.Constant)
                    self.assertIn(node.args[0].value,SPANISH)

    def test_locales_change_only_interface_not_configuration(self):
        code='''
import json,tempfile
from pathlib import Path
from app import QApplication,Editor
from i18n import install_qt_translations
from config_model import validate
from PySide6.QtWidgets import QMessageBox
q=QApplication([]);install_qt_translations(q)
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'test.conf';source='# Mi nota\\nfps\\nfont_size=28\\nvulkan_present_mode=mailbox\\n';p.write_text(source)
 w=Editor(p)
 assert w.text()==source and not w.dirty()
 e,c,k=w.controls['vulkan_present_mode'];assert c.currentData()=='mailbox'
 box=QMessageBox();box.setStandardButtons(QMessageBox.Yes|QMessageBox.No)
 try:validate('bad key=1')
 except ValueError as exc:error=str(exc)
 print(json.dumps({'tab':w.tabs.tabText(0),'error':error,'yes':box.button(QMessageBox.Yes).text(),'data':c.currentData()}))
 w.hide()
'''
        results={}
        for locale in ('C','en_US.UTF-8','es_UY.UTF-8','de_DE.UTF-8'):
            env=dict(os.environ,QT_QPA_PLATFORM='offscreen',LC_ALL=locale,LANGUAGE='')
            run=subprocess.run([sys.executable,'-c',code],cwd=ROOT,env=env,text=True,capture_output=True,check=True)
            results[locale]=json.loads(run.stdout)
        self.assertEqual(results['C'],results['en_US.UTF-8'])
        self.assertEqual(results['C'],results['de_DE.UTF-8'])
        self.assertEqual(results['C']['tab'],'Appearance')
        self.assertIn('invalid option',results['C']['error'])
        self.assertEqual(results['es_UY.UTF-8']['tab'],'Apariencia')
        self.assertIn('inválido',results['es_UY.UTF-8']['error'])
        self.assertIn('Yes',results['C']['yes'])
        self.assertIn('Sí',results['es_UY.UTF-8']['yes'])

if __name__=='__main__':unittest.main()
