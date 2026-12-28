![TitanCut, by TitanKatya19](marca/portada.png)

# TitanCut

**Programa de escritorio gratis para Windows que hace la parte aburrida de editar.** Sirve para shorts y para vídeos horizontales. Le das tus grabaciones y te devuelve el vídeo cortado, con subtítulos, zooms, música y efectos. Después lo rematas tú en una línea de tiempo normal.

Todo se procesa en tu PC: no se sube ningún vídeo, no hay cuentas y no hay cuotas.

![El editor](docs/editor.jpg)

## Qué hace

- **Corta los silencios** y se queda con la última toma cuando repites una frase.
- **Subtítulos palabra a palabra**, con las palabras clave en una caja de color. Tres estilos.
- **Editas leyendo:** borra una palabra del texto y desaparece del vídeo.
- **Voz en off:** le das tu voz y tus gameplays, y elige los planos con más luz y movimiento.
- **Rótulos 3D** animados, hechos con Blender.
- **Zooms, efectos de sonido, música** que baja cuando hablas y mejora de voz.
- **Short y horizontal del mismo montaje:** con un botón sacas la otra versión, entera o solo un trozo.
- **Marca de agua** que puedes cambiar o quitar.
- **Cola de trabajo:** deja varios vídeos editándose por la noche.

## Ejemplos

| Subtítulos con palabra en caja | Rótulo 3D sobre el vídeo |
|---|---|
| ![Subtítulos](docs/ejemplo_subtitulos.jpg) | ![Rótulo 3D](docs/ejemplo_rotulo.jpg) |

**Hasta dónde puedes llegar con Claude y Blender.** Estos fotogramas son de un vídeo de mi canal montado con Claude escribiendo escenas a medida en Blender. TitanCut no hace esto con un botón: trae los rótulos y los subtítulos de ese estilo.

![Vídeo hecho con Claude y Blender](docs/claude_blender.jpg)

## Instalar

1. Descarga **`TitanCut-Instalador.exe`** desde [Releases](../../releases/latest).
2. Ábrelo y sigue los pasos. No pide permisos de administrador.
3. Abre TitanCut desde el menú Inicio.

Windows puede avisar de que «protegió su PC», porque el instalador no lleva una firma de pago. Si lo has bajado de esta página, pulsa **Más información → Ejecutar de todas formas**. El instalador lo fabrica GitHub a partir de este mismo código, y junto a él está su huella SHA-256 para comprobarlo.

Con tu primer vídeo descarga el modelo de voz (1,6 GB, una sola vez). A partir de ahí funciona sin internet.

