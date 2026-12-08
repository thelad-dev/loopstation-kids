# PyInstaller spec for the macOS build (a .app bundle, shipped in a .dmg).
#
#   python packaging/windows/make_icon.py build/loopstation.icns
#   pyinstaller --noconfirm packaging/macos/loopstation.spec
#
# Result: dist/Loopstation.app for the architecture of the Python that builds it, ad-hoc signed by
# PyInstaller (no Apple developer account, so not notarised). Entry script, icon drawing and the
# pinned versions are shared with the Windows build (packaging/windows). Rubber Band (pylibrb, GPL)
# is deliberately excluded, as on Windows.

import tomllib
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parents[1]  # noqa: F821 - SPECPATH is set by PyInstaller
ICON = ROOT / "build" / "loopstation.icns"
if not ICON.is_file():
    raise SystemExit(f"{ICON} is missing: run python packaging/windows/make_icon.py build/loopstation.icns first")
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
# PySide6 and numpy wheels need this; macos-app.yml checks every bundled binary against it.
MINIMUM_MACOS = "14.0"

a = Analysis(  # noqa: F821
    [str(ROOT / "packaging" / "windows" / "entry.py")],
    pathex=[str(ROOT)],
    datas=[(str(ROOT / "settings.toml"), ".")],
    hiddenimports=["loopstation.installed", "mido.backends.rtmidi", "rtmidi"],
    excludes=["tkinter", "pylibrb"],
    noarchive=False,
)
pyz = PYZ(a.pure)  # noqa: F821

exe = EXE(  # noqa: F821
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Loopstation",
    console=False,
    upx=False,
)

coll = COLLECT(  # noqa: F821
    exe,
    a.binaries,
    a.datas,
    name="Loopstation",
    upx=False,
)

app = BUNDLE(  # noqa: F821
    coll,
    name="Loopstation.app",
    icon=str(ICON),
    bundle_identifier="io.github.thelad-dev.loopstation-kids",
    version=VERSION,
    info_plist={
        "CFBundleDisplayName": "Loopstation",
        "CFBundleVersion": VERSION,
        "CFBundleDevelopmentRegion": "de",
        "LSMinimumSystemVersion": MINIMUM_MACOS,
        "NSHighResolutionCapable": True,
        # Without this text macOS ends the app instead of asking for the microphone.
        "NSMicrophoneUsageDescription":
            "Die Loopstation nimmt Geräusche mit dem Mikrofon auf. Die Aufnahmen bleiben auf diesem Mac.",
        "NSDocumentsFolderUsageDescription":
            "Die Loopstation legt Sets und Exporte im Ordner Dokumente ab.",
    },
)
