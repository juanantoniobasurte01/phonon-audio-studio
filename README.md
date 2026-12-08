# Phonum Audio Studio

Aplicación de escritorio para crear y transformar voces en español. Reúne síntesis de voz, conversión con una muestra de referencia y generación con indicaciones de interpretación en una sola interfaz.

## Funciones

- **Texto a voz:** escribe un texto y elige una de las 102 voces del catálogo. La aplicación muestra primero las voces de español de España y México.
- **Clonación de voz:** combina un audio con el contenido que se quiere conservar y una muestra de la voz de referencia. Se recomienda una muestra clara de entre 5 y 30 segundos. Se pueden escuchar ambas entradas antes de convertirlas.
- **Voz con instrucciones:** genera una interpretación a partir de texto y una descripción, como «habla con alegría y energía». Este modo usa sus propias voces; el resultado puede utilizarse como origen de una conversión.
- **Formatos de entrada:** WAV, MP3, M4A, AAC, FLAC, OGG, OPUS, WMA y vídeos MP4, MOV, MKV, WEBM o AVI con audio. La salida se guarda en WAV.

Una vez descargados los modelos y las dependencias, el procesamiento se realiza localmente. El resultado de la clonación y de las instrucciones depende de las muestras y del texto utilizado.

## Requisitos

- Windows de 64 bits, Python 3.11 y Git.
- Espacio libre suficiente para varios gigabytes de modelos y dependencias.
- GPU NVIDIA con CUDA compatible y memoria suficiente. La configuración incluida se ha probado con una RTX 4060 de 8 GB; el funcionamiento en otros equipos puede variar.
- Cuenta de Hugging Face con acceso aprobado a [Phonon 40M multilingual](https://huggingface.co/gradium/phonon-40m-multilingual). Es necesario aceptar sus condiciones y disponer de un token de lectura para la descarga inicial.
- Conexión a Internet durante la instalación. Una vez preparada, la aplicación trabaja con los archivos locales.

## Instalación

Abre PowerShell en la carpeta del proyecto. Los dos entornos mantienen separadas las dependencias de la interfaz y las de los modelos:

```powershell
py -3.11 -m venv entorno
py -3.11 -m venv entorno-ia
.\entorno\Scripts\python.exe -m pip install -r requirements.txt
.\entorno-ia\Scripts\python.exe -m pip install -r requirements-ia.txt
```

Inicia sesión con tu token de Hugging Face y descarga los componentes:

```powershell
.\entorno\Scripts\hf.exe auth login
.\entorno\Scripts\python.exe preparar_modelos.py
```

El preparador descarga los modelos, el catálogo de voces y Seed-VC, y configura los archivos que necesita la aplicación. La primera descarga puede tardar y requiere varios gigabytes. No incluyas tu token en el proyecto ni lo compartas.

Para iniciar la aplicación:

```powershell
.\entorno\Scripts\pythonw.exe app.py
```

Puedes crear un acceso directo a `entorno\Scripts\pythonw.exe` con la ruta completa de `app.py` como argumento y la carpeta del proyecto como directorio de trabajo. El icono está en `phonum.ico`.

## Uso

Selecciona **Texto a voz**, **Clonar una voz** o **Voz con instrucciones** en la parte superior. En la clonación puedes elegir archivos de audio o vídeo, preescucharlos y usar el último audio generado como entrada. Guarda el resultado cuando estés satisfecho: los archivos temporales se pueden sustituir en una generación posterior.

Utiliza muestras de voz propias o para las que tengas autorización.

## Componentes y licencias

Este proyecto utiliza componentes de terceros, cuyas condiciones deben revisarse antes de distribuirlo o utilizarlo:

- [Phonon 40M multilingual](https://huggingface.co/gradium/phonon-40m-multilingual): modelo bajo **CC BY-NC 4.0**, que no permite el uso comercial. Su acceso requiere aceptar las condiciones en Hugging Face.
- [Catálogo de voces Phonon](https://huggingface.co/gradium/phonon-voices) y [motor ptts](https://github.com/gradium-ai/xn-ptts): consultar las licencias de cada repositorio.
- [Seed-VC](https://github.com/Plachtaa/seed-vc): conversión de voz, distribuido bajo GPL-3.0; los modelos y componentes asociados pueden tener condiciones adicionales.
- [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) y su [modelo CustomVoice](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice): generación expresiva, Apache 2.0.
- [FFmpeg](https://ffmpeg.org/): lectura y preparación de audio mediante `imageio-ffmpeg`; consulta las licencias del paquete y de su ejecutable distribuido.

El código de este repositorio y los modelos descargados no comparten necesariamente la misma licencia. Antes de publicar o redistribuir, revisa las condiciones aplicables a todos los componentes y los derechos de los archivos que incluyas.

## Archivos locales

Los entornos, modelos, voces descargadas y archivos de audio y vídeo están excluidos por `.gitignore`. Antes de publicar, revisa el contenido que vas a añadir al repositorio para asegurarte de que no incluye grabaciones personales, credenciales u otros archivos que no quieras compartir.
