![TitanCut, by TitanKatya19](marca/portada.png)

# TitanCut

**Español** · [English](README.en.md)

**Programa de escritorio gratis para Windows (Mac, en pruebas) que hace la parte aburrida de editar.** Sirve para shorts y para vídeos horizontales. Le das tus grabaciones y te devuelve el vídeo cortado, con subtítulos, zooms, música y efectos. Después lo rematas tú en una línea de tiempo normal.

Todo se procesa en tu PC: no se sube ningún vídeo, no hay cuentas y no hay cuotas.

![El editor](docs/editor.jpg)

![La pantalla de inicio](docs/inicio.jpg)

## Qué hace

- **Corta los silencios** y se queda con la última toma cuando repites una frase.
- **Subtítulos palabra a palabra**, con las palabras clave en una caja de color. Tres estilos.
- **Editas leyendo:** borra una palabra del texto y desaparece del vídeo.
- **Voz en off:** le das tu voz y tus gameplays, y elige los planos con más luz y movimiento.
- **15 animaciones 3D** hechas con Blender: titulares, chat que se escribe, teclas, sellos, listas, carnet que se rompe, suscríbete... Eliges una y cambias el texto.
- **Zooms, efectos de sonido, música** que baja cuando hablas y mejora de voz.
- **Short y horizontal del mismo montaje:** con un botón sacas la otra versión, entera o solo un trozo.
- **Marca de agua** que puedes cambiar o quitar.
- **Cola de trabajo:** deja varios vídeos editándose por la noche.

## Ejemplos

| Subtítulos con palabra en caja | Rótulo 3D sobre el vídeo |
|---|---|
| ![Subtítulos](docs/ejemplo_subtitulos.jpg) | ![Rótulo 3D](docs/ejemplo_rotulo.jpg) |

### Animaciones 3D

![Las animaciones 3D de TitanCut](docs/animaciones.jpg)

Las eliges en esta ventana: escena, texto y color.

![La ventana Animación 3D](docs/ventana_animacion.jpg)

Todas salen de un vídeo de mi canal, montado con Claude y Blender, y ahora están en un botón. Funcionan en horizontal y en vertical, con tu texto y tu color. Cada una tarda alrededor de un minuto en un PC con tarjeta gráfica, y puedes seguir editando mientras tanto.

![El vídeo del que salen](docs/claude_blender.jpg)

## Instalar

### Windows

1. Descarga **`TitanCut-Instalador.exe`** desde [Releases](../../releases/latest).
2. Ábrelo y sigue los pasos. No pide permisos de administrador.
3. Abre TitanCut desde el menú Inicio.

Windows puede avisar de que «protegió su PC», porque el instalador no lleva una firma de pago. Si lo has bajado de esta página, pulsa **Más información → Ejecutar de todas formas**.

### Mac

> **En pruebas.** Si en Releases aún no aparece `TitanCut-Mac.dmg`, es que no ha pasado todas las pruebas.

1. Descarga **`TitanCut-Mac.dmg`** desde [Releases](../../releases/latest), ábrelo y arrastra TitanCut a **Aplicaciones**.
2. Ábrelo. La primera vez, macOS lo bloqueará porque no lleva la firma de pago de Apple.
3. Ve a **Ajustes del Sistema → Privacidad y seguridad**, baja hasta el aviso de TitanCut y pulsa **Abrir igualmente**. Solo pasa una vez.

Los instaladores los fabrica GitHub a partir de este mismo código. Su huella está en `SHA256.txt` (la de Mac, en `SHA256-Mac.txt`), por si quieres comprobarla.

### Requisitos

