"""PRG Starter per a VICE: detecta el fitxer i construeix l'ordre d'execucio.
Sense interficie: es pot provar sense pantalla."""
import os, re, json, shlex, platform, struct, subprocess
from i18n import t

EXT_TYPES = {'.prg': 'prg', '.t64': 't64', '.d64': 'd64', '.d71': 'd71', '.d81': 'd81',
             '.g64': 'g64', '.crt': 'crt', '.tap': 'tap', '.p00': 'p00', '.bin': 'bin'}

SOUND_RE = re.compile(r'\.(wav|flac)(\.xz)?$', re.I)

def sound_type(path):
    """'wav' o 'flac' si es una cinta en so (tambe .wav.xz i .flac.xz), si no None."""
    m = SOUND_RE.search(os.path.basename(path))
    return m.group(1).lower() if m else None

def analyse(path):
    """Retorna un dict amb el tipus, l'adreca de carrega, la mida i la maquina suggerida."""
    ext = os.path.splitext(path)[1].lower()
    info = {'file': os.path.basename(path), 'type': sound_type(path) or EXT_TYPES.get(ext, 'desconegut'),
            'size': os.path.getsize(path), 'load': None, 'machine': None, 'memory': None,
            'note': ''}
    if info['type'] == 'prg':
        with open(path, 'rb') as f:
            head = f.read(2)
        if len(head) == 2:
            load = struct.unpack('<H', head)[0]
            info['load'] = load
            body = info['size'] - 2
            info['end'] = (load + body) & 0xFFFF
            info['machine'], info['memory'], info['note'] = guess_vic_or_c64(load, body)
    elif info['type'] in ('d64', 'd71', 'd81', 'g64', 't64', 'tap', 'crt', 'wav', 'flac'):
        info['machine'] = 'auto'
    return info

def guess_vic_or_c64(load, body):
    """Adreca de carrega -> maquina i memoria necessaria (VIC-20 o C64)."""
    if load == 0x0801:
        return 'c64', None, t('g_c64')
    if load == 0xA000 and body == 8192:
        return 'vic20', 'block5', t('g_cart')
    if load >= 0xA000:
        return 'vic20', 'block5', t('g_block5')
    if 0x2000 <= load < 0x4000:
        return 'vic20', '8k', t('g_8k')
    if 0x0400 <= load < 0x1000:
        return 'vic20', '3k', t('g_3k')
    if 0x1000 <= load < 0x2000:
        return 'vic20', 'none', t('g_none')
    return 'vic20', None, t('g_unknown')

def _vice_path(name):
    system = platform.system()
    if system == 'Darwin':
        return '/Applications/VICE/%s.app/Contents/MacOS/%s' % (name, name)
    if system == 'Windows':
        return r'C:\Program Files\VICE\%s.exe' % name
    return name

EMU_KEYS = {'vic20': 'vice_vic20', 'c64': 'vice_c64', 'plus4': 'vice_plus4', 'pet': 'vice_pet'}
MACHINE_CHOICES = [('auto', t('machine_auto')), ('vic20', 'VIC-20'), ('c64', 'C64'),
                   ('plus4', 'C16 / Plus/4'), ('pet', 'PET')]

EMULATORS = [('vice', 'VICE'), ('z64k', 'Z64K')]
Z64K_MACHINES = ('vic20', 'c64')   # Z64K no fa C16/Plus4 ni PET

def auto_machine(load):
    return 'c64' if load == 0x0801 else 'vic20'

def default_config():
    system = platform.system()
    if system == 'Darwin':
        vice = '/Applications/VICE/xvic.app/Contents/MacOS/xvic'
        vice_c64 = '/Applications/VICE/x64sc.app/Contents/MacOS/x64sc'
    elif system == 'Windows':
        vice = r'C:\Program Files\VICE\xvic.exe'
        vice_c64 = r'C:\Program Files\VICE\x64sc.exe'
    else:
        vice = 'xvic'
        vice_c64 = 'x64sc'
    z64k = {'Darwin': '/Applications/Z64K/Z64K.jar', 'Windows': r'C:\Program Files\Z64K\Z64K.jar'}.get(system, '')
    return {'vice_vic20': vice, 'vice_c64': vice_c64,
            'vice_plus4': _vice_path('xplus4'), 'vice_pet': _vice_path('xpet'),
            'dimconsole': '', 'java': 'java', 'z64k_jar': z64k,
            'z64k_reset_tecla': 'r', 'z64k_reset_espera': 5, 'z64k_reset_modificador': 'option',
            'emulador_defecte': 'vice', 'emulador': {},
            }

