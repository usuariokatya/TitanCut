![TitanCut, by TitanKatya19](marca/portada.png)

# TitanCut: free automatic video editor for Windows (Mac in testing)

[Español](README.md) · **English**

**A free desktop app that does the boring part of video editing for you.** It removes silences, adds word-by-word captions, zooms, music and sound effects, and makes both YouTube videos (16:9) and vertical Shorts, Reels and TikToks (9:16). Then you finish it on a normal timeline.

Everything runs on your computer: no uploads, no accounts, no subscription.

> The app's buttons and menus are in Spanish for now. This guide shows the Spanish label next to each step. It can transcribe other languages too: see [Other languages](#other-languages).

![The editor](docs/editor.jpg)

![The home screen](docs/inicio.jpg)

## Features

- **Silence remover** that also keeps only the last take when you repeat a sentence.
- **Animated captions**, word by word, with key words in a coloured box. Three styles.
- **Text-based editing:** delete a word from the transcript and it disappears from the video.
- **Voice-over mode:** give it your voice and your gameplay clips, and it picks the brighter shots with more movement.
- **15 animated 3D scenes** made with Blender: headlines, a chat that types itself, keycaps, stamps, checklists, a breaking ID card, a subscribe button... Pick one and change the text.
- **Zooms, sound effects, voice clean-up, and music** that gets quieter when you talk.
- **Shorts and landscape from the same edit**, with one button.
- **Your own watermark**, or none.

| Captions | 3D title |
|---|---|
| ![Captions](docs/ejemplo_subtitulos.jpg) | ![3D title](docs/ejemplo_rotulo.jpg) |

![TitanCut's 3D animations](docs/animaciones.jpg)

You choose them in this window: scene, text and colour.

![The 3D animation window](docs/ventana_animacion.jpg)

Each animation takes about a minute on a computer with a graphics card, and you can keep editing meanwhile.

## Install

**Windows 10 or 11 (64-bit).** Download `TitanCut-Instalador.exe` from [Releases](../../releases/latest) and open it. Windows may say it "protected your PC", because the installer has no paid signature. If you downloaded it from this page, choose **More info → Run anyway**.

**Mac with Apple Silicon (M1 or later), macOS 14 or later.** In testing: if `TitanCut-Mac.dmg` is not in Releases yet, it has not passed every test. Download `TitanCut-Mac.dmg` from [Releases](../../releases/latest) and drag TitanCut to **Applications**. The first time, macOS will block it because it has no paid Apple signature. Go to **System Settings → Privacy & Security** and click **Open Anyway**. Intel Macs are not supported.

You need about 3 GB of free space and 8 GB of memory (16 GB is better). Your first video downloads the speech model (1.6 GB, only once). After that it works offline. [Blender](https://www.blender.org/download/) is only needed for 3D animations.

GitHub builds the installers from this code. Their checksums are in `SHA256.txt` (`SHA256-Mac.txt` for Mac).

## How to use it

1. Drop your videos on the window, or click **Nuevo proyecto** (new project) and choose them. Then click **Editar automáticamente** (edit automatically).
2. Check the text. Crossed-out words are not in the video. Click a word to remove, restore, correct or colour it.
3. Adjust the timeline: drag clip edges, split clips or change their zoom.
4. Click **Exportar** (export). The video is saved in `Videos/TitanCut/exportados` (`Movies/TitanCut/exportados` on Mac).
5. **Animación 3D** adds a 3D animation at the cursor.
6. **Short / horizontal** makes the other version, complete or only part of it.

Keys: Space plays, S splits, Q and W trim the start and end, Delete removes.

## Use it with Claude (optional)

TitanCut works without AI subscriptions. If you use [Claude](https://claude.com/pricing), it can decide which sentences to cut and which words to highlight. It only reads the **text**, never the video, so it uses very few tokens.

- **Any Claude account:** click **Pulir con Claude → Copiar encargo**, paste it into [claude.ai](https://claude.ai), then paste the answer back and click **Aplicar cambios**.
- **Claude Pro (around $20 a month, includes Claude Code):** download the code, open `TitanCut.bat` (`TitanCut.command` on Mac) once to install it, close it, and open the folder in Claude Code. Then ask in your own words: *"Edit this video as a vertical short and add a 3D animation when I explain the mistake."*

## Other languages

Create `config.json` in the TitanCut folder inside your Videos folder (Movies on Mac):

```json
{"idioma": "en", "sustituir": {"five m": "FiveM"}}
```

`idioma` is the language (`""` detects it). `sustituir` always replaces what it hears with what you want to read. So far it has mostly been tested with Spanish videos, so check the cuts in other languages.

## Privacy and security

Your videos, voice and text stay on your computer. The app only goes online to download the speech model. Exported videos do not keep hidden data from the originals, such as GPS location. [Automated security tests](pruebas/test_seguridad.py) run on every version, but no program is invulnerable: see [SECURITY.md](SECURITY.md).

## Support

TitanCut is free. If you want to help, message me on [Instagram](https://instagram.com/katyaaath), [TikTok](https://www.tiktok.com/@TitanKatya19), [Twitch](https://www.twitch.tv/TitanKatya19) or [Kick](https://kick.com/TitanKatya19). Found a bug? Open an **Issue**, in English or Spanish.

Code under the [MIT licence](LICENSE); the installers include [other people's software](LICENCIAS.md). The TitanCut name, logo and images belong to TitanKatya19.
