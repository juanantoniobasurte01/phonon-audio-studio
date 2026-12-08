import argparse
from pathlib import Path

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

parser = argparse.ArgumentParser()
parser.add_argument('--text', required=True)
parser.add_argument('--instruct', required=True)
parser.add_argument('--speaker', required=True)
parser.add_argument('--output', required=True)
args = parser.parse_args()
device = 'cuda:0' if torch.cuda.is_available() else 'cpu'
model = Qwen3TTSModel.from_pretrained(str(Path(__file__).resolve().parent / 'qwen-modelo'), device_map=device, dtype=torch.bfloat16 if device.startswith('cuda') else torch.float32, attn_implementation='sdpa')
wavs, rate = model.generate_custom_voice(text=args.text, language='Spanish', speaker=args.speaker, instruct=args.instruct)
sf.write(args.output, wavs[0], rate)
