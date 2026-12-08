"""Descarga los componentes necesarios para ejecutar la aplicación sin conexión."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from huggingface_hub import hf_hub_download, snapshot_download

ROOT = Path(__file__).resolve().parent
SEED = ROOT / 'seed-vc'
SEED_REVISION = '51383efd921027683c89e5348211d93ff12ac2a8'


def prepare_seed():
    if not SEED.exists():
        subprocess.run(['git', 'clone', 'https://github.com/Plachtaa/seed-vc.git', str(SEED)], check=True)
        subprocess.run(['git', '-C', str(SEED), 'checkout', '--detach', SEED_REVISION], check=True)
    elif not (SEED / 'inference.py').is_file():
        raise RuntimeError('La carpeta seed-vc ya existe, pero no contiene inference.py.')
    inference = SEED / 'inference.py'
    code = inference.read_text(encoding='utf-8')
    changes = [
        ("bigvgan_name = model_params.vocoder.name", "bigvgan_name = './bigvgan-local'"),
        ('vc_wave.cpu(), sr)', 'vc_wave.cpu(), sr, encoding="PCM_S", bits_per_sample=16)'),
    ]
    for old, new in changes:
        if new not in code:
            if old not in code:
                raise RuntimeError('La versión de Seed-VC no es compatible con los ajustes necesarios.')
            code = code.replace(old, new, 1)
    inference.write_text(code, encoding='utf-8')


def download_models():
    print('Descargando Phonon y las voces…', flush=True)
    snapshot_download('gradium/phonon-40m-multilingual', local_dir=ROOT / 'modelo', allow_patterns=['config.json', 'tokenizer.json', 'model.q8.gguf', 'default-voice.safetensors'])
    voices = json.loads((ROOT / 'voces.json').read_text(encoding='utf-8'))
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(lambda voice: hf_hub_download('gradium/phonon-voices', voice['file'], local_dir=ROOT), voices))

    print('Descargando el modelo de voz expresiva…', flush=True)
    snapshot_download('Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice', local_dir=ROOT / 'qwen-modelo', ignore_patterns=['*.md', '.gitattributes'])

    print('Preparando el conversor de voz…', flush=True)
    prepare_seed()
    cache = SEED / 'checkpoints'
    for repo, filename in [('Plachta/Seed-VC', 'DiT_seed_v2_uvit_whisper_small_wavenet_bigvgan_pruned.pth'), ('Plachta/Seed-VC', 'config_dit_mel_seed_uvit_whisper_small_wavenet.yml'), ('funasr/campplus', 'campplus_cn_common.bin')]:
        hf_hub_download(repo, filename, cache_dir=cache)
    snapshot_download('openai/whisper-small', cache_dir=cache / 'hf_cache', allow_patterns=['config.json', 'preprocessor_config.json', 'model.safetensors'])
    snapshot_download('nvidia/bigvgan_v2_22khz_80band_256x', local_dir=SEED / 'bigvgan-local', allow_patterns=['config.json', 'bigvgan_generator.pt'])
    print('Modelos preparados.', flush=True)


if __name__ == '__main__':
    download_models()
