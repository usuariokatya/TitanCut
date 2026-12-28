"""python -m unittest discover pruebas"""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from motor import corte, exportar, proyectos, subs


def habla(txt, t=.5, m=0, d=.25):
    r = []
    for w in txt.split():
        if w == "_": t += 1.2; continue
        r.append(dict(m=m, w=w, s=round(t, 3), e=round(t + d, 3))); t += d + .05
    return r


def voz(P, dur):
    e = np.full(int(dur * 100), -70., np.float32)
    for p in P: e[int(p["s"] * 100):int(p["e"] * 100)] = -20
    return [e]


def dicho(P, C): return " ".join(w["w"] for w in subs.tiempo(C, P))


class Corte(unittest.TestCase):
    def test_quita_silencios(self):
        P = habla("hola a todos _ esto es una prueba"); C = corte.cortar(P, voz(P, 9), [9])
        self.assertEqual(len(C), 2); self.assertEqual(dicho(P, C), "hola a todos esto es una prueba"); self.assertLess(corte.duracion(C), 3)

    def test_se_queda_la_ultima_toma(self):
        P = habla("hoy vamos a ver los _ hoy vamos a ver los comandos _ y ya esta todo"); self.assertEqual(dicho(P, corte.cortar(P, voz(P, 9), [9])), "hoy vamos a ver los comandos y ya esta todo")

    def test_no_borra_enfasis_corto(self):
        P = habla("nunca nunca _ nunca nunca _ hagas eso jamas"); self.assertEqual(len(subs.tiempo(corte.cortar(P, voz(P, 9), [9]), P)), len(P))

    def test_muletillas_y_sin_voz(self):
        P = habla("bueno eh vamos alla"); C = corte.cortar(P, voz(P, 5) + [np.full(300, -70.)], [5, 3]); self.assertEqual(dicho(P, C), "bueno vamos alla"); self.assertEqual(C[-1], dict(m=1, s=0, e=3))

    def test_los_fotogramas_no_se_desvian(self):
        C = [dict(m=0, s=i, e=i + .3517) for i in range(500)]; self.assertAlmostEqual(sum(n for _, n in exportar.trozos(C, 30)) / 30, 500 * .3517, delta=.02)

    def test_respirar_no_pierde_nada(self):
        P = habla("uno dos tres cuatro cinco seis siete ocho nueve diez. " * 4, d=.3); C = [dict(m=0, s=0, e=16)]; R = corte.respirar(C, P)
        self.assertGreater(len(R), 1); self.assertAlmostEqual(corte.duracion(R), 16); self.assertEqual(dicho(P, R), dicho(P, C))

    def test_sustituir_jerga(self):
        P = habla("usa el barra mi, y el ¿barra du? en fifin."); R = corte.sustituir(P, {"barra mi": "/me", "barra du": "/do", "Fifín": "FiveM"})
        self.assertEqual(" ".join(p["w"] for p in R), "usa el /me, y el ¿/do? en FiveM."); self.assertEqual((R[2]["s"], R[2]["e"]), (P[2]["s"], P[3]["e"])); self.assertEqual(corte.sustituir(P, {}), P)

    def test_plan_de_claude(self):
        P = habla("primera frase aqui _ segunda frase mala _ tercera frase buena"); C = corte.cortar(P, voz(P, 9), [9], tomas=False)
        p = dict(palabras=P, medios=[dict(dur=9)], edicion=dict(clips=C)); proyectos.aplicar(p, dict(quitar=[1], destacar={"tercera": "verde"}, corregir={"aqui": "aquí"}))
        self.assertEqual(dicho(P, p["edicion"]["clips"]), "primera frase aquí tercera frase buena"); self.assertIn("1x segunda", proyectos.guion(p)); self.assertEqual(P[6]["k"], "verde")
        proyectos.aplicar(p, dict(poner=[1])); self.assertEqual(dicho(P, p["edicion"]["clips"]), "primera frase aquí segunda frase mala tercera frase buena")
        with self.assertRaises(RuntimeError): proyectos.aplicar(p, dict(quitar=[0, 1, 2]))

    def test_grupos_no_se_pisan(self):
        P = habla("uno dos tres cuatro cinco seis, siete ocho"); G = subs.grupos(subs.tiempo([dict(m=0, s=0, e=9)], P), "titan")
        for a, b in zip(G, G[1:]): self.assertLessEqual(a["b"], b["a"] + 1e-6)
        self.assertEqual(sum(len(g["p"]) for g in G), 8)


if __name__ == "__main__": unittest.main()