def load_config(path):
    cfg = default_config()
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            cfg.update(json.load(f))
    return cfg

def save_config(path, cfg):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)

def raw_cartridge(path, outdir):
    """Treu la capçalera de 2 bytes d'un PRG de 8 K a $A000 i en desa el binari cru."""
    base = os.path.splitext(os.path.basename(path))[0] + '_a000.bin'
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, base)
    with open(path, 'rb') as f:
        data = f.read()[2:]
    with open(out, 'wb') as f:
        f.write(data)
    return out


# ---- primer PRG d'un .d64 (per decidir si es un programa de $A000) ----
def _d64_off(t, s):
    spt = lambda x: 21 if x <= 17 else 19 if x <= 24 else 18 if x <= 30 else 17
    return (sum(spt(i) for i in range(1, t)) + s) * 256

def t64_first_entry(path):
    """Primer fitxer utilitzat d'un .t64: (adreca de carrega, bytes amb capcalera) o None."""
    with open(path, 'rb') as f:
        data = f.read()
    count = struct.unpack('<H', data[34:36])[0] if len(data) > 36 else 0
    for k in range(max(count, 1)):
        e = data[64 + k * 32: 64 + k * 32 + 32]
        if len(e) < 32 or e[0] == 0:
            continue
        start, end = struct.unpack('<HH', e[2:6])
        off = struct.unpack('<I', e[8:12])[0]
        body = data[off:off + (end - start)]
        return start, struct.pack('<H', start) + body
    return None

def d64_first_prg_bytes(path):
    """Contingut complet (amb la capcalera de 2 bytes) del primer PRG del directori."""
    with open(path, 'rb') as f:
        data = f.read()
    sec = data[_d64_off(18, 1):_d64_off(18, 1) + 256]
    for k in range(8):
        e = sec[2 + k * 32:2 + k * 32 + 32]
        if e[0] & 0x07 == 2:
            t, sc = e[1], e[2]
            out = b''
            seen = set()
            while t and (t, sc) not in seen:
                seen.add((t, sc))
                blk = data[_d64_off(t, sc):_d64_off(t, sc) + 256]
                if blk[0] == 0:
                    out += blk[2:blk[1] + 1]
                    break
                out += blk[2:]
                t, sc = blk[0], blk[1]
            return out
    return b''

def d64_first_prg_load(path):
    """Adreca de carrega del primer PRG del directori, o None."""
    with open(path, 'rb') as f:
        data = f.read()
    sec = data[_d64_off(18, 1):_d64_off(18, 1) + 256]
    for k in range(8):
        e = sec[2 + k * 32:2 + k * 32 + 32]
        if e[0] & 0x07 == 2:
            t, sc = e[1], e[2]
            blk = data[_d64_off(t, sc):_d64_off(t, sc) + 256]
            return blk[2] | (blk[3] << 8)
    return None

