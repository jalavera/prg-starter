"""PRG Starter per a VICE (Windows, macOS, Linux). Requereix Python 3 amb tkinter."""
import os, shlex, subprocess, platform, sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from core import analyse, load_config, save_config, build, default_config, autodetect, find_program, open_image, launch_program, MEM_CHOICES, MACHINE_CHOICES, EMU_KEYS, mem_key, auto_machine, required_memory, looks_basic

HOME = os.path.join(os.path.expanduser('~'), '.prg_starter')
CFG = os.path.join(HOME, 'config.json')
HELP = ("Obre un fitxer (PRG, T64, D64, D71, G64, CRT...). El programa mostra l'adreca de carrega, "
        "la mida i la memoria que cal. Executa amb VICE (xvic, x64sc, xplus4, xpet).\n\n"
        "Configura les rutes a Setup.")

class App:
    def __init__(self, root):
        self.root = root
        self.cfg = load_config(CFG)
        self.path = None
        self.first_search()
        self.info = None
        self.listing = None
        root.title('PRG Starter - VICE')
        bar = tk.Frame(root); bar.pack(fill='x', padx=8, pady=6)
        tk.Button(bar, text='Obrir', command=self.open_file).pack(side='left')
        tk.Button(bar, text='Setup', command=self.setup).pack(side='left', padx=4)
        tk.Button(bar, text='Ajuda', command=lambda: messagebox.showinfo('Ajuda', HELP)).pack(side='left')
        tk.Button(bar, text='Memòria...', command=self.memory_dialog).pack(side='left')
        tk.Button(bar, text='Ordre...', command=self.main_command).pack(side='left', padx=4)
        tk.Label(bar, text='Màquina:').pack(side='left', padx=(12, 2))
        self.mach = tk.StringVar(value='Automàtica')
        ttk.Combobox(bar, textvariable=self.mach, state='readonly',
                     values=[label for _, label in MACHINE_CHOICES], width=14).pack(side='left')
        tk.Button(bar, text='bytes', command=self.show_bytes).pack(side='right')
        self.text = tk.Text(root, width=64, height=14, font=('Courier', 11))
        self.text.pack(fill='both', expand=True, padx=8, pady=4)
        tk.Button(root, text='Executa', command=self.run, width=14).pack(pady=6)
        self.text.insert('end', 'Obre un fitxer per comencar.\n')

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
        p = filedialog.askopenfilename(title='Obre un fitxer de Commodore')
        if not p:
            return
        self.path = p
        self.info = analyse(p)
        i = self.info
        lines = ['Fitxer: %s' % i['file'], 'Tipus: %s' % i['type'], 'Mida: %d bytes' % i['size']]
        if i.get('load') is not None:
            lines.append('Adreca de carrega: $%04X' % i['load'])
            lines.append('Final aproximat: $%04X' % i.get('end', 0))
        if i.get('machine'):
            lines.append('Maquina: %s' % i['machine'])
        if i.get('memory'):
            lines.append('Memoria: %s' % i['memory'])
        if i.get('note'):
            lines.append('')
            lines.append(i['note'])
        self.text.delete('1.0', 'end')
        self.text.insert('end', '\n'.join(lines) + '\n')
        # Discs, cintes i PRG: s'executa (un sol programa) o es mostra la llista de programes
        if i.get('type') in ('d64', 't64', 'tap', 'prg'):
            try:
                self.run_image(auto_show=True)
            except Exception as e:
                messagebox.showerror('Error', str(e))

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
            messagebox.showinfo('bytes', '%d bytes' % self.info['size'])

    def show_command(self, cmd, title='Ordre d\'execució'):
        """Mostra l'ordre d'execució completa en una finestra annexa, amb botó per copiar-la."""
        text = shlex.join(cmd)
        win = tk.Toplevel(self.root)
        win.title(title)
        # Els botons van primer (sempre visibles) i aquesta finestra pren el control del ratoli i del teclat
        row = tk.Frame(win)
        row.pack(side='bottom', pady=8)
        box = tk.Text(win, width=80, height=6, wrap='word', font=('Courier', 11))
        box.insert('1.0', text)
        box.pack(side='top', padx=8, pady=8, fill='both', expand=True)
        def copy():
            win.clipboard_clear()
            win.clipboard_append(text)
        tk.Button(row, text='Copia', command=copy).pack(side='left', padx=4)
        tk.Button(row, text='Tanca', command=win.destroy).pack(side='left', padx=4)
        win.transient(self.root)
        win.focus_force()

    def machine_key(self):
        label = self.mach.get()
        return next(k for k, l in MACHINE_CHOICES if l == label)

    def run(self):
        if not self.path:
            messagebox.showwarning('PRG Starter', 'Obre primer un fitxer.')
            return
        emu = 'vice'
        if emu == 'vice':
            if self.info.get('type') in ('d64', 't64', 'tap'):
                machine = self.machine_key()
                machine = 'vic20' if machine == 'auto' else machine
            else:
                choice = self.machine_key()
                machine = (self.info.get('machine') or 'vic20') if choice == 'auto' else choice
            key = EMU_KEYS[machine] if machine in EMU_KEYS else 'vice_vic20'
            if not os.path.isfile(self.cfg.get(key, '') or ''):
                if not self.locate(key, 'Indica l\'executable de VICE'):
                    return
            if self.info.get('type') in ('d64', 't64', 'tap'):
                self.run_image()
                return
        try:
            info = dict(self.info)
            if emu == 'vice':
                info['machine'] = machine
            cmd = build(self.cfg, info, self.path, emu)
            subprocess.Popen(cmd)
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def run_image(self, force_picker=False, auto_show=False):
        """Obre una imatge (d64, t64, tap) o un PRG, tria el programa i l'executa. No bloqueja la resta de finestres."""
        choice = self.machine_key()
        try:
            _, _, progs, image = self.listing_for(self.path)
        except Exception as e:
            messagebox.showerror('Error', str(e))
            return
        if not progs:
            messagebox.showwarning('PRG Starter', 'No hi ha cap programa executable en aquest fitxer.')
            return
        mach_fixed = None if choice == 'auto' else choice

        def launch(entry, mem, mach):
            try:
                subprocess.Popen(launch_program(self.cfg, image, entry, self.path, mem, mach))
            except Exception as e:
                messagebox.showerror('Error', str(e))

        if len(progs) == 1 and not force_picker:
            launch(progs[0], None, mach_fixed)
            if auto_show:
                self.pick_program(progs, image, launch)
            return
        self.pick_program(progs, image, launch)

    def main_command(self):
        """Ordre d'execucio del fitxer obert (els discs i cintes es mostren des de la llista de programes)."""
        if not self.path:
            messagebox.showwarning('PRG Starter', 'Obre primer un fitxer.')
            return
        if self.info.get('type') in ('d64', 't64', 'tap'):
            messagebox.showinfo('Ordre', 'Per a discs i cintes, obre «Memòria...» i tria el programa: '
                                         'allà es mostra l\'ordre.')
            return
        choice = self.machine_key()
        info = dict(self.info)
        info['machine'] = (self.info.get('machine') or 'vic20') if choice == 'auto' else choice
        try:
            self.show_command(build(self.cfg, info, self.path, 'vice'))
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def memory_dialog(self):
        if not self.path or self.info.get('type') not in ('d64', 't64', 'tap'):
            messagebox.showwarning('Memòria', 'Obre primer un .d64, .t64 o .tap.')
            return
        self.run_image(force_picker=True)

    def pick_program(self, progs, image, on_choose):
        """Llista de programes amb maquina i memoria. No es modal: en Executa crida on_choose(entry, mem, mach)."""
        win = tk.Toplevel(self.root)
        win.title('Programes de la imatge')
        lb = tk.Listbox(win, width=56, height=min(12, len(progs)))
        for p in progs:
            tipus = 'BASIC' if p.get('basic') else 'màquina'
            lb.insert('end', '%-16s  %-8s carrega $%04X  %d bytes' % (p['name'], tipus, p['load'], p['size']))
        lb.selection_set(0)
        lb.activate(0)
        lb.pack(padx=8, pady=6)
        row = tk.Frame(win)
        row.pack(pady=2)
        tk.Label(row, text='Màquina:').pack(side='left')
        machvar = tk.StringVar(value='')
        tk.OptionMenu(row, machvar, *[l for k, l in MACHINE_CHOICES if k != 'auto']).pack(side='left', padx=4)
        tk.Label(row, text='Memòria (VIC-20):').pack(side='left', padx=(8, 0))
        memvar = tk.StringVar(value='')
        tk.OptionMenu(row, memvar, *[l for k, l in MEM_CHOICES if k != 'auto']).pack(side='left', padx=4)
        rememb = tk.BooleanVar(value=False)
        tk.Checkbutton(win, text='Recorda la màquina i la memòria per a aquest programa',
                       variable=rememb).pack(pady=2)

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

        def choices():
            entry = progs[(lb.curselection() or (0,))[0]]
            memkey = next(k for k, label in MEM_CHOICES if label == memvar.get())
            machkey = next(k for k, label in MACHINE_CHOICES if label == machvar.get())
            return entry, memkey, machkey

        def ok(event=None):
            try:
                entry, memkey, machkey = choices()
                if rememb.get():
                    k = mem_key(self.path, entry)
                    self.cfg.setdefault('memoria', {})[k] = memkey
                    self.cfg.setdefault('maquina', {})[k] = machkey
                    save_config(CFG, self.cfg)
                win.destroy()
                on_choose(entry, memkey, machkey)
            except Exception as e:
                messagebox.showerror('Error', str(e), parent=win)

        def show_cmd():
            try:
                entry, memkey, machkey = choices()
                self.show_command(launch_program(self.cfg, image, entry, self.path, memkey, machkey))
            except Exception as e:
                messagebox.showerror('Error', str(e), parent=win)

        lb.bind('<<ListboxSelect>>', load_defaults)
        load_defaults()
        lb.bind('<Double-Button-1>', ok)
        win.bind('<Return>', ok)
        btns = tk.Frame(win)
        btns.pack(pady=6)
        tk.Button(btns, text="Mostra l'ordre", command=show_cmd).pack(side='left', padx=4)
        tk.Button(btns, text='Executa', command=ok).pack(side='left', padx=4)
        win.transient(self.root)

    def setup(self):
        win = tk.Toplevel(self.root)
        win.title('Setup')
        fields = [('Ruta de xvic (VIC-20)', 'vice_vic20'), ('Ruta de x64sc (C64)', 'vice_c64'),
                  ('Ruta de xplus4 (C16/Plus/4)', 'vice_plus4'), ('Ruta de xpet (PET)', 'vice_pet'),
                  ('Ruta de DIMConsole', 'dimconsole'),
                  ]
        entries = {}
        def browse(key, e):
            p = filedialog.askopenfilename(title='Tria el fitxer')
            if p:
                e.delete(0, 'end')
                e.insert(0, p)
        def search(key, names, e):
            hit = find_program(names)
            if hit:
                e.delete(0, 'end')
                e.insert(0, hit)
            else:
                messagebox.showinfo('Cerca', 'No he trobat l\'executable. Usa Cerca... per indicar-lo.')
        for r, (label, key) in enumerate(fields):
            tk.Label(win, text=label).grid(row=r, column=0, sticky='w', padx=6, pady=3)
            e = tk.Entry(win, width=48)
            e.insert(0, self.cfg.get(key, ''))
            e.grid(row=r, column=1, padx=6)
            entries[key] = e
            tk.Button(win, text='Cerca...', command=lambda k=key, en=e: browse(k, en)).grid(row=r, column=2, padx=4)
            if key in ('vice_vic20', 'vice_c64', 'vice_plus4', 'vice_pet', 'dimconsole'):
                names = {'vice_vic20': ['xvic'], 'vice_c64': ['x64sc', 'x64'], 'vice_plus4': ['xplus4'],
                         'vice_pet': ['xpet'], 'dimconsole': ['DIMConsole', 'dimconsole']}[key]
                tk.Button(win, text='Busca', command=lambda n=names, en=e: search(None, n, en)).grid(row=r, column=3, padx=2)
        def save():
            for key, e in entries.items():
                self.cfg[key] = e.get()
            save_config(CFG, self.cfg)
            win.destroy()
        tk.Button(win, text='Desa', command=save).grid(row=len(fields), column=1, sticky='e', pady=6)

if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
