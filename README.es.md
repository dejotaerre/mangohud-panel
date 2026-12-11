# MangoHud Panel 0.3.1

[English](README.md) · **Español**

Editor visual del formato clásico de configuración de MangoHud, compatible con la
versión 0.8.4. Aplicación independiente para Linux; no es un proyecto oficial de MangoHud.

![MangoHud Panel en inglés](docs/screenshot-en.png)

## Capturas

### Muestra real de Vulkan con vkcube

MangoHud funcionando sobre vkcube. Esta captura muestra solo la ventana de prueba
con un HUD personalizado con métricas en vivo de GPU/CPU, memoria, gráficos y FPS.
Los valores pertenecen a esa sesión; no son una prueba de rendimiento ni el perfil
predeterminado.

![MangoHud real sobre vkcube](docs/vulkan-live-preview.png)

### Métricas

Selecciona qué métricas mostrar. La vista previa integrada utiliza datos de ejemplo.

![Selección de métricas y vista previa integrada](docs/metrics-en.png)

### Distribución

Ordena los bloques del HUD y ajusta la posición, las columnas y la separación.

![Controles de distribución y orden de los bloques](docs/layout-en.png)

## Requisitos e instalación

Se necesitan Python 3.10 o posterior y PySide6 (QtCore, QtGui y QtWidgets).
La configuración está orientada a MangoHud 0.8.4. Las muestras reales requieren
además `mangohud` y `glxgears` (OpenGL, opción predeterminada) o `vkcube` (Vulkan).
Para editar archivos y usar la maqueta integrada no hace falta ejecutar un juego.

En Arch Linux / CachyOS, los paquetes nativos utilizados para el desarrollo son:

```sh
sudo pacman -S python pyside6 mangohud mesa-utils vulkan-tools
```

En otras distribuciones, instala Python, PySide6 y las herramientas de prueba desde
sus repositorios. Los nombres de los paquetes pueden variar. Todavía no se ha
comprobado el funcionamiento en otras distribuciones.

Descarga el repositorio con **Code → Download ZIP** y extráelo, o clónalo con Git:

```sh
git clone https://github.com/dejotaerre/mangohud-panel.git
cd mangohud-panel
```

Desde la carpeta de los fuentes, ejecuta como tu usuario habitual, **sin sudo**:

```sh
python3 install.py install
~/bin/mangohud-panel
```

El instalador utiliza el intérprete de Python con el que se ejecuta. Copia la
aplicación a `$XDG_DATA_HOME/mangohud-panel` (por defecto,
`~/.local/share/mangohud-panel`), crea el lanzador en `~/bin` y una entrada de
escritorio en la categoría Juegos. Después de instalar, no depende de la ubicación
de los fuentes. El instalador no modifica el PATH de tu shell.

Para actualizar, cierra el editor y ejecuta el mismo comando desde los nuevos
fuentes. Los archivos de la instalación anterior se respaldan en
`$XDG_DATA_HOME/mangohud-panel-install-backups`. Las configuraciones no se reemplazan.

Para desinstalar, desde la carpeta de los fuentes:

```sh
python3 install.py uninstall
```

Solo se eliminan los archivos registrados en el manifiesto de instalación que
no hayan cambiado. Se conservan los archivos modificados, ajustes, perfiles,
registros y respaldos. No uses sudo.
Para desarrollar sin instalar, ejecuta `python3 app.py [configuracion.conf]`.

## Edición y perfiles

Los cambios se aplican únicamente al guardar. Si hay un borrador modificado, al
cerrar, abrir otro archivo o recargar se pide confirmación antes de descartarlo.
La pestaña Archivo completo permite pegar o editar texto manualmente; los controles
y la maqueta se actualizan con esos cambios. La validación comprueba la sintaxis
básica y algunos valores, no todas las opciones de MangoHud ni las capacidades del equipo.

Guardar como perfil crea un archivo `.conf` dentro de la carpeta `profiles` de
MangoHud. Guardar un perfil **no** lo activa globalmente ni lo asigna a un juego.
Para usarlo en Steam, configura las opciones de lanzamiento del juego sustituyendo
la ruta del ejemplo por la ruta absoluta del perfil:

```sh
MANGOHUD_CONFIGFILE="/ruta/absoluta/al/perfil.conf" mangohud %command%
```

Gamescope/mangoapp y otros lanzadores pueden necesitar su propia integración. MHP
no modifica las opciones de lanzamiento de Steam. Abrir la configuración global
y guardar cambios allí actualiza ese archivo; las configuraciones por juego o las
variables de entorno pueden prevalecer sobre él. Algunos ajustes requieren reiniciar el juego.

El botón de reproducción abre una muestra real usando una copia temporal del
borrador actual. No guarda ni activa el borrador. El botón de detener cierra esa
muestra. La vista previa integrada es una maqueta escalada con datos de ejemplo,
no una medición en tiempo real.

## Idioma

La interfaz usa inglés por defecto y cambia a español cuando el idioma de interfaz
del sistema es español. La detección respeta `LC_ALL`, `LC_MESSAGES`, `LANG` y la
primera preferencia de `LANGUAGE`. `C` y `POSIX` usan inglés. Los demás idiomas
usan inglés como alternativa. El nombre MangoHud Panel no cambia con el idioma.

Para cambiar el idioma solo durante una ejecución:

```sh
LC_ALL=C ~/bin/mangohud-panel
LC_ALL=es_UY.UTF-8 LANGUAGE=es ~/bin/mangohud-panel
```

