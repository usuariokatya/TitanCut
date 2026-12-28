![TitanCut, by TitanKatya19](marca/portada.png)

# TitanCut

**Editor de vídeo gratis para Windows que hace la parte aburrida por ti.** Le das tus grabaciones y te devuelve el vídeo cortado, con subtítulos, zooms, música y efectos. Después lo rematas tú en una línea de tiempo normal.

Todo se procesa en tu PC: no se sube ningún vídeo, no hay cuentas y no hay cuotas.

![El editor](docs/editor.jpg)

## Qué hace

- **Corta los silencios** y se queda con la última toma cuando repites una frase.
- **Subtítulos palabra a palabra**, con las palabras clave en una caja de color. Tres estilos.
- **Editas leyendo:** borra una palabra del texto y desaparece del vídeo.
- **Voz en off:** le das tu voz y tus gameplays, y elige los planos con más luz y movimiento.
- **Rótulos 3D** animados, hechos con Blender.
- **Zooms, efectos de sonido, música** que baja cuando hablas y mejora de voz.
- **YouTube 16:9 y vertical 9:16**, con marca de agua que puedes cambiar o quitar.
- **Cola de trabajo:** deja varios vídeos editándose por la noche.

## Ejemplos

| Subtítulos con palabra en caja | Rótulo 3D sobre el vídeo |
|---|---|
| ![Subtítulos](docs/ejemplo_subtitulos.jpg) | ![Rótulo 3D](docs/ejemplo_rotulo.jpg) |

**Hasta dónde puedes llegar con Claude y Blender.** Estos fotogramas son de un vídeo de mi canal montado con Claude escribiendo escenas a medida en Blender. TitanCut no hace esto con un botón: trae los rótulos y los subtítulos de ese estilo.

![Vídeo hecho con Claude y Blender](docs/claude_blender.jpg)

## Qué necesitas

| | Para qué | Precio |
|---|---|---|
| Windows 10 u 11 | | |
| [Python](https://www.python.org/downloads/) 3.11, 3.12 o 3.13 | Que funcione el programa | Gratis |
| Unos 3 GB libres | El programa y el modelo que transcribe | Gratis |
| [Blender](https://www.blender.org/download/) | Solo para los rótulos 3D | Gratis |
| [Claude](https://claude.com/pricing) | Solo si quieres que te ayude a editar | Opcional |

FFmpeg se instala solo. Si tienes tarjeta gráfica NVIDIA, AMD o Intel, la usa para exportar más rápido. Con NVIDIA, la transcripción también puede ir por la gráfica.

## Instalar

1. Instala Python. Lo más rápido es abrir PowerShell y pegar `winget install Python.Python.3.12`.
2. En esta página, pulsa **Code → Download ZIP** y descomprímelo donde quieras.
3. Doble clic en **`TitanCut.bat`**. La primera vez instala lo que falta.

Con tu primer vídeo descarga el modelo de voz (1,6 GB, una sola vez). A partir de ahí funciona sin internet.

## Usarlo

1. **Nuevo proyecto**, elige tus archivos y pulsa **Editar automáticamente**.
2. Repasa el texto. Lo tachado está fuera del vídeo: pulsa una palabra para quitarla, recuperarla, corregirla o darle color.
3. Ajusta en la línea de tiempo: arrastra los bordes de un clip, divídelo o cambia su zoom.
4. **Exportar.** El vídeo queda en `datos/exportados`.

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
2. Abre TitanCut una vez para que se instale, y ciérralo.
3. En la app, entra en **Code** y elige la carpeta de TitanCut. Claude lee solo el archivo `CLAUDE.md` y ya sabe manejarlo.
4. Pídeselo con tus palabras. Por ejemplo:

> Edita `D:\grabaciones\directo.mp4` en vertical y con ritmo apurado. Quita lo que sobre y pon un rótulo 3D rojo cuando cuente el error.

> Tengo mis voces en `D:\voz` y los gameplays en `D:\clips`. Hazme el vídeo para YouTube y dime dónde lo dejas.

5. Abre `TitanCut.bat` para darle el toque final.

## Preguntas

**¿Puedo quitar la marca de agua?** Sí. En *Marca de agua* la quitas o pones la tuya.

**¿Se tocan mis vídeos originales?** Nunca. TitanCut trabaja con copias en la carpeta `datos`, que puedes borrar cuando termines.

**La transcripción va lenta.** Crea `datos/config.json` con `{"modelo": "small"}`. Es más rápido y algo menos preciso. Ahí mismo puedes cambiar `"idioma": "es"`, o dejarlo en `""` para que lo detecte.

**No entiende mis palabras raras.** Añade en ese mismo archivo `"vocabulario": "FiveM, roleplay, mi apodo"` y las reconocerá mejor.

**¿Qué música puedo usar?** La que tengas permiso para usar. Si la metes en `datos/musica`, TitanCut elige una al azar.

## Apoyar

TitanCut es gratis. Si te sirve y quieres ayudar a mejorarlo, escríbeme por privado:
[Instagram](https://instagram.com/katyaaath) · [TikTok](https://www.tiktok.com/@TitanKatya19) · [Twitch](https://www.twitch.tv/TitanKatya19) · [Kick](https://kick.com/TitanKatya19)

¿Has encontrado un fallo? Cuéntalo en la pestaña **Issues** con lo que estabas haciendo.

## Licencia

El código tiene licencia [MIT](LICENSE). El nombre, el logo y las imágenes de esta página pertenecen a TitanKatya19: si publicas tu propia versión, cámbiales el nombre y el logo.
