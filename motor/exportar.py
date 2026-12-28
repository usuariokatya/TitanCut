"""Montaje final: trozos exactos al fotograma + mezcla de audio + subtítulos, rótulos y marca de agua."""
import os, shutil, subprocess, wave
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
from . import medios, sonidos, subs

FORMATO = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def trozos(clips, fps):
    """[(clip, fotogramas)] redondeando sobre el total para que voz e imagen no se separen nunca."""
    r = []; t = 0; a = 0
    for c in clips:
        t += c["e"] - c["s"]; b = round(t * fps)
        if b > a: r.append((c, b - a)); a = b
    return r


def filtro(med, W, H, fps, n, zoom, relleno):
    v = medios.HDR if med["hdr"] else ""
    v += f"fps={fps},"
    if relleno == "borroso" and abs(med["w"] / med["h"] - W / H) > .02:
        v += (f"split[a][b];[a]scale={W // 8}:{H // 8}:force_original_aspect_ratio=increase,crop={W // 8}:{H // 8},gblur=9,eq=brightness=-0.12,scale={W}:{H}[f];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2[d];[f][d]overlay=(W-w)/2:(H-h)/2")
    else: v += f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H}"
    if zoom == "cerca": v += f",crop=trunc(iw/1.12/2)*2:trunc(ih/1.12/2)*2,scale={W}:{H}:flags=bicubic"
    elif zoom == "lento":
        k = f"(0.05*min(1\\,on/{max(1, n)}))"      # perspective mueve por debajo del píxel: sin temblores
        v += f",perspective=x0=W*{k}:y0=H*{k}:x1=W-W*{k}:y1=H*{k}:x2=W*{k}:y2=H-H*{k}:x3=W-W*{k}:y3=H-H*{k}:eval=frame:interpolation=linear"
    return v + f",tpad=stop=-1:stop_mode=clone,setsar=1,format=yuv420p"


def trozo(med, s, n, W, H, fps, zoom, relleno, salida, q):
    medios.correr(["-ss", f"{max(0, s):.4f}", "-t", f"{n / fps + .5:.4f}", *medios.ent(med["ruta"]), "-map_metadata", "-1", "-an", "-sn", "-dn", "-vf", filtro(med, W, H, fps, n, zoom, relleno),
                   "-frames:v", str(n), "-r", str(fps), "-video_track_timescale", "90000", *q, salida])


