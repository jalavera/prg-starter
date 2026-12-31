# PRG Starter

Eina d'escriptori per obrir i executar fitxers de Commodore amb **VICE** (xvic, x64sc, xplus4, xpet) o amb **Z64K** (VIC-20 i C64). Funciona a Windows, macOS i Linux. Interfície en català i en anglès.

Inspirada en el PRG Starter de Boray.

## Què fa

- **Fitxers `.prg`**: els executa directament. Tria la màquina (VIC-20, C64, C16/Plus4, PET) i la memòria que necessita el programa.
- **Discs `.d64`, cintes `.t64` i `.tap`**: llista els programes (BASIC inclòs) i en tries un. Si només n'hi ha un, s'executa de seguida. Els `.tap` es converteixen a `.d64` amb DIMConsole.
- **Cintes de so** (`.wav`, `.flac`, `.wav.xz`, `.flac.xz`): DIMConsole les converteix a `.t64` i es tracten com una imatge.
- **Memòria**: la proposa segons on comença i on acaba el programa. Pots canviar-la i desar-la per a cada programa.
- **Emulador**: VICE o Z64K, per a la barra principal o per a cada programa.
- **Codi màquina**: els programes que no són BASIC mostren un avís amb l'acció recomanada (Arxiu > Reset > Soft, o un SYS suggerit). A Z64K, els cartutxos de `$A000` es fan amb un reset automàtic (Alt+R), que es pot configurar.
- **Finestra d'ordre**: mostra l'ordre completa de l'emulador, amb un botó per copiar-la.
- **Detecció automàtica**: busca sol els emuladors, DIMConsole i el Z64K.jar la primera vegada. Els camins es poden canviar a Setup.

## Requisits

- Python 3 amb tkinter.
- VICE (xvic, x64sc, xplus4, xpet) i/o Z64K (`Z64K.jar`, amb Java).
- DIMConsole (Disc Image Manager), només per a `.tap` i cintes de so.

### macOS

Els emuladors de VICE solen estar a `/Applications/VICE/`. El Python de Homebrew pot no tenir tkinter; la solució és:

```
brew install python@3.13 python-tk@3.13
```

El reset automàtic de Z64K envia Alt+R amb AppleScript. Cal donar permís d'accessibilitat a Terminal (o al llançador) a Preferències del Sistema.

## Ús

- **macOS**: fes doble clic a `PRG Starter (Mac).command`. Si no s'obre, dona-li permís d'execució amb `chmod +x`.
- **Windows**: fes doble clic a `PRG Starter (Windows).bat`.
- **Linux**: executa `PRG Starter (Linux).sh`.

També pots executar-lo directament: `python3 prg_starter.py`.

Botons principals:

- **Obrir**: obre el fitxer i l'executa, o mostra la llista de programes.
- **Memòria...**: obre la llista de programes d'un disc o cinta, encara que només n'hi hagi un.
- **Ordre...**: mostra l'ordre d'execució de l'emulador del fitxer obert.
- **Emulador** i **Màquina**: trien l'emulador i la màquina. Automàtica decideix segons l'adreça de càrrega.
- **Setup**: rutes dels emuladors, DIMConsole, la tecla de reset de Z64K i la detecció automàtica.

## Limitacions

- Z64K només emula VIC-20 i C64. Per a C16/Plus4 i PET s'usa VICE.
- Z64K carrega els programes com a `.prg`; els discs i cintes s'extreuen abans.
- La memòria és una proposta a partir de les adreces. Si un programa no arrenca, cal triar-la a mà.
- Els SYS suggerits per als programes de codi màquina no estan garantits.
- Les cintes `.tap` i de so depenen de la conversió de DIMConsole; no tots els carregadors són estàndard.
- Les rutes de xplus4 i xpet, i la conversió de cintes de C16, encara no s'han provat a fons.

## Fitxers

- `prg_starter.py`: interfície gràfica (tkinter).
- `core.py`: lògica de detecció, memòria, llistat de programes i ordres de VICE i Z64K.
- `i18n.py`: textos en català i en anglès.
- `test_core.py`: proves de la lògica.
- `mkd64.py`: utilitat per crear discs `.d64` de prova.
- `PRG Starter (*)`: llançadors per a cada sistema.
- `LLEGEIX.txt`: historial de versions.

## Proves

```
python3 test_core.py
```

## Llicència

Pendent de decidir.
