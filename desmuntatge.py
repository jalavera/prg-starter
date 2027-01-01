"""Heuristiques per proposar adreces d'entrada (SYS) per a un programa de codi maquina 6502.
Son suggeriments: no es poden garantir."""

ONE = {0x00,0x40,0x60,0x08,0x18,0x28,0x38,0x48,0x58,0x68,0x78,0x88,0x98,0xA8,0xB8,0xC8,0xD8,0xE8,0xF8,
       0x0A,0x2A,0x4A,0x6A,0x8A,0xAA,0xCA,0xEA,0x1A,0x3A,0x5A,0x7A,0x9A,0xBA,0xDA,0xFA}
THREE = {0x0C,0x0D,0x0E,0x19,0x1C,0x1D,0x1E,0x20,0x2C,0x2D,0x2E,0x39,0x3C,0x3D,0x3E,0x4C,0x4D,0x4E,
         0x59,0x5D,0x5E,0x6C,0x6D,0x6E,0x79,0x7D,0x7E,0x8C,0x8D,0x8E,0x99,0x9C,0x9D,0x9E,0xAC,0xAD,
         0xAE,0xB9,0xBC,0xBD,0xBE,0xCC,0xCD,0xCE,0xD9,0xDD,0xDE,0xEC,0xED,0xEE,0xF9,0xFD,0xFE}

def _len(op):
    if op in ONE: return 1
    if op in THREE: return 3
    return 2

def _sweep(body):
    """Recorregut lineal: retorna (desplacament, opcode, operand) de cada instruccio."""
    out, pos = [], 0
    while pos < len(body):
        n = _len(body[pos])
        if pos + n > len(body):
            break
        out.append((pos, body[pos], body[pos + 1:pos + n]))
        pos += n
    return out

def candidats_sys(prg, max_refs=3):
    """Retorna una llista de (adreca, motiu) ordenada de millor a pitjor suggeriment.
    1) per a un cartutx a $A000 (signatura A0CBM): el reinici de la ROM ($FD22, SYS 64802) i el vector d'arrencada;
    2) adreca de carrega del programa;
    3) les adreces mes cridades (JSR/JMP) des de dins del mateix bloc."""
    if len(prg) < 4:
        return []
    load = prg[0] | (prg[1] << 8)
    body = prg[2:]
    end = load + len(body)
    out = []
    def add(addr, motiu):
        if addr not in [a for a, _ in out]:
            out.append((addr, motiu))
    if load >= 0xA000 and len(prg) >= 11 and prg[6:11] == b'\x41\x30\xc3\xc2\xcd':
        add(0xFD22, 'reinici de la ROM del VIC-20 (SYS 64802)')
        add(prg[2] | (prg[3] << 8), 'vector d\'arrencada del cartutx')
    if load < 0xA000:  # a $A000 les dues primeres adreces son vectors, no codi
        add(load, 'adreca de carrega')
    refs = {}
    for pos, op, opd in _sweep(body):
        if op in (0x20, 0x4C) and len(opd) == 2:
            tg = opd[0] | (opd[1] << 8)
            if load <= tg < end:
                refs[tg] = refs.get(tg, 0) + 1
    for tg, n in sorted(refs.items(), key=lambda kv: -kv[1])[:max_refs]:
        if n >= 2:
            add(tg, 'cridada %d cops des del programa' % n)
    return out
