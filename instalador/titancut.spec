# pyinstaller instalador/titancut.spec  ->  dist/TitanCut/
import os, re, sys
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs
R = os.path.dirname(SPECPATH)
datos = [(R + "/web", "web"), (R + "/marca/*.png", "marca"), (R + "/marca/icono.ico", "marca"), (R + "/motor/titulo3d.py", "motor"), (R + "/motor/escenas3d.py", "motor"), (R + "/LICENSE", "."), (R + "/LICENCIAS.md", "."), (R + "/CLAUDE.md", ".")]
datos += collect_data_files("faster_whisper") + collect_data_files("imageio_ffmpeg", include_py_files=False)
a = Analysis([R + "/app.py"], pathex=[R], datas=datos, binaries=collect_dynamic_libs("ctranslate2"), hiddenimports=["faster_whisper", "ctranslate2"], excludes=["tkinter", "matplotlib", "torch", "tensorflow", "pytest"])
z = PYZ(a.pure)
MAC = sys.platform == "darwin"; ico = R + ("/marca/icono.png" if MAC else "/marca/icono.ico")
com = dict(exclude_binaries=True, icon=ico, upx=False)
v = EXE(z, a.scripts, name="TitanCut", console=False, **com)
c = EXE(z, a.scripts, name="TitanCut-cli", console=True, **com)
t = COLLECT(v, c, a.binaries, a.datas, name="TitanCut", upx=False)
if MAC:
    n = re.sub(r"^v", "", os.environ.get("VERSION", "")) or "0.0.0"
    BUNDLE(t, name="TitanCut.app", icon=ico, bundle_identifier="io.github.usuariokatya.titancut", version=n,
           info_plist=dict(CFBundleExecutable="TitanCut", LSBackgroundOnly=False, LSMinimumSystemVersion="14.0", NSHighResolutionCapable=True, CFBundleDevelopmentRegion="es", NSHumanReadableCopyright="TitanKatya19 · MIT",
                           NSAppTransportSecurity=dict(NSAllowsLocalNetworking=True)))
