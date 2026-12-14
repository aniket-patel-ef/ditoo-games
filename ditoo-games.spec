# Standalone app build: python -m PyInstaller ditoo-games.spec
# macOS gets "dist/Ditoo Games.app"; Windows and Linux get a single dist/ditoo-games executable.
import sys

a = Analysis(["ditoo_games.py"])
pyz = PYZ(a.pure)

if sys.platform == "darwin":
    exe = EXE(pyz, a.scripts, exclude_binaries=True, name="Ditoo Games", console=False)
    coll = COLLECT(exe, a.binaries, a.datas, name="Ditoo Games")
    app = BUNDLE(
        coll,
        name="Ditoo Games.app",
        bundle_identifier="io.github.aniket-patel-ef.ditoo-games",
        info_plist={
            # Without this macOS kills the app the moment it touches Bluetooth.
            "NSBluetoothAlwaysUsageDescription": "Ditoo Games draws the games on your Divoom Ditoo over Bluetooth.",
            "NSHighResolutionCapable": True,
        },
    )
else:
    # A console stays open so Windows can ask for the Ditoo's address.
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, name="ditoo-games", console=True)
