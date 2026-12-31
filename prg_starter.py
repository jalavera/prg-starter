"""PRG Starter per a VICE (Windows, macOS, Linux). Requereix Python 3 amb tkinter."""
import os, shlex, subprocess, platform, sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
VERSION = '0.68'
from i18n import t
from core import IMAGE_TYPES, Z64K_MACHINES, analyse, load_config, save_config, build, default_config, autodetect, find_program, open_image, launch_program, MEM_CHOICES, MACHINE_CHOICES, EMU_KEYS, EMULATORS, mem_key, auto_machine, required_memory, looks_basic

HOME = os.path.join(os.path.expanduser('~'), '.prg_starter')
CFG = os.path.join(HOME, 'config.json')


def note_text(entry):
    """Avis per a tots els programes de codi maquina (no BASIC): RUN no els arrenca.
    Proposa una accio; el SYS es suggeriment (als cartutxos de $A000 surt del vector d'arrencada
    en fred, si hi ha la signatura A0CBM als bytes 6..10 del .prg)."""
    if entry.get('basic'):
        return None
    prg = entry.get('prg', b'')
    load = entry.get('load', 0)
    if load >= 0xA000 and len(prg) >= 11 and prg[6:11] == b'\x41\x30\xc3\xc2\xcd':
        sys_addr = prg[2] | (prg[3] << 8)
        return t('note_mc_cart', load, sys_addr)
    if load >= 0xA000:
        return t('note_mc_cart_nosys', load)
    if load:
        return t('note_mc_sys', load, load)
    return t('note_mc')


