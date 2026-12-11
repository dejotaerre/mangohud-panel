"""Opciones del formato clásico verificadas contra MangoHud v0.8.4."""
from i18n import tr
from pathlib import Path


def extend_schema(schema, presets, shortcuts):
    def add(tab, key, label, kind='bool', options=None):
        schema[tab].append((key, label, kind, options))

    def choices(tab, key, label, options):
        add(tab, key, label, 'choice', options)

    metrics = {
        'gpu_junction_temp':tr('GPU junction temperature'), 'gpu_mem_temp':tr('GPU memory temperature'),
        'gpu_power_limit':tr('GPU power limit'), 'gpu_fan':tr('GPU fan'),
        'gpu_voltage':tr('GPU voltage (AMD)'), 'gpu_efficiency':tr('GPU efficiency'),
        'cpu_efficiency':tr('CPU efficiency'), 'core_load':tr('Per-core load'),
        'core_load_change':tr('Color per-core load'), 'core_bars':tr('Per-core bars'),
        'core_type':tr('Core type'), 'ram_temp':tr('RAM temperature'), 'swap':tr('Swap usage'),
        'procmem':tr('Process RAM'), 'procmem_shared':tr('Process shared memory'),
        'procmem_virt':tr('Process virtual memory'), 'proc_vram':tr('Process VRAM'),
        'io_read':tr('Disk reads'), 'io_write':tr('Disk writes'),
        'battery':tr('System battery'), 'battery_icon':tr('Battery icon'),
        'battery_watt':tr('Battery power'), 'battery_time':tr('Battery time remaining'),
        'device_battery_icon':tr('Peripheral battery icon'),
        'frame_count':tr('Frame counter'), 'frame_timing':tr('Frame-time graph'),
        'frame_timing_detailed':tr('Detailed frame times'),
        'dynamic_frame_timing':tr('Dynamic graph scale'), 'histogram':tr('Frame-time histogram'),
        'throttling_status':tr('Thermal or power throttling'),
        'throttling_status_graph':tr('Throttling graph'),
        'engine_version':tr('Engine version'), 'gpu_name':tr('GPU model'),
        'wine':tr('Wine / Proton version'), 'exec_name':tr('Executable name'),
        'winesync':tr('Wine synchronization'), 'present_mode':tr('Presentation mode'),
        'arch':tr('Architecture'), 'dx_api':'API DirectX', 'vkbasalt':tr('vkBasalt status'),
        'show_fps_limit':tr('Show FPS limit'), 'display_server':tr('Display server'),
        'time':tr('Clock'), 'duration':tr('Session duration'), 'version':tr('MangoHud version'),
        'media_player':tr('Media playback'), 'fsr':'FSR (Gamescope)',
        'hide_fsr_sharpness':tr('Hide FSR sharpness'), 'hdr':'HDR (Gamescope)',
        'refresh_rate':tr('Refresh rate (Gamescope)'), 'debug':tr('Debug (Gamescope)'),
        'mangoapp_steam':tr('Steam integration (mangoapp)'), 'fan':tr('Fan (Steam Deck)'),
    }
    for key,label in metrics.items(): add(tr('Metrics'), key,label)
    choices(tr('Metrics'),'device_battery',tr('Peripheral batteries'),
            [(tr('Gamepad'),'gamepad'),(tr('Mouse'),'mouse'),(tr('Gamepad and mouse'),'gamepad,mouse')])
    choices(tr('Metrics'),'network',tr('Network traffic'), [(tr('All interfaces'),'1')] +
            [(p.name,p.name) for p in sorted(Path('/sys/class/net').glob('*')) if p.name!='lo'])
    choices(tr('Metrics'),'fps_metrics',tr('FPS statistics'), [
        (tr('Average and 1% low'),'avg,0.01'),(tr('Average, 1% and 0.1% lows'),'avg,0.01,0.001'),(tr('Average only'),'avg')])
    choices(tr('Metrics'),'fps_sampling_period',tr('FPS sampling interval'),[(f'{n} ms',str(n)) for n in (100,250,500,1000,2000)])
    sensors=[]
    for hw in sorted(Path('/sys/class/hwmon').glob('hwmon*')):
        try:
            name=(hw/'name').read_text().strip()
            for sensor in sorted(hw.glob('temp*_input')):
                label=sensor.with_name(sensor.name.replace('_input','_label'))
                detail=label.read_text().strip() if label.exists() else sensor.stem
                sensors.append((f'{name} · {detail}',f'{name},{sensor.name}'))
        except OSError: continue
    choices(tr('Metrics'),'cpu_custom_temp_sensor',tr('CPU temperature sensor'),sensors)
    choices(tr('Metrics'),'fex_stats',tr('FEX statistics'),[
        (tr('Full summary'),'status+apptype+hotthreads+jitload+sigbus+smc+softfloat'),(tr('Status'),'status'),(tr('JIT load'),'jitload')])

    for key,label in {
        'engine_color':tr('Engine'), 'io_color':tr('Read / write'), 'frametime_color':tr('Frame time'),
        'media_player_color':'Multimedia', 'wine_color':'Wine / Proton', 'battery_color':tr('Battery'),
        'network_color':tr('Network'), 'horizontal_separator_color':tr('Separators'), 'text_outline_color':tr('Text outline'),
    }.items():add(tr('Appearance'),key,label,'color')
    for key,label in {
        'no_small_font':tr('Use main font size for units'), 'text_outline':tr('Text outline'),
        'time_no_label':tr('Clock without label'), 'engine_short_names':tr('Short engine names'),
        'hide_engine_names':tr('Hide engine names'), 'hide_fps_superscript':tr('Hide FPS superscript'),
        'temp_fahrenheit':tr('Temperatures in Fahrenheit'), 'flip_efficiency':tr('Invert efficiency unit'),
    }.items():add(tr('Appearance'),key,label)
    for key,label in [('font_file',tr('Main font')),('font_file_text',tr('Text font'))]:add(tr('Appearance'),key,label,'file')
    for key,label in [('font_size_text',tr('Text size')),('font_size_secondary',tr('Secondary text size'))]:
        choices(tr('Appearance'),key,label,[(f'{n} px',str(n)) for n in (10,12,14,16,18,20,24,28,32,36,48)])
    for key,label in [('font_scale',tr('Font scale')),('font_scale_media_player',tr('Media font scale'))]:
        choices(tr('Appearance'),key,label,[(f'{n:g} %',str(n/100)) for n in (50,55,75,100,125,150,200)])
    choices(tr('Appearance'),'text_outline_thickness',tr('Outline thickness'),[(f'{n} px',str(n)) for n in (0.5,1,1.5,2,3)])
    choices(tr('Appearance'),'alpha',tr('Content opacity'),[(f'{n} %',str(n/100)) for n in (25,50,75,90,100)])
    choices(tr('Appearance'),'time_format',tr('Clock format'),[(tr('24-hour clock'),'%T'),(tr('Hours and minutes'),'%H:%M'),(tr('12-hour clock'),'%I:%M %p')])
    choices(tr('Appearance'),'font_glyph_ranges',tr('Additional characters'),[
        (tr('Extended Latin'),'latin_ext_a,latin_ext_b'),(tr('Cyrillic'),'cyrillic'),(tr('Japanese'),'japanese'),(tr('Korean'),'korean'),(tr('Full Chinese'),'chinese')])
    for key,label in [('custom_text',tr('Custom text')),('custom_text_center',tr('Centered text')),('fps_text',tr('FPS label')),('media_player_name',tr('Media player'))]:add(tr('Appearance'),key,label,'text')
    choices(tr('Appearance'),'media_player_format',tr('Media format'),[
        (tr('Title'),'{title}'),(tr('Artist and title'),'{artist}: {title}'),(tr('Title and album'),'{title} ({album})')])

    choices(tr('FPS and synchronization'),'vulkan_present_mode',tr('Vulkan presentation'),[
        (tr('Immediate'),'immediate'),('Mailbox','mailbox'),(tr('FIFO · synchronized'),'fifo'),
        (tr('Relaxed FIFO'),'fifo_relaxed'),(tr('FIFO latest ready'),'fifo_latest_ready'),
        (tr('Shared demand refresh'),'shared_demand_refresh'),(tr('Shared continuous refresh'),'shared_continuous_refresh')])
    for key,label in [('bicubic',tr('Bicubic filtering')),('trilinear',tr('Trilinear filtering')),('retro',tr('Retro filtering'))]:add(tr('FPS and synchronization'),key,label)
    choices(tr('FPS and synchronization'),'af',tr('Anisotropic filtering'),[(tr('Do not override'),'-1')]+[(f'{n}×',str(n)) for n in (0,2,4,8,16)])
    choices(tr('FPS and synchronization'),'picmip',tr('Texture LOD bias'),[(tr('Do not override'),'-17')]+[(str(n),str(n)) for n in (-16,-8,-4,-2,0,2,4,8,16)])
    choices(tr('FPS and synchronization'),'gl_size_query',tr('OpenGL size query'),[('Viewport','viewport'),('Scissor box','scissorbox')])
    choices(tr('FPS and synchronization'),'gl_bind_framebuffer','Framebuffer OpenGL',[(str(n),str(n)) for n in (0,1,2,3)])
    add(tr('FPS and synchronization'),'gl_dont_flip',tr('Prevent OpenGL flipping'))
    add(tr('FPS and synchronization'),'fcat',tr('FCAT indicator'))
    choices(tr('FPS and synchronization'),'fcat_screen_edge',tr('FCAT edge'),[(v,str(i)) for i,v in enumerate((tr('Left'),tr('Bottom'),tr('Right'),tr('Top')))])
    choices(tr('FPS and synchronization'),'fcat_overlay_width',tr('FCAT width'),[(f'{n} px',str(n)) for n in (8,16,24,32,48)])

    for key,label in [('toggle_hud_position',tr('Cycle HUD position')),('toggle_preset',tr('Cycle preset')),
                      ('toggle_fps_limit',tr('Cycle FPS limit')),('reset_fps_metrics',tr('Reset FPS statistics'))]:
        choices(tr('Shortcuts and logging'),key,label,shortcuts)
    choices(tr('Shortcuts and logging'),'autostart_log',tr('Automatic logging start'),[
        (tr('Disabled'),'0')]+[(tr('After {0} seconds').format(n),str(n)) for n in (1,5,10,30,60)])
    add(tr('Shortcuts and logging'),'log_versioning',tr('Version log files'))
    add(tr('Shortcuts and logging'),'output_file',tr('Log filename'),'text')
    presets['log_interval']=[(tr('Every frame'),'0')]+presets['log_interval']
    # El modo adaptativo GLX fue retirado; se preservan valores antiguos al cargar.
    presets['gl_vsync']=[(tr('Do not override'),'-2'),(tr('Disabled'),'0'),(tr('Every refresh'),'1'),(tr('Every 2 refreshes'),'2')]


LAYOUT_EXTRA = [
    ('horizontal_stretch',tr('Stretch horizontal layout'),'bool',None),
    ('height',tr('HUD height'),'choice',[(tr('Automatic'),'0')]+[(f'{n} px',str(n)) for n in (100,200,300,400,500,600,800)]),
]
