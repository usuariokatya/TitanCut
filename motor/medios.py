"""Todo lo que habla con ffmpeg: leer archivos, copias ligeras, audio y ondas."""
import functools, os, re, shutil, subprocess, sys, wave
import numpy as np

OCULTA = getattr(subprocess, "CREATE_NO_WINDOW", 0)
SR = 48000


@functools.lru_cache(None)
def ffmpeg():
    f = shutil.which("ffmpeg")
    if f: return f
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise RuntimeError("No encuentro ffmpeg. Abre TitanCut con TitanCut.bat (TitanCut.command en Mac) para que se instale solo.")


# Un «vídeo» trampa puede ser en realidad una lista que pide leer otros archivos o conectarse a internet.
# Con esto ffmpeg solo abre archivos locales y solo formatos que son de verdad vídeo, audio o imagen.
SEGURO = ["-protocol_whitelist", "file,pipe", "-format_whitelist", "mov,mp4,matroska,webm,avi,mpegts,mpeg,asf,flv,wav,w64,mp3,aac,ogg,flac,image2,png_pipe,jpeg_pipe,webp_pipe"]


def ent(ruta): return [*SEGURO, "-i", os.path.abspath(ruta)]


def correr(args, progreso=None, dur=0):
    """Lanza ffmpeg. progreso(0..1) si se conoce la duración."""
    cmd = [ffmpeg(), "-hide_banner", "-nostdin", "-y", "-v", "error"]
    if not progreso:
        r = subprocess.run(cmd + args, capture_output=True, creationflags=OCULTA)
        if r.returncode: raise RuntimeError("ffmpeg: " + r.stderr.decode("utf-8", "replace")[-600:])
        return
    p = subprocess.Popen(cmd + ["-progress", "pipe:1", "-stats_period", "0.5"] + args, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=OCULTA)
    cola = []
    for l in p.stdout:
        if l.startswith("out_time_us="):
            v = l.split("=")[1].strip()
            if v.lstrip("-").isdigit(): progreso(max(0, min(1, int(v) / 1e6 / max(dur, .01))))
        elif "=" not in l: cola.append(l)
    if p.wait(): raise RuntimeError("ffmpeg: " + "".join(cola)[-600:])


def datos(ruta):
    """Duración, tamaño y pistas, leídos de `ffmpeg -i` (así no hace falta ffprobe)."""
    if not os.path.isfile(ruta): raise RuntimeError(f"No existe el archivo: {ruta}")
    t = subprocess.run([ffmpeg(), "-hide_banner", "-nostdin", *ent(ruta)], capture_output=True, creationflags=OCULTA).stderr.decode("utf-8", "replace")
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t)
    if not m: raise RuntimeError(f"No puedo leer este archivo: {os.path.basename(ruta)}")
    d = dict(ruta=ruta, nombre=os.path.basename(ruta), dur=int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]),
             audio=bool(re.search(r"Stream #.*Audio:", t)), video=False, w=0, h=0, hdr=False)
    for l in t.splitlines():
        if re.search(r"Stream #.*Video:", l) and "attached pic" not in l:
            s = re.search(r"[ ,](\d{2,5})x(\d{2,5})", l)
            if s:
                d.update(video=True, w=int(s[1]), h=int(s[2]), hdr=bool(re.search("arib-std-b67|smpte2084", l)))
                break
    r = re.search(r"rotation of (-?[\d.]+)", t)
    if r and abs(round(float(r[1]))) % 180 == 90: d["w"], d["h"] = d["h"], d["w"]
    return d


@functools.lru_cache(None)
def codificador():
    """El primer codificador por hardware que funcione de verdad en este PC; si no, libx264."""
    for c in ("h264_videotoolbox",) if sys.platform == "darwin" else ("h264_nvenc", "h264_amf", "h264_qsv"):
        try:
            correr(["-f", "lavfi", "-i", "color=black:s=640x360:d=0.2", "-pix_fmt", "yuv420p", *_ajustes(c, 20), "-f", "null", "-"])
            return c
        except RuntimeError: pass
    return "libx264"


