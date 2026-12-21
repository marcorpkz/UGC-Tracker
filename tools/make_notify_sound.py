"""Gera assets/notify.wav — um 'pop' curto de notificacao para a nova venda.
Totalmente sintetizado (stdlib, sem dependencias externas), entao e original
e sem questao de licenca."""
import os
import math
import wave
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "notify.wav")
SR = 44100


def pop():
    """Blip curto com uma queda de tom (900 -> 400 Hz) e decaimento rapido."""
    dur = 0.12
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        freq = 900 - 500 * (t / dur)
        out.append(math.exp(-t * 18) * math.sin(2 * math.pi * freq * t))
    return out


def main():
    samples = pop()
    peak = max(1e-6, max(abs(s) for s in samples))
    gain = 0.9 / peak
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with wave.open(OUT, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"".join(
            struct.pack("<h", int(max(-1.0, min(1.0, s * gain)) * 32767)) for s in samples))
    print("ok:", OUT, f"({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
