import os
import shutil
import subprocess
import sys
import tempfile
import threading
import winsound
import wave
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
import imageio_ffmpeg
import tema as t

ROOT = Path(__file__).resolve().parent
PYTHON = ROOT / 'entorno-ia' / 'Scripts' / 'python.exe'


class Advanced(ctk.CTkFrame):
    def __init__(self, container, parent):
        super().__init__(container, fg_color=t.PANEL, corner_radius=18)
        self.parent = parent
        self.source = None
        self.reference = None
        self.result = None
        self.audio_temp = tempfile.TemporaryDirectory(prefix='voces-audio-')
        self.audio_requests = {'source': 0, 'reference': 0}
        self.audio_pending = set()
        self.busy = False
        self.heading = ctk.CTkLabel(self, text='', font=('Segoe UI', 26, 'bold'))
        self.heading.pack(anchor='w', padx=26, pady=(12, 1))
        self.forms = ctk.CTkFrame(self, fg_color='transparent')
        self.conversion_tab = ctk.CTkFrame(self.forms, fg_color='transparent')
        self.expression_tab = ctk.CTkFrame(self.forms, fg_color='transparent')
        self.build_conversion()
        self.build_expression()
        bar = ctk.CTkFrame(self, fg_color='transparent')
        self.play_btn = ctk.CTkButton(bar, text='▶  Escuchar resultado', command=self.play, state='disabled', fg_color=t.CONTROLES, hover_color=t.CONTROLES_HOVER, height=40)
        self.play_btn.pack(side='left', padx=(0, 10))
        self.save_btn = ctk.CTkButton(bar, text='↓  Guardar WAV', command=self.save, state='disabled', fg_color=t.CONTROLES, hover_color=t.CONTROLES_HOVER, height=40)
        self.save_btn.pack(side='left')
        self.status = ctk.CTkLabel(self, text='', anchor='w', text_color=t.SECUNDARIO, wraplength=760)
        self.status.pack(side='bottom', fill='x', padx=28, pady=(0, 8))
        bar.pack(side='bottom', fill='x', padx=28, pady=(0, 4))
        self.forms.pack(fill='both', expand=True, padx=8, pady=2)

    def show_mode(self, mode):
        self.conversion_tab.pack_forget()
        self.expression_tab.pack_forget()
        self.heading.configure(text=mode)
        panel = self.conversion_tab if mode == 'Clonar una voz' else self.expression_tab
        panel.pack(fill='both', expand=True)

    def build_conversion(self):
        tab = self.conversion_tab
        ctk.CTkLabel(tab, text='Una voz, con las palabras de otra', font=('Segoe UI', 19, 'bold'), text_color=t.TEXTO).pack(anchor='w', padx=20, pady=(8, 2))
        ctk.CTkLabel(tab, text='Elige el contenido que quieres conservar y la voz que quieres escuchar.', wraplength=700, justify='left', text_color=t.SECUNDARIO).pack(anchor='w', padx=20, pady=(0, 12))
        cards = ctk.CTkFrame(tab, fg_color='transparent')
        cards.pack(fill='x', padx=20)
        cards.grid_columnconfigure((0, 1), weight=1, uniform='audio')
        self.audio_card(cards, 'source', '01  ·  AUDIO DE ORIGEN', 'Contiene las palabras', 0)
        self.audio_card(cards, 'reference', '02  ·  VOZ DE REFERENCIA', 'Muestra clara de 5 a 30 segundos', 1)
        actions = ctk.CTkFrame(tab, fg_color='transparent')
        actions.pack(fill='x', padx=20, pady=(14, 4))
        self.convert_btn = ctk.CTkButton(actions, text='✦  Convertir voz', height=44, fg_color=t.ACENTO, hover_color=t.ACENTO_HOVER, command=self.convert, font=('Segoe UI', 13, 'bold'))
        self.convert_btn.pack(side='left', padx=(0, 10))
        ctk.CTkButton(actions, text='Usar el último audio generado', command=self.use_last, fg_color=t.CONTROLES, hover_color=t.CONTROLES_HOVER, height=44).pack(side='left')

    def audio_card(self, container, kind, title, description, column):
        card = ctk.CTkFrame(container, fg_color=t.SUPERFICIE, border_width=1, border_color=t.BORDE, corner_radius=14)
        card.grid(row=0, column=column, sticky='nsew', padx=(0, 6) if column == 0 else (6, 0))
        ctk.CTkLabel(card, text=title, text_color=t.DESTACADO, font=('Segoe UI', 11, 'bold'), anchor='w').pack(fill='x', padx=16, pady=(6, 0))
        ctk.CTkLabel(card, text=description, text_color=t.SECUNDARIO, font=('Segoe UI', 11), anchor='w').pack(fill='x', padx=16)
        label = ctk.CTkLabel(card, text='Ningún archivo seleccionado', text_color=t.TEXTO, anchor='w', wraplength=330, justify='left', font=('Segoe UI', 12, 'bold'))
        label.pack(fill='x', padx=16, pady=(3, 0))
        setattr(self, kind + '_label', label)
        detail = ctk.CTkLabel(card, text='Audio o vídeo con sonido', text_color=t.ATENUADO, anchor='w', font=('Segoe UI', 11))
        detail.pack(fill='x', padx=16)
        setattr(self, kind + '_detail', detail)
        row = ctk.CTkFrame(card, fg_color='transparent')
        row.pack(fill='x', padx=16, pady=(4, 8))
        ctk.CTkButton(row, text='Elegir archivo', command=lambda: self.select_audio(kind), fg_color=t.CONTROLES, hover_color=t.CONTROLES_HOVER, height=34, width=120).pack(side='left', padx=(0, 8))
        preview = ctk.CTkButton(row, text='▶  Escuchar', command=lambda: self.preview_input(kind), state='disabled', fg_color=t.CONTROLES, hover_color=t.CONTROLES_HOVER, height=34, width=100)
        preview.pack(side='left')
        setattr(self, kind + '_preview', preview)

    def build_expression(self):
        tab = self.expression_tab
        ctk.CTkLabel(tab, text='Dirige la interpretación', font=('Segoe UI', 19, 'bold')).pack(anchor='w', padx=20, pady=(4, 0))
        ctk.CTkLabel(tab, text='Escribe el texto e indica cómo quieres que suene.', wraplength=700, justify='left', text_color=t.SECUNDARIO).pack(anchor='w', padx=20, pady=(0, 4))
        self.text = ctk.CTkTextbox(tab, height=70, fg_color=t.SUPERFICIE, text_color=t.TEXTO, border_width=1, border_color=t.BORDE, font=('Segoe UI', 14), wrap='word')
        self.text.pack(fill='x', padx=20)
        self.text.insert('1.0', 'Hoy tengo una noticia estupenda que compartir contigo.')
        row = ctk.CTkFrame(tab, fg_color='transparent')
        row.pack(fill='x', padx=20, pady=(5, 0))
        ctk.CTkLabel(row, text='Voz:').pack(side='left', padx=(0, 8))
        self.speaker = ctk.CTkOptionMenu(row, values=['Ryan', 'Aiden', 'Vivian', 'Serena', 'Uncle_Fu', 'Dylan', 'Eric', 'Ono_Anna', 'Sohee'], fg_color=t.CONTROLES, button_color=t.CONTROLES_HOVER, button_hover_color=t.ACENTO_HOVER, dropdown_fg_color=t.PANEL, dropdown_hover_color=t.CONTROLES_HOVER)
        self.speaker.pack(side='left')
        ctk.CTkLabel(tab, text='Indicación de interpretación', anchor='w').pack(fill='x', padx=20, pady=(3, 0))
        self.instruction = ctk.CTkEntry(tab, placeholder_text='Por ejemplo: habla con alegría y energía, enfatizando la última frase', fg_color=t.SUPERFICIE, border_color=t.BORDE, text_color=t.TEXTO, placeholder_text_color=t.ATENUADO, height=40)
        self.instruction.pack(fill='x', padx=20)
        self.express_btn = ctk.CTkButton(tab, text='✦  Generar con expresión', height=44, fg_color=t.ACENTO, hover_color=t.ACENTO_HOVER, command=self.express, font=('Segoe UI', 13, 'bold'))
        self.express_btn.pack(anchor='w', padx=20, pady=(7, 0))

    def select_audio(self, kind):
        path = filedialog.askopenfilename(parent=self, title='Seleccionar audio o vídeo', filetypes=[('Audio y vídeo', '*.wav *.mp3 *.m4a *.aac *.flac *.ogg *.opus *.wma *.mp4 *.mov *.mkv *.webm *.avi'), ('Todos los archivos', '*.*')])
        if path:
            self.set_audio(kind, Path(path))

    def set_audio(self, kind, path):
        if self.busy:
            messagebox.showinfo('Operación en curso', 'Espera a que termine la operación actual antes de cambiar el audio.', parent=self)
            return
        self.audio_requests[kind] += 1
        request = self.audio_requests[kind]
        self.audio_pending.add(kind)
        self.update_actions()
        getattr(self, kind + '_label').configure(text=path.name)
        getattr(self, kind + '_detail').configure(text='Preparando audio…')
        getattr(self, kind + '_preview').configure(state='disabled')

        def prepare():
            output = Path(self.audio_temp.name) / f'{kind}-{request}.wav'
            try:
                command = [imageio_ffmpeg.get_ffmpeg_exe(), '-nostdin', '-v', 'error', '-protocol_whitelist', 'file,pipe', '-i', str(path), '-map', '0:a:0', '-vn', '-ac', '1', '-ar', '24000', '-c:a', 'pcm_s16le', '-y', str(output)]
                process = subprocess.run(command, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
                if process.returncode:
                    raise ValueError('No se ha encontrado audio compatible en el archivo o el archivo está dañado.')
                with wave.open(str(output), 'rb') as audio:
                    seconds = audio.getnframes() / audio.getframerate()
                if seconds <= 0:
                    raise ValueError('El archivo no contiene audio.')
                self.after(0, lambda: self.audio_ready(kind, request, path, output, seconds))
            except Exception as exc:
                self.after(0, lambda error=str(exc): self.audio_error(kind, request, error))

        threading.Thread(target=prepare, daemon=True).start()

    def update_actions(self):
        self.convert_btn.configure(state='disabled' if self.busy or self.audio_pending else 'normal')
        self.express_btn.configure(state='disabled' if self.busy else 'normal')

    def audio_ready(self, kind, request, original, output, seconds):
        if request != self.audio_requests[kind]:
            output.unlink(missing_ok=True)
            return
        previous = getattr(self, kind)
        setattr(self, kind, output)
        if previous and Path(previous).parent == Path(self.audio_temp.name):
            Path(previous).unlink(missing_ok=True)
        self.audio_pending.discard(kind)
        getattr(self, kind + '_label').configure(text=original.name)
        getattr(self, kind + '_detail').configure(text=f'{original.suffix.upper().lstrip(".")}  ·  {int(seconds // 60):02d}:{int(seconds % 60):02d}')
        getattr(self, kind + '_preview').configure(state='normal')
        self.update_actions()

    def audio_error(self, kind, request, error):
        if request != self.audio_requests[kind]:
            return
        self.audio_pending.discard(kind)
        setattr(self, kind, None)
        getattr(self, kind + '_label').configure(text='No se ha podido abrir el archivo')
        getattr(self, kind + '_detail').configure(text='Elige otro audio o vídeo')
        getattr(self, kind + '_preview').configure(state='disabled')
        self.update_actions()
        messagebox.showerror('No se puede abrir el audio', error, parent=self)

    def preview_input(self, kind):
        path = getattr(self, kind)
        if path and path.is_file():
            try:
                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
            except RuntimeError:
                messagebox.showerror('No se puede reproducir', 'Windows no puede reproducir este audio.', parent=self)

    def use_last(self):
        candidates = [Path(path) for path in (self.result, self.parent.audio) if path and Path(path).is_file()]
        if candidates:
            self.set_audio('source', max(candidates, key=lambda path: path.stat().st_mtime_ns))
        else:
            messagebox.showinfo('Audio no disponible', 'Primero genera un audio en Phonon o con instrucciones.', parent=self)

    def start(self, command, cwd, output, label):
        self.busy = True
        self.update_actions()
        self.status.configure(text=label)
        def run():
            env = os.environ.copy()
            env.update({'HF_HUB_OFFLINE': '1', 'TRANSFORMERS_OFFLINE': '1', 'HF_HUB_DISABLE_TELEMETRY': '1', 'PYTHONUTF8': '1'})
            try:
                process = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=subprocess.CREATE_NO_WINDOW)
                if process.returncode:
                    raise RuntimeError((process.stderr or process.stdout)[-2200:])
                result = output() if callable(output) else output
                if not Path(result).is_file():
                    raise RuntimeError('El motor no ha producido un archivo de audio.')
                self.after(0, lambda: self.complete(Path(result)))
            except Exception as exc:
                self.after(0, lambda error=str(exc): self.fail(error))
        threading.Thread(target=run, daemon=True).start()

    def convert(self):
        if not self.source or not self.reference:
            messagebox.showinfo('Faltan audios', 'Selecciona un audio de origen y otro de referencia.', parent=self)
            return
        output_dir = Path(tempfile.mkdtemp(prefix='conversion-', dir=ROOT))
        command = [str(PYTHON), 'inference.py', '--source', str(self.source), '--target', str(self.reference), '--output', str(output_dir)]
        def collect():
            result = next(output_dir.glob('*.wav'))
            destination = ROOT / 'ultima-conversion.wav'
            shutil.copyfile(result, destination)
            shutil.rmtree(output_dir)
            return destination
        self.start(command, ROOT / 'seed-vc', collect, 'Convirtiendo la voz localmente. Puede tardar varios minutos…')

    def express(self):
        text = self.text.get('1.0', 'end').strip()
        instruction = self.instruction.get().strip()
        if not text or not instruction:
            messagebox.showinfo('Falta información', 'Escribe el texto y una indicación de interpretación.', parent=self)
            return
        output = ROOT / 'ultima-expresion.wav'
        command = [str(PYTHON), str(ROOT / 'expresion.py'), '--text', text, '--instruct', instruction, '--speaker', self.speaker.get(), '--output', str(output)]
        self.start(command, ROOT, output, 'Generando la interpretación localmente. Puede tardar varios minutos…')

    def complete(self, result):
        self.result = result
        self.busy = False
        self.update_actions()
        self.play_btn.configure(state='normal')
        self.save_btn.configure(state='normal')
        self.status.configure(text='Audio listo. Puedes escucharlo, guardarlo o usarlo como origen.')

    def fail(self, error):
        self.busy = False
        self.update_actions()
        self.status.configure(text='No se ha podido completar la operación.')
        messagebox.showerror('Error del motor local', error, parent=self)

    def play(self):
        if self.result:
            winsound.PlaySound(str(self.result), winsound.SND_FILENAME | winsound.SND_ASYNC)

    def save(self):
        if self.result:
            path = filedialog.asksaveasfilename(parent=self, title='Guardar audio', defaultextension='.wav', filetypes=[('Audio WAV', '*.wav')])
            if path:
                shutil.copyfile(self.result, path)
                self.status.configure(text='Audio guardado correctamente.')
