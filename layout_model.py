"""Orden de los bloques visuales, sin reescribir el resto de la configuración."""
from i18n import tr
from collections import Counter

LABELS = {
 'gpu_stats':tr('GPU · usage, temperature, clock and power'),
 'cpu_stats':tr('CPU · usage, temperature, clock and power'),
 'vram':tr('Video memory'), 'ram':tr('RAM'), 'fps':'FPS',
 'resolution':tr('Resolution'), 'gamemode':'GameMode', 'vulkan_driver':tr('Vulkan driver'),
 'frame_timing':tr('Frame-time graph'), 'time':tr('Time'), 'version':tr('Version'),
 'core_load':tr('CPU cores'), 'io_read':tr('Disk read'), 'io_write':tr('Disk write'),
 'arch':tr('Architecture'), 'wine':'Wine', 'procmem':tr('Process memory'),
 'vkbasalt':'vkBasalt', 'engine_version':tr('Engine'), 'show_fps_limit':tr('FPS limit'),
 'proc_vram':tr('Process VRAM'), 'gpu_name':tr('GPU name'), 'media_player':tr('Media player'),
 'custom_text':tr('Text'), 'custom_text_center':tr('Centered text'), 'exec':tr('Command output'),
 'battery':tr('Battery'), 'fps_only':tr('FPS only'), 'fsr':tr('Upscaling'), 'debug':tr('Gamescope graph'),
 'device_battery':tr('Device batteries'), 'frame_count':tr('Accumulated frames'),
 'fan':tr('Fan'), 'throttling_status':tr('Thermal throttling'), 'exec_name':tr('Executable'),
 'duration':tr('Duration'), 'graphs':tr('Graph'), 'fps_metrics':tr('FPS statistics'), 'hdr':'HDR',
 'refresh_rate':tr('Display refresh rate'), 'winesync':tr('Wine synchronization'),
 'present_mode':tr('Presentation mode'), 'network':tr('Network'), 'display_server':tr('Display session'),
 'fex_stats':'FEX', 'ftrace':tr('Trace')}
GRAPH_NAMES={'gpu_load':tr('GPU load'),'cpu_load':tr('CPU load'),'gpu_core_clock':tr('GPU clock'),
 'gpu_mem_clock':tr('VRAM clock'),'vram':'VRAM','ram':'RAM','cpu_temp':tr('CPU temperature'),'gpu_temp':tr('GPU temperature')}


def blocks(text):
    result=[]
    for index,line in enumerate(text.splitlines(keepends=True)):
        stripped=line.strip()
        if not stripped or stripped.startswith('#'):continue
        key,sep,value=stripped.partition('=');key=key.strip();value=value.strip()
        if key not in LABELS or (sep and value in ('0','false') and key not in ('custom_text','custom_text_center','exec','graphs')):continue
        label=LABELS[key]
        if key=='graphs':label+=' · '+', '.join(GRAPH_NAMES.get(x.strip(),x.strip()) for x in value.split(','))
        elif key in ('custom_text','custom_text_center'):label+=' · '+value
        result.append((index,key,value,label))
    return result


def reorder(text, indexes):
    expected=[index for index,_,_,_ in blocks(text)]
    if Counter(indexes)!=Counter(expected):raise ValueError(tr('The list changed; reload the layout before reordering.'))
    lines=text.splitlines(keepends=True)
    # Solo se permutan las líneas de bloques; las demás permanecen en su lugar.
    replacements=[lines[i].rstrip('\r\n')+'\n' for i in indexes]
    for index,line in zip(expected,replacements):lines[index]=line
    return ''.join(lines)
