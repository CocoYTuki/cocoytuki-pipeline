"""Monta el video final de Coco y Tuki sobre la canción.

- Quita el audio propio de los clips (era inconsistente y no tenía que ver con la escena).
- Cada escena cae en la sección de la canción que le corresponde (tiempos medidos).
- Los cortes caen en el pulso de la canción.
- Coros: baile, con variación (espejo y acercamiento) para que no se sienta repetido.
- Audio: solo la canción, normalizada a -14 LUFS (estándar de YouTube), con fundido al final.

Uso: python montar_video.py clips_dir cancion.m4a salida.mp4
"""
import subprocess, sys, os

# (inicio_en_cancion, clip, desde_seg, hasta_seg, espejo, acercar)
PLAN = [
    # Saludo 0-9: salen de las hojas y saludan (gancho inmediato)
    (0.00, "e1", 0.0, 8.0, False, False),
    # Coro 1
    (9.01, "e7", 0.0, 6.0, False, False),
    (15.01, "e1", 3.0, 8.0, False, True),
    # Arriba / abajo: Tuki vuela alto, Coco baja por la liana
    (20.81, "e2", 1.5, 6.0, False, False),
    (25.00, "e3", 3.0, 7.2, False, False),
    # Coro 2
    (29.19, "e7", 2.0, 8.0, True, False),
    (35.19, "e1", 1.0, 5.8, True, True),
    # Elefante grande / hormiga pequeña
    (40.01, "e4", 0.0, 8.0, False, False),
    # Coro 3
    (47.86, "e7", 0.0, 8.0, False, True),
    (55.86, "e1", 0.5, 7.7, False, False),
    # Tortuga lenta / conejo rápido
    (63.11, "e5", 0.0, 8.0, False, False),
    # Coro 4
    (72.21, "e7", 1.0, 8.0, True, True),
    (79.21, "e3", 0.0, 3.0, False, False),
    (82.21, "e1", 4.2, 8.0, True, False),
    # Día y noche
    (85.98, "e6", 0.5, 8.0, False, False),
    # Coro final
    (92.88, "e7", 0.0, 8.0, False, False),
    (100.88, "e1", 4.5, 8.0, False, True),
    # Despedida
    (104.19, "e8", 0.0, 8.0, False, False),
]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])


def main(clips, song, out):
    dur_song = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", song],
        capture_output=True, text=True).stdout)
    end_voice = dur_song - 0.3
    tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "_seg")
    os.makedirs(tmp, exist_ok=True)
    parts = []
    for i, (t0, clip, a, b, flip, zoom) in enumerate(PLAN):
        t1 = PLAN[i + 1][0] if i + 1 < len(PLAN) else end_voice
        slot = t1 - t0
        speed = (b - a) / slot  # >1 acelera, <1 ralentiza
        assert 0.8 <= speed <= 1.35, (clip, speed)
        vf = [f"trim={a}:{b}", "setpts=PTS-STARTPTS", f"setpts=PTS/{speed:.5f}"]
        if flip:
            vf.append("hflip")
        vf.append("scale=1920:1080:flags=lanczos")
        if zoom:  # acercamiento lento (Ken Burns) para variar los coros
            n = int(slot * 30) + 1
            vf.append(f"zoompan=z='min(1+0.0015*on,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30")
        vf += ["fps=30", f"trim=duration={slot:.3f}", "format=yuv420p"]
        p = os.path.join(tmp, f"{i:02d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(clips, clip + ".mp4"), "-an",
             "-vf", ",".join(vf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", p])
        parts.append(p)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    vid = os.path.join(tmp, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", song,
         "-filter_complex",
         f"[0:v]fade=t=in:st=0:d=0.3,fade=t=out:st={end_voice-0.8:.2f}:d=0.8[v];"
         f"[1:a]atrim=0:{end_voice:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,"
         f"afade=t=out:st={end_voice-1.2:.2f}:d=1.2,aresample=48000[a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out])
    print("listo:", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
