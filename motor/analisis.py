"""Transcripción local (Whisper) y elección de planos de fondo. Nada sale del PC."""
import random
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from . import corte, medios

_modelo = {}


def modelo(nombre):
    if nombre not in _modelo:
        from faster_whisper import WhisperModel
        import ctranslate2
        gpu = ctranslate2.get_cuda_device_count() > 0
        if gpu:
            try: _modelo[nombre] = WhisperModel(nombre, device="cuda", compute_type="float16"); return _modelo[nombre]
            except Exception: pass
        _modelo[nombre] = WhisperModel(nombre, device="cpu", compute_type="int8")
    return _modelo[nombre]


def transcribir(wav, m, nombre="turbo", idioma=None, vocabulario="", progreso=lambda p: None):
    x = medios.leer(wav); n = len(x) // 3
    if n < 1600: return []
    a = np.asarray(x[:n * 3], np.float32).mean(1).reshape(-1, 3).mean(1) / 32768     # 48 k → 16 k
    if np.abs(a).max() < .003: return []
    segs, info = modelo(nombre).transcribe(a, language=idioma or None, word_timestamps=True, vad_filter=True,
                                            condition_on_previous_text=False, beam_size=5, hotwords=vocabulario or None)
    r = []
    for s in segs:
        nueva = True
        for w in s.words or []:
            t = w.word.strip()
            if t: r.append(dict(m=m, w=t, s=round(float(w.start), 3), e=round(max(float(w.end), float(w.start) + .05), 3)) | (dict(n=1) if nueva else {})); nueva = False      # n: empieza frase
        progreso(min(1, s.end / max(info.duration, .1)))
    return r


def elegir_plano(fondos, d, usados, rnd):
    """Prueba varios momentos y se queda con el que tenga luz y movimiento."""
    mejor = None
    pesos = [max(1, f["dur"]) ** .5 / (1 + sum(u["f"] == i for u in usados)) for i, f in enumerate(fondos)]
    for _ in range(5):
        i = rnd.choices(range(len(fondos)), pesos)[0]; f = fondos[i]; lib = max(0, f["dur"] - d - .5)
        t = round(rnd.uniform(lib * .04, lib * .97), 2)
        if any(u["f"] == i and abs(u["s"] - t) < d + 3 for u in usados): continue
        g = medios.fotos_gris(f["ruta"], t)
        if not len(g): continue
        luz = g.mean(); mov = np.abs(g[-1] - g[0]).mean() if len(g) > 1 else 0
        nota = min(mov, 28) + min(g.std(), 45) * .5 - max(0, 45 - luz) - max(0, luz - 200)
        if mejor is None or nota > mejor[0]: mejor = (nota, dict(f=i, s=t, d=d))
    return mejor[1] if mejor else dict(f=0, s=0, d=d)


def planos(fondos, duraciones, progreso=lambda p: None, semilla=None):
    """Por tandas: cada tanda en paralelo, pero sabiendo lo que ya se ha usado."""
    r = []; base = random.Random(semilla)
    with ThreadPoolExecutor(4) as ex:
        for i in range(0, len(duraciones), 4):
            ya = list(r)
            r += ex.map(lambda q: elegir_plano(fondos, q[0], ya, random.Random(q[1])), [(d, base.random()) for d in duraciones[i:i + 4]])
            progreso(len(r) / len(duraciones))
    return r
