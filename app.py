#!/usr/bin/python
"""Editor visual de configuraciones de MangoHud."""
from i18n import tr, install_qt_translations
import sys
from pathlib import Path
from html import escape
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QColor, QFont, QKeySequence, QAction, QIcon, QPixmap, QPainter
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QComboBox, QCheckBox, QLineEdit,
    QSpinBox, QDoubleSpinBox, QFormLayout, QScrollArea, QTabWidget, QPlainTextEdit,
    QFileDialog, QMessageBox, QColorDialog, QFrame, QSplitter, QListWidget, QListWidgetItem, QAbstractItemView, QInputDialog, QToolButton, QStyle)
from config_model import values, update, validate, save_config, generated_header, profile_path, delete_profile
from layout_model import blocks, reorder
from preview import table_preview, RealPreview, FitPreview, number
from initial_settings import config_home, neutral_settings, initial_settings, default_log_folder

BASE = Path(__file__).resolve().parent
GLOBAL = config_home() / 'MangoHud/MangoHud.conf'
INITIAL = config_home() / 'mangohud-panel/initial.conf'
SUGGESTED = BASE / 'suggested.conf'
PROFILES = GLOBAL.parent / 'profiles'
# Cada control conserva su opción tal como está hasta que el usuario la modifica.
SCHEMA = {
 tr('Appearance'): [
  ('position',tr('Position'),'choice',['top-left','top-center','top-right','middle-left','middle-right','bottom-left','bottom-center','bottom-right']),
  ('font_size',tr('Font size'),'int',(8,80)),
  ('background_alpha',tr('Background opacity'),'float',(0.,1.)),
  ('round_corners',tr('Rounded corners'),'int',(0,50)),
  ('table_columns',tr('Columns'),'int',(1,10)),
  ('background_color',tr('Background'),'color',None),('text_color',tr('Text'),'color',None),
  ('gpu_color',tr('GPU label'),'color',None),('cpu_color',tr('CPU label'),'color',None),
  ('vram_color',tr('Video memory'),'color',None),('ram_color',tr('RAM'),'color',None),
  ('gpu_text',tr('GPU label text'),'text',None),('cpu_text',tr('CPU label text'),'text',None),
  ('no_display',tr('Start hidden'),'bool',None),('legacy_layout',tr('Legacy layout'),'choice',['0','1'])],
 tr('Metrics'): [
  (key,label,'bool',None) for key,label in [
   ('fps',tr('Frames per second')),('frametime',tr('Frame time')),
   ('gpu_stats',tr('GPU usage')),('gpu_core_clock',tr('GPU clock')),
   ('gpu_mem_clock',tr('GPU memory clock')),('gpu_temp',tr('GPU temperature')),
   ('gpu_power',tr('GPU power')),('vram',tr('VRAM usage')),('vulkan_driver',tr('Vulkan driver')),
   ('cpu_stats',tr('CPU usage')),('cpu_mhz',tr('CPU clock')),('cpu_temp',tr('CPU temperature')),
   ('cpu_power',tr('CPU power')),('ram',tr('RAM usage')),('resolution',tr('Resolution')),('gamemode',tr('GameMode status'))]
  ] + [('graphs',tr('Graphs (one per line)'),'graphs',None),
   ('gpu_list',tr('GPU indices'),'text',None)],
 tr('FPS and synchronization'): [
  ('fps_limit',tr('FPS limits, comma-separated (0 = unlimited)'),'limits',None),
  ('fps_limit_method',tr('Limiter timing'),'choice',['early','late']),
  ('vsync','VSync Vulkan','choice',[(tr('Do not override'),'-1'),(tr('Adaptive'),'0'),(tr('Disabled'),'1'),('Mailbox','2'),(tr('Enabled'),'3')]),
  ('gl_vsync','VSync OpenGL','choice',[(tr('Do not override'),'-2'),(tr('Adaptive'),'-1'),(tr('Disabled'),'0'),(tr('Every refresh'),'1'),(tr('Every 2 refreshes'),'2')]),
  ('fps_color_change',tr('Color FPS by thresholds'),'bool',None),
  ('fps_value',tr('FPS thresholds'),'text',None),('fps_color',tr('FPS colors (comma-separated hex)'),'colors',None),
  ('gpu_load_change',tr('Color GPU load'),'bool',None),('gpu_load_value',tr('GPU thresholds (%)'),'text',None),
  ('gpu_load_color',tr('GPU load colors'),'colors',None),
  ('cpu_load_change',tr('Color CPU load'),'bool',None),('cpu_load_value',tr('CPU thresholds (%)'),'text',None),
  ('cpu_load_color',tr('CPU load colors'),'colors',None)],
 tr('Shortcuts and logging'): [
  ('toggle_hud',tr('Show / hide HUD'),'text',None),('toggle_logging',tr('Start / stop logging'),'text',None),
  ('reload_cfg',tr('Reload configuration'),'text',None),
  ('output_folder',tr('Log folder'),'folder',None),('log_duration',tr('Logging duration (seconds)'),'int',(0,86400)),
  ('log_interval',tr('Logging interval (milliseconds)'),'int',(1,60000)),
  ('blacklist',tr('Excluded applications (comma-separated)'),'text',None)]}