| | Para qué | Precio |
|---|---|---|
| Windows 10 u 11 y unos 3 GB libres | El programa y el modelo que transcribe | Gratis |
| [Blender](https://www.blender.org/download/) | Solo para los rótulos 3D | Gratis |
| [Claude](https://claude.com/pricing) | Solo si quieres que te ayude a editar | Opcional |

Si tienes tarjeta gráfica NVIDIA, AMD o Intel, la usa para exportar más rápido.

<details><summary>Usarlo desde el código, sin instalador</summary>

Instala Python 3.11, 3.12 o 3.13 (`winget install Python.Python.3.12`), descarga el código con **Code → Download ZIP** y haz doble clic en `TitanCut.bat`. La primera vez instala lo que falta.
</details>

## Usarlo

1. **Nuevo proyecto**, elige tus archivos y pulsa **Editar automáticamente**.
2. Repasa el texto. Lo tachado está fuera del vídeo: pulsa una palabra para quitarla, recuperarla, corregirla o darle color.
3. Ajusta en la línea de tiempo: arrastra los bordes de un clip, divídelo o cambia su zoom.
4. **Exportar.** El vídeo queda en `Vídeos/TitanCut/exportados`.
5. **Short / horizontal** crea la otra versión: por ejemplo, un short con los 60 segundos que empiezan en el cursor.

| Tecla | |
|---|---|
| Espacio | Reproducir |
| S | Dividir |
| Q / W | Cortar el inicio / el final |
| Supr | Borrar |
| Ctrl+Z / Ctrl+Y | Deshacer / rehacer |
| Flechas | Un fotograma (con Mayús, un segundo) |

## Usarlo con Claude

TitanCut funciona entero sin Claude. Si lo añades, él decide qué frases sobran, qué palabras destacar y dónde va un rótulo. Solo lee el **texto**, nunca el vídeo, así que gasta muy poco.

### Opción A: copiar y pegar (vale cualquier cuenta de Claude)

1. En el editor, pulsa **Pulir con Claude → Copiar encargo**.
2. Pégalo en [claude.ai](https://claude.ai).
3. Copia su respuesta, pégala en TitanCut y pulsa **Aplicar cambios**.

### Opción B: que lo haga él solo (con la suscripción Pro)

La suscripción Pro ronda los 20 € al mes ([precio actual](https://claude.com/pricing)) e incluye Claude Code. Tiene límites de uso, pero no hay que pagar nada más aparte.

1. Instala la [app de Claude](https://claude.com/download) e inicia sesión.
2. Descarga el código de esta página con **Code → Download ZIP**, descomprímelo, abre `TitanCut.bat` una vez para que se instale y ciérralo.
3. En la app de Claude, entra en **Code** y elige esa carpeta. Claude lee solo el archivo `CLAUDE.md` y ya sabe manejarlo.
4. Pídeselo con tus palabras. Por ejemplo:

> Edita `D:\grabaciones\directo.mp4` en vertical y con ritmo apurado. Quita lo que sobre y pon un rótulo 3D rojo cuando cuente el error.

> Tengo mis voces en `D:\voz` y los gameplays en `D:\clips`. Hazme el vídeo para YouTube y dime dónde lo dejas.

5. Abre `TitanCut.bat` para darle el toque final.

## Voz clonada: no grabar la voz

Si no quieres grabarte cada vez, puedes clonar tu voz con [VoiceStudio](https://github.com/debpalash/VoiceStudio), un programa aparte, gratuito y que también funciona en tu PC.

1. Graba una muestra limpia de tu voz, de 5 a 15 segundos, sin música ni eco.
2. En VoiceStudio crea una voz con esa muestra.
3. Pídele a Claude el guion **escrito para ser hablado**, frase a frase. Suena más humana con frases cortas, comas donde respirarías y las palabras inglesas escritas como suenan (*metagaming* → *metagueimin*).
4. Genera un audio por bloque y escúchalos. Repite los que suenen raros.
5. En TitanCut, elige **Voz en off** y añade esos audios con tus vídeos de fondo.

> Clona solo **tu voz**, o una de la que tengas permiso. Revisa también la licencia del modelo: el que usa por defecto, OmniVoice, es **solo para uso no comercial**. Si ganas dinero con tu canal, elige otro modelo que lo permita. YouTube y TikTok pueden pedirte que indiques que la voz es sintética.

## Miniaturas

TitanCut no hace miniaturas. Puedes pedírselas a ChatGPT, que genera imágenes. Cuanto más concreto seas, mejor:

```text
Crea una miniatura de YouTube horizontal 16:9 (1280x720), estilo [ESTILO: gaming 3D, realista, cómic...], muy llamativa y legible en móvil.

Usa el personaje de la imagen adjunta: mantén su pelo, ropa y aspecto. Ponlo en el centro, de cintura para arriba, con cara de [EXPRESIÓN] y [GESTO DE LAS MANOS].

A la izquierda, [OBJETO 1] gigante de color [COLOR 1] con el texto "[TEXTO 1]". A la derecha, [OBJETO 2] gigante de color [COLOR 2] con el texto "[TEXTO 2]".

Arriba, en letras enormes, blancas, gruesas y con borde negro: "[TÍTULO DE 2 A 4 PALABRAS]"
Abajo, un sello [COLOR DEL SELLO] algo inclinado: "[FRASE CORTA]"

Fondo: [LUGAR Y MOMENTO DEL DÍA], desenfocado, con luces [COLOR DE LAS LUCES]. Mucho contraste y borde de luz alrededor del personaje.

No añadas más texto, logos ni marcas de agua. Deja libre la esquina inferior derecha, porque YouTube pone ahí la duración. Escribe los textos exactamente como te los doy.
```

Cambia todo lo que va entre corchetes y adjunta la imagen de tu personaje, o una foto tuya.

<details><summary>Ejemplo ya relleno: un vídeo sobre /me y /do en FiveM</summary>

```text
Crea una miniatura de YouTube horizontal 16:9 (1280x720), estilo gaming 3D, muy llamativa y legible en móvil.

Usa el personaje de la imagen adjunta: mantén su pelo, ropa y aspecto. Ponlo en el centro, de cintura para arriba, con cara de confusión y las manos abiertas, como dudando entre dos opciones.

A la izquierda, una tecla 3D gigante amarilla con el texto "/ME". A la derecha, una tecla 3D gigante morada con el texto "/DO".

Arriba, en letras enormes, blancas, gruesas y con borde negro: "¿/ME O /DO?"
Abajo, un sello rojo algo inclinado: "NO SEAS NOVATO"

Fondo: calle de ciudad estilo GTA de noche, desenfocada, con luces moradas. Mucho contraste y borde de luz alrededor del personaje.

No añadas más texto, logos ni marcas de agua. Deja libre la esquina inferior derecha, porque YouTube pone ahí la duración. Escribe los textos exactamente como te los doy.
```
</details>

Mírala en pequeño antes de subirla: si el texto no se lee en el móvil, quita palabras.

## Seguridad y privacidad

- Tus vídeos, tu voz y tus textos no salen de tu PC. TitanCut solo se conecta a internet para bajar el modelo de voz, la primera vez.
- El programa solo atiende a su propia ventana: ni otras páginas web ni otros equipos de tu red pueden usarlo.
- Lo que exportas sale sin los datos ocultos del original, como la ubicación GPS del móvil.
- Un archivo trampa disfrazado de vídeo no puede leer otros archivos tuyos.

Todo eso se comprueba con [pruebas automáticas](pruebas/test_seguridad.py) en cada versión. Ningún programa es invulnerable: si encuentras un fallo, mira [SECURITY.md](SECURITY.md).

## Preguntas

**¿Puedo quitar la marca de agua?** Sí. En *Marca de agua* la quitas o pones la tuya.

**¿Se tocan mis vídeos originales?** Nunca. TitanCut trabaja con copias en `Vídeos/TitanCut`, que puedes borrar cuando termines.

**La transcripción va lenta.** Crea `Vídeos/TitanCut/config.json` con `{"modelo": "small"}`. Es más rápido y algo menos preciso. Ahí mismo puedes cambiar `"idioma": "es"`, o dejarlo en `""` para que lo detecte.

**Escribe mal mis palabras raras.** Dile en ese mismo archivo qué oye y cómo se escribe, y lo cambiará siempre: `"sustituir": {"barra mi": "/me", "faivem": "FiveM"}`.

**¿Qué música puedo usar?** La que tengas permiso para usar. Si la metes en `Vídeos/TitanCut/musica`, TitanCut elige una al azar.

## Apoyar

TitanCut es gratis. Si te sirve y quieres ayudar a mejorarlo, escríbeme por privado:
[Instagram](https://instagram.com/katyaaath) · [TikTok](https://www.tiktok.com/@TitanKatya19) · [Twitch](https://www.twitch.tv/TitanKatya19) · [Kick](https://kick.com/TitanKatya19)

¿Has encontrado un fallo? Cuéntalo en la pestaña **Issues** con lo que estabas haciendo.

## Licencia

El código tiene licencia [MIT](LICENSE). El instalador incluye [programas de otros](LICENCIAS.md) con la suya. El nombre, el logo y las imágenes de esta página pertenecen a TitanKatya19: si publicas tu propia versión, cámbiales el nombre y el logo.
