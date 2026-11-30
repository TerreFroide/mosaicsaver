# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic)
# Licence PolyForm Noncommercial 1.0.0 — voir le fichier LICENSE.
"""Português."""

STRINGS = {
    "lang.name": "Português",
    "lang.auto": "Automático (idioma do sistema)",
    "tab.images.title": "Imagens",
    "tab.images.desc": "Pastas de imagens a utilizar",
    "tab.display.title": "Exibição",
    "tab.display.desc": "Ritmo e aparência do zoom",
    "tab.mosaic.title": "Mosaico",
    "tab.mosaic.desc": "Escolha das imagens e limitação da carga",
    "tab.color.title": "Cores",
    "tab.color.desc": "Aproximação e correção de cor",
    "tab.index.title": "Indexação",
    "tab.index.desc": "Análise das imagens",
    "tab.startup.title": "Inicialização",
    "tab.startup.desc": "Início automático após inatividade",
    "tab.about": "Sobre",
    "unit.s": "s", "unit.px": "px", "unit.cells": "células", "unit.fps": "fps",
    "unit.min": "min", "unit.h": "h",
    "opt.directories.label": "Pastas",
    "opt.directories.help": (
        "Pastas onde as imagens são procuradas. Todas as imagens encontradas são analisadas e "
        "guardadas na base de dados. Quanto mais imagens, mais rico e fiel é o mosaico "
        "(idealmente centenas ou milhares).<br>Após uma alteração, clique em "
        "<b>Indexar agora</b>."),
    "opt.recursive.label": "Incluir subpastas",
    "opt.recursive.help": (
        "Se marcado, as subpastas também são exploradas (pastas ocultas, cujo nome começa "
        "por um ponto, são ignoradas)."),
    "opt.extensions.label": "Extensões aceitas",
    "opt.extensions.help": (
        "Tipos de arquivo considerados imagens, separados por vírgulas. O formato HEIC "
        "(iPhone) requer o pacote opcional <i>pillow-heif</i>."),
    "opt.display.hold_seconds.label": "Tempo de exibição",
    "opt.display.hold_seconds.help": (
        "Tempo durante o qual cada imagem fica parada na tela antes de o zoom começar."),
    "opt.display.zoom_seconds.label": "Duração do zoom",
    "opt.display.zoom_seconds.help": (
        "Duração do zoom completo: da imagem inteira até a célula alvo preencher a tela. O "
        "zoom é exponencial, por isso a velocidade parece constante."),
    "opt.display.grid_size.label": "Tamanho do mosaico",
    "opt.display.grid_size.help": (
        "Número de «pixels» do mosaico por lado (cada célula tem o formato da tela). Um "
        "valor alto dá um zoom mais longo e detalhado, mas exige mais processamento."),
    "opt.display.fps.label": "Quadros por segundo",
    "opt.display.fps.help": (
        "Taxa de quadros desejada. Também serve de referência ao mecanismo adaptativo: se "
        "não for mantida, menos imagens são exibidas ao mesmo tempo."),
    "opt.display.multi_monitor.label": "Várias telas",
    "opt.display.multi_monitor.help": (
        "Comportamento com vários monitores. <b>Um mosaico por tela</b>: cada tela tem a sua "
        "própria animação, defasada no tempo (mais processamento). <b>Telas secundárias em "
        "preto</b>: o mosaico na tela principal, as outras em preto. <b>Só a tela "
        "principal</b>: as outras telas não são alteradas."),
    "opt.display.multi_monitor.mosaic": "Um mosaico por tela",
    "opt.display.multi_monitor.black": "Telas secundárias em preto",
    "opt.display.multi_monitor.primary": "Só a tela principal",
    "opt.display.pixel_visible.label": "Aparecimento dos pixels",
    "opt.display.pixel_visible.help": (
        "Altura na tela (em pixels) de uma célula do mosaico a partir da qual a imagem fica "
        "claramente pixelada."),
    "opt.display.tiles_start.label": "Início do aparecimento das imagens",
    "opt.display.tiles_start.help": (
        "Altura de uma célula a partir da qual as imagens começam a substituir os pixels "
        "(transição). Deve ser menor que o valor final."),
    "opt.display.tiles_full.label": "Imagens totalmente visíveis",
    "opt.display.tiles_full.help": (
        "Altura de uma célula em que as imagens substituíram completamente os pixels."),
    "opt.mosaic.max_tiles.label": "Imagens simultâneas (máx.)",
    "opt.mosaic.max_tiles.help": (
        "Número máximo de imagens exibidas ao mesmo tempo no lugar dos pixels. São sempre as "
        "células mais próximas do ponto de zoom; as outras continuam pixels lisos. Reduza em "
        "uma máquina modesta (ex. 150), aumente com uma boa placa gráfica."),
    "opt.mosaic.adaptive.label": "Ajuste automático",
    "opt.mosaic.adaptive.help": (
        "Mede a fluidez continuamente: se quadros forem perdidos, o número de imagens "
        "simultâneas diminui automaticamente e volta a subir até o máximo quando a máquina "
        "acompanha."),
    "opt.mosaic.tile_resolution.label": "Resolução das miniaturas",
    "opt.mosaic.tile_resolution.help": (
        "Largura em pixels das miniaturas carregadas na memória gráfica. Mais alto = mais "
        "nítido durante o zoom, mas mais memória. Não pode exceder o tamanho das miniaturas "
        "do índice."),
    "opt.mosaic.candidates.label": "Variedade",
    "opt.mosaic.candidates.help": (
        "Para cada célula, uma imagem é sorteada entre as N de cor mais próxima (com "
        "preferência pelas melhores). 1 = sempre a melhor (mais fiel, mais repetitivo)."),
    "opt.mosaic.recent_exclusion.label": "Antirrepetição",
    "opt.mosaic.recent_exclusion.help": (
        "A imagem em que se dá o zoom não será nenhuma das N últimas exibidas em tela cheia."),
    "opt.mosaic.min_color_jump.label": 'Mudança de cor mínima',
    "opt.mosaic.min_color_jump.help": 'Diferença de cor (ΔE) mínima entre a imagem exibida e a seguinte. Evita que a sequência de zooms fique presa num mesmo tom (por exemplo, imagens cada vez mais brancas). 0 = sem restrição.',
    "opt.mosaic.prefer_detail.label": 'Preferência por imagens contrastadas',
    "opt.mosaic.prefer_detail.help": 'Favorece como imagem seguinte as imagens contrastadas em vez das quase uniformes (céu, parede, névoa…), para as quais o zoom tende a convergir. 0 = sem preferência, 1 = preferência forte.',
    "opt.mosaic.min_contrast.label": 'Contraste mínimo',
    "opt.mosaic.min_contrast.help": 'Contraste (desvio-padrão da luminância, de 0 a ~80) abaixo do qual uma imagem nunca é escolhida como seguinte: imagens quase uniformes, superexpostas, desfocadas… Continuam utilizáveis como pequenas miniaturas do mosaico. Referências: 5 = quase uniforme, 20 = foto pouco contrastada, 50 = muito contrastada.',
    "opt.mosaic.escape_stuck.label": 'Sair de impasses',
    "opt.mosaic.escape_stuck.help": 'Se a sequência ficar presa (imagem uniforme demais ou várias imagens seguidas do mesmo tom), o zoom segue para uma imagem contrastada sorteada. A correção de cor suaviza a transição e depois a imagem recupera as suas cores reais.',
    "opt.mosaic.loader_threads.label": "Threads de carregamento",
    "opt.mosaic.loader_threads.help": "Número de threads que decodificam imagens em segundo plano.",
    "opt.color.tolerance.label": "Tolerância (ΔE)",
    "opt.color.tolerance.help": (
        "Diferença de cor aceita sem retoque, medida em ΔE (espaço CIE Lab: ≈ 2 quase "
        "imperceptível, ≈ 10 claramente visível). Se a melhor imagem disponível estiver mais "
        "distante da cor da célula, ela é recolorida."),
    "opt.color.correction.label": "Intensidade da correção",
    "opt.color.correction.help": (
        "0 = nunca recolorir (aceita-se a aproximação), 1 = correção completa da diferença "
        "acima da tolerância. Útil sobretudo quando a base tem poucas imagens."),
    "opt.color.fade_seconds.label": "Retorno às cores originais",
    "opt.color.fade_seconds.help": (
        "Uma imagem recolorida que chega à tela cheia recupera gradualmente as suas cores "
        "reais durante este tempo."),
    "opt.index.workers.label": "Processos paralelos",
    "opt.index.workers.help": "Número de núcleos usados para analisar as imagens. 0 = todos.",
    "opt.index.aspect.label": "Formato da tela",
    "opt.index.aspect.help": (
        "Formato usado para calcular a cor da parte visível de cada imagem. «auto» o detecta. "
        "Alterá-lo provoca uma nova análise completa."),
    "opt.index.thumb_size.label": "Tamanho das miniaturas em cache",
    "opt.index.thumb_size.help": (
        "Lado maior das miniaturas guardadas no disco. Uma alteração só se aplica às imagens "
        "reanalisadas (use «Reanalisar tudo»)."),
    "opt.index.auto_hours.label": "Atualização automática",
    "opt.index.auto_hours.help": (
        "Ao iniciar o protetor de tela, se a base tiver mais de N horas, ela é atualizada em "
        "segundo plano com baixa prioridade (as fotos novas aparecem na próxima vez). "
        "0 = nunca."),
    "opt.daemon.idle_minutes.label": "Tempo de inatividade",
    'opt.daemon.idle_minutes.help': 'Tempo sem atividade de teclado ou mouse antes de o protetor de tela iniciar. Linux: detectado pelo próprio Mosaic Saver. Windows: aplicado ao tempo de espera da proteção de tela do Windows quando o Mosaic Saver é o ativo.',
    "opt.daemon.lock_on_exit.label": "Bloquear ao sair",
    "opt.daemon.lock_on_exit.help": 'Ao sair da proteção de tela (mouse, teclado), a sessão é bloqueada: a senha é pedida pela tela de bloqueio habitual do sistema. Linux: o mosaico continua visível até ela aparecer. Windows: marca a opção «Ao retomar, exibir a tela de logon».',
    "gui.title": "{app} — Configuração",
    "gui.file_status": "Arquivo: {path}",
    "btn.preview": "Pré-visualizar",
    "tip.preview": ("Executa o protetor de tela numa janela com as configurações exibidas "
                    "(mesmo não salvas). Esc para fechar. (F5)"),
    "btn.defaults": "Valores padrão",
    "btn.revert": "Descartar alterações",
    "btn.save": "Salvar",
    "menu.file": "&Arquivo",
    "act.save": "&Salvar",
    "act.open_config": "Abrir o arquivo de configuração",
    "act.open_cache": "Abrir a pasta de cache",
    "act.quit": "Sai&r",
    "menu.tools": "&Ferramentas",
    "act.preview": "&Pré-visualizar",
    "act.fullscreen": "Executar em &tela cheia",
    "act.index": "&Indexar agora",
    "act.reindex": "&Reanalisar tudo",
    "act.desktop_entry": "Adicionar ao menu de aplicativos",
    "menu.language": "&Idioma",
    "menu.help": "A&juda",
    "act.help": "A&juda",
    "act.options_ref": "Referência das &opções",
    "act.license": "&Licença",
    "act.about": "&Sobre",
    "dirs.add": "Adicionar…",
    "dirs.remove": "Remover",
    "dirs.choose": "Escolher uma pasta de imagens",
    "box.db": "Base de imagens",
    "btn.index": "Indexar agora",
    "tip.index": ("Analisa as imagens novas ou alteradas e remove as que desapareceram (as "
                  "configurações exibidas são salvas antes)."),
    "btn.reindex": "Reanalisar tudo",
    "tip.reindex": ("Recalcula todas as imagens (após mudar o formato da tela ou o tamanho "
                    "das miniaturas)."),
    "db.status": "<b>{n}</b> imagem(ns) na base — última atualização: {when}",
    "fmt.datetime": "%d/%m/%Y %H:%M",
    "db.never": "nunca",
    "box.autostart": "Início automático",
    "auto.check": ("Iniciar o protetor de tela automaticamente após o tempo de inatividade "
                   "(a cada sessão)"),
    'auto.linux_info': 'O Mosaic Saver detecta sozinho a inatividade (Wayland: KDE, Sway, Hyprland…; GNOME; X11) e inicia com a sua sessão através de um serviço de usuário do systemd. Estado: <b>{state}</b>.',
    "auto.state_active": "ativado e em execução",
    "auto.state_stopped": "ativado mas parado",
    "auto.state_disabled": "desativado",
    'auto.no_swayidle': "<span style='color:#c00'>Não é possível detectar a inatividade nesta sessão.</span> Instalar o swayidle pode ajudar: <code>{cmd}</code>.",
    "win.info": ("O Windows inicia a proteção de tela sozinho após o tempo de inatividade "
                 "(<i>Configurações → Personalização → Tela de bloqueio → Proteção de tela</i>)."),
    "win.set_saver": "Definir como proteção de tela",
    "win.open_settings": "Configurações de proteção de tela do Windows…",
    "win.state_active": "<b style='color:green'>O Mosaic Saver é a proteção de tela ativa.</b>",
    "win.state_inactive": "O Mosaic Saver não é a proteção de tela ativa.",
    "win.not_installed": ("Versão não instalada: use o instalador para registrá-la como "
                          "proteção de tela do Windows."),
    "help.title": "Ajuda — {app}",
    "help.guide": "Guia de uso",
    "help.options": "Referência das opções",
    "help.license": "Licença",
    "help.ref_title": "Referência das opções",
    "help.hover_hint": 'Passe o mouse sobre uma opção para ver aqui a ajuda. F1: ajuda completa.',
    "about.title": "Sobre o {app}",
    "about.desc": ("Protetor de tela com zoom infinito em fotomosaico: uma foto fica pixelada "
                   "à medida que o zoom avança, os seus pixels tornam-se outras fotos da mesma "
                   "cor e uma delas passa a ser a imagem seguinte."),
    "about.license": ("Software de código disponível, distribuído sob a <b>licença PolyForm "
                      "Noncommercial 1.0.0</b>: uso, cópia, modificação e redistribuição "
                      "gratuitos para qualquer fim não comercial (uso pessoal, lazer, estudo, "
                      "pesquisa…) e para qualquer organização beneficente, instituição de "
                      "ensino, organismo público de pesquisa, de saúde, de proteção ambiental "
                      "ou órgão governamental, qualquer que seja o seu financiamento. Todo uso "
                      "comercial requer a autorização dos autores. Fornecido «como está», sem "
                      "garantia."),
    "about.credits": "Concebido por Denis Grenier, desenvolvido com Claude AI (Anthropic).",
    "about.components": ("Componentes: pygame-ce / SDL2 (LGPL / zlib), Pillow (HPND), NumPy e "
                         "SciPy (BSD), Qt 6 via PySide6 (LGPL), ou PyQt6 (GPL) se já estiver "
                         "instalado no sistema."),
    "err.invalid_title": "Configurações inválidas",
    "err.tiles_order": ("«Início do aparecimento das imagens» deve ser menor que «Imagens "
                        "totalmente visíveis»."),
    "err.aspect": "Formato de tela inválido: «{a}» (exemplo: 16:9).",
    "err.no_ext": "Nenhuma extensão de arquivo é aceita.",
    "err.save_failed": "Não foi possível salvar:\n{e}",
    "info.no_dirs": ("Nenhuma pasta de imagens foi indicada: o protetor de tela não terá nada "
                     "para mostrar."),
    "msg.saved": "Salvo em {path}",
    "msg.preview_failed": "Não foi possível iniciar a pré-visualização.",
    "msg.index_done": "Indexação concluída",
    "msg.index_error": "Erro na indexação (veja o registro)",
    "msg.systemctl_failed": "systemctl falhou:\n{out}",
    "msg.desktop_added": "«Mosaic Saver» foi adicionado ao menu de aplicativos.\n({path})",
    "q.reindex_dirs": "As pastas mudaram. Atualizar a base de imagens agora?",
    "q.defaults": ("Restaurar todas as opções para os valores padrão? (as pastas são mantidas; "
                   "nada é salvo até clicar em Salvar)"),
    "q.save_changes": "Salvar as alterações?",
    "desktop.comment": "Configurar o protetor de tela de fotomosaico",
    "idx.missing_dir": "pasta não encontrada: {d}",
    "idx.locked": "Já há uma indexação em andamento.",
    "idx.scanning": "Explorando {n} pasta(s)…",
    "idx.found": "{found} imagens encontradas, {todo} a analisar, {removed} removida(s).",
    "idx.scan_progress": "Procurando imagens… {n} encontrada(s)",
    "idx.progress": "{done} / {total} imagens analisadas",
    "idx.eta_wait": "estimando o tempo restante…",
    "idx.eta_soon": "menos de um minuto restante",
    "idx.eta_min": "cerca de {n} min restantes",
    "idx.eta_hours": "cerca de {h} h {m} min restantes",
    "idx.errors": "{n} erro(s).",
    "idx.done": "Índice atualizado em {t} s ({path}).",
    "saver.load_error": "não foi possível carregar {key}: {e}",
    "saver.empty_title": "Mosaic Saver: nenhuma imagem na base",
    "saver.empty_hint": "Abra a configuração para escolher as suas pastas de imagens.",
    "saver.indexing": "Analisando imagens… elas aparecerão na próxima vez.",
    "cli.description": "Protetor de tela com zoom infinito em fotomosaico.",
    "cli.config": "arquivo de configuração TOML",
    "cli.index": "explora as pastas e atualiza a base",
    "cli.force": "reanalisar tudo",
    "cli.run": "executa o protetor de tela em tela cheia",
    "cli.window": "numa janela (Esc para sair)",
    "cli.record": "(depuração) grava imagens nesta pasta",
    "cli.duration": "(depuração) duração em segundos",
    "cli.screens": "(depuração) simula N telas em janelas",
    "cli.stats": '(depuração) mostra a carga medida a cada 5 s',
    "cli.preview": "pré-visualização numa janela",
    "cli.gui": "interface gráfica de configuração",
    "cli.path": "mostra apenas o caminho do arquivo de configuração",
    "cli.daemon": "(Linux) vigia a inatividade e inicia o protetor de tela",
    "cli.idle": "minutos de inatividade",
    "cli.gui_unavailable": "Interface gráfica indisponível ({e}).\nArquivo: {path}",
    'daemon.need_swayidle': 'não é possível detectar a inatividade nesta sessão; instalar o swayidle pode ajudar: {cmd}',
    "about.inspirations_title": 'Inspirações e obras anteriores',
    "about.inspirations_intro": 'O fotomosaico e o zoom infinito têm uma longa história. Algumas obras e programas que os exploraram antes do Mosaic Saver:',
    "about.independent": 'O Mosaic Saver é uma implementação independente: não reutiliza código, imagens nem recursos destas obras.',
    'btn.browse': 'Procurar…',
    'act.welcome': 'Assistente inicial…',
    'welcome.title': 'Bem-vindo ao {app}',
    'welcome.intro': '<b>Bem-vindo!</b> Três passos e pronto: escolha a pasta das suas fotos, o {app} as analisa (alguns minutos na primeira vez) e depois o protetor de tela inicia sozinho quando o computador fica inativo. Tudo pode ser alterado depois na configuração.',
    'welcome.folder': 'Pasta de fotos',
    'welcome.auto': 'Iniciar o protetor de tela automaticamente quando o computador estiver inativo',
    'welcome.note': 'Dica: quanto mais fotos (e mais variadas as cores), mais bonito fica o mosaico. Alguns milhares é o ideal; as subpastas são incluídas.',
    'welcome.start': 'Começar',
    'welcome.later': 'Mais tarde',
    'welcome.bad_folder': 'Esta pasta não existe.',
    'welcome.done': 'Suas fotos estão prontas. Uma pré-visualização será aberta numa janela: Espaço para dar zoom imediatamente, Esc para fechá-la.',
    'about.charity': '❤ Se você gosta deste programa, em vez de me pagar uma cerveja, proponho que doe algo a uma instituição de caridade de sua escolha.',
}