# Valores legibles en la interfaz; los códigos se guardan únicamente en el archivo.
COLORS = [(tr('White'),'FFFFFF'), (tr('Black'),'000000'), (tr('Charcoal'),'020202'),
          (tr('Emerald green'),'2E9762'), (tr('Sky blue'),'2E97CB'), (tr('Violet'),'AD64C1'),
          (tr('Pink'),'C26693'), (tr('Mint'),'83DFBC'), (tr('Red'),'CC0000'),
          (tr('Orange'),'FFAA7F'), (tr('Yellow'),'FDFD09'), (tr('Light gray'),'B8C4CC')]
PALETTES = [(tr('White → orange → red'),'FFFFFF,FFAA7F,CC0000'),
            (tr('Red → yellow → green'),'B22222,FDFD09,39F900'),
            (tr('Blue → yellow → orange'),'56B4E9,F0E442,E69F00'),
            (tr('Mint → blue → violet'),'83DFBC,2E97CB,AD64C1'),
            (tr('Solid white'),'FFFFFF,FFFFFF,FFFFFF')]
PRESETS = {
 'position': [(tr('Top · left'),'top-left'),(tr('Top · center'),'top-center'),(tr('Top · right'),'top-right'),
              (tr('Middle · left'),'middle-left'),(tr('Middle · right'),'middle-right'),
              (tr('Bottom · left'),'bottom-left'),(tr('Bottom · center'),'bottom-center'),(tr('Bottom · right'),'bottom-right')],
 'font_size': [(f'{n} px',str(n)) for n in (12,14,16,18,20,22,24,26,28,30,32,36,40,48,56,64)],
 'background_alpha': [(f'{n} %',str(n/100)) for n in range(0,101,10)],
 'round_corners': [(tr('Square corners'),'0'),(tr('Subtle · 5 px'),'5'),(tr('Medium · 10 px'),'10'),(tr('Wide · 15 px'),'15'),(tr('Very wide · 20 px'),'20'),(tr('Maximum · 30 px'),'30')],
 'table_columns': [(tr('{0} column').format(n) + ('s' if n!=1 else ''),str(n)) for n in range(1,7)],
 'legacy_layout': [(tr('Modern'),'0'),(tr('Classic'),'1')],
 'gpu_list': [(tr('First GPU'),'0'),(tr('Second GPU'),'1'),(tr('First and second'),'0,1')],
 'fps_limit': [(tr('Unlimited'),'0')] + [(f'{n} FPS',str(n)) for n in (30,40,60,75,90,120,144,165,180,240,360,500)] + [(tr('Cycle: 60 / 120 / 180 FPS'),'60,120,180')],
 'fps_limit_method': [(tr('End of frame'),'late'),(tr('Start of frame'),'early')],
 'fps_value': [('30 / 60 FPS','30,60'),('60 / 120 FPS','60,120'),('90 / 144 FPS','90,144'),('120 / 180 FPS','120,180')],
 'gpu_load_value': [('50 / 90 %','50,90'),('40 / 80 %','40,80'),('60 / 95 %','60,95')],
 'cpu_load_value': [('50 / 90 %','50,90'),('40 / 80 %','40,80'),('60 / 95 %','60,95')],
 'log_duration': [(tr('No fixed duration'),'0')] + [(tr('{0} seconds').format(n),str(n)) for n in (10,15,30,60,120,300,600)],
 'log_interval': [(f'{n} ms',str(n)) for n in (10,50,100,250,500,1000,2000)],
}
# Combinaciones habituales; se muestran nombres legibles y se guardan nombres X11.
SHORTCUTS = [(f'{label} + F{n}',f'{key}+F{n}')
             for label,key in [(tr('Right Shift'),'Shift_R'),(tr('Left Shift'),'Shift_L'),
                               (tr('Right Ctrl'),'Control_R'),(tr('Left Ctrl'),'Control_L'),
                               (tr('Left Alt'),'Alt_L')]
             for n in (1,2,3,4,5,6,9,10,11,12)]
