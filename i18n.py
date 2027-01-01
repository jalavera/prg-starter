"""Textos de la interficie en catala (ca) i angles (en). L'idioma es llegeix de config.json ('idioma')."""
import json, os

HOME = os.path.join(os.path.expanduser('~'), '.prg_starter')
CFG = os.path.join(HOME, 'config.json')

def _idioma():
    try:
        with open(CFG, encoding='utf-8') as f:
            return json.load(f).get('idioma', 'ca')
    except Exception:
        return 'ca'

LANG = _idioma() if _idioma() in ('ca', 'en') else 'ca'

STR = {
 'ca': {
  'app_title': 'PRG Starter - VICE / Z64K',
  'btn_open': 'Obrir', 'btn_setup': 'Setup', 'btn_help': 'Ajuda', 'btn_memory': 'Memòria...',
  'btn_order': 'Ordre...', 'btn_bytes': 'bytes', 'lbl_machine': 'Màquina:',
  'machine_auto': 'Automàtica',
  'start_text': 'Obre un fitxer per començar.\n',
  'dlg_open_title': 'Obre un fitxer de Commodore',
  'info_file': 'Fitxer: %s', 'info_type': 'Tipus: %s', 'info_size': 'Mida: %d bytes',
  'info_load': 'Adreça de càrrega: $%04X', 'info_end': 'Final aproximat: $%04X',
  'info_machine': 'Màquina: %s', 'info_memory': 'Memòria: %s',
  'err_title': 'Error', 'warn_open_first': 'Obre primer un fitxer.',
  'ask_exe': "Indica l'executable de VICE",
  'err_no_program': "No hi ha cap programa executable en aquest fitxer.",
  'order_title': 'Ordre',
  'order_info': "Per a discs i cintes, obre «Memòria...» i tria el programa: allà es mostra l'ordre.",
  'memory_title': 'Memòria', 'memory_need_image': 'Obre primer un .d64, .t64 o .tap.',
  'list_title': 'Programes de la imatge',
  'col_basic': 'BASIC', 'col_machine': 'màquina',
  'col_load': 'carrega $%04X  %d bytes',
  'lbl_memory': 'Memòria (VIC-20):',
  'chk_remember': 'Recorda la màquina i la memòria per a aquest programa',
  'btn_show_cmd': "Mostra l'ordre", 'btn_run': 'Executa',
  'cmd_title': "Ordre d'execució", 'btn_copy': 'Copia', 'btn_close': 'Tanca',
  'setup_title': 'Setup',
  'f_xvic': 'Ruta de xvic (VIC-20)', 'f_x64sc': 'Ruta de x64sc (C64)',
  'f_xplus4': 'Ruta de xplus4 (C16/Plus/4)', 'f_xpet': 'Ruta de xpet (PET)',
  'f_dim': 'Ruta de DIMConsole', 'f_lang': 'Idioma / Language',
  'lang_restart': "L'idioma canvia en reiniciar el programa.",
  'btn_browse': 'Cerca...', 'btn_search': 'Busca', 'btn_save': 'Desa',
  'dlg_pick_exe': 'Tria el fitxer', 'search_title': 'Cerca',
  'search_notfound': "No he trobat l'executable. Usa Cerca... per indicar-lo.",
  'help': ("Obre un fitxer (PRG, T64, D64, TAP, WAV, FLAC...). Les imatges i cintes mostren la llista "
           "de programes: tria'n un i prem Executa.\n\n"
           "Emulador: VICE (xvic, x64sc, xplus4, xpet) o Z64K (VIC-20 i C64). Z64K i VICE reben sempre "
           "el programa com a .prg.\n\n"
           "Memòria: el launcher proposa la que cal segons la mida i l'adreça. Si hi ha un BASIC que no cap, "
           "el programa es corromp.\n\n"
           "Codi màquina (no BASIC): RUN no l'arrenca. Els cartutxos de $A000 arranquen sols; "
           "en els altres casos pot caldre un SYS.\n\n"
           "Setup: rutes dels emuladors, DIMConsole, Z64K.jar, Java i la tecla de reset de Z64K."),
  'mem_none': 'Sense expansió · cap bloc · $1000–$1FFF',
  'mem_3k': '3 K · bloc 0 · $0400–$0FFF', 'mem_8k': '8 K · bloc 1 · $2000–$3FFF',
  'mem_16k': '16 K · blocs 1–2 · $2000–$5FFF', 'mem_24k': '24 K · blocs 1–3 · $2000–$7FFF',
  'mem_5': '8 K · bloc 5 · $A000–$BFFF',
  'mem_all': 'Completa · blocs 0,1,2,3,5 · $0400–$7FFF i $A000–$BFFF',
  'mem_auto': 'Automàtica',
  'e_dim_machine': 'DIMConsole no converteix cintes de %s',
  'e_dim_path': 'Cal la ruta de DIMConsole (Setup) per convertir cintes .tap.',
  'f_java': 'Ruta de Java (java)',
  'f_z64k': 'Ruta de Z64K.jar',
  'f_reset_mod': "Modificador",
  'btn_capture': "Captura",
  'msg_press_key': "Prem una tecla...",
  'f_reset_key': "Tecla de reset (amb modificador)",
  'f_reset_wait': "Segons d'espera abans de la tecla de reset",
  'lbl_emulator': 'Emulador:',
  'ask_jar': 'Indica el fitxer Z64K.jar',
  'e_z64k_jar': 'Cal la ruta de Z64K.jar (Setup) per fer servir Z64K.',
  'note_cart': "Aquest és un programa de codi màquina a $A000: RUN no l'arrenca. Fes Arxiu > Reset > Soft a l'emulador perquè el programa arrenqui.",
  'note_disc_basic': 'Escriu LOAD"%s",8,1 i després RUN.',
  'note_disc_mc': 'Escriu LOAD"%s",8,1 i després fes Arxiu > Reset > Soft (o el SYS del programa).',
  'note_cart_dbg': "Aquest és un programa de codi màquina a $A000: RUN no l'arrenca. Fes Arxiu > Reset > Soft a l'emulador perquè el programa arrenqui.\n\nBytes 2 a 9 del fitxer: %s (vector $%04X). No hi ha signatura de cartutx, així que no es pot calcular el SYS.",
  'note_cart_sys': "Aquest és un programa de codi màquina a $A000: RUN no l'arrenca. Fes Arxiu > Reset > Soft a l'emulador, o escriu SYS %d (adreça $%04X).",
  'note_mc_cart': "Codi màquina a $%04X (cartutx): RUN no l'arrenca. Pots fer Arxiu > Reset > Soft, o bé provar SYS %d (suggeriment, pot no funcionar).",
  'note_mc_cart_nosys': "Codi màquina a $%04X: RUN no l'arrenca. Pots fer Arxiu > Reset > Soft, o bé cercar l'adreça SYS del programa.",
  'note_mc_cands': "Codi màquina a $%04X: RUN no l'arrenca. Pots fer Arxiu > Reset > Soft, o bé provar un d'aquests SYS (suggeriments, no garantits): %s",
  'note_mc': "Aquest és un programa de codi màquina, no BASIC: RUN no l'arrenca. Fes Arxiu > Reset > Soft a l'emulador, o cerca el SYS del programa.",
  'note_mc_sys': "Aquest és un programa de codi màquina, no BASIC: RUN no l'arrenca. Fes Arxiu > Reset > Soft, o prova SYS %d (adreça de càrrega $%04X). El SYS és un suggeriment, no està garantit.",
  'note_title': 'Codi màquina',
  'note_sys_only': "Aquest és un programa de codi màquina a $A000: RUN no l'arrenca. Prova SYS %d (vector de la cartutxera, $%04X). És un suggeriment: pot no funcionar.",
  'e_dim_fail': 'DIMConsole no ha pogut convertir la cinta: %s',
  'e_format': 'Format no suportat per llistar programes: %s',
  'g_c64': 'Programa de C64', 'g_cart': 'Cartutxera de VIC-20 a $A000 (8 K)',
  'g_block5': 'Carrega a $A000 o superior: cal bloc 5', 'g_8k': "Carrega a 8 K de memòria d'expansió",
  'g_3k': 'Carrega per sota de $1000: cal expansió de 3 K', 'g_none': 'VIC-20 sense expansió',
  'g_unknown': 'Adreça desconeguda',
  'list_basic': 'BASIC', 'list_machine_kind': 'màquina',
 },
 'en': {
  'app_title': 'PRG Starter - VICE / Z64K',
  'btn_open': 'Open', 'btn_setup': 'Setup', 'btn_help': 'Help', 'btn_memory': 'Memory...',
  'btn_order': 'Command...', 'btn_bytes': 'bytes', 'lbl_machine': 'Machine:',
  'machine_auto': 'Automatic',
  'start_text': 'Open a file to start.\n',
  'dlg_open_title': 'Open a Commodore file',
  'info_file': 'File: %s', 'info_type': 'Type: %s', 'info_size': 'Size: %d bytes',
  'info_load': 'Load address: $%04X', 'info_end': 'Approximate end: $%04X',
  'info_machine': 'Machine: %s', 'info_memory': 'Memory: %s',
  'err_title': 'Error', 'warn_open_first': 'Open a file first.',
  'ask_exe': 'Select the VICE executable',
  'err_no_program': 'There is no runnable program in this file.',
  'order_title': 'Command',
  'order_info': 'For discs and tapes, open "Memory..." and pick a program: the command is shown there.',
  'memory_title': 'Memory', 'memory_need_image': 'Open a .d64, .t64 or .tap first.',
  'list_title': 'Programs in the image',
  'col_basic': 'BASIC', 'col_machine': 'machine',
  'col_load': 'loads at $%04X  %d bytes',
  'lbl_memory': 'Memory (VIC-20):',
  'chk_remember': 'Remember the machine and memory for this program',
  'btn_show_cmd': 'Show command', 'btn_run': 'Run',
  'cmd_title': 'Launch command', 'btn_copy': 'Copy', 'btn_close': 'Close',
  'setup_title': 'Setup',
  'f_xvic': 'xvic path (VIC-20)', 'f_x64sc': 'x64sc path (C64)',
  'f_xplus4': 'xplus4 path (C16/Plus/4)', 'f_xpet': 'xpet path (PET)',
  'f_dim': 'DIMConsole path', 'f_lang': 'Language / Idioma',
  'lang_restart': 'The language changes when you restart the program.',
  'btn_browse': 'Browse...', 'btn_search': 'Search', 'btn_save': 'Save',
  'dlg_pick_exe': 'Choose the file', 'search_title': 'Search',
  'search_notfound': 'Executable not found. Use Browse... to set it.',
  'help': ('Open a file (PRG, T64, D64, TAP, WAV, FLAC...). Disc and tape images show the program '
           'list: pick one and press Run.\n\n'
           'Emulator: VICE (xvic, x64sc, xplus4, xpet) or Z64K (VIC-20 and C64). Both always receive '
           'the program as a .prg.\n\n'
           'Memory: the launcher suggests what is needed from the size and the address. If a BASIC '
           'program does not fit, it gets corrupted.\n\n'
           'Machine code (not BASIC): RUN does not start it. Cartridges at $A000 start by themselves; '
           'in other cases you may need a SYS.\n\n'
           'Setup: emulator paths, DIMConsole, Z64K.jar, Java and the Z64K reset key.'),
  'mem_none': 'No expansion · no block · $1000–$1FFF',
  'mem_3k': '3 K · block 0 · $0400–$0FFF', 'mem_8k': '8 K · block 1 · $2000–$3FFF',
  'mem_16k': '16 K · blocks 1–2 · $2000–$5FFF', 'mem_24k': '24 K · blocks 1–3 · $2000–$7FFF',
  'mem_5': '8 K · block 5 · $A000–$BFFF',
  'mem_all': 'Full · blocks 0,1,2,3,5 · $0400–$7FFF and $A000–$BFFF',
  'mem_auto': 'Automatic',
  'e_dim_machine': 'DIMConsole does not convert tapes for %s',
  'e_dim_path': 'Set the DIMConsole path (Setup) to convert .tap tapes.',
  'f_java': 'Java path (java)',
  'f_z64k': 'Z64K.jar path',
  'f_reset_mod': "Modifier",
  'btn_capture': "Capture",
  'msg_press_key': "Press a key...",
  'f_reset_key': "Reset key (with modifier)",
  'f_reset_wait': "Seconds to wait before the reset key",
  'lbl_emulator': 'Emulator:',
  'ask_jar': 'Locate Z64K.jar',
  'e_z64k_jar': 'Set the Z64K.jar path (Setup) to use Z64K.',
  'note_cart': "This is a machine code program at $A000: RUN does not start it. Choose File > Reset > Soft in the emulator so the program starts.",
  'note_disc_basic': 'Type LOAD"%s",8,1 and then RUN.',
  'note_disc_mc': "Type LOAD\"%s\",8,1 and then choose File > Reset > Soft (or the SYS of the program).",
  'note_cart_dbg': "This is a machine code program at $A000: RUN does not start it. Choose File > Reset > Soft in the emulator so the program starts.\n\nFile bytes 2 to 9: %s (vector $%04X). There is no cartridge signature, so the SYS cannot be worked out.",
  'note_cart_sys': "This is a machine code program at $A000: RUN does not start it. Choose File > Reset > Soft in the emulator, or type SYS %d (address $%04X).",
  'note_mc_cart': "Machine code at $%04X (cartridge): RUN does not start it. You can choose File > Reset > Soft, or try SYS %d (a suggestion, may not work).",
  'note_mc_cart_nosys': "Machine code at $%04X: RUN does not start it. You can choose File > Reset > Soft, or look up the program's SYS address.",
  'note_mc_cands': "Machine code at $%04X: RUN does not start it. You can choose File > Reset > Soft, or try one of these SYS suggestions (not guaranteed): %s",
  'note_mc': "This is a machine code program, not BASIC: RUN does not start it. Choose File > Reset > Soft in the emulator, or look up the program's SYS address.",
  'note_mc_sys': "This is a machine code program, not BASIC: RUN does not start it. Choose File > Reset > Soft, or try SYS %d (load address $%04X). The SYS is a suggestion, not guaranteed.",
  'note_title': 'Machine code',
  'note_sys_only': "This is a machine code program at $A000: RUN does not start it. Try SYS %d (cartridge vector, $%04X). It is a suggestion and may not work.",
  'e_dim_fail': 'DIMConsole could not convert the tape: %s',
  'e_format': 'Format not supported to list programs: %s',
  'g_c64': 'C64 program', 'g_cart': 'VIC-20 cartridge at $A000 (8 K)',
  'g_block5': 'Loads at $A000 or above: needs block 5', 'g_8k': 'Loads into 8 K of expansion memory',
  'g_3k': 'Loads below $1000: needs 3 K expansion', 'g_none': 'VIC-20 without expansion',
  'g_unknown': 'Unknown address',
  'list_basic': 'BASIC', 'list_machine_kind': 'machine',
 },
}

def t(key, *args):
    s = STR[LANG].get(key) or STR['ca'].get(key, key)
    return s % args if args else s