def build_vice(cfg, info, path):
    """Ordre per a VICE. Autostart carrega i executa el fitxer (PRG, T64, D64...)."""
    machine = info.get('machine')
    if info.get('load') == 0xA000 and info.get('size') == 8194 and machine == 'vic20':
        return [cfg['vice_vic20'], '-cartA', path]
    if machine in EMU_KEYS and machine != 'vic20':
        exe = cfg[EMU_KEYS[machine]]
        extra = []
    else:
        exe = cfg['vice_vic20']
        extra = []
        if info.get('type') == 'prg' and info.get('load') is not None:
            # Memoria calculada per la mida i l'adreca (mateixa logica que la llista de programes)
            mem = required_memory(info['load'], info['size'] - 2)
            extra = MEM_ARGS[mem]
        else:
            mem = info.get('memory')
            if mem == 'block5':
                extra = ['-memory', '5']
            elif mem == '3k':
                extra = ['-memory', '3k']
            elif mem == '8k':
                extra = ['-memory', '8k']
    if info.get('type') == 'tap' and machine == 'vic20':
        # Cinta: DIMConsole la converteix a .d64 i es segueix el mateix flux que un disc
        d64 = convert_tap(cfg, path, 'vic20')
        return build_vice(cfg, {'type': 'd64', 'machine': 'vic20', 'memory': None}, d64)
    if info.get('type') == 't64' and machine != 'c64':
        first = t64_first_entry(path)
        if first and first[0] == 0xA000:
            out = os.path.join(os.path.expanduser('~'), '.prg_starter', 'tmp')
            os.makedirs(out, exist_ok=True)
            prg = os.path.join(out, 'a000.prg')
            with open(prg, 'wb') as f:
                f.write(first[1])
            return [exe, '-cartA', prg]
    if info.get('type') in ('d64', 'd71', 'd81') and machine == 'vic20':
        if d64_first_prg_load(path) == 0xA000:
            # Programa de $A000: s'extreu el PRG del disc i s'adjunta com a cartutx (com Sargon)
            out = os.path.join(os.path.expanduser('~'), '.prg_starter', 'tmp')
            os.makedirs(out, exist_ok=True)
            prg = os.path.join(out, 'a000.prg')
            with open(prg, 'wb') as f:
                f.write(d64_first_prg_bytes(path))
            return [exe, '-cartA', prg]
    return [exe] + extra + ['-autostart', path]

def build(cfg, info, path, emulator='vice'):
    """Ordre per al fitxer obert. Z64K nomes fa VIC-20: per a la resta es fa servir VICE."""
    if (emulator == 'z64k' and info.get('type') == 'prg' and info.get('load') is not None
            and info.get('machine') in (None,) + Z64K_MACHINES):
        return z64k_cmd(cfg, path, info.get('machine') or 'vic20', 'auto', info['load'], info['size'] - 2)
    return build_vice(cfg, info, path)

def search_roots():
    """Carpetes on buscar els emuladors, segons el sistema operatiu."""
    system = platform.system()
    home = os.path.expanduser('~')
    if system == 'Darwin':
        return ['/Applications', os.path.join(home, 'Applications'), '/usr/local/bin', '/opt/homebrew/bin']
    if system == 'Windows':
        return [os.environ.get('ProgramFiles', r'C:\Program Files'),
                os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)'),
                os.path.join(home, 'Downloads'), os.path.join(home, 'Desktop')]
    return ['/usr/bin', '/usr/local/bin', '/opt', os.path.join(home, '.local', 'bin'), home]

def find_program(names, roots=None, max_depth=7):
    """Busca un executable amb un d'aquests noms (sense extensio), primer al PATH i despres a les carpetes."""
    import shutil
    exts = ['.exe', ''] if platform.system() == 'Windows' else ['']
    for n in names:
        for e in exts:
            hit = shutil.which(n + e)
            if hit:
                return hit
    for root in (roots or search_roots()):
        if not os.path.isdir(root):
            continue
        base_depth = root.rstrip(os.sep).count(os.sep)
        for dirpath, dirnames, filenames in os.walk(root):
            if dirpath.count(os.sep) - base_depth >= max_depth:
                dirnames[:] = []
                continue
            for fn in filenames:
                stem, ext = os.path.splitext(fn)
                full = os.path.join(dirpath, fn)
                if fn.lower() in [n.lower() for n in names]:
                    return full
                if stem.lower() in [n.lower() for n in names] and ext.lower() in ('.exe', ''):
                    if os.access(full, os.X_OK) or fn.lower().endswith('.exe'):
                        return full
    return None

def autodetect(cfg):
    """Omple les rutes que falten. Retorna la llista de les que ha trobat."""
    found = []
    for key, names in [('vice_vic20', ['xvic']), ('vice_c64', ['x64sc', 'x64']), ('vice_plus4', ['xplus4']),
                       ('vice_pet', ['xpet']), ('dimconsole', ['DIMConsole', 'dimconsole']),
                       ('java', ['java']), ('z64k_jar', ['Z64K.jar'])]:
        if not os.path.isfile(cfg.get(key, '') or ''):
            hit = find_program(names)
            if hit:
                cfg[key] = hit
                found.append((key, hit))
    return found