for key,preferred in [('toggle_hud','Shift_R+F1'),('toggle_logging','Shift_L+F2'),('reload_cfg','Shift_L+F4')]:
    PRESETS[key]=sorted(SHORTCUTS,key=lambda option:option[1]!=preferred)

from options_084 import extend_schema, LAYOUT_EXTRA
extend_schema(SCHEMA, PRESETS, SHORTCUTS)

COLOR_KEYS = {key for fields in SCHEMA.values() for key,_,kind,_ in fields if kind in ('color','colors')}
for fields in SCHEMA.values():
    for i,(key,label,kind,opts) in enumerate(fields):
        if kind in ('color','colors'):
            fields[i]=(key, tr('FPS palette') if key=='fps_color' else label, 'choice', COLORS if kind=='color' else PALETTES)
        elif key in PRESETS:
            fields[i]=(key, tr('FPS limit') if key=='fps_limit' else label, 'choice', PRESETS[key])



# La posición y la estructura pertenecen a la misma pestaña.
layout_fields=[field for field in SCHEMA[tr('Appearance')] if field[0] in ('position','table_columns','legacy_layout')]
SCHEMA[tr('Appearance')]=[field for field in SCHEMA[tr('Appearance')] if field[0] not in ('position','table_columns','legacy_layout')]
layout_fields += [
 ('offset_x',tr('Horizontal offset'),'choice',[(f'{n:+d} px' if n else tr('No offset'),str(n)) for n in (0,10,20,30,50,100,200,-20,-50,-100,-200)]),
 ('offset_y',tr('Vertical offset'),'choice',[(f'{n:+d} px' if n else tr('No offset'),str(n)) for n in (0,10,20,30,50,100,200,-20,-50,-100,-200)]),
 ('width',tr('HUD width'),'choice',[(tr('Automatic'),'0')]+[(f'{n} px',str(n)) for n in (200,250,300,350,400,500,600,800)]),
 ('cellpadding_y',tr('Vertical spacing'),'choice',[(tr('Tight'),'-0.085'),(tr('No extra spacing'),'0'),(tr('Subtle'),'0.1'),(tr('Medium'),'0.2'),(tr('Wide'),'0.35')]),
 ('hud_no_margin',tr('Remove inner margins'),'bool',None),
 ('hud_compact',tr('Compact layout'),'bool',None),
 ('horizontal',tr('Horizontal layout'),'bool',None)]
SCHEMA={tr('Appearance'):SCHEMA[tr('Appearance')], tr('Metrics'):SCHEMA[tr('Metrics')],
        tr('Layout'):layout_fields + LAYOUT_EXTRA,
        **{name:fields for name,fields in SCHEMA.items() if name not in (tr('Appearance'),tr('Metrics'))}}

