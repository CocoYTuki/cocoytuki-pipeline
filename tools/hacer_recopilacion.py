"""Junta varias canciones finales de Coco y Tuki en una recopilación monetizable (>= 12 min).

Uso: python hacer_recopilacion.py logo.png salida.mp4 video1.mp4 video2.mp4 ...
- Entre canciones pone una transición corta de 1.5 s con el logo (sin texto).
- Si el total queda por debajo de 12:00 se detiene: agregá más canciones, no rellenes.
- Usá un orden distinto en cada recopilación y empezá siempre con la canción más nueva.
"""
import subprocess, sys, os

MIN_SEG = 12 * 60


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", p], capture_output=True, text=True).stdout)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])


def main(logo, out, *videos):
    total = sum(dur(v) for v in videos) + 1.5 * (len(videos) - 1)
    if total < MIN_SEG:
        sys.exit(f"Total {total/60:.1f} min < 12 min: faltan canciones. No se rellena.")
    tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "_recop")
    os.makedirs(tmp, exist_ok=True)
    bumper = os.path.join(tmp, "bumper.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0xFFF6D6:s=1920x1080:d=1.5:r=30",
         "-i", logo, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
         "[1:v]scale=640:-1[l];[0:v][l]overlay=(W-w)/2:(H-h)/2,fade=t=in:d=0.3,fade=t=out:st=1.2:d=0.3,format=yuv420p[v]",
         "-map", "[v]", "-map", "2:a", "-t", "1.5", "-c:v", "libx264", "-c:a", "aac", "-ar", "48000", bumper])
    norm = []
    for i, v in enumerate(videos):
        p = os.path.join(tmp, f"v{i}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", "scale=1920:1080,fps=30,format=yuv420p",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-ar", "48000",
             "-ac", "2", p])
        norm.append(p)
    seq = []
    for i, p in enumerate(norm):
        if i:
            seq.append(bumper)
        seq.append(p)
    args = []
    for p in seq:
        args += ["-i", p]
    fc = "".join(f"[{i}:v][{i}:a]" for i in range(len(seq))) + f"concat=n={len(seq)}:v=1:a=1[v][a]"
    big = os.path.join(tmp, "big.mp4")
    run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k", big])
    sys.path.insert(0, os.path.dirname(__file__))
    from montar_video import comprimir
    comprimir(big, out, vbit="1500k")
    print(f"listo: {out} ({dur(out)/60:.1f} min)")


if __name__ == "__main__":
    main(*sys.argv[1:])