Los mensajes fuente en inglés utilizan `tr()`; las traducciones al español están
en `locales/es.json`. Los diálogos estándar de Qt usan el catálogo `qtbase_es`.
Las claves y valores de configuración, comentarios del usuario, nombres de
perfiles y rutas no se traducen.

Los controles cubren sensores, estadísticas de FPS, tiempos de fotograma, baterías,
redes, Gamescope, fuentes, colores, presentación Vulkan, filtrado y registros.
Los valores numéricos, colores y atajos se seleccionan mediante listas de valores
predefinidos. Los valores personalizados ya existentes se conservan al cargar el archivo.

La compatibilidad de las opciones se contrastó con:

- https://github.com/flightlessmango/MangoHud/blob/v0.8.4/src/overlay_params.h
- https://github.com/flightlessmango/MangoHud/blob/v0.8.4/src/overlay_params.cpp
- https://github.com/flightlessmango/MangoHud/blob/v0.8.4/data/MangoHud.conf

Las métricas dependen del equipo y del backend. Seleccionar un sensor no garantiza
que el controlador lo exponga. Las opciones de Gamescope requieren ese entorno;
las muestras vkcube/glxgears no lo reproducen. La maqueta usa datos de ejemplo y no
reproduce todos los ajustes de renderizado. `vulkan_present_mode` prevalece sobre
`vsync` y depende del soporte del controlador.

MangoHud Next, `cpu_max_core_load` y `cgroup_mem` no están incluidos.
El analizador de 0.8.4 ignora `benchmark_percentiles`; utiliza estadísticas de FPS
(`fps_metrics`) en su lugar. No se ofrece VSync adaptativo de GLX.
Las opciones especializadas sin controles específicos —comandos externos, trazas,
subida de registros y socket de control— se pueden editar en Archivo completo.

Al guardar se genera una cabecera de versión y se respalda el archivo anterior en
una carpeta `backups` junto a la configuración. Cargar, editar y previsualizar no
aplica los cambios. La muestra real utiliza una copia temporal con los comandos
externos, el registro automático y los atajos de subida desactivados.

## Perfil sugerido

Selecciona **Sugerido por MangoHud Panel** en el selector de perfiles para probar
el diseño incluido: tres columnas, GPU verde, CPU azul, RAM rosa y gráficos de carga
de GPU/CPU. Este perfil opcional no incluye rutas personales, selección de GPU,
fuente personalizada, límite de FPS, VSync forzado, lista de aplicaciones excluidas
ni atajos personalizados. El HUD comienza visible. La disponibilidad de sensores
sigue dependiendo del equipo.

Seleccionarlo o probarlo no escribe ninguna configuración. **Guardar** pide un nombre
de perfil y crea tu propia copia; nunca sobrescribe el perfil incluido ni lo aplica
globalmente de forma automática. Si ya existe un perfil con ese nombre, se pide
confirmación antes de reemplazarlo. El arranque sigue cargando tu configuración, o
valores neutrales si no existe ninguna. Tu copia de valores iniciales no cambia.

## Valores iniciales

En el primer arranque, MHP copia la configuración global actual del usuario a
`$XDG_CONFIG_HOME/mangohud-panel/initial.conf` (normalmente,
`~/.config/mangohud-panel/initial.conf`). Esta copia privada se crea una sola vez:
los siguientes arranques, guardados y actualizaciones no la reemplazan.

El archivo de origen es `$XDG_CONFIG_HOME/MangoHud/MangoHud.conf`, o
`~/.config/MangoHud/MangoHud.conf` si XDG_CONFIG_HOME no está definido o es relativo.
Abrir otro archivo mediante la línea de comandos no cambia el origen de esa copia.
Si no existe el archivo global, MHP guarda los valores neutrales incluidos:
métricas básicas de FPS, CPU/GPU y memoria, sin selección personalizada de GPU,
atajos, límite de FPS, VSync forzado ni lista de exclusión. La carpeta de registros
predeterminada es `$XDG_CONFIG_HOME/MangoHud/logs` (normalmente,
`~/.config/MangoHud/logs`); se crea al guardar una configuración que la utilice.
Se conservan las carpetas de registros ya configuradas y las copias iniciales
existentes. Un archivo existente vacío se conserva como configuración inicial vacía.

El botón Mis valores iniciales restaura la copia únicamente en el borrador actual.
Si no existe configuración global, el editor muestra un borrador y solo crea
MangoHud.conf al guardar. Los errores de lectura o codificación se muestran al
usuario; no se sustituyen silenciosamente sus ajustes por los neutrales.

## Verificación y limitaciones

Probado localmente en CachyOS con Python 3.14.10, PySide6 6.12.1 y MangoHud 0.8.4.
Se comprueba la compatibilidad sintáctica con Python 3.10; no se han probado las
combinaciones de intérprete y bibliotecas anteriores. Las pruebas automatizadas
usan Qt sin pantalla y no verifican el renderizado real de la GPU, todos los
sensores ni todas las distribuciones.

```sh
QT_QPA_PLATFORM=offscreen LC_ALL=C python3 -m unittest discover -v
QT_QPA_PLATFORM=offscreen LC_ALL=es_UY.UTF-8 LANGUAGE=es python3 -m unittest discover -v
```

## Licencia

MIT; consulta [LICENSE](LICENSE). La licencia cubre el código y los recursos gráficos
del proyecto. Python, Qt/PySide6, MangoHud y las herramientas de prueba son
dependencias externas con sus propias licencias; el instalador no las incluye.
