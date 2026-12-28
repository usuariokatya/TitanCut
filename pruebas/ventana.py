"""Abre la ventana de verdad con el primer proyecto y comprueba que el editor funciona. Uso: python pruebas/ventana.py [captura.png]   (TITANCUT_DATOS = carpeta con un proyecto listo)"""
import json, os, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app
from motor import proyectos as pr

R = {}
k = "Content-Security-Policy"; app.CABECERAS[k] = app.CABECERAS[k].replace("script-src 'self'", "script-src 'self' 'unsafe-eval'")      # solo en esta prueba: WebKit lo exige para mirar la página desde fuera


def mira():
    try:
        while not app.VENTANA: time.sleep(.2)
        v = app.VENTANA; v.events.loaded.wait(30); time.sleep(3)
        js = v.evaluate_js; i = [p["id"] for p in pr.lista() if p["estado"] == "listo"][0]
        R["proyectos"] = js("document.querySelectorAll('#lista .p').length"); js(f"abre({json.dumps(i)});0"); time.sleep(4); js("busca(.5);0"); time.sleep(1)
        R["video_listo"] = js("pV.v[pV.k].readyState"); R["palabras"] = js("document.querySelectorAll('#palabras span').length"); R["error"] = js("$('#aviso').textContent")
        js("reproduce(true);0"); time.sleep(2.5); R["avanza"] = round(js("t") or 0, 2); js("reproduce(false);0"); time.sleep(.5)
        if len(sys.argv) > 1: subprocess.run(["screencapture", "-x", sys.argv[1]], timeout=20)
        pr.vivo.clear()
    except Exception as e: R["fallo"] = repr(e)
    finally: app.VENTANA.destroy()


s = app.Servidor(("127.0.0.1", app.PUERTO), app.Web); threading.Thread(target=s.serve_forever, daemon=True).start(); threading.Thread(target=mira, daemon=True).start()
app.escritorio(f"http://127.0.0.1:{app.PUERTO}/entrar?k={app.LLAVE}"); print(json.dumps(R), flush=True)
os._exit(0 if R.get("video_listo", 0) >= 2 and R.get("avanza", 0) > 1.5 and not R.get("fallo") else 1)