def calidad(q, maxima=False): return ["-c:v", "libx264", "-preset", "medium", "-crf", str(q)] if maxima else _ajustes(codificador(), q)


def _ajustes(c, q):
    if c == "h264_videotoolbox": return ["-c:v", c, "-q:v", str(round(100 - q * 1.7))]
    if c == "h264_nvenc": return ["-c:v", c, "-preset", "p5", "-rc", "vbr", "-cq", str(q), "-b:v", "0"]
    if c == "h264_amf": return ["-c:v", c, "-quality", "quality", "-rc", "cqp", "-qp_i", str(q), "-qp_p", str(q)]
    if c == "h264_qsv": return ["-c:v", c, "-global_quality", str(q)]
    return ["-c:v", c, "-preset", "veryfast", "-crf", str(q)]


HDR = "zscale=t=linear:npl=100,format=gbrpf32le,tonemap=hable:desat=0,zscale=p=bt709:t=bt709:m=bt709:r=tv,"


def ligera(med, salida, progreso):
    """Copia pequeña con muchos fotogramas clave: el editor salta al instante."""
    vf = (HDR if med["hdr"] else "") + "fps=30,scale=w='if(gt(iw,ih),-2,540)':h='if(gt(iw,ih),540,-2)',format=yuv420p"
    correr([*ent(med["ruta"]), "-map_metadata", "-1", "-map", "0:v:0", "-map", "0:a:0?", "-vf", vf, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "27",
            "-g", "10", "-c:a", "aac", "-b:a", "128k", "-ac", "2", "-movflags", "+faststart", salida], progreso, med["dur"])


def audio(med, salida):
    if not med["audio"]:
        n = int(med["dur"] * SR)
        w = wave.open(salida, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        while n > 0: k = min(n, SR * 60); w.writeframes(bytes(k * 4)); n -= k
        w.close(); return
    correr([*ent(med["ruta"]), "-map_metadata", "-1", "-map", "0:a:0", "-af", "aresample=async=1:first_pts=0", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", "-rf64", "auto", salida])


def leer(ruta):
    """WAV 48 kHz estéreo como int16 [n,2] sin cargarlo entero en memoria."""
    with open(ruta, "rb") as f:
        f.seek(12)
        while True:
            c = f.read(8)
            if len(c) < 8: return np.zeros((0, 2), np.int16)
            n = int.from_bytes(c[4:], "little")
            if c[:4] == b"data": ini = f.tell(); break
            f.seek(n + n % 2, 1)
    k = (os.path.getsize(ruta) - ini) // 4
    return np.memmap(ruta, np.int16, "r", offset=ini, shape=(k, 2)) if k else np.zeros((0, 2), np.int16)


def energia(x, paso=.01):
    """Volumen en dB cada 10 ms."""
    k = int(SR * paso); n = len(x) // k; r = np.empty(n, np.float32)
    for i in range(0, n, 6000):
        b = np.asarray(x[i * k:min(n, i + 6000) * k], np.float32).mean(1).reshape(-1, k) / 32768
        r[i:i + len(b)] = np.sqrt((b * b).mean(1))
    return 20 * np.log10(r + 1e-6)


def fotos_gris(ruta, t, n=2, sep=1.2):
    """n miniaturas grises de 64x36 para medir luz y movimiento."""
    r = subprocess.run([ffmpeg(), "-v", "error", "-nostdin", "-ss", f"{t:.2f}", "-t", str(n * sep + .5), *ent(ruta), "-an", "-vf", f"fps=1/{sep},scale=64:36,format=gray",
                        "-frames:v", str(n), "-f", "rawvideo", "-"], capture_output=True, creationflags=OCULTA).stdout
    return np.frombuffer(r[:len(r) // 2304 * 2304], np.uint8).reshape(-1, 36, 64).astype(np.float32)
