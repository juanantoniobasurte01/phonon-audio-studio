import json
import shutil
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
import winsound

import customtkinter as ctk
import ptts
import tema as t

ROOT = Path(__file__).resolve().parent
VOICES = json.loads((ROOT / 'voces.json').read_text(encoding='utf-8'))
LOCALES = {'es-es': 'Español · España', 'es-mx': 'Español · México', 'en-us': 'Inglés · EE. UU.', 'en-gb': 'Inglés · Reino Unido', 'fr-fr': 'Francés', 'de-de': 'Alemán', 'pt-br': 'Portugués · Brasil'}
ctk.set_appearance_mode('dark')


class Studio(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title('Phonum Audio Studio')
        self.iconbitmap(str(ROOT / 'phonum.ico'))
        self.geometry('1000x620')
        self.minsize(850, 560)
        self.configure(fg_color=t.FONDO)
        self.model = None
        self.audio = None
        self.visible_voices = []
        self.selected = None
        self.build()
        self.filter_voices()

    def build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        header = ctk.CTkFrame(self, fg_color='transparent')
        header.grid(row=0, column=0, columnspan=2, sticky='ew', padx=30, pady=(14, 8))
        ctk.CTkLabel(header, text='◉', text_color=t.ACENTO, font=('Segoe UI', 28, 'bold')).pack(side='left', padx=(0, 10))
        brand = ctk.CTkFrame(header, fg_color='transparent')
        brand.pack(side='left')
        ctk.CTkLabel(brand, text='Phonum Audio Studio', text_color=t.TEXTO, font=('Segoe UI', 21, 'bold'), anchor='w').pack(anchor='w')

        self.selector = ctk.CTkSegmentedButton(self, values=['Texto a voz', 'Clonar una voz', 'Voz con instrucciones'], command=self.change_mode, fg_color=t.PANEL, selected_color=t.ACENTO, selected_hover_color=t.ACENTO_HOVER, unselected_color=t.PANEL, unselected_hover_color=t.CONTROLES, text_color=t.TEXTO, height=42, font=('Segoe UI', 13, 'bold'))
        self.selector.grid(row=1, column=0, columnspan=2, sticky='ew', padx=30, pady=(0, 10))
        self.selector.set('Texto a voz')
        self.content = ctk.CTkFrame(self, fg_color='transparent')
        self.content.grid(row=2, column=0, columnspan=2, sticky='nsew')
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)
        self.phonon_view = ctk.CTkFrame(self.content, fg_color='transparent')
        self.phonon_view.grid(row=0, column=0, sticky='nsew')
        self.phonon_view.grid_columnconfigure(1, weight=1)
        self.phonon_view.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(self.phonon_view, fg_color=t.PANEL, corner_radius=18)
        sidebar.grid(row=0, column=0, sticky='nsew', padx=(30, 10), pady=(0, 24))
        sidebar.grid_rowconfigure(3, weight=1)
        sidebar.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(sidebar, text='Biblioteca de voces', font=('Segoe UI', 19, 'bold'), anchor='w').grid(row=0, column=0, sticky='ew', padx=20, pady=(20, 2))
        ctk.CTkLabel(sidebar, text='Encuentra la voz perfecta', text_color=t.SECUNDARIO, anchor='w').grid(row=1, column=0, sticky='ew', padx=20, pady=(0, 14))
        controls = ctk.CTkFrame(sidebar, fg_color='transparent')
        controls.grid(row=2, column=0, sticky='ew', padx=16)
        self.search = ctk.CTkEntry(controls, placeholder_text='Buscar una voz...', width=235, height=38, fg_color=t.SUPERFICIE, border_color=t.BORDE, text_color=t.TEXTO, placeholder_text_color=t.ATENUADO)
        self.search.pack(fill='x', pady=(0, 8))
        self.search.bind('<KeyRelease>', lambda e: self.filter_voices())
        self.group = ctk.CTkOptionMenu(controls, values=['Español', 'Todas las voces', 'España', 'México', 'Otros idiomas'], command=lambda _: self.filter_voices(), height=36, fg_color=t.CONTROLES, button_color=t.CONTROLES_HOVER, button_hover_color=t.ACENTO_HOVER, dropdown_fg_color=t.PANEL, dropdown_hover_color=t.CONTROLES_HOVER, text_color=t.TEXTO)
        self.group.pack(fill='x', pady=(0, 10))
        self.voice_list = tk.Listbox(sidebar, bg=t.PANEL, fg=t.TEXTO, selectbackground=t.CONTROLES_HOVER, selectforeground=t.TEXTO, relief='flat', highlightthickness=0, font=('Segoe UI', 11), activestyle='none', exportselection=False)
        self.voice_list.grid(row=3, column=0, sticky='nsew', padx=18, pady=(0, 12))
        self.voice_list.bind('<<ListboxSelect>>', self.choose_voice)

        main = ctk.CTkFrame(self.phonon_view, fg_color=t.PANEL, corner_radius=18)
        main.grid(row=0, column=1, sticky='nsew', padx=(10, 30), pady=(0, 24))
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(4, weight=1)
        ctk.CTkLabel(main, text='Tu texto, con voz.', anchor='w', font=('Segoe UI', 29, 'bold')).grid(row=0, column=0, sticky='ew', padx=28, pady=(25, 0))
        ctk.CTkLabel(main, text='Escribe, escucha y guarda tu narración.', text_color=t.SECUNDARIO, anchor='w', font=('Segoe UI', 14)).grid(row=1, column=0, sticky='ew', padx=28, pady=(2, 22))
        self.voice_label = ctk.CTkLabel(main, text='', anchor='w', text_color=t.DESTACADO, font=('Segoe UI', 15, 'bold'))
        self.voice_label.grid(row=2, column=0, sticky='ew', padx=28, pady=(0, 14))
        ctk.CTkLabel(main, text='TEXTO PARA NARRAR', text_color=t.SECUNDARIO, anchor='w', font=('Segoe UI', 11, 'bold')).grid(row=3, column=0, sticky='ew', padx=28, pady=(0, 8))
        self.textbox = ctk.CTkTextbox(main, font=('Segoe UI', 16), fg_color=t.SUPERFICIE, text_color=t.TEXTO, border_width=1, border_color=t.BORDE, corner_radius=12, wrap='word')
        self.textbox.grid(row=4, column=0, sticky='nsew', padx=28)
        self.textbox.insert('1.0', 'Hola, bienvenido a tu estudio de voz. Escribe aquí lo que quieras escuchar.')
        buttons = ctk.CTkFrame(main, fg_color='transparent')
        buttons.grid(row=5, column=0, sticky='ew', padx=28, pady=(18, 10))
        self.generate_button = ctk.CTkButton(buttons, text='✦  Generar voz', command=self.generate, height=44, fg_color=t.ACENTO, hover_color=t.ACENTO_HOVER, text_color=t.TEXTO, font=('Segoe UI', 14, 'bold'))
        self.generate_button.pack(side='left', padx=(0, 10))
        self.play_button = ctk.CTkButton(buttons, text='▶  Escuchar', command=self.play, state='disabled', height=44, width=110, fg_color=t.CONTROLES, hover_color=t.CONTROLES_HOVER)
        self.play_button.pack(side='left', padx=(0, 10))
        self.save_button = ctk.CTkButton(buttons, text='↓  Guardar WAV', command=self.save, state='disabled', height=44, width=135, fg_color=t.CONTROLES, hover_color=t.CONTROLES_HOVER)
        self.save_button.pack(side='left')
        self.status = ctk.CTkLabel(main, text='', text_color=t.SECUNDARIO, anchor='w', wraplength=580)
        self.status.grid(row=6, column=0, sticky='ew', padx=28, pady=(0, 22))
        from avanzado import Advanced
        self.advanced_view = Advanced(self.content, self)
        self.advanced_view.grid(row=0, column=0, sticky='nsew', padx=30, pady=(0, 24))
        self.advanced_view.grid_remove()

    def filter_voices(self):
        search = self.search.get().casefold().strip()
        group = self.group.get()
        self.visible_voices = []
        for voice in VOICES:
            locale = voice.get('locale', '')
            if group == 'Español' and voice.get('language') != 'es': continue
            if group == 'España' and locale != 'es-es': continue
            if group == 'México' and locale != 'es-mx': continue
            if group == 'Otros idiomas' and voice.get('language') == 'es': continue
            if search and search not in (voice['name'] + ' ' + locale).casefold(): continue
            self.visible_voices.append(voice)
        self.voice_list.delete(0, 'end')
        for voice in self.visible_voices:
            self.voice_list.insert('end', f"  {voice['name']}  ·  {LOCALES.get(voice.get('locale'), voice.get('locale', 'Personaje'))}")
        if self.visible_voices:
            index = next((i for i, v in enumerate(self.visible_voices) if self.selected and v['file'] == self.selected['file']), 0)
            self.voice_list.selection_set(index)
            self.choose_voice()
        else:
            self.selected = None
            self.voice_label.configure(text='SIN RESULTADOS  ·  Prueba otra búsqueda')

    def choose_voice(self, event=None):
        selection = self.voice_list.curselection()
        if selection:
            self.selected = self.visible_voices[selection[0]]
            self.voice_label.configure(text=f"VOZ SELECCIONADA   /   {self.selected['name']}  ·  {LOCALES.get(self.selected.get('locale'), self.selected.get('locale', 'Personaje'))}")

    def generate(self):
        text = self.textbox.get('1.0', 'end').strip()
        if not text or not self.selected:
            messagebox.showinfo('Falta información', 'Escribe un texto y selecciona una voz.')
            return
        voice = self.selected
        self.generate_button.configure(state='disabled', text='Generando…')
        self.status.configure(text='Preparando el modelo y generando el audio. La primera vez puede tardar un poco.')
        threading.Thread(target=self.worker, args=(text, voice), daemon=True).start()

    def worker(self, text, voice):
        try:
            if self.model is None:
                self.model = ptts.TTS(str(ROOT / 'modelo'), lang='es', quant='q8')
            out = ROOT / 'ultima-generacion.wav'
            voice_id = Path(voice['file']).stem
            self.model.add_voice(voice_id, str(ROOT / voice['file']))
            self.model.save(str(out), text, voice=voice_id)
            self.after(0, lambda: self.finished(out, voice['name']))
        except Exception as exc:
            self.after(0, lambda error=str(exc): self.failed(error))

    def finished(self, out, name):
        self.audio = out
        self.generate_button.configure(state='normal', text='✦  Generar voz')
        self.play_button.configure(state='normal')
        self.save_button.configure(state='normal')
        self.status.configure(text=f'Audio generado con {name}. Ya puedes escucharlo o guardarlo.')

    def failed(self, error):
        self.generate_button.configure(state='normal', text='✦  Generar voz')
        self.status.configure(text='No se ha podido generar el audio. Revisa el detalle del error.')
        messagebox.showerror('Error al generar', error)

    def play(self):
        if self.audio:
            winsound.PlaySound(str(self.audio), winsound.SND_FILENAME | winsound.SND_ASYNC)

    def save(self):
        if self.audio:
            path = filedialog.asksaveasfilename(title='Guardar narración', defaultextension='.wav', filetypes=[('Audio WAV', '*.wav')], initialfile='narracion.wav')
            if path:
                shutil.copyfile(self.audio, path)
                self.status.configure(text='Narración guardada correctamente.')

    def change_mode(self, mode):
        if mode == 'Texto a voz':
            self.advanced_view.grid_remove()
            self.phonon_view.grid()
        else:
            self.phonon_view.grid_remove()
            self.advanced_view.grid()
            self.advanced_view.show_mode(mode)


if __name__ == '__main__':
    Studio().mainloop()
