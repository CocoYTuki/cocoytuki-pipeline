"""Monta un video de Coco y Tuki sobre su canción.

- Quita el audio propio de los clips (suele ser inconsistente y no tener que ver con la escena).
- Cada escena cae en la sección de la canción que le corresponde.
- Audio: solo la canción, normalizada a -14 LUFS, con fundido al final.

Uso: python montar_video.py clips_dir cancion.m4a plan.json salida.mp4

plan.json = lista de segmentos, en orden:
  [{"t": 0.0, "clip": "e1", "desde": 0.0, "hasta": 8.0, "espejo": false, "acercar": false}, ...]
  t = segundo de la canción donde empieza el segmento (el siguiente "t" marca su final;
  el último termina con la canción). La velocidad resultante debe quedar entre 0.8x y 1.35x.
  Ejemplo real: plantillas/plan_opuestos.json
"""
import json, subprocess, sys, os


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])


def main(clips, song, plan_path, out):
    plan = json.load(open(plan_path, encoding="utf-8"))
    dur_song = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", song],
        capture_output=True, text=True).stdout)
    end = dur_song - 0.3
    tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "_seg")
    os.makedirs(tmp, exist_ok=True)
    parts = []
    for i, s in enumerate(plan):
        t1 = plan[i + 1]["t"] if i + 1 < len(plan) else end
        slot = t1 - s["t"]
        speed = (s["hasta"] - s["desde"]) / slot
        if not 0.8 <= speed <= 1.35:
            sys.exit(f"segmento {i} ({s['clip']}): velocidad {speed:.2f} fuera de 0.8-1.35; ajusta desde/hasta")
        vf = [f"trim={s['desde']}:{s['hasta']}", "setpts=PTS-STARTPTS", f"setpts=PTS/{speed:.5f}"]
        if s.get("espejo"):
            vf.append("hflip")
        vf.append("scale=1920:1080:flags=lanczos")
        if s.get("acercar"):
            vf.append("zoompan=z='min(1+0.0015*on,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30")
        vf += ["fps=30", f"trim=duration={slot:.3f}", "format=yuv420p"]
        p = os.path.join(tmp, f"{i:02d}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(clips, s["clip"] + ".mp4"), "-an",
             "-vf", ",".join(vf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", p])
        parts.append(p)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    vid = os.path.join(tmp, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
    # Entrega final ya comprimida (~25 MB por 2 min): 2 pasadas, perfil animación
    mix = os.path.join(tmp, "mix.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", song, "-filter_complex",
         f"[0:v]fade=t=in:st=0:d=0.3,fade=t=out:st={end-0.8:.2f}:d=0.8[v];"
         f"[1:a]atrim=0:{end:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,"
         f"afade=t=out:st={end-1.2:.2f}:d=1.2,aresample=48000[a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
         "-c:a", "aac", "-b:a", "192k", "-shortest", mix])
    comprimir(mix, out)
    print("listo:", out)


def comprimir(src, out, vbit="1650k"):
    log = os.path.join(os.path.dirname(os.path.abspath(out)), "_2pass")
    base = ["ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "libx264", "-preset", "slow",
            "-tune", "animation", "-b:v", vbit, "-maxrate", "2500k", "-bufsize", "4000k",
            "-passlogfile", log]
    run(base + ["-pass", "1", "-an", "-f", "null", os.devnull])
    run(base + ["-pass", "2", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out])


if __name__ == "__main__":
    main(*sys.argv[1:5])