class App:
    def __init__(self, root):
        self.root = root
        self.cfg = load_config(CFG)
        self.path = None
        self.first_search()
        self.info = None
        self.listing = None
        root.title(t('app_title') + ' v' + VERSION)
        bar = tk.Frame(root); bar.pack(fill='x', padx=8, pady=6)
        tk.Button(bar, text=t('btn_open'), command=self.open_file).pack(side='left')
        tk.Button(bar, text=t('btn_setup'), command=self.setup).pack(side='left', padx=4)
        tk.Button(bar, text=t('btn_help'), command=lambda: messagebox.showinfo(t('btn_help'), t('help'))).pack(side='left')
        tk.Button(bar, text=t('btn_memory'), command=self.memory_dialog).pack(side='left')
        tk.Button(bar, text=t('btn_order'), command=self.main_command).pack(side='left', padx=4)
        tk.Label(bar, text=t('lbl_machine')).pack(side='left', padx=(12, 2))
        self.mach = tk.StringVar(value=t('machine_auto'))
        ttk.Combobox(bar, textvariable=self.mach, state='readonly',
                     values=[label for _, label in MACHINE_CHOICES], width=14).pack(side='left')
        tk.Label(bar, text=t('lbl_emulator')).pack(side='left', padx=(12, 2))
        self.emu = tk.StringVar(value=dict(EMULATORS).get(self.cfg.get('emulador_defecte'), 'VICE'))
        cb = ttk.Combobox(bar, textvariable=self.emu, state='readonly',
                          values=[label for _, label in EMULATORS], width=7)
        cb.pack(side='left')
        cb.bind('<<ComboboxSelected>>', self.emu_changed)
        tk.Button(bar, text=t('btn_bytes'), command=self.show_bytes).pack(side='right')
        self.text = tk.Text(root, width=64, height=14, font=('Courier', 11))
        self.text.pack(fill='both', expand=True, padx=8, pady=4)
        tk.Button(root, text=t('btn_run'), command=self.run, width=14).pack(pady=6)
        self.text.insert('end', t('start_text'))
        tk.Label(root, text='v' + VERSION, fg='gray').pack(side='bottom', anchor='e', padx=8, pady=2)

    def emu_changed(self, event=None):
        self.cfg['emulador_defecte'] = next(k for k, l in EMULATORS if l == self.emu.get())
        save_config(CFG, self.cfg)

    def first_search(self):
        """Si falten rutes, les busca al sistema i les desa."""
        found = autodetect(self.cfg)
        if found:
            save_config(CFG, self.cfg)

    def locate(self, key, title):
        """Demana a l'usuari on es l'executable, amb un navegador de carpetes."""
        p = filedialog.askopenfilename(title=title)
        if p:
            self.cfg[key] = p
            save_config(CFG, self.cfg)
        return p

    def open_file(self):
        p = filedialog.askopenfilename(title=t('dlg_open_title'))
        if not p:
            return
        self.path = p
        self.info = analyse(p)
        i = self.info
        lines = [t('info_file', i['file']), t('info_type', i['type']), t('info_size', i['size'])]
        if i.get('load') is not None:
            lines.append(t('info_load', i['load']))
            lines.append(t('info_end', i.get('end', 0)))
        if i.get('machine'):
            lines.append(t('info_machine', i['machine']))
        if i.get('memory'):
            lines.append(t('info_memory', i['memory']))
        if i.get('note'):
            lines.append('')
            lines.append(i['note'])
        self.text.delete('1.0', 'end')
        self.text.insert('end', '\n'.join(lines) + '\n')
        # Discs, cintes i PRG: s'executa (un sol programa) o es mostra la llista de programes
        if i.get('type') in IMAGE_TYPES + ('prg',):
            try:
                self.run_image(auto_show=True)
            except Exception as e:
                messagebox.showerror(t('err_title'), str(e))

    def listing_for(self, path):
        """Llista de programes (d'una imatge o d'un PRG), guardada per no tornar a convertir la cinta."""
        choice = self.machine_key()
        machine = 'vic20' if choice == 'auto' else choice
        if self.listing and self.listing[0] == path and self.listing[1] == machine:
            return self.listing
        if os.path.splitext(path)[1].lower() == '.prg':
            with open(path, 'rb') as f:
                prg = f.read()
            load = prg[0] | (prg[1] << 8)
            entry = {'name': os.path.basename(path), 'prg': prg, 'load': load,
                     'size': len(prg) - 2, 'basic': looks_basic(prg), 'first': True}
            self.listing = (path, machine, [entry], path)
        else:
            image, progs = open_image(self.cfg, path, machine)
            self.listing = (path, machine, progs, image)
        return self.listing

    def show_bytes(self):
        if self.info:
            messagebox.showinfo(t('btn_bytes'), t('info_size', self.info['size']))

    def after_launch(self, entry, cmd):
        """Despres de llancar: si es un programa de codi maquina, es fa el reset automatic a Z64K (Mac)
        i, si no es pot fer, es mostra l'avis."""
        z64k = '-jar' in cmd
        cart = entry.get('load', 0) >= 0xA000 and not entry.get('basic')
        if z64k and platform.system() == 'Darwin' and cart:
            try:
                wait = float(self.cfg.get('z64k_reset_espera', 5))
            except (TypeError, ValueError):
                wait = 5.0
            self.root.after(int(max(wait, 0) * 1000), self.soft_reset)
        note = note_text(entry)
        if note:
            self.show_note(note)

    def soft_reset(self):
        """Envia Alt+R (soft reset a Z64K) a la finestra de l'emulador amb AppleScript.
        Necessita el permis d'accessibilitat del Mac. Si falla, no fa res mes."""
        tecla = (self.cfg.get('z64k_reset_tecla') or 'r')[:1].lower()
        if not tecla.isalnum():
            tecla = 'r'
        mod = self.cfg.get('z64k_reset_modificador') or 'option'
        if mod not in ('option', 'control', 'command', 'shift'):
            mod = 'option'
        script = (
            'tell application "System Events"\n'
            '  repeat with pn in {"Z64K", "java"}\n'
            '    if (name of processes) contains (pn as text) then\n'
            '      tell process (pn as text) to keystroke "%s" using {%s down}\n'
            '      return "ok"\n'
            '    end if\n'
            '  end repeat\n'
            '  return "no"\n'
            'end tell') % (tecla, mod)
        try:
            r = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=10)
            ok = r.returncode == 0 and 'ok' in r.stdout
        except Exception:
            ok = False
        return ok

    def show_note(self, text):
        """Finestra no modal amb l'explicacio (reset o SYS)."""
        win = tk.Toplevel(self.root)
        win.title(t('note_title'))
        tk.Label(win, text=text, justify='left', wraplength=460).pack(padx=12, pady=10)
        tk.Button(win, text=t('btn_close'), command=win.destroy).pack(pady=6)
        win.lift()

    def show_command(self, cmd, title=None, parent=None):
        """Mostra l'ordre d'execucio completa en una finestra annexa, amb boto per copiar-la.
        No es modal: no bloqueja la resta de finestres."""
        text = shlex.join(cmd)
        win = tk.Toplevel(self.root)
        win.title(title or t('cmd_title'))
        # Els botons van primer (sempre visibles)
        row = tk.Frame(win)
        row.pack(side='bottom', pady=8)
        box = tk.Text(win, width=80, height=6, wrap='word', font=('Courier', 11))
        box.insert('1.0', text)
        box.pack(side='top', padx=8, pady=8, fill='both', expand=True)
        def copy():
            win.clipboard_clear()
            win.clipboard_append(text)
        tk.Button(row, text=t('btn_copy'), command=copy).pack(side='left', padx=4)
        tk.Button(row, text=t('btn_close'), command=win.destroy).pack(side='left', padx=4)
        win.lift()

    def machine_key(self):
        label = self.mach.get()
        return next(k for k, l in MACHINE_CHOICES if l == label)

    def run(self):
        if not self.path:
            messagebox.showwarning(t('app_title'), t('warn_open_first'))
            return
        emu = self.cfg.get('emulador_defecte', 'vice')
        if self.info.get('type') in IMAGE_TYPES:
            machine = self.machine_key()
            machine = 'vic20' if machine == 'auto' else machine
        else:
            choice = self.machine_key()
            machine = (self.info.get('machine') or 'vic20') if choice == 'auto' else choice
        if emu == 'z64k' and machine in Z64K_MACHINES:
            key, ask = 'z64k_jar', t('ask_jar')
        else:
            key, ask = (EMU_KEYS[machine] if machine in EMU_KEYS else 'vice_vic20'), t('ask_exe')
        if not os.path.isfile(self.cfg.get(key, '') or ''):
            if not self.locate(key, ask):
                return
        if self.info.get('type') in IMAGE_TYPES:
            self.run_image()
            return
        try:
            info = dict(self.info)
            info['machine'] = machine
            cmd = build(self.cfg, info, self.path, emu)
            subprocess.Popen(cmd)
            progs = self.listing_for(self.path)[2]
            if progs:
                self.after_launch(progs[0], cmd)
        except Exception as e:
            messagebox.showerror(t('err_title'), str(e))

    def run_image(self, force_picker=False, auto_show=False):
        """Obre una imatge (d64, t64, tap) o un PRG, tria el programa i l'executa. No bloqueja la resta de finestres."""
        choice = self.machine_key()
        try:
            _, _, progs, image = self.listing_for(self.path)
        except Exception as e:
            messagebox.showerror(t('err_title'), str(e))
            return
        if not progs:
            messagebox.showwarning(t('app_title'), t('err_no_program'))
            return
        mach_fixed = None if choice == 'auto' else choice

        def launch(entry, mem, mach, emu=None):
            try:
                cmd = launch_program(self.cfg, image, entry, self.path, mem, mach, emu)
                subprocess.Popen(cmd)
                self.after_launch(entry, cmd)
            except Exception as e:
                messagebox.showerror(t('err_title'), str(e))

        if len(progs) == 1 and not force_picker:
            launch(progs[0], None, mach_fixed)
            if auto_show:
                self.pick_program(progs, image, launch)
            return
        self.pick_program(progs, image, launch)

    def main_command(self):
        """Ordre d'execucio del fitxer obert (els discs i cintes es mostren des de la llista de programes)."""
        if not self.path:
            messagebox.showwarning(t('order_title'), t('warn_open_first'))
            return
        if self.info.get('type') in IMAGE_TYPES:
            messagebox.showinfo(t('order_title'), t('order_info'))
            return
        choice = self.machine_key()
        info = dict(self.info)
        info['machine'] = (self.info.get('machine') or 'vic20') if choice == 'auto' else choice
        try:
            self.show_command(build(self.cfg, info, self.path, self.cfg.get('emulador_defecte', 'vice')))
        except Exception as e:
            messagebox.showerror(t('err_title'), str(e))

    def memory_dialog(self):
        if not self.path or self.info.get('type') not in IMAGE_TYPES:
            messagebox.showwarning(t('memory_title'), t('memory_need_image'))
            return
        self.run_image(force_picker=True)

    def pick_program(self, progs, image, on_choose):
        """Llista de programes amb maquina i memoria. No es modal.
        En Executa crida on_choose(entry, mem, mach) i la llista es queda oberta (amb el focus),
        perque es pugui tornar a executar amb una altra configuracio."""
        win = tk.Toplevel(self.root)
        win.title(t('list_title'))
        lb = tk.Listbox(win, width=56, height=min(12, len(progs)))
        for p in progs:
            tipus = t('col_basic') if p.get('basic') else t('col_machine')
            lb.insert('end', ('%-16s  %-8s ' % (p['name'], tipus)) + t('col_load', p['load'], p['size']))
        lb.selection_set(0)
        lb.activate(0)
        lb.pack(padx=8, pady=6)
        row = tk.Frame(win)
        row.pack(pady=2)
        tk.Label(row, text=t('lbl_machine')).pack(side='left')
        machvar = tk.StringVar(value='')
        tk.OptionMenu(row, machvar, *[l for k, l in MACHINE_CHOICES if k != 'auto']).pack(side='left', padx=4)
        tk.Label(row, text=t('lbl_memory')).pack(side='left', padx=(8, 0))
        memvar = tk.StringVar(value='')
        tk.OptionMenu(row, memvar, *[l for k, l in MEM_CHOICES if k != 'auto']).pack(side='left', padx=4)
        tk.Label(row, text=t('lbl_emulator')).pack(side='left', padx=(8, 0))
        emuvar = tk.StringVar(value='')
        tk.OptionMenu(row, emuvar, *[l for _, l in EMULATORS]).pack(side='left', padx=4)
        rememb = tk.BooleanVar(value=False)
        tk.Checkbutton(win, text=t('chk_remember'), variable=rememb).pack(pady=2)

        def load_defaults(event=None):
            # Si no hi ha res desat, proposa el mes probable: la maquina de la finestra principal
            # (o la que correspon a l'adreca) i la memoria que necessita el programa
            sel = lb.curselection() or (0,)
            entry = progs[sel[0]]
            k = mem_key(self.path, entry)
            mk = self.cfg.get('maquina', {}).get(k)
            if mk in (None, 'auto'):
                mk = self.machine_key()
                if mk == 'auto':
                    mk = auto_machine(entry['load'])
            machvar.set(dict(MACHINE_CHOICES)[mk])
            mm = self.cfg.get('memoria', {}).get(k)
            if mm in (None, 'auto'):
                mm = required_memory(entry['load'], entry['size'])
            memvar.set(dict(MEM_CHOICES)[mm])
            ek = self.cfg.get('emulador', {}).get(k, self.cfg.get('emulador_defecte', 'vice'))
            emuvar.set(dict(EMULATORS).get(ek, 'VICE'))

        def choices():
            entry = progs[(lb.curselection() or (0,))[0]]
            memkey = next(k for k, label in MEM_CHOICES if label == memvar.get())
            machkey = next(k for k, label in MACHINE_CHOICES if label == machvar.get())
            emukey = next(k for k, label in EMULATORS if label == emuvar.get())
            return entry, memkey, machkey, emukey

        def ok(event=None):
            try:
                entry, memkey, machkey, emukey = choices()
                if rememb.get():
                    k = mem_key(self.path, entry)
                    self.cfg.setdefault('memoria', {})[k] = memkey
                    self.cfg.setdefault('maquina', {})[k] = machkey
                    self.cfg.setdefault('emulador', {})[k] = emukey
                    save_config(CFG, self.cfg)
                on_choose(entry, memkey, machkey, emukey)
                # La llista es queda oberta i recupera el focus despres de llancar l'emulador
                win.lift()
                win.focus_force()
            except Exception as e:
                messagebox.showerror(t('err_title'), str(e), parent=win)

        def show_cmd():
            try:
                entry, memkey, machkey, emukey = choices()
                self.show_command(launch_program(self.cfg, image, entry, self.path, memkey, machkey, emukey))
            except Exception as e:
                messagebox.showerror(t('err_title'), str(e), parent=win)

        lb.bind('<<ListboxSelect>>', load_defaults)
        load_defaults()
        lb.bind('<Double-Button-1>', ok)
        win.bind('<Return>', ok)
        btns = tk.Frame(win)
        btns.pack(pady=6)
        tk.Button(btns, text=t('btn_show_cmd'), command=show_cmd).pack(side='left', padx=4)
        tk.Button(btns, text=t('btn_run'), command=ok).pack(side='left', padx=4)
        # Sense transient: en macOS una finestra transient s'amaga quan la principal perd el focus
        win.lift()
        win.focus_force()

    def setup(self):
        win = tk.Toplevel(self.root)
        win.title(t('setup_title'))
        fields = [(t('f_xvic'), 'vice_vic20'), (t('f_x64sc'), 'vice_c64'),
                  (t('f_xplus4'), 'vice_plus4'), (t('f_xpet'), 'vice_pet'),
                  (t('f_dim'), 'dimconsole'), (t('f_java'), 'java'), (t('f_z64k'), 'z64k_jar')]
        entries = {}
        def browse(key, e):
            p = filedialog.askopenfilename(title=t('dlg_pick_exe'))
            if p:
                e.delete(0, 'end')
                e.insert(0, p)
        def search(key, names, e):
            hit = find_program(names)
            if hit:
                e.delete(0, 'end')
                e.insert(0, hit)
            else:
                messagebox.showinfo(t('search_title'), t('search_notfound'))
        for r, (label, key) in enumerate(fields):
            tk.Label(win, text=label).grid(row=r, column=0, sticky='w', padx=6, pady=3)
            e = tk.Entry(win, width=48)
            e.insert(0, self.cfg.get(key, ''))
            e.grid(row=r, column=1, padx=6)
            entries[key] = e
            tk.Button(win, text=t('btn_browse'), command=lambda k=key, en=e: browse(k, en)).grid(row=r, column=2, padx=4)
            names = {'vice_vic20': ['xvic'], 'vice_c64': ['x64sc', 'x64'], 'vice_plus4': ['xplus4'],
                     'vice_pet': ['xpet'], 'dimconsole': ['DIMConsole', 'dimconsole'],
                     'java': ['java'], 'z64k_jar': ['Z64K.jar']}[key]
            tk.Button(win, text=t('btn_search'), command=lambda n=names, en=e: search(None, n, en)).grid(row=r, column=3, padx=2)
        # Tecla de reset (es pot escriure o capturar prement-la), espera i modificador
        r0 = len(fields)
        tk.Label(win, text=t('f_reset_key')).grid(row=r0, column=0, sticky='w', padx=6, pady=3)
        ek = tk.Entry(win, width=10)
        ek.insert(0, self.cfg.get('z64k_reset_tecla', 'r'))
        ek.grid(row=r0, column=1, sticky='w', padx=6)
        entries['z64k_reset_tecla'] = ek
        capbtn = tk.Button(win, text=t('btn_capture'))
        capbtn.grid(row=r0, column=2, padx=4)
        def capture():
            capbtn.config(text=t('msg_press_key'))
            def on_key(ev):
                win.unbind('<KeyPress>')
                capbtn.config(text=t('btn_capture'))
                if len(ev.keysym) == 1 and ev.keysym.isalnum():
                    ek.delete(0, 'end')
                    ek.insert(0, ev.keysym.lower())
                return 'break'
            win.bind('<KeyPress>', on_key)
            win.focus_force()
        capbtn.config(command=capture)
        r1 = r0 + 1
        tk.Label(win, text=t('f_reset_wait')).grid(row=r1, column=0, sticky='w', padx=6, pady=3)
        ew = tk.Entry(win, width=10)
        ew.insert(0, str(self.cfg.get('z64k_reset_espera', 5)))
        ew.grid(row=r1, column=1, sticky='w', padx=6)
        entries['z64k_reset_espera'] = ew
        r2 = r0 + 2
        mods = [('option', 'Alt / AltGr (Option)'), ('control', 'Ctrl'), ('command', 'Cmd'), ('shift', 'Shift')]
        tk.Label(win, text=t('f_reset_mod')).grid(row=r2, column=0, sticky='w', padx=6, pady=3)
        modvar = tk.StringVar(value=dict(mods).get(self.cfg.get('z64k_reset_modificador', 'option'), mods[0][1]))
        tk.OptionMenu(win, modvar, *[l for _, l in mods]).grid(row=r2, column=1, sticky='w', padx=6)
        lang_var = tk.StringVar(value='English' if self.cfg.get('idioma') == 'en' else 'Català')
        n = r2 + 1
        tk.Label(win, text=t('f_lang')).grid(row=n, column=0, sticky='w', padx=6, pady=3)
        tk.OptionMenu(win, lang_var, 'Català', 'English').grid(row=n, column=1, sticky='w', padx=6)

        def save():
            old = self.cfg.get('idioma', 'ca')
            for key, e in entries.items():
                self.cfg[key] = e.get()
            self.cfg['z64k_reset_modificador'] = next(k for k, l in mods if l == modvar.get())
            self.cfg['idioma'] = 'en' if lang_var.get() == 'English' else 'ca'
            save_config(CFG, self.cfg)
            win.destroy()
            if self.cfg['idioma'] != old:
                messagebox.showinfo(t('app_title'), t('lang_restart'))
        tk.Button(win, text=t('btn_save'), command=save).grid(row=n + 1, column=1, sticky='e', pady=6)


if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
