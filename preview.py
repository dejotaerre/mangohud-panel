"""Maqueta por celdas y proceso aislado para comprobar el HUD real."""
from i18n import tr
import os
import math
import shutil
import tempfile
from pathlib import Path
from html import escape
from PySide6.QtCore import QObject,QProcess,QProcessEnvironment,Signal
from config_model import values,update
from layout_model import blocks


def value(text,key,default):
    vals=values(text,key)
    return vals[-1] if vals and vals[-1] is not None else default


def enabled(text,key):
    vals=values(text,key)
    return bool(vals) and vals[-1] not in ('0','false')


def number(text,key,default):
    try:
        result=float(value(text,key,str(default)))
        return result if math.isfinite(result) else default
    except ValueError:return default


def table_preview(text):
    columns=max(1,min(10,int(number(text,'table_columns',3))))
    size=max(10,min(26,number(text,'font_size',24)*.7))
    gap=max(0,round((max(-1,min(1000,number(text,'cellpadding_y',-.085)))+.085)*size*2))
    if enabled(text,'hud_compact'):gap=max(0,gap-2)
    rows=[]
    def color(key):
        v=value(text,key,'FFFFFF')
        return '#'+v if len(v)==6 and all(c in '0123456789abcdefABCDEF' for c in v) else '#FFFFFF'
    for _,key,v,label in blocks(text):
        color_key='text_color';cells=[label]
        if key in ('gpu_stats','cpu_stats'):
            prefix='gpu' if key=='gpu_stats' else 'cpu';color_key=prefix+'_color'
            cells=[value(text,prefix+'_text',prefix.upper()),'72 %' if prefix=='gpu' else '24 %']
            for option,sample in ([(prefix+'_temp','64 °C' if prefix=='gpu' else '58 °C'),
                ('gpu_core_clock' if prefix=='gpu' else 'cpu_mhz','2400 MHz' if prefix=='gpu' else '4800 MHz'),
                (prefix+'_power','115 W' if prefix=='gpu' else '62 W')]):
                if enabled(text,option):cells.append(sample)
        elif key=='vram':cells=['VRAM','6.2 GiB'];color_key='vram_color'
        elif key=='ram':cells=['RAM','12.4 GiB'];color_key='ram_color'
        elif key=='fps':cells=['FPS','120'];
        elif key=='resolution':cells=['2560 × 1440']
        elif key=='graphs':
            rows.append(f'<tr><td colspan="{columns}" style="padding: {gap}px 3px">{escape(label)}<br>▁▂▃▂▅▄▃▂▃▄▂▁</td></tr>');continue
        elif key=='exec':cells=[tr('Command output (not executed)')]
        # Las continuaciones de GPU/CPU reservan la columna de etiqueta.
        first=True
        while cells:
            reserve=not first and columns>1 and key in ('gpu_stats','cpu_stats')
            count=columns-int(reserve);chunk=cells[:count];cells=cells[count:]
            if reserve:chunk.insert(0,'')
            chunk+=['']*(columns-len(chunk))
            rows.append('<tr>'+''.join(f'<td style="padding:{gap}px 3px;color:{color(color_key)}">{escape(c).replace(" ", "&#160;")}</td>' for c in chunk)+'</tr>')
            first=False
    padding=0 if enabled(text,'hud_no_margin') else 10
    return f'<div style="margin:{padding}px"><table cellspacing="0" cellpadding="0">'+''.join(rows)+'</table></div>',columns,gap


