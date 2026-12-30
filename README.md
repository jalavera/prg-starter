# PRG Starter

Eina d'escriptori per obrir i executar fitxers de Commodore (`.prg`, `.t64`, `.d64`, `.tap`) amb l'emulador **VICE** (xvic, x64sc, xplus4, xpet). Funciona a Windows, macOS i Linux.

Inspirada en el PRG Starter de Boray.

## Què fa

- **Fitxers `.prg`**: els executa directament. Tria la màquina (VIC-20, C64, C16/Plus4, PET) i la memòria que necessita el programa.
- **Discs `.d64` i cintes `.t64`**: llista els programes funcionals (BASIC inclòs) i en tries un. Si només n'hi ha un, s'executa de seguida.
- **Cintes `.tap`**: les converteix a `.d64` amb DIMConsole (Disc Image Manager) i després s'hi aplica el mateix flux que als discs.
- **Memòria**: la proposa segons on comença i on acaba el programa (per exemple, un BASIC que arriba a `$2633` necessita 8 K). Pots canviar-la i desar-la per a cada programa.
- **Finestra d'ordre**: mostra l'ordre completa de VICE, amb un botó per copiar-la.
- **Detecció automàtica**: busca sol els emuladors i DIMConsole la primera vegada, i els camins es poden canviar a Setup.

## Requisits

- Python 3 amb tkinter.
- VICE (xvic, x64sc, xplus4, xpet).
- DIMConsole, només si vols obrir cintes `.tap`.

### macOS

Els emuladors de VICE solen estar a `/Applications/VICE/`. El Python de Homebrew pot no tenir tkinter; la solució és:

```
brew install python@3.13 python-tk@3.13
```

## Ús

- **macOS**: fes doble clic a `llancadors/PRG Starter (Mac).command` (cal tenir `prg_starter.py` a la mateixa carpeta). Si no s'obre, dona-li permís d'execució amb `chmod +x`.
- **Windows**: fes doble clic a `llancadors/PRG Starter (Windows).bat`.
- **Linux**: executa `llancadors/PRG Starter (Linux).sh`.

També pots executar-lo directament: `python3 prg_starter.py`.

Botons principals:

- **Obrir**: obre el fitxer i l'executa, o mostra la llista de programes.
- **Memòria...**: obre la llista de programes d'un disc o cinta, encara que només n'hi hagi un.
- **Ordre...**: mostra l'ordre d'execució de VICE del fitxer obert.
- **Màquina**: tria la màquina de la finestra principal. Automàtica decideix segons l'adreça de càrrega.
- **Setup**: rutes dels emuladors, DIMConsole, i la detecció automàtica.

## Limitacions

- Només s'executa amb VICE. El suport de Z64K s'ha eliminat, perquè no pot carregar un programa sol.
- La memòria és una proposta a partir de les adreces. Si un programa no arrenca, cal triar-la a mà.
- Els fitxers de cinta `.tap` depenen de la conversió de DIMConsole; no tots els carregadors són estàndard.
- Els programes de `$A000` (cartutxos) s'adjunten com a cartutx.
- Les rutes de xplus4 i xpet, i la conversió de cintes de C16, encara no s'han provat a fons.

## Fitxers

- `prg_starter.py`: interfície gràfica (tkinter).
- `core.py`: lògica de detecció, memòria, llistat de programes i ordres de VICE.
- `test_core.py`: proves de la lògica.
- `mkd64.py`: utilitat per crear discs `.d64` de prova.
- `llancadors/`: scripts per obrir el programa amb un clic.
- `LLEGEIX.txt`: historial de versions.

## Proves

```
python3 test_core.py
```

## Llicència

Pendent de decidir.