def voz(wavs, T, fps, salida):
    X = {m: medios.leer(p) for m, p in wavs.items()}; w = wave.open(salida, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(medios.SR); a = 0
    for j, (c, n) in enumerate(T):
        une = lambda x, y: x["m"] == y["m"] and abs(x["e"] - y["s"]) < .002      # mismo audio que sigue: sin fundido
        k = round((a + n) / fps * medios.SR) - round(a / fps * medios.SR); a += n; i = sig if j and une(T[j - 1][0], c) else int(c["s"] * medios.SR); sig = i + k
        x = np.zeros((k, 2), np.float32); y = X[c["m"]][i:i + k]; x[:len(y)] = y
        f = min(240, k // 2); r = np.linspace(0, 1, f)[:, None]; 
        if not (j and une(T[j - 1][0], c)): x[:f] *= r      # 5 ms: sin chasquidos
        if not (j + 1 < len(T) and une(c, T[j + 1][0])): x[k - f:] *= r[::-1]
        w.writeframes(x.astype(np.int16).tobytes())
    w.close(); return a / fps


def mezcla(d, dur, fx, musica, vol, mejorar, salida):
    n = int(dur * medios.SR) + 1; x = np.zeros(n, np.float32)
    for nom, t, v in fx:
        e = sonidos.efecto(nom); i = int(t * medios.SR)
        if i < n: k = min(len(e), n - i); x[i:i + k] += e[:k] * v
    w = wave.open(d + "/fx.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(medios.SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    a = ["-i", d + "/voz.wav", "-i", d + "/fx.wav"]
    fc = "[0:a]" + ("highpass=f=80,afftdn=nr=8:nf=-50,acompressor=threshold=-30dB:ratio=3:attack=8:release=120:makeup=4," if mejorar else "") + "loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000,asplit[v][s];[1:a]aformat=channel_layouts=stereo[f];"
    if musica:
        a += ["-stream_loop", "-1", *medios.ent(musica)]
        fc += (f"[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur},loudnorm=I=-15:TP=-1.5,aresample=48000,volume={vol},afade=t=in:d=0.8,afade=t=out:st={max(0, dur - 2)}:d=2[m];"
               "[m][s]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=450[mm];[v][f][mm]amix=inputs=3:normalize=0:duration=first")
    else: fc += "[s]anullsink;[v][f]amix=inputs=2:normalize=0:duration=first"
    medios.correr(a + ["-filter_complex", fc + f",alimiter=limit=0.89:level=0,atrim=0:{dur}[o]", "-map", "[o]", "-ar", "48000", salida])


def exportar(p, carpeta, salida, maxima=False, progreso=lambda f, x: None):
    E = p["edicion"]; W, H = FORMATO[p["formato"]]; fps = E.get("fps", 30); T = trozos(E["clips"], fps)
    if not T: raise RuntimeError("No queda ningún clip en la línea de tiempo.")
    d = os.path.join(carpeta, "montaje").replace("\\", "/"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    q = medios.calidad(17, maxima); total = sum(n for _, n in T)
    if p["modo"] == "voz":
        trab = []; a = 0; t = 0; Pl = E["planos"]
        for i, s in enumerate(Pl):
            t += s["d"]; b = total if i == len(Pl) - 1 else min(total, round(t * fps))
            if b > a: trab.append((p["fondos"][s["f"]], s["s"], b - a, s.get("z", "lento"))); a = b
    else: trab = [(p["medios"][c["m"]], c["s"], n, c.get("z", "no")) for c, n in T]
    try:
        with ThreadPoolExecutor(3) as ex:
            F = [ex.submit(trozo, m, s, n, W, H, fps, z if E.get("zooms", True) else "no", E.get("relleno", "llenar"), f"{d}/{i:05d}.mp4", q) for i, (m, s, n, z) in enumerate(trab)]
            try:
                for k, f in enumerate(as_completed(F)): f.result(); progreso("Montando planos", (k + 1) / len(F) * .6)
            except BaseException:
                for f in F: f.cancel()
                raise
        with open(d + "/lista.txt", "w") as f: f.writelines(f"file '{i:05d}.mp4'\n" for i in range(len(trab)))
        progreso("Mezclando el audio", .62)
        dur = voz({m: os.path.join(carpeta, f"audio_{m}.wav") for m in range(len(p["medios"]))}, T, fps, d + "/voz.wav")
        ps = subs.Pintor(dict(w=W, h=H), E["clips"], p["palabras"], E["subs"]); R = [r for r in E.get("rotulos", []) if os.path.isfile(os.path.join(carpeta, r["archivo"])) and r["t"] < dur]
        fx = sonidos.lista(E["clips"], ps.G, R) if E.get("fx") else []
        mus = E.get("musica") or {}; ruta = mus.get("ruta") if mus.get("si") else None
        if ruta and not os.path.isfile(ruta): raise RuntimeError(f"No encuentro la música: {ruta}")
        mezcla(d, dur, fx, ruta, mus.get("vol", .12), E.get("mejorar", True), d + "/audio.wav")
        a = ["-f", "concat", "-safe", "0", "-i", d + "/lista.txt", "-i", d + "/audio.wav"]; fc = "[0:v]null[v0]"; v = "v0"; k = 2
        for r in R:
            a += ["-i", os.path.join(carpeta, r["archivo"])]
            fc += f";[{k}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,setpts=PTS-STARTPTS+{r['t']}/TB[r{k}];[{v}][r{k}]overlay=(W-w)/2:(H-h)/2:eof_action=pass[v{k}]"; v = f"v{k}"; k += 1
        ms = E["marca"]
        if ms.get("si"):
            img = ms.get("ruta") or os.path.join(AQUI, "marca", "marca_agua.png")
            x, y = dict(ai=("M", "M"), ad=("W-w-M", "M"), bi=("M", "H-h-M"), bd=("W-w-M", "H-h-M"))[ms.get("pos", "ad")]; M = str(round(min(W, H) * .03))
            a += medios.ent(img); fc += f";[{k}:v]format=rgba,scale={round(min(W, H) * ms.get('tam', .2))}:-1,colorchannelmixer=aa={ms.get('op', .75)}[w];[{v}][w]overlay={x.replace('M', M)}:{y.replace('M', M)}[v{k}]"; v = f"v{k}"; k += 1
        con = E["subs"].get("si") and ps.G
        if con:
            a += ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{ps.w}x{ps.h}", "-r", str(fps), "-i", "pipe:0"]
            fc += f";[{v}][{k}:v]overlay=0:{ps.y}[v{k}]"; v = f"v{k}"
        tmp = salida + ".parcial.mp4"
        cmd = [medios.ffmpeg(), "-hide_banner", "-y", "-v", "error", *a, "-filter_complex", fc + f";[{v}]format=yuv420p[o]", "-map", "[o]", "-map", "1:a", "-map_metadata", "-1", "-map_chapters", "-1", *medios.calidad(17 if maxima else 20, maxima),
               "-frames:v", str(total), "-r", str(fps), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp]
        with open(d + "/error.txt", "wb") as err:
            pr = subprocess.Popen(cmd, stdin=subprocess.PIPE if con else subprocess.DEVNULL, stderr=err, creationflags=medios.OCULTA)
            if con:
                try:
                    for i in range(total):
                        pr.stdin.write(ps.tira(i / fps))
                        if i % 30 == 0: progreso("Subtítulos y acabado", .66 + .33 * i / total)
                    pr.stdin.close()
                except OSError: pass
            else: progreso("Acabado final", .8)
            cod = pr.wait()
        if cod: raise RuntimeError("ffmpeg: " + open(d + "/error.txt", encoding="utf-8", errors="replace").read()[-600:])
        os.replace(tmp, salida); return dur
    finally:
        if os.path.exists(salida + ".parcial.mp4"): os.remove(salida + ".parcial.mp4")
        shutil.rmtree(d, ignore_errors=True)