def swatch(value):
    colors=value.split(',');pixmap=QPixmap(72,18);pixmap.fill(Qt.transparent)
    painter=QPainter(pixmap)
    for i,color in enumerate(colors):
        painter.fillRect(i*72//len(colors),0,72//len(colors)+1,18,QColor('#'+color))
    painter.end()
    return QIcon(pixmap)


class Editor(QMainWindow):
    def __init__(self, path=GLOBAL, initial_text=None):
        super().__init__()
        self.path = Path(path)
        self.initial_text = neutral_settings() if initial_text is None else initial_text
        self.original = b''
        self.loading = False
        self.controls = {}
        self.real_preview = RealPreview(self)
        self.setWindowTitle('MangoHud Panel')
        self.resize(1190, 850)
        root = QWidget(); self.setCentralWidget(root)
        layout = QVBoxLayout(root); layout.setContentsMargins(24,20,24,16); layout.setSpacing(12)
        heading = QLabel('MangoHud <span style="color:#83dfbc">Panel</span>')
        heading.setObjectName('heading'); layout.addWidget(heading)
        bar = QHBoxLayout()
        self.profiles = QComboBox()
        files = sorted(GLOBAL.parent.glob('*.conf')) + sorted(PROFILES.glob('*.conf'))
        if GLOBAL in files: files.remove(GLOBAL); files.insert(0,GLOBAL)
        for f in files: self.profiles.addItem(self.profile_label(f), str(f))
        self.profiles.addItem(tr('Suggested by MangoHud Panel'),str(SUGGESTED))
        bar.addWidget(self.profiles,1)
        for label, slot in [(tr('Save as profile…'),self.save_profile),(tr('Open…'),self.open_file),(tr('Reload'),self.reload),(tr('Initial settings'),self.defaults)]:
            b=self.action_button(label); b.clicked.connect(slot); bar.addWidget(b)
        layout.addLayout(bar)
        self.path_label=QLabel(); self.path_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.path_label.setObjectName('muted');layout.addWidget(self.path_label)
        split=QSplitter();layout.addWidget(split,1)
        self.tabs=QTabWidget();split.addWidget(self.tabs)
        for tab,fields in SCHEMA.items():
            scroll=QScrollArea();scroll.setWidgetResizable(True)
            page=QWidget();form=QFormLayout(page);form.setContentsMargins(16,16,16,16);form.setSpacing(16)
            form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
            if tab==tr('Layout'):
                hint=QLabel(tr('Drag blocks to reorder them, or use Move up / Move down.\nTemperatures and clocks stay within GPU / CPU. Graphs are separate blocks.'))
                hint.setWordWrap(True);form.addRow(hint)
                self.layout_note=QLabel();self.layout_note.setWordWrap(True);form.addRow(self.layout_note)
                self.order_list=QListWidget();self.order_list.setMinimumHeight(260)
                self.order_list.setDragDropMode(QAbstractItemView.InternalMove)
                self.order_list.setDefaultDropAction(Qt.MoveAction)
                self.order_list.setSelectionMode(QAbstractItemView.SingleSelection)
                self.order_list.setAccessibleName(tr('HUD block order'))
                self.order_list.model().rowsMoved.connect(lambda *_:QTimer.singleShot(0,self.apply_order))
                form.addRow(self.order_list)
                buttons=QWidget();buttons_box=QHBoxLayout(buttons);buttons_box.setContentsMargins(0,0,0,0)
                for label,direction in [(tr('↑ Move up'),-1),(tr('↓ Move down'),1)]:
                    button=self.action_button(label);button.clicked.connect(lambda _checked=False,d=direction:self.move_block(d));buttons_box.addWidget(button)
                form.addRow(buttons)
            for key,label,kind,opts in fields:
                self.make_control(form,key,label,kind,opts)
            scroll.setWidget(page);self.tabs.addTab(scroll,tab)
        self.raw=QPlainTextEdit();self.raw.setFont(QFont('monospace',11));self.raw.textChanged.connect(self.raw_changed)
        rawpage=QWidget();rawlayout=QVBoxLayout(rawpage)
        note=QLabel(tr('Full configuration. Additional options, comments and repeated lines are preserved.\nValidation checks basic syntax, not every MangoHud value.'));note.setWordWrap(True)
        rawlayout.addWidget(note);rawlayout.addWidget(self.raw);self.tabs.addTab(rawpage,tr('Full configuration'))
        side=QWidget();side.setMinimumWidth(320);sl=QVBoxLayout(side);sl.setContentsMargins(18,12,0,0)
        label=QLabel(tr('PREVIEW'));label.setObjectName('section');sl.addWidget(label)
        hint=QLabel(tr('Adaptive mockup · sample data'));hint.setWordWrap(True);hint.setObjectName('muted');sl.addWidget(hint)
        self.preview=FitPreview();sl.addWidget(self.preview,1)
        demos=QHBoxLayout();demos.setSpacing(6);demos.addWidget(QLabel(tr('Test with')));self.demo_choice=QComboBox()
        self.demo_choice.addItem('Vulkan · vkcube','vkcube');self.demo_choice.addItem('OpenGL · glxgears','glxgears');demos.addWidget(self.demo_choice,1)
        self.demo_choice.setCurrentIndex(self.demo_choice.findData('glxgears'))
        run=self.action_button(tr('Start preview'));run.clicked.connect(self.run_preview);demos.addWidget(run)
        stop=self.action_button(tr('Stop preview'));stop.clicked.connect(self.real_preview.stop);demos.addWidget(stop)
        sl.addLayout(demos)
        self.demo_status=QLabel();self.demo_status.hide();self.demo_status.setWordWrap(True);self.demo_status.setMaximumHeight(46);self.demo_status.setObjectName('muted');sl.addWidget(self.demo_status)
        self.real_preview.status.connect(self.show_demo_status)
        split.setChildrenCollapsible(False);split.setHandleWidth(8)
        split.addWidget(side);split.setStretchFactor(0,2);split.setStretchFactor(1,1);split.setSizes([730,360])
        bottom=QHBoxLayout();self.state=QLabel();self.state.setWordWrap(True);bottom.addWidget(self.state,1)
        self.delete_button=self.action_button(tr('Delete profile'));self.delete_button.clicked.connect(self.remove_profile)
        bottom.addWidget(self.delete_button)
        export=self.action_button(tr('Export copy…'));export.clicked.connect(self.export);bottom.addWidget(export)
        self.save_button=self.action_button(tr('Save changes'));self.save_button.setObjectName('primary');self.save_button.clicked.connect(self.save);bottom.addWidget(self.save_button);layout.addLayout(bottom)
        self.profiles.currentIndexChanged.connect(self.select_profile)
        action=QAction(self);action.setShortcut(QKeySequence.Save);action.triggered.connect(self.save);self.addAction(action)
        self.load(self.path)

    def action_button(self,label):
        icons={
            tr('Save as profile…'):'profile', tr('Open…'):'open', tr('Reload'):'reload',
            tr('Initial settings'):'reset', tr('Save changes'):'save',
            tr('Export copy…'):'export', tr('Delete profile'):'delete',
            tr('Start preview'):'play', tr('Stop preview'):'stop', tr('↑ Move up'):'up',
            tr('↓ Move down'):'down', tr('Choose…'):'open', tr('Color…'):'color'}
        button=QToolButton();button.setToolButtonStyle(Qt.ToolButtonIconOnly)
        button.setIcon(QIcon(str(BASE/'assets/actions'/(icons[label]+'.svg'))))
        button.setIconSize(QSize(22,22));button.setFixedSize(38,38)
        button.setToolTip(label);button.setAccessibleName(label)
        return button

    def make_control(self, form, key, label, kind, opts):
        row=QWidget();box=QHBoxLayout(row);box.setContentsMargins(0,0,0,0)
        enabled=QCheckBox();enabled.setToolTip(tr('Set ')+key+tr(' in this file'));enabled.setAccessibleName(tr('Set ')+label)
        if kind=='bool':
            w=QCheckBox(label);form.addRow(w)
            self.controls[key]=(w,w,kind);w.toggled.connect(lambda _v,k=key:self.change(k));return
        box.addWidget(enabled)
        if kind=='int':w=QSpinBox();w.setRange(*opts)
        elif kind=='float':w=QDoubleSpinBox();w.setRange(*opts);w.setSingleStep(.05);w.setDecimals(2)
        elif kind=='choice':
            w=QComboBox()
            for v in opts:
                text,data=v if isinstance(v,tuple) else (v,v)
                if key in COLOR_KEYS:w.addItem(swatch(data),text,data)
                else:w.addItem(text,data)
        elif kind=='graphs':w=QPlainTextEdit();w.setMaximumHeight(85);w.setPlaceholderText('gpu_load\ncpu_load')
        else:w=QLineEdit()
        tip = (tr('Overrides Vulkan VSync. Available modes depend on the driver.')
               if key=='vulkan_present_mode' else key)
        w.setToolTip(tip);w.setAccessibleName(label);box.addWidget(w,1)
        if kind in ('color','folder','file'):
            button=self.action_button(tr('Color…') if kind=='color' else tr('Choose…'))
            button.clicked.connect(lambda _v=False,k=key:self.pick(k));box.addWidget(button)
        form.addRow(label,row);self.controls[key]=(enabled,w,kind)
        enabled.toggled.connect(lambda _v,k=key:self.change(k))
        signal=(w.valueChanged if kind in ('int','float') else w.currentIndexChanged if kind=='choice'
                else w.textChanged if kind=='graphs' else w.textEdited)
        signal.connect(lambda *_args,k=key:self.change(k))

    def text(self):return self.raw.toPlainText()
    def dirty(self):return self.text().encode()!=self.original

    def sync(self):
        self.loading=True
        try:
            for key,(enabled,w,kind) in self.controls.items():
                vals=values(self.text(),key);enabled.setChecked(bool(vals) and (kind!='bool' or vals[-1] not in ('0','false')))
                if kind=='bool':continue
                w.setEnabled(bool(vals));v=vals[-1] if vals and vals[-1] is not None else ''
                if kind=='choice':
                    i=w.findData(v)
                    if i<0 and vals:
                        if key in COLOR_KEYS:w.addItem(swatch(v),tr('Current color') if ',' not in v else tr('Current palette'),v)
                        else:w.addItem(tr('Current value · ')+v,v)
                        i=w.count()-1
                    w.setCurrentIndex(max(0,i))
                    enabled.setEnabled(w.count()>0)
                elif kind in ('int','float'):
                    try:
                        n=float(v) if kind=='float' else int(v)
                        if n<w.minimum():w.setMinimum(n)
                        if n>w.maximum():w.setMaximum(n)
                        w.setValue(n)
                    except ValueError:pass
                elif kind=='graphs':w.setPlainText('\n'.join(x or '' for x in vals))
                else:w.setText(str(default_log_folder()) if key=='output_folder' and not vals else v)
        finally:self.loading=False
        self.refresh()

    def change(self,key):
        if self.loading:return
        enabled,w,kind=self.controls[key];repl=[]
        if enabled.isChecked():
            if kind=='bool':repl=[None]
            elif kind=='choice':repl=[str(w.currentData())]
            elif kind in ('int','float'):repl=[str(w.value())]
            elif kind=='graphs':repl=[line.strip() for line in w.toPlainText().splitlines() if line.strip()]
            else:repl=[w.text().strip()]
        if kind=='bool' and not enabled.isChecked():repl=['0']
        if kind!='bool':w.setEnabled(enabled.isChecked())
        self.loading=True;self.raw.setPlainText(update(self.text(),key,repl));self.loading=False
        self.refresh()

    def raw_changed(self):
        if not self.loading:self.sync()

    def pick(self,key):
        enabled,w,kind=self.controls[key]
        if kind=='color':
            color=QColorDialog.getColor(QColor('#'+w.text()),self,tr('Choose color'))
            if not color.isValid():return
            value=color.name().lstrip('#').upper()
        elif kind=='file':
            value,_=QFileDialog.getOpenFileName(self,tr('Choose font'),w.text() or str(Path.home()),tr('Fonts (*.ttf *.otf *.ttc);;All files (*)'))
            if not value:return
        else:
            value=QFileDialog.getExistingDirectory(self,tr('Log folder'),w.text() or str(Path.home()))
            if not value:return
        self.loading=True;enabled.setChecked(True);w.setText(value);self.loading=False;self.change(key)

    def refresh(self):
        text=self.text();dirty=self.dirty();self.save_button.setEnabled(self.path==SUGGESTED or dirty or generated_header(text).encode()!=self.original)
        self.sync_order()
        self.setWindowTitle(('● ' if dirty else '')+'MangoHud Panel')
        self.state.setText(tr('Unsaved changes') if dirty else tr('No changes · active configuration unchanged'))
        def val(k,default=''):
            v=values(text,k);return v[-1] if v and v[-1] is not None else default
        def color(k,default):
            v=val(k,default);return '#'+v if len(v)==6 and all(c in '0123456789abcdefABCDEF' for c in v) else '#'+default
        def active(k):
            v=values(text,k);return bool(v) and v[-1] not in ('0','false')
        markup,columns,gap=table_preview(text)
        size=max(10,min(26,number(text,'font_size',24)*.7));radius=max(0,min(1000,number(text,'round_corners',0)));alpha=max(0,min(1,number(text,'background_alpha',.5)))
        bg=QColor(color('background_color','020202'))
        self.preview.set_preview(markup,size,bg.name(),alpha,0 if active('hud_no_margin') else 10,radius)

    def sync_order(self):
        if not hasattr(self,'order_list'):return
        current=self.order_list.currentRow()
        data=blocks(self.text())
        signature=[(i,k,v,label) for i,k,v,label in data]
        if getattr(self,'order_signature',None)!=signature:
            self.order_list.blockSignals(True);self.order_list.clear()
            for index,key,value,label in data:
                item=QListWidgetItem('↕  '+label);item.setData(Qt.UserRole,index)
                item.setToolTip(key + ('='+value if value else ''));self.order_list.addItem(item)
            self.order_list.setCurrentRow(min(max(0,current),len(data)-1));self.order_list.blockSignals(False)
            self.order_signature=signature
        legacy=values(self.text(),'legacy_layout')
        enabled=bool(legacy) and legacy[-1] in ('0','false')
        self.layout_note.setText(tr('Custom order enabled.') if enabled else tr('Moving a block enables the modern layout to follow this order.'))

    def move_block(self,direction):
        row=self.order_list.currentRow();target=row+direction
        if row<0 or target<0 or target>=self.order_list.count():return
        item=self.order_list.takeItem(row);self.order_list.insertItem(target,item)
        self.order_list.setCurrentRow(target);self.apply_order()

    def apply_order(self):
        if self.loading:return
        indexes=[self.order_list.item(i).data(Qt.UserRole) for i in range(self.order_list.count())]
        try:new=reorder(self.text(),indexes)
        except ValueError:
            self.order_signature=None;self.sync_order();return
        if new==self.text():return
        new=update(new,'legacy_layout',['0'])
        self.loading=True;self.raw.setPlainText(new);self.loading=False
        self.order_signature=None;self.sync()

    def permit_discard(self):
        return not self.dirty() or QMessageBox.question(self,tr('Unsaved changes'),tr('Discard unsaved changes?'),QMessageBox.Discard|QMessageBox.Cancel,QMessageBox.Cancel)==QMessageBox.Discard

    def load(self,path):
        try:
            if Path(path)==GLOBAL and not Path(path).exists():
                data=None;text=self.initial_text
            else:
                data=Path(path).read_bytes();text=data.decode('utf-8')
        except (OSError,UnicodeError) as e:QMessageBox.critical(self,tr('Could not open'),str(e));return
        self.path=Path(path);self.original=data;self.loading=True;self.raw.setPlainText(text);self.loading=False
        self.path_label.setText(tr('Built-in profile · Save creates your own copy') if self.path==SUGGESTED else str(self.path));self.profiles.blockSignals(True)
        i=self.profiles.findData(str(self.path))
        if i<0:self.profiles.addItem(self.profile_label(self.path),str(self.path));i=self.profiles.count()-1
        self.profiles.setCurrentIndex(i);self.profiles.blockSignals(False);self.sync()
        self.order_list.setCurrentRow(0);self.order_list.scrollToTop()
        removable=self.path.parent.resolve()==PROFILES.resolve() and not self.path.is_symlink()
        self.delete_button.setEnabled(removable)
        self.delete_button.setToolTip(tr('Delete profile «')+self.path.stem+'»' if removable else tr('The global configuration and external files cannot be deleted here'))

    def select_profile(self):
        target=self.profiles.currentData()
        if target and self.permit_discard():self.load(target)
        else:
            self.profiles.blockSignals(True);self.profiles.setCurrentIndex(self.profiles.findData(str(self.path)));self.profiles.blockSignals(False)

    def open_file(self):
        if not self.permit_discard():return
        path,_=QFileDialog.getOpenFileName(self,tr('Open configuration'),str(GLOBAL.parent),tr('MangoHud (*.conf);;All files (*)'))
        if path:self.load(path)

    def reload(self):
        if self.permit_discard():self.load(self.path)

    def defaults(self):
        if QMessageBox.question(self,tr('Initial settings'),tr('Load the initial configuration into this draft? It will not take effect until you save.'),QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        self.raw.setPlainText(self.initial_text)

    def checked_text(self):
        import re
        text=validate(self.text())
        for tab in SCHEMA.values():
            for key,_label,kind,_opts in tab:
                for v in values(text,key):
                    if kind in ('color','colors') and (v is None or any(not re.fullmatch('[0-9a-fA-F]{6}',c.strip()) for c in v.split(','))):raise ValueError(tr('{0}: use six-digit hexadecimal colors without #.').format(key))
                    if kind=='limits' and (v is None or any(not re.fullmatch(r'\d+',s.strip()) for s in v.split(','))):raise ValueError(tr('fps_limit: use comma-separated integers; 0 means unlimited.'))
        return text

    def save(self):
        if self.path==SUGGESTED:
            self.save_profile();return
        if generated_header(self.text()).encode()==self.original:return
        try:self.original,backup=save_config(self.path,self.checked_text(),self.original)
        except (OSError,ValueError,RuntimeError) as e:QMessageBox.warning(self,tr('Could not save'),str(e));return
        self.loading=True;self.raw.setPlainText(self.original.decode('utf-8'));self.loading=False
        self.sync();self.state.setText(tr('Saved with backup: ')+str(backup))
        QMessageBox.information(self,tr('Configuration saved'),
            tr('Configuration saved successfully.\n\nFile: ')+str(self.path)+tr('\n\nA backup of the previous version was created.'))

    @staticmethod
    def profile_label(path):
        path=Path(path)
        if path==SUGGESTED:return tr('Suggested by MangoHud Panel')
        if path==GLOBAL:return 'Global · MangoHud.conf'
        if path.parent==PROFILES:return tr('Profile · ')+path.stem
        return path.name

    def show_demo_status(self,message):
        self.demo_status.setText(message);self.demo_status.setVisible(bool(message))

    def remove_profile(self):
        if self.path.parent.resolve()!=PROFILES.resolve() or self.path.is_symlink():return
        target=self.path
        warning=tr('Delete profile «{0}»? A copy will be kept in backups.').format(target.stem)
        if self.dirty():warning+=tr('\n\nUnsaved changes will be discarded.')
        if QMessageBox.question(self,tr('Delete profile'),warning,QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
        try:backup=delete_profile(target,PROFILES,self.original)
        except (OSError,ValueError,RuntimeError) as error:
            QMessageBox.warning(self,tr('Could not delete'),str(error));return
        self.profiles.blockSignals(True)
        index=self.profiles.findData(str(target))
        if index>=0:self.profiles.removeItem(index)
        self.profiles.blockSignals(False)
        self.load(GLOBAL)
        self.state.setText(tr('Profile deleted · backup: ')+str(backup))

    def save_profile(self):
        try:text=self.checked_text()
        except ValueError as error:
            QMessageBox.warning(self,tr('Check the configuration'),str(error));return
        name,accepted=QInputDialog.getText(self,tr('Save as profile'),
            tr('Profile name (for example: Compact, Full or Competitive):'),
            text=tr('Suggested') if self.path==SUGGESTED else self.path.stem if self.path.parent==PROFILES else '')
        if not accepted:return
        try:target=profile_path(PROFILES,name)
        except ValueError as error:
            QMessageBox.warning(self,tr('Invalid name'),str(error));return
        try:expected=target.read_bytes() if target.exists() else None
        except OSError as error:
            QMessageBox.warning(self,tr('Could not save profile'),str(error));return
        if expected is not None:
            answer=QMessageBox.question(self,tr('Profile already exists'),
                tr('Replace profile «{0}»? The previous version will be backed up.').format(target.stem),
                QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
            if answer!=QMessageBox.Yes:return
        try:save_config(target,text,expected)
        except (OSError,ValueError,RuntimeError) as error:
            QMessageBox.warning(self,tr('Could not save profile'),str(error));return
        self.load(target)
        self.state.setText(tr('Profile saved: ')+target.stem+tr(' · Global configuration unchanged.'))

    def export(self):
        try:text=self.checked_text()
        except ValueError as e:QMessageBox.warning(self,tr('Check the configuration'),str(e));return
        name,_=QFileDialog.getSaveFileName(self,tr('Export copy'),str(Path.home()/'MangoHud-personal.conf'),'MangoHud (*.conf)')
        if not name:return
        if Path(name).resolve()==self.path.resolve():self.save();return
        try:
            target=Path(name);save_config(target,text,target.read_bytes() if target.exists() else None)
            self.state.setText(tr('Copy exported: ')+name)
        except (OSError,ValueError,RuntimeError) as e:QMessageBox.warning(self,tr('Could not export'),str(e))

    def run_preview(self):
        try:self.real_preview.start(self.checked_text(),self.demo_choice.currentData())
        except (OSError,ValueError,RuntimeError) as error:QMessageBox.warning(self,tr('Could not start preview'),str(error))

    def closeEvent(self,event):
        if self.permit_discard():
            self.real_preview.stop();event.accept()
        else:event.ignore()

STYLE='''
QWidget { background:#172127; color:#e3ecee; font-size:13px; }
QLabel#heading { font-size:30px; font-weight:700; }
QLabel#muted { color:#9dafb7; font-size:12px; }
QLabel#section { color:#83dfbc; font-weight:700; letter-spacing:2px; }
QPushButton { background:#293940; border:1px solid #42545d; border-radius:6px; padding:9px 12px; }
QPushButton:hover { background:#354a53; } QPushButton#primary { background:#83dfbc; color:#10231c; font-weight:bold; }
QPushButton:disabled { background:#263238; color:#71838b; }
QLineEdit,QComboBox,QSpinBox,QDoubleSpinBox,QPlainTextEdit { background:#10191e; border:1px solid #42545d; border-radius:4px; padding:6px; selection-background-color:#366857; }
QTabWidget::pane { border:1px solid #354750; border-radius:5px; }
QTabBar::tab { padding:10px 9px; background:#213038; } QTabBar::tab:selected { color:#83dfbc; border-bottom:2px solid #83dfbc; }
QScrollArea { border:0; } QCheckBox { spacing:8px; } QCheckBox::indicator { width:17px; height:17px; }
QListWidget { background:#10191e; border:1px solid #42545d; border-radius:5px; }
QListWidget::item { padding:9px; border-bottom:1px solid #24363e; }
QListWidget::item:selected { background:#315d50; color:#ffffff; }
QToolButton { background:#293940; border:1px solid #42545d; border-radius:6px; padding:4px; }
QToolButton:hover { background:#414141; border-color:#dddddd; }
QToolButton#primary { background:#414141; border-color:#aaaaaa; }
QToolButton:disabled { background:#263238; border-color:#304048; }
QToolTip { background:#30434b; color:white; }
'''

def main():
    QApplication.setAttribute(Qt.AA_DontUseNativeDialogs)
    app=QApplication(sys.argv);install_qt_translations(app);app.setApplicationName('mangohud-panel');app.setDesktopFileName('mangohud-panel');app.setWindowIcon(QIcon(str(BASE/'assets/mangohud-panel.svg')));app.setStyle('Fusion');app.setStyleSheet(STYLE)
    try:
        initial=initial_settings(GLOBAL,INITIAL)
    except (OSError,UnicodeError) as error:
        QMessageBox.critical(None,tr('Could not prepare initial settings'),str(error))
        return 1
    window=Editor(Path(sys.argv[1]) if len(sys.argv)>1 else GLOBAL,initial_text=initial);window.show()
    sys.exit(app.exec())

if __name__=='__main__':sys.exit(main())