class RealPreview(QObject):
    status=Signal(str)
    def __init__(self,parent=None):
        super().__init__(parent);self.process=None;self.directory=None;self.expected_stop=False

    def stop(self):
        if self.process is not None:
            self.expected_stop=True
            if self.process.state()!=QProcess.NotRunning:
                self.process.terminate()
                if not self.process.waitForFinished(1500):
                    self.process.kill();self.process.waitForFinished(1500)
            self.process.deleteLater();self.process=None
        if self.directory:
            shutil.rmtree(self.directory);self.directory=None
        self.status.emit(tr('Preview stopped.'))

    def start(self,text,demo):
        program=shutil.which(demo);wrapper=shutil.which('mangohud')
        if not program or not wrapper:raise RuntimeError(tr('Not installed: ')+(demo if not program else 'mangohud'))
        self.stop();self.expected_stop=False
        self.directory=Path(tempfile.mkdtemp(prefix='mangohud-preview-'))
        # La prueba muestra el HUD sin alterar el ajuste del perfil activo.
        draft=update(text,'no_display',['0']);draft=update(draft,'exec',[])
        for key in ('autostart_log','permit_upload','upload_log','upload_logs'):
            draft=update(draft,key,[])
        path=self.directory/'preview.conf';path.write_text(draft)
        env=QProcessEnvironment.systemEnvironment();env.remove('MANGOHUD_CONFIG')
        env.insert('MANGOHUD','1');env.insert('MANGOHUD_CONFIGFILE',str(path))
        process=QProcess(self);self.process=process
        process.setProcessEnvironment(env);process.setProcessChannelMode(QProcess.MergedChannels)
        self.output='';process.readyReadStandardOutput.connect(self.read_output)
        process.finished.connect(self.finished)
        args=[program,'--width','1000','--height','700'] if demo=='vkcube' else ['--dlsym',program,'-geometry','1000x700']
        process.start(wrapper,args)
        if not process.waitForStarted(3000):
            error=process.errorString();self.stop();raise RuntimeError(error)
        self.status.emit(tr('Preview started · no changes saved. After changing options, click “Start preview” to open a new preview.'))

    def read_output(self):
        if self.process:self.output=(self.output+bytes(self.process.readAllStandardOutput()).decode(errors='replace'))[-8000:]

    def finished(self,code,_status):
        if self.expected_stop:return
        self.read_output()
        if code:self.status.emit(tr('The demo exited with an error: ')+self.output[-900:])
        else:self.status.emit(tr('Preview stopped. You can start another using the current draft.'))


from PySide6.QtCore import QSize
from PySide6.QtGui import QTextDocument, QPainter, QColor, QFont
from PySide6.QtWidgets import QWidget, QSizePolicy


class FitPreview(QWidget):
    """Escala la maqueta completa sin alterar el tamaño configurado del HUD."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.document=QTextDocument(self)
        self.document.setDefaultFont(QFont('monospace',14))
        self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding)
        self.setMinimumSize(230,200)
        self.markup='';self.background=QColor('#020202');self.radius=10
        self.scale=1.;self.rendered_size=(0,0)

    def sizeHint(self):return QSize(360,440)
    def text(self):return self.markup

    def set_preview(self,markup,size,color,alpha,padding,radius):
        self.markup=markup;self.radius=radius
        self.background=QColor(color);self.background.setAlphaF(alpha)
        self.document.setDefaultStyleSheet(f'body {{color:#e3ecee;font-family:monospace;font-size:{size}px;}}')
        self.document.setHtml('<body>'+markup+'</body>')
        self.document.setDocumentMargin(padding)
        self.document.setTextWidth(-1)
        self.document.adjustSize()
        self.update()

    def paintEvent(self,event):
        painter=QPainter(self);painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(),QColor('#10191e'))
        width=self.document.idealWidth();height=self.document.size().height()
        available_w=max(1,self.width()-16);available_h=max(1,self.height()-16)
        self.scale=min(1.,available_w/max(1,width),available_h/max(1,height))
        self.rendered_size=(width*self.scale,height*self.scale)
        painter.translate(8,8);painter.scale(self.scale,self.scale)
        painter.setPen(QColor('#42545d'));painter.setBrush(self.background)
        from PySide6.QtCore import QRectF
        painter.drawRoundedRect(QRectF(0,0,width,height),self.radius,self.radius)
        self.document.drawContents(painter)