| | Windows | Mac |
|---|---|---|
| Sistema | Windows 10 u 11 de 64 bits | macOS 14 Sonoma o posterior |
| Procesador | Cualquiera de 64 bits (Intel o AMD) | Apple Silicon (M1 o posterior). Los Mac con Intel no sirven |
| Memoria | 8 GB; mejor 16 GB | 8 GB; mejor 16 GB |
| Espacio | Unos 3 GB, más tus vídeos | Unos 3 GB, más tus vídeos |
| [Blender](https://www.blender.org/download/) | Solo para las animaciones 3D. Gratis | Igual |
| [Claude](https://claude.com/pricing) | Opcional, para que te ayude a editar | Igual |

Con tu primer vídeo descarga el modelo de voz (1,6 GB, una sola vez). A partir de ahí funciona sin internet.

Si tu gráfica es NVIDIA, AMD, Intel o Apple, la usa para exportar más rápido.

<details><summary>Usarlo desde el código, sin instalador</summary>

Instala Python 3.11, 3.12 o 3.13 (`winget install Python.Python.3.12`), descarga el código con **Code → Download ZIP** y haz doble clic en `TitanCut.bat`. La primera vez instala lo que falta.

En Mac instala Python desde [python.org](https://www.python.org/downloads/), abre Terminal en la carpeta y escribe `bash TitanCut.command`.
</details>

## Usarlo

1. Arrastra tus vídeos a la ventana, o pulsa **Nuevo proyecto** y elígelos. Después pulsa **Editar automáticamente**.
2. Repasa el texto. Lo tachado está fuera del vídeo: pulsa una palabra para quitarla, recuperarla, corregirla o darle color.
3. Ajusta en la línea de tiempo: arrastra los bordes de un clip, divídelo o cambia su zoom.
4. **Exportar.** El vídeo queda en `Vídeos/TitanCut/exportados` (en Mac, `Películas/TitanCut/exportados`).
5. **Animación 3D** añade una donde esté el cursor. Luego puedes arrastrarla en la línea de tiempo.
6. **Short / horizontal** crea la otra versión: por ejemplo, un short con los 60 segundos que empiezan en el cursor.

| Tecla | |
|---|---|
| Espacio | Reproducir |
| S | Dividir |
| Q / W | Cortar el inicio / el final |
| Supr | Borrar |
| Ctrl+Z / Ctrl+Y | Deshacer / rehacer (en Mac, ⌘Z / ⌘Y) |
| Flechas | Un fotograma (con Mayús, un segundo) |

## Usarlo con Claude

TitanCut funciona entero sin Claude. Si lo añades, él decide qué frases sobran, qué palabras destacar y dónde va una animación 3D. Solo lee el **texto**, nunca el vídeo, así que gasta muy poco.

### Opción A: copiar y pegar (vale cualquier cuenta de Claude)

1. En el editor, pulsa **Pulir con Claude → Copiar encargo**.
2. Pégalo en [claude.ai](https://claude.ai).
3. Copia su respuesta, pégala en TitanCut y pulsa **Aplicar cambios**.

### Opción B: que lo haga él solo (con la suscripción Pro)

La suscripción Pro ronda los 20 € al mes ([precio actual](https://claude.com/pricing)) e incluye Claude Code. Tiene límites de uso, pero no hay que pagar nada más aparte.

1. Instala la [app de Claude](https://claude.com/download) e inicia sesión.
2. Descarga el código de esta página con **Code → Download ZIP**, descomprímelo, abre `TitanCut.bat` (en Mac, `TitanCut.command`) una vez para que se instale y ciérralo.
3. En la app de Claude, entra en **Code** y elige esa carpeta. Claude lee solo el archivo `CLAUDE.md` y ya sabe manejarlo.
4. Pídeselo con tus palabras. Por ejemplo:

> Edita `D:\grabaciones\directo.mp4` en vertical y con ritmo apurado. Quita lo que sobre y pon la animación de «Prohibido» cuando cuente el error.

> Tengo mis voces en `D:\voz` y los gameplays en `D:\clips`. Hazme el vídeo para YouTube y dime dónde lo dejas.

5. Abre TitanCut igual que antes para darle el toque final.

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

## Herramientas y fuentes

TitanCut está escrito en Python y JavaScript, programado con ayuda de [Claude Code](https://claude.com/product/claude-code). Se apoya en estos proyectos:

| Herramienta | Para qué | Documentación |
|---|---|---|
| FFmpeg | Cortar, mezclar y exportar | [ffmpeg.org/documentation](https://ffmpeg.org/documentation.html) |
| Whisper y faster-whisper | Pasar la voz a texto | [Artículo de Whisper](https://arxiv.org/abs/2212.04356) · [faster-whisper](https://github.com/SYSTRAN/faster-whisper) |
| Blender | Animaciones 3D | [docs.blender.org](https://docs.blender.org/api/current/) |
| pywebview | La ventana del programa | [pywebview.flowrl.com](https://pywebview.flowrl.com) |
| NumPy y Pillow | Audio, análisis de planos y subtítulos | [numpy.org](https://numpy.org/doc/) · [pillow](https://pillow.readthedocs.io) |
| PyInstaller e Inno Setup | Crear los instaladores | [pyinstaller.org](https://pyinstaller.org) · [jrsoftware.org](https://jrsoftware.org/isinfo.php) |

Las licencias de cada pieza están en [LICENCIAS.md](LICENCIAS.md).

## Apoyar

TitanCut es gratis. Si te sirve y quieres ayudar a mejorarlo, escríbeme por privado:
[Instagram](https://instagram.com/katyaaath) · [TikTok](https://www.tiktok.com/@TitanKatya19) · [Twitch](https://www.twitch.tv/TitanKatya19) · [Kick](https://kick.com/TitanKatya19)

¿Has encontrado un fallo? Cuéntalo en la pestaña **Issues** con lo que estabas haciendo.

## Licencia

El código tiene licencia [MIT](LICENSE). El instalador incluye [programas de otros](LICENCIAS.md) con la suya. El nombre, el logo y las imágenes de esta página pertenecen a TitanKatya19: si publicas tu propia versión, cámbiales el nombre y el logo.
