"""The installer window: finds both games, then Install / Update, Uninstall and Play."""
import os, queue, sys, threading, traceback
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from . import sources, build, install, VERSION

TITLE = 'Two Worlds II - Expanded World  ' + VERSION


def data_dir():
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, 'data')


class App:
    def __init__(self, root):
        self.root = root
        root.title(TITLE)
        root.minsize(640, 460)
        self.q = queue.Queue()
        self.busy = False
        f = ttk.Frame(root, padding=12)
        f.pack(fill='both', expand=True)
        ttk.Label(f, text='Two Worlds II - Expanded World', font=('Segoe UI', 14, 'bold')).grid(row=0, column=0, columnspan=3, sticky='w')
        ttk.Label(f, text="Raven's Cry weapons and skills in Two Worlds II. Needs both games installed: "
                          'the mod is built on this PC from your own game files.', wraplength=600).grid(row=1, column=0, columnspan=3, sticky='w', pady=(2, 10))
        tw2, rc = sources.find_games()
        self.tw2 = tk.StringVar(value=tw2 or '')
        self.rc = tk.StringVar(value=rc or '')
        for r, (label, var) in enumerate((('Two Worlds II', self.tw2), ("Raven's Cry", self.rc)), start=2):
            ttk.Label(f, text=label).grid(row=r, column=0, sticky='w', padx=(0, 8))
            ttk.Entry(f, textvariable=var, width=62).grid(row=r, column=1, sticky='we', pady=2)
            ttk.Button(f, text='Browse...', command=lambda v=var: self.browse(v)).grid(row=r, column=2, padx=(6, 0))
            var.trace_add('write', lambda *a: self.refresh())
        self.status = ttk.Label(f, text='', wraplength=600)
        self.status.grid(row=4, column=0, columnspan=3, sticky='w', pady=(10, 4))
        b = ttk.Frame(f)
        b.grid(row=5, column=0, columnspan=3, sticky='w', pady=4)
        self.b_inst = ttk.Button(b, text='Install', command=self.do_install)
        self.b_uninst = ttk.Button(b, text='Uninstall', command=self.do_uninstall)
        self.b_play = ttk.Button(b, text='Play', command=self.do_play)
        for x in (self.b_inst, self.b_uninst, self.b_play):
            x.pack(side='left', padx=(0, 8))
        self.prog = ttk.Progressbar(f, mode='determinate', maximum=1.0)
        self.prog.grid(row=6, column=0, columnspan=3, sticky='we', pady=4)
        self.log = tk.Text(f, height=12, wrap='word', state='disabled', font=('Consolas', 9))
        self.log.grid(row=7, column=0, columnspan=3, sticky='nsew', pady=(4, 0))
        f.columnconfigure(1, weight=1)
        f.rowconfigure(7, weight=1)
        self.refresh()
        root.after(100, self.pump)

    def browse(self, var):
        d = filedialog.askdirectory(initialdir=var.get() or None)
        if d:
            var.set(os.path.normpath(d))

    def write(self, msg):
        self.log.configure(state='normal')
        self.log.insert('end', msg + '\n')
        self.log.see('end')
        self.log.configure(state='disabled')

    def refresh(self):
        ok_tw2 = sources.check_tw2(self.tw2.get())
        ok_rc = sources.check_rc(self.rc.get())
        rec = install.read_record(self.tw2.get()) if ok_tw2 else None
        msgs = []
        if not ok_tw2:
            msgs.append('Two Worlds II folder not found: pick the folder that contains WDFiles.')
        if not ok_rc:
            msgs.append("Raven's Cry folder not found: pick the folder that contains wdfiles and sounddata.")
        if ok_tw2 and ok_rc:
            if rec:
                msgs.append('Installed: version %s (%s).' % (rec.get('version'), rec.get('time')))
            else:
                msgs.append('Ready to install.')
            others = install.other_mods(self.tw2.get())
            if others:
                msgs.append('Other mods found (they can conflict): ' + ', '.join(others))
        self.status.configure(text='\n'.join(msgs))
        st = 'disabled' if self.busy else 'normal'
        self.b_inst.configure(text='Update' if rec else 'Install', state=st if (ok_tw2 and ok_rc) else 'disabled')
        self.b_uninst.configure(state=st if rec else 'disabled')
        self.b_play.configure(state=st if rec else 'disabled')

    def pump(self):
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == 'log':
                    self.write(val)
                elif kind == 'prog':
                    self.prog['value'] = val
                elif kind == 'done':
                    self.busy = False
                    self.refresh()
                    if val:
                        messagebox.showerror(TITLE, val)
        except queue.Empty:
            pass
        self.root.after(100, self.pump)

    def run(self, job):
        self.busy = True
        self.refresh()
        self.prog['value'] = 0

        def worker():
            err = None
            try:
                job()
            except (sources.MissingSource, Exception) as e:
                self.q.put(('log', traceback.format_exc()))
                err = str(e)
            self.q.put(('done', err))
        threading.Thread(target=worker, daemon=True).start()

    def do_install(self):
        tw2, rc = self.tw2.get(), self.rc.get()
        log = lambda m: self.q.put(('log', m))

        def job():
            gf = sources.GameFiles(sources.load_manifest(data_dir()), tw2, rc, log)
            out = build.build(gf, data_dir(), log, lambda f: self.q.put(('prog', f * 0.9)))
            log('Writing files...')
            install.install(tw2, out, VERSION, log)
            self.q.put(('prog', 1.0))
            log('Done. Start the game with "Play" or the desktop shortcut.')
        self.run(job)

    def do_uninstall(self):
        if not messagebox.askyesno(TITLE, 'Remove the mod from Two Worlds II?\nThe original game files are not touched.'):
            return
        tw2 = self.tw2.get()
        self.run(lambda: (install.uninstall(tw2, lambda m: self.q.put(('log', m))), self.q.put(('log', 'Removed.'))))

    def do_play(self):
        install.launch(self.tw2.get())


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()