# ---- programes d'una imatge (disc, cinta) : llista i execucio ----
TMP_DIR = os.path.join(os.path.expanduser('~'), '.prg_starter', 'tmp')

def _chain(data, t, s):
    out = b''
    seen = set()
    while t and (t, s) not in seen:
        seen.add((t, s))
        blk = data[_d64_off(t, s):_d64_off(t, s) + 256]
        if blk[0] == 0:
            out += blk[2:blk[1] + 1]
            break
        out += blk[2:]
        t, s = blk[0], blk[1]
    return out

def d64_programs(path):
    """Tots els PRG tancats (no esborrats) d'un .d64: nom i bytes (amb la capcalera de carrega)."""
    with open(path, 'rb') as f:
        data = f.read()
    res = []
    t, s = 18, 1
    seen = set()
    while t and (t, s) not in seen:
        seen.add((t, s))
        sec = data[_d64_off(t, s):_d64_off(t, s) + 256]
        for k in range(8):
            e = sec[2 + k * 32:2 + k * 32 + 32]
            if e[0] & 0x07 == 2 and e[0] & 0x80:   # PRG i tancat
                name = e[3:19].rstrip(b'\xa0').decode('latin1')
                res.append({'name': name, 'prg': _chain(data, e[1], e[2])})
        t, s = sec[0], sec[1]
    return res

def t64_programs(path):
    """Tots els fitxers d'un .t64: nom i bytes amb la capcalera de carrega."""
    with open(path, 'rb') as f:
        d = f.read()
    res = []
    cnt = struct.unpack('<H', d[34:36])[0]
    for k in range(cnt):
        e = d[64 + k * 32:96 + k * 32]
        if len(e) < 32 or e[0] == 0:
            continue
        st, en = struct.unpack('<HH', e[2:6])
        off = struct.unpack('<I', e[8:12])[0]
        name = e[16:32].rstrip(b' \x00').decode('latin1')
        res.append({'name': name, 'prg': struct.pack('<H', st) + d[off:off + (en - st)]})
    return res

BASIC_STARTS = (0x0401, 0x0801, 0x1001, 0x1201, 0x1C01)

def looks_basic(prg):
    """Un programa BASIC es una cadena de linies: cada enllac apunta a la seguent linia, els numeros
    de linia pugen, cada linia acaba en 0 i la cadena acaba amb un enllac 0. Aixi un codi maquina
    que casualment comenci amb un valor semblant no es confon amb BASIC."""
    if len(prg) < 6:
        return False
    load = prg[0] | (prg[1] << 8)
    if load not in BASIC_STARTS:
        return False
    pos, prev, lines = 2, -1, 0
    while True:
        if pos + 2 > len(prg):
            return False
        link = prg[pos] | (prg[pos + 1] << 8)
        if link == 0:
            return lines > 0
        if pos + 4 > len(prg):
            return False
        num = prg[pos + 2] | (prg[pos + 3] << 8)
        if num <= prev:
            return False
        nxt = link - load + 2          # desplacament dins el .prg de la seguent linia
        if nxt <= pos or nxt > len(prg):
            return False
        if 0 not in prg[pos + 4:nxt]:  # la linia ha d'acabar en 0
            return False
        prev, lines, pos = num, lines + 1, nxt

def functional(progs):
    """Deixa tots els programes no buits, BASIC inclosos."""
    out = []
    for p in progs:
        prg = p['prg']
        load = prg[0] | (prg[1] << 8) if len(prg) >= 2 else 0
        if len(prg) < 3:   # buits
            continue
        out.append({'name': p['name'], 'prg': prg, 'load': load, 'size': len(prg) - 2,
                    'basic': looks_basic(prg), 'first': not out})
    return out

