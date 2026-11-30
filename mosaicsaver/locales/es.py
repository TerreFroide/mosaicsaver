# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Español."""

STRINGS = {
    "lang.name": "Español",
    "lang.auto": "Automático (idioma del sistema)",
    "tab.images.title": "Imágenes",
    "tab.images.desc": "Carpetas de imágenes que se usarán",
    "tab.display.title": "Pantalla",
    "tab.display.desc": "Ritmo y aspecto del zoom",
    "tab.mosaic.title": "Mosaico",
    "tab.mosaic.desc": "Selección de imágenes y limitación de la carga",
    "tab.color.title": "Colores",
    "tab.color.desc": "Aproximación y corrección del color",
    "tab.index.title": "Indexación",
    "tab.index.desc": "Análisis de las imágenes",
    "tab.startup.title": "Inicio",
    "tab.startup.desc": "Inicio automático tras un período de inactividad",
    "tab.about": "Acerca de",
    "unit.s": "s", "unit.px": "px", "unit.cells": "celdas", "unit.fps": "fps",
    "unit.min": "min", "unit.h": "h",
    "opt.directories.label": "Carpetas",
    "opt.directories.help": (
        "Carpetas donde se buscan imágenes. Todas las imágenes encontradas se analizan y se "
        "guardan en la base de datos. Cuantas más imágenes, más rico y fiel es el mosaico "
        "(idealmente varios cientos o miles).<br>Tras un cambio, pulse <b>Indexar ahora</b>."),
    "opt.recursive.label": "Incluir subcarpetas",
    "opt.recursive.help": (
        "Si está marcado, también se exploran las subcarpetas (las carpetas ocultas, cuyo "
        "nombre empieza por un punto, se ignoran)."),
    "opt.extensions.label": "Extensiones aceptadas",
    "opt.extensions.help": (
        "Tipos de archivo considerados imágenes, separados por comas. El formato HEIC "
        "(iPhone) requiere el paquete opcional <i>pillow-heif</i>."),
    "opt.display.hold_seconds.label": "Tiempo de visualización",
    "opt.display.hold_seconds.help": (
        "Tiempo que cada imagen permanece inmóvil en pantalla antes de que empiece el zoom."),
    "opt.display.zoom_seconds.label": "Duración del zoom",
    "opt.display.zoom_seconds.help": (
        "Duración del zoom completo: desde la imagen entera hasta que la celda objetivo llena "
        "la pantalla. El zoom es exponencial, por lo que su velocidad parece constante."),
    "opt.display.grid_size.label": "Tamaño del mosaico",
    "opt.display.grid_size.help": (
        "Número de «píxeles» del mosaico por lado (cada celda tiene el formato de la "
        "pantalla). Un valor alto da un zoom más largo y detallado, pero requiere más cálculo."),
    "opt.display.fps.label": "Imágenes por segundo",
    "opt.display.fps.help": (
        "Frecuencia de imagen deseada. También sirve de referencia al mecanismo adaptativo: "
        "si no se alcanza, se muestran menos imágenes a la vez."),
    "opt.display.multi_monitor.label": "Varias pantallas",
    "opt.display.multi_monitor.help": (
        "Comportamiento con varios monitores. <b>Un mosaico por pantalla</b>: cada pantalla "
        "tiene su propia animación, desfasada en el tiempo (más cálculo). <b>Pantallas "
        "secundarias en negro</b>: el mosaico en la pantalla principal y las demás en negro. "
        "<b>Solo la pantalla principal</b>: las demás pantallas no se tocan."),
    "opt.display.multi_monitor.mosaic": "Un mosaico por pantalla",
    "opt.display.multi_monitor.black": "Pantallas secundarias en negro",
    "opt.display.multi_monitor.primary": "Solo la pantalla principal",
    "opt.display.pixel_visible.label": "Aparición de los píxeles",
    "opt.display.pixel_visible.help": (
        "Altura en pantalla (en píxeles) de una celda del mosaico a partir de la cual la "
        "imagen se ve claramente pixelada."),
    "opt.display.tiles_start.label": "Inicio de aparición de las imágenes",
    "opt.display.tiles_start.help": (
        "Altura de una celda a partir de la cual las imágenes empiezan a sustituir a los "
        "píxeles (fundido). Debe ser menor que el valor final."),
    "opt.display.tiles_full.label": "Imágenes totalmente visibles",
    "opt.display.tiles_full.help": (
        "Altura de una celda a la que las imágenes han sustituido por completo a los píxeles."),
    "opt.mosaic.max_tiles.label": "Imágenes simultáneas (máx.)",
    "opt.mosaic.max_tiles.help": (
        "Número máximo de imágenes mostradas a la vez en lugar de píxeles. Siempre son las "
        "celdas más cercanas al punto de zoom; las demás siguen siendo píxeles lisos. Bájelo "
        "en un equipo modesto (p. ej. 150) y súbalo con una buena tarjeta gráfica."),
    "opt.mosaic.adaptive.label": "Ajuste automático",
    "opt.mosaic.adaptive.help": (
        "Mide la fluidez continuamente: si se pierden fotogramas, el número de imágenes "
        "simultáneas baja automáticamente y vuelve a subir hasta el máximo cuando el equipo "
        "lo permite."),
    "opt.mosaic.tile_resolution.label": "Resolución de las miniaturas",
    "opt.mosaic.tile_resolution.help": (
        "Ancho en píxeles de las miniaturas cargadas en la memoria gráfica. Más alto = más "
        "nítido durante el zoom, pero más memoria. No puede superar el tamaño de las "
        "miniaturas del índice."),
    "opt.mosaic.candidates.label": "Variedad",
    "opt.mosaic.candidates.help": (
        "Para cada celda se elige al azar una imagen entre las N de color más parecido "
        "(con preferencia por las mejores). 1 = siempre la mejor (más fiel, más repetitivo)."),
    "opt.mosaic.recent_exclusion.label": "Antirrepetición",
    "opt.mosaic.recent_exclusion.help": (
        "La imagen en la que se hace zoom no será ninguna de las N últimas mostradas a "
        "pantalla completa."),
    "opt.mosaic.min_color_jump.label": 'Cambio de color mínimo',
    "opt.mosaic.min_color_jump.help": 'Diferencia de color (ΔE) mínima entre la imagen mostrada y la siguiente. Evita que la secuencia de zooms se quede atascada en un mismo tono (por ejemplo, imágenes cada vez más blancas). 0 = sin restricción.',
    "opt.mosaic.prefer_detail.label": 'Preferencia por imágenes contrastadas',
    "opt.mosaic.prefer_detail.help": 'Favorece como imagen siguiente las imágenes contrastadas frente a las casi uniformes (cielo, pared, bruma…), hacia las que tiende a converger el zoom. 0 = sin preferencia, 1 = preferencia fuerte.',
    "opt.mosaic.min_contrast.label": 'Contraste mínimo',
    "opt.mosaic.min_contrast.help": 'Contraste (desviación típica de la luminancia, de 0 a ~80) por debajo del cual una imagen nunca se elige como siguiente: imágenes casi uniformes, sobreexpuestas, borrosas… Se pueden seguir usando como pequeñas miniaturas del mosaico. Referencias: 5 = casi uniforme, 20 = foto poco contrastada, 50 = muy contrastada.',
    "opt.mosaic.escape_stuck.label": 'Salir de los atascos',
    "opt.mosaic.escape_stuck.help": 'Si la secuencia se atasca (imagen demasiado uniforme, o varias imágenes seguidas del mismo tono), el zoom se dirige a una imagen contrastada elegida al azar. La corrección de color suaviza la transición y luego la imagen recupera sus colores reales.',
    "opt.mosaic.loader_threads.label": "Hilos de carga",
    "opt.mosaic.loader_threads.help": "Número de hilos que decodifican imágenes en segundo plano.",
    "opt.color.tolerance.label": "Tolerancia (ΔE)",
    "opt.color.tolerance.help": (
        "Diferencia de color aceptada sin retoque, medida en ΔE (espacio CIE Lab: ≈ 2 apenas "
        "perceptible, ≈ 10 claramente visible). Si la mejor imagen disponible se aleja más "
        "del color de la celda, se recolorea."),
    "opt.color.correction.label": "Intensidad de la corrección",
    "opt.color.correction.help": (
        "0 = no recolorear nunca (se acepta la aproximación), 1 = corrección completa de la "
        "diferencia que supera la tolerancia. Útil sobre todo cuando la base tiene pocas "
        "imágenes."),
    "opt.color.fade_seconds.label": "Vuelta a los colores originales",
    "opt.color.fade_seconds.help": (
        "Una imagen recoloreada que llega a pantalla completa recupera poco a poco sus "
        "colores reales durante este tiempo."),
    "opt.index.workers.label": "Procesos en paralelo",
    "opt.index.workers.help": "Número de núcleos usados para analizar las imágenes. 0 = todos.",
    "opt.index.aspect.label": "Formato de pantalla",
    "opt.index.aspect.help": (
        "Formato usado para calcular el color de la parte visible de cada imagen. «auto» lo "
        "detecta. Cambiarlo provoca un nuevo análisis completo."),
    "opt.index.thumb_size.label": "Tamaño de las miniaturas en caché",
    "opt.index.thumb_size.help": (
        "Lado mayor de las miniaturas guardadas en disco. Un cambio solo se aplica a las "
        "imágenes reanalizadas (use «Reanalizar todo»)."),
    "opt.index.auto_hours.label": "Actualización automática",
    "opt.index.auto_hours.help": (
        "Al iniciarse el salvapantallas, si la base tiene más de N horas, se actualiza en "
        "segundo plano con prioridad baja (las fotos nuevas aparecen en el siguiente inicio). "
        "0 = nunca."),
    "opt.daemon.idle_minutes.label": "Tiempo de inactividad",
    'opt.daemon.idle_minutes.help': 'Tiempo sin actividad de teclado o ratón antes de que se inicie el salvapantallas. Linux: lo detecta el propio Mosaic Saver. Windows: se aplica al tiempo de espera del protector de pantalla de Windows cuando Mosaic Saver es el activo.',
    "opt.daemon.lock_on_exit.label": "Bloquear al salir",
    "opt.daemon.lock_on_exit.help": 'Al salir del salvapantallas (ratón, teclado), la sesión se bloquea: la contraseña la pide la pantalla de bloqueo habitual del sistema. Linux: el mosaico sigue visible hasta que aparece. Windows: activa la casilla «Mostrar la pantalla de inicio de sesión al reanudar».',
    "gui.title": "{app} — Configuración",
    "gui.file_status": "Archivo: {path}",
    "btn.preview": "Vista previa",
    "tip.preview": ("Ejecuta el salvapantallas en una ventana con los ajustes mostrados (aunque "
                    "no estén guardados). Esc para cerrar. (F5)"),
    "btn.defaults": "Valores predeterminados",
    "btn.revert": "Descartar cambios",
    "btn.save": "Guardar",
    "menu.file": "&Archivo",
    "act.save": "&Guardar",
    "act.open_config": "Abrir el archivo de configuración",
    "act.open_cache": "Abrir la carpeta de caché",
    "act.quit": "&Salir",
    "menu.tools": "&Herramientas",
    "act.preview": "&Vista previa",
    "act.fullscreen": "Ejecutar a &pantalla completa",
    "act.index": "&Indexar ahora",
    "act.reindex": "&Reanalizar todo",
    "act.desktop_entry": "Añadir al menú de aplicaciones",
    "menu.language": "&Idioma",
    "menu.help": "A&yuda",
    "act.help": "A&yuda",
    "act.options_ref": "Referencia de &opciones",
    "act.license": "&Licencia",
    "act.about": "&Acerca de",
    "dirs.add": "Añadir…",
    "dirs.remove": "Quitar",
    "dirs.choose": "Elegir una carpeta de imágenes",
    "box.db": "Base de imágenes",
    "btn.index": "Indexar ahora",
    "tip.index": ("Analiza las imágenes nuevas o modificadas y quita las que han desaparecido "
                  "(antes se guardan los ajustes mostrados)."),
    "btn.reindex": "Reanalizar todo",
    "tip.reindex": ("Recalcula todas las imágenes (tras cambiar el formato de pantalla o el "
                    "tamaño de las miniaturas)."),
    "db.status": "<b>{n}</b> imagen(es) en la base — última actualización: {when}",
    "fmt.datetime": "%d/%m/%Y %H:%M",
    "db.never": "nunca",
    "box.autostart": "Inicio automático",
    "auto.check": ("Iniciar el salvapantallas automáticamente tras el tiempo de inactividad "
                   "(en cada inicio de sesión)"),
    'auto.linux_info': 'Mosaic Saver detecta por sí mismo la inactividad (Wayland: KDE, Sway, Hyprland…; GNOME; X11) y se inicia con su sesión mediante un servicio de usuario de systemd. Estado: <b>{state}</b>.',
    "auto.state_active": "activado y en funcionamiento",
    "auto.state_stopped": "activado pero detenido",
    "auto.state_disabled": "desactivado",
    'auto.no_swayidle': "<span style='color:#c00'>No se puede detectar la inactividad en esta sesión.</span> Instalar swayidle puede ayudar: <code>{cmd}</code>.",
    "win.info": ("Windows inicia el protector de pantalla por sí mismo tras el tiempo de "
                 "inactividad (<i>Configuración → Personalización → Pantalla de bloqueo → "
                 "Protector de pantalla</i>)."),
    "win.set_saver": "Establecer como protector de pantalla",
    "win.open_settings": "Configuración del protector de pantalla de Windows…",
    "win.state_active": "<b style='color:green'>Mosaic Saver es el protector de pantalla activo.</b>",
    "win.state_inactive": "Mosaic Saver no es el protector de pantalla activo.",
    "win.not_installed": ("Versión no instalada: use el instalador para registrarla como "
                          "protector de pantalla de Windows."),
    "help.title": "Ayuda — {app}",
    "help.guide": "Guía de uso",
    "help.options": "Referencia de opciones",
    "help.license": "Licencia",
    "help.ref_title": "Referencia de opciones",
    "help.hover_hint": 'Pase el ratón sobre una opción para ver aquí su ayuda. F1: ayuda completa.',
    "about.title": "Acerca de {app}",
    "about.desc": ("Salvapantallas de zoom infinito en fotomosaico: una foto se pixela a medida "
                   "que avanza el zoom, sus píxeles se convierten en otras fotos del mismo color "
                   "y una de ellas pasa a ser la imagen siguiente."),
    "about.license": ("Software de código disponible publicado bajo la <b>licencia PolyForm "
                      "Noncommercial 1.0.0</b>: uso, copia, modificación y redistribución "
                      "gratuitos para cualquier fin no comercial (uso personal, ocio, estudio, "
                      "investigación…) y para cualquier organización benéfica, centro educativo, "
                      "organismo público de investigación, de salud, de protección del medio "
                      "ambiente o administración pública, sea cual sea su financiación. Todo uso "
                      "comercial requiere la autorización de los autores. Se ofrece «tal cual», "
                      "sin garantía."),
    "about.credits": "Diseñado por Denis Grenier, desarrollado con Claude AI (Anthropic).",
    "about.components": ("Componentes: pygame-ce / SDL2 (LGPL / zlib), Pillow (HPND), NumPy y "
                         "SciPy (BSD), Qt 6 mediante PySide6 (LGPL), o PyQt6 (GPL) si ya está "
                         "instalado en el sistema."),
    "err.invalid_title": "Ajustes no válidos",
    "err.tiles_order": ("«Inicio de aparición de las imágenes» debe ser menor que «Imágenes "
                        "totalmente visibles»."),
    "err.aspect": "Formato de pantalla no válido: «{a}» (ejemplo: 16:9).",
    "err.no_ext": "No se acepta ninguna extensión de archivo.",
    "err.save_failed": "No se pudo guardar:\n{e}",
    "info.no_dirs": ("No se ha indicado ninguna carpeta de imágenes: el salvapantallas no "
                     "tendrá nada que mostrar."),
    "msg.saved": "Guardado en {path}",
    "msg.preview_failed": "No se pudo iniciar la vista previa.",
    "msg.index_done": "Indexación terminada",
    "msg.index_error": "Error de indexación (vea el registro)",
    "msg.systemctl_failed": "systemctl ha fallado:\n{out}",
    "msg.desktop_added": "«Mosaic Saver» se ha añadido al menú de aplicaciones.\n({path})",
    "q.reindex_dirs": "Las carpetas han cambiado. ¿Actualizar ahora la base de imágenes?",
    "q.defaults": ("¿Restablecer todas las opciones a sus valores predeterminados? (las "
                   "carpetas se conservan; no se guarda nada hasta que pulse Guardar)"),
    "q.save_changes": "¿Guardar los cambios?",
    "desktop.comment": "Configurar el salvapantallas de fotomosaico",
    "idx.missing_dir": "carpeta no encontrada: {d}",
    "idx.locked": "Ya hay una indexación en curso.",
    "idx.scanning": "Explorando {n} carpeta(s)…",
    "idx.found": "{found} imágenes encontradas, {todo} por analizar, {removed} eliminada(s).",
    "idx.scan_progress": "Buscando imágenes… {n} encontrada(s)",
    "idx.progress": "{done} / {total} imágenes analizadas",
    "idx.eta_wait": "estimando el tiempo restante…",
    "idx.eta_soon": "menos de un minuto restante",
    "idx.eta_min": "unos {n} min restantes",
    "idx.eta_hours": "unas {h} h {m} min restantes",
    "idx.errors": "{n} error(es).",
    "idx.done": "Índice actualizado en {t} s ({path}).",
    "saver.load_error": "no se pudo cargar {key}: {e}",
    "saver.empty_title": "Mosaic Saver: no hay imágenes en la base",
    "saver.empty_hint": "Abra la configuración para elegir sus carpetas de imágenes.",
    "saver.indexing": "Analizando imágenes… aparecerán en el próximo inicio.",
    "cli.description": "Salvapantallas de zoom infinito en fotomosaico.",
    "cli.config": "archivo de configuración TOML",
    "cli.index": "explora las carpetas y actualiza la base",
    "cli.force": "reanalizar todo",
    "cli.run": "ejecuta el salvapantallas a pantalla completa",
    "cli.window": "en una ventana (Esc para salir)",
    "cli.record": "(depuración) guarda imágenes en esta carpeta",
    "cli.duration": "(depuración) duración en segundos",
    "cli.screens": "(depuración) simula N pantallas en ventanas",
    "cli.stats": '(depuración) muestra la carga medida cada 5 s',
    "cli.preview": "vista previa en una ventana",
    "cli.gui": "interfaz gráfica de configuración",
    "cli.path": "muestra solo la ruta del archivo de configuración",
    "cli.daemon": "(Linux) vigila la inactividad e inicia el salvapantallas",
    "cli.idle": "minutos de inactividad",
    "cli.gui_unavailable": "Interfaz gráfica no disponible ({e}).\nArchivo: {path}",
    'daemon.need_swayidle': 'no se puede detectar la inactividad en esta sesión; instalar swayidle puede ayudar: {cmd}',
    "about.inspirations_title": 'Inspiraciones y obras anteriores',
    "about.inspirations_intro": 'El fotomosaico y el zoom infinito tienen una larga historia. Algunas obras y programas que los exploraron antes de Mosaic Saver:',
    "about.independent": 'Mosaic Saver es una implementación independiente: no reutiliza código, imágenes ni recursos de estas obras.',
    'btn.browse': 'Examinar…',
    'act.welcome': 'Asistente de inicio…',
    'welcome.title': 'Bienvenido a {app}',
    'welcome.intro': '<b>¡Bienvenido!</b> Tres pasos y listo: elija la carpeta de sus fotos, {app} las analiza (unos minutos la primera vez) y luego el salvapantallas se inicia solo cuando el equipo está inactivo. Todo puede cambiarse después en la configuración.',
    'welcome.folder': 'Carpeta de fotos',
    'welcome.auto': 'Iniciar el salvapantallas automáticamente cuando el equipo esté inactivo',
    'welcome.note': 'Consejo: cuantas más fotos (y más variados sus colores), más bonito es el mosaico. Unos miles es lo ideal; se incluyen las subcarpetas.',
    'welcome.start': 'Empezar',
    'welcome.later': 'Más tarde',
    'welcome.bad_folder': 'Esta carpeta no existe.',
    'welcome.done': 'Sus fotos están listas. Ahora se abrirá una vista previa en una ventana: pulse Espacio para hacer zoom enseguida y Esc para cerrarla.',
    'about.charity': '❤ Si le gusta este programa, en lugar de invitarme a una cerveza, le propongo que done algo a una organización benéfica de su elección.',
}
