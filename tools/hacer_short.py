"""Saca un Short vertical (1080x1920, máx. 59 s) de un video final de Coco y Tuki.

Uso: python hacer_short.py video_final.mp4 inicio_seg duracion_seg salida.mp4
Elige el tramo del coro más pegajoso (normalmente el primer coro). El video horizontal
queda al centro, con el mismo cuadro difuminado de fondo, y el audio sale tal cual.
"""
import subprocess, sys


def main(src, start, dur, out):
    dur = min(float(dur), 59.0)
    f = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,"
         "crop=1080:1920,boxblur=30:2,eq=brightness=-0.05[bg];"
         "[b]scale=1620:-2:flags=lanczos,crop=1080:ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
         f"fade=t=out:st={dur-0.6:.2f}:d=0.6,format=yuv420p[v];"
         f"[0:a]afade=t=in:d=0.3,afade=t=out:st={dur-1:.2f}:d=1[au]")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", src,
                        "-filter_complex", f, "-map", "[v]", "-map", "[au]", "-c:v", "libx264",
                        "-preset", "slow", "-tune", "animation", "-b:v", "3500k", "-c:a", "aac",
                        "-b:a", "128k", "-movflags", "+faststart", out], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    print("listo:", out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
