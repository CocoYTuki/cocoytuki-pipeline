"""Ojos y oídos para revisar un clip antes de usarlo.

Uso: python revisar_clip.py clip.mp4 [salida_dir]
Genera:
  - <nombre>_frames.jpg : hoja de contacto (1 cuadro por segundo) para revisar imagen
  - <nombre>_audio.png  : forma de onda + espectrograma + volumen para revisar audio
  - imprime un resumen: duración, volumen medio/pico, silencios, si hay voz probable
"""
import json, subprocess, sys, os
import numpy as np


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def main(path, out):
    os.makedirs(out, exist_ok=True)
    base = os.path.join(out, os.path.splitext(os.path.basename(path))[0])
    info = json.loads(sh(["ffprobe", "-v", "quiet", "-print_format", "json",
                          "-show_streams", "-show_format", path]).stdout)
    dur = float(info["format"]["duration"])
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])

    # Hoja de contacto: 1 cuadro por segundo
    n = max(1, int(dur))
    sh(["ffmpeg", "-y", "-v", "error", "-i", path, "-vf",
        f"fps=1,scale=320:-1,tile={min(n,4)}x{(n+3)//4}", "-frames:v", "1",
        base + "_frames.jpg"])

    if not has_audio:
        print(json.dumps({"clip": path, "duracion": round(dur, 2), "audio": False}))
        return

    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar",
                          "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(12, 7), sharex=True)
    t = np.arange(len(x)) / 16000
    ax[0].plot(t, x, lw=0.3); ax[0].set_title("Forma de onda"); ax[0].set_ylim(-1, 1)
    ax[1].specgram(x + 1e-9, NFFT=512, Fs=16000, noverlap=384, cmap="magma")
    ax[1].set_title("Espectrograma (voz = bandas horizontales 100-4000 Hz)")
    ax[1].set_ylim(0, 8000)
    hop = 1600
    rms = [20 * np.log10(np.sqrt(np.mean(x[i:i+hop] ** 2)) + 1e-9)
           for i in range(0, len(x) - hop, hop)]
    ax[2].plot(np.arange(len(rms)) * 0.1, rms); ax[2].set_title("Volumen (dBFS)")
    ax[2].set_ylim(-70, 0); ax[2].set_xlabel("segundos")
    plt.tight_layout(); plt.savefig(base + "_audio.png", dpi=80); plt.close()

    # Indicadores simples
    rms = np.array(rms)
    lo = sh(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128", "-f", "null", "-"]).stderr
    lufs = None
    for line in lo.splitlines()[::-1]:
        if "I:" in line and "LUFS" in line:
            lufs = float(line.split("I:")[1].split("LUFS")[0]); break
    # voz probable: energía concentrada en 300-3400 Hz con modulación silábica (~4 Hz)
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    f = np.fft.rfftfreq(len(x), 1 / 16000)
    band = spec[(f > 300) & (f < 3400)].sum() / (spec.sum() + 1e-9)
    env = rms - rms.mean()
    mod = np.abs(np.fft.rfft(env)); mf = np.fft.rfftfreq(len(env), 0.1)
    syl = mod[(mf > 2.5) & (mf < 6)].sum() / (mod[mf > 0.3].sum() + 1e-9)
    print(json.dumps({
        "clip": os.path.basename(path), "duracion": round(dur, 2), "audio": True,
        "lufs": lufs, "pico_dbfs": round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1),
        "segundos_en_silencio": round(float((rms < -50).sum() * 0.1), 1),
        "energia_banda_voz": round(float(band), 2),
        "modulacion_silabica": round(float(syl), 2),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "revision")