def convert_tap(cfg, path, machine='vic20'):
    """Converteix un .tap a .d64 amb DIMConsole i retorna la ruta del .d64."""
    dim_machine = {'vic20': 'vic20', 'c64': 'c64', 'plus4': 'c16'}.get(machine)
    if dim_machine is None:
        raise ValueError(t('e_dim_machine', machine))
    if not cfg.get('dimconsole') or not os.path.isfile(cfg['dimconsole']):
        raise ValueError(t('e_dim_path'))
    os.makedirs(TMP_DIR, exist_ok=True)
    d64 = os.path.join(TMP_DIR, os.path.splitext(os.path.basename(path))[0] + '.d64')
    r = subprocess.run([cfg['dimconsole'], 'convert', path, d64, '--machine', dim_machine, '--force'],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.isfile(d64):
        raise ValueError(t('e_dim_fail', (r.stderr or r.stdout).strip()))
    return d64

def convert_sound(cfg, path, machine='vic20'):
    """Cinta en so (.wav, .flac, .xz): DIMConsole la converteix a .t64 i en retorna la ruta."""
    dim_machine = {'vic20': 'vic20', 'c64': 'c64', 'plus4': 'c16'}.get(machine)
    if dim_machine is None:
        raise ValueError(t('e_dim_machine', machine))
    if not cfg.get('dimconsole') or not os.path.isfile(cfg['dimconsole']):
        raise ValueError(t('e_dim_path'))
    os.makedirs(TMP_DIR, exist_ok=True)
    stem = SOUND_RE.sub('', os.path.basename(path))
    t64 = os.path.join(TMP_DIR, stem + '.t64')
    r = subprocess.run([cfg['dimconsole'], 'convert', path, t64, '--machine', dim_machine, '--force'],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.isfile(t64):
        raise ValueError(t('e_dim_fail', (r.stderr or r.stdout).strip()))
    return t64

def open_image(cfg, path, machine='vic20'):
    """Retorna (imatge, programes funcionals) d'un .d64, .t64, .tap o una cinta en so."""
    ext = os.path.splitext(path)[1].lower()
    image = path
    if sound_type(path):
        image = convert_sound(cfg, path, machine)
        ext = '.t64'
    elif ext == '.tap':
        image = convert_tap(cfg, path, machine)
        ext = '.d64'
    if ext == '.d64':
        progs = d64_programs(image)
    elif ext == '.t64':
        progs = t64_programs(image)
    else:
        raise ValueError(t('e_format', ext))
    return image, functional(progs)

IMAGE_TYPES = ('d64', 't64', 'tap', 'wav', 'flac')

MEM_CHOICES = [('auto', t('machine_auto')),
               ('none', t('mem_none')),
               ('3k', t('mem_3k')),
               ('8k', t('mem_8k')),
               ('16k', t('mem_16k')),
               ('24k', t('mem_24k')),
               ('5', t('mem_5')),
               ('all', t('mem_all'))]
MEM_ARGS = {k: ['-memory', k] for k in ('none', '3k', '8k', '16k', '24k', 'all', '5')}

def required_memory(load, size):
    """Memoria que necessita un programa segons on comenca i on acaba (no nomes l'adreca de carrega)."""
    end = load + size
    if load >= 0xA000:
        return '5'
    if load < 0x1000 and end > 0x2000:
        return 'all'
    if end > 0xA000:
        return 'all'
    if end > 0x6000:
        return '24k'
    if end > 0x4000:
        return '16k'
    if end > 0x2000:
        return '8k'
    if load < 0x1000:
        return '3k'
    return 'none'

def mem_key(src, entry):
    return os.path.basename(src) + '|' + entry['name']

def prg_to_crt(prg, out):
    """Escriu un cartutx CRT del VIC-20 de 8 K a $A000 a partir d'un .prg de cartutx.
    Capcalera de 64 bytes ('VIC20 CARTRIDGE'), tipus 0 (cartutx normal), EXROM=0, GAME=1,
    i un paquet CHIP amb les dades a l'adreca $A000."""
    body = prg[2:2 + 0x2000]
    if len(body) < 0x2000:
        body = body + bytes(0x2000 - len(body))
    head = bytearray(64)
    head[0:16] = b'VIC20 CARTRIDGE '   # signatura que espera el VIC-20 (VICE la comprova)
    head[16:20] = (0x40).to_bytes(4, 'big')
    head[20:22] = b'\x01\x00'
    head[22:24] = b'\x00\x00'
    head[24] = 0      # EXROM
    head[25] = 1      # GAME
    name = b'PRG Starter'
    head[32:32 + len(name)] = name
    chip = bytearray(b'CHIP')
    chip += (0x10 + 0x2000).to_bytes(4, 'big')
    chip += (0).to_bytes(2, 'big')          # tipus: ROM
    chip += (0).to_bytes(2, 'big')          # banc 0
    chip += (0xA000).to_bytes(2, 'big')     # adreca de carrega
    chip += (0x2000).to_bytes(2, 'big')     # mida de la imatge
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'wb') as f:
        f.write(bytes(head) + bytes(chip) + body)
    return out

def z64k_cmd(cfg, prg_path, machine, mem, load, size):
    """Ordre de Z64K: java -jar Z64K.jar <vic20|c64> [-memory <mem> | -full] <fitxer.prg>.
    El bloc 5 ($A000) s'obte amb -memory all. El C64 no te opcions de memoria."""
    if not cfg.get('z64k_jar') or not os.path.isfile(cfg['z64k_jar']):
        raise ValueError(t('e_z64k_jar'))
    head = [cfg.get('java') or 'java', '-jar', cfg['z64k_jar'], machine]
    if machine == 'c64':
        return head + [prg_path]
    if mem in (None, 'auto'):
        mem = required_memory(load, size)
    if mem == '5':
        return head + ['-memory', 'all', prg_path]
    return head + ['-memory', mem, prg_path]

def write_prg(entry):
    """Desa un programa d'un disc o cinta com a .prg (amb la capcalera de carrega) per a Z64K."""
    d = os.path.join(TMP_DIR, 'prg')
    os.makedirs(d, exist_ok=True)
    name = re.sub(r'[^A-Za-z0-9_-]+', '_', entry['name'].strip()).strip('_') or 'programa'
    out = os.path.join(d, name + '.prg')
    with open(out, 'wb') as f:
        f.write(entry['prg'])
    return out

def launch_program(cfg, image, entry, src, mem=None, machine=None, emu=None):
    """Ordre de VICE per executar un programa triat.
    mem: 'auto', 'none', '3k', '8k' o '5' (nomes VIC-20). machine: 'auto', 'vic20', 'c64', 'plus4' o 'pet'.
    Si mem o machine son None, s'usa el valor recordat per a aquest programa (o l'automatic)."""
    key = mem_key(src, entry)
    if mem is None:
        mem = cfg.get('memoria', {}).get(key, 'auto')
    if machine is None:
        machine = cfg.get('maquina', {}).get(key, 'auto')
    if machine == 'auto':
        machine = auto_machine(entry['load'])
    if emu is None:
        emu = cfg.get('emulador', {}).get(key, cfg.get('emulador_defecte', 'vice'))
    # Els emuladors executen sempre un .prg: un .prg es passa tal qual; un .d64, .t64 o .tap
    # s'extreu el programa triat i es passa com a .prg (sense muntar imatges ni -autostart d'imatge)
    prg_file = src if os.path.splitext(src)[1].lower() == '.prg' else write_prg(entry)
    if emu == 'z64k' and machine in Z64K_MACHINES:
        return z64k_cmd(cfg, prg_file, machine, mem, entry['load'], entry['size'])
    if machine != 'vic20':
        return [cfg[EMU_KEYS[machine]], '-autostart', prg_file]
    exe = cfg['vice_vic20']
    prg = entry['prg']
    cart = len(prg) == 8194 and prg[0:2] == b'\x00\xa0'
    if cart and mem in ('auto', '5', 'all'):
        os.makedirs(TMP_DIR, exist_ok=True)
        out = os.path.join(TMP_DIR, 'a000.prg')
        with open(out, 'wb') as f:
            f.write(prg)
        return [exe, '-cartA', out]
    if mem == 'auto':
        mem = required_memory(entry['load'], entry['size'])
    extra = MEM_ARGS[mem]
    return [exe] + extra + ['-autostart', prg_file]
