# Ditoo Games

Snake and a falling-blocks puzzle for the 16×16 pixel display of a Divoom Ditoo / Ditoo Plus, played from your computer over Bluetooth. A small window on the computer mirrors the display and takes your keyboard input.

Not affiliated with Divoom.

## Platform support

| OS | Status | Bluetooth via |
|---|---|---|
| macOS | Tested with a Ditoo Plus (app: Apple Silicon only) | IOBluetooth (PyObjC) |
| Linux | Should work, untested | Python's built-in RFCOMM sockets (BlueZ) |
| Windows | Should work, untested | Python's built-in RFCOMM sockets |

## Download

Pair the Ditoo with your computer over Bluetooth first, and close the Divoom app on your phone. Then get the file for your computer from the [latest release](https://github.com/aniket-patel-ef/ditoo-games/releases/latest):

- **macOS** (`ditoo-games-macos-apple-silicon.zip`): unzip and move **Ditoo Games** to Applications. The app isn't notarized by Apple, so the first time you open it macOS says it can't verify it. Click Done, then go to System Settings → Privacy & Security, scroll down and click **Open Anyway**. Allow Bluetooth when asked.
- **Windows** (`ditoo-games-windows.zip`): unzip and run `ditoo-games.exe`. If SmartScreen says "Windows protected your PC", click More info → Run anyway. The first time, type the Ditoo's Bluetooth address in the black console window ([how to find it](#troubleshooting)); it's remembered for next time.
- **Linux** (`ditoo-games-linux-x64.tar.gz`, needs Ubuntu 22.04 or a similarly recent distro): `tar -xzf ditoo-games-linux-x64.tar.gz && ./ditoo-games`.

The app opens on a game menu shown on the Ditoo: click its window, press ← → to choose, Enter to play. Esc in a game goes back to the menu; Esc in the menu quits. If the Ditoo isn't found, the window title says "Ditoo not connected" and the games still play in the window.

## Run from source

You need Python 3.10+.

```bash
git clone https://github.com/aniket-patel-ef/ditoo-games.git
cd ditoo-games
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

On Windows use `py -m venv .venv` and `.venv\Scripts\pip install -r requirements.txt`, and replace `.venv/bin/python` with `.venv\Scripts\python` below.

**macOS:** the terminal app you run the games from needs Bluetooth access (System Settings → Privacy & Security → Bluetooth). macOS asks the first time.

Run from the repo folder, either the menu or one game straight away:

```bash
.venv/bin/python ditoo_games.py
.venv/bin/python -m snake
.venv/bin/python -m blocks
```

Click the game window so it gets your keys. Both games count down 3-2-1 on the Ditoo before starting.

| Option | Meaning |
|---|---|
| `--mac auto` | Use the first paired Divoom device (default). Windows can't list paired devices, so it asks for the address once and saves it in `~/.ditoo-games-address` |
| `--mac 11-22-33-44-55-66` | Use this Bluetooth address |
| `--mac none` | Window only, no device |
| `--channel 1` | RFCOMM channel (default 1) |

### Snake controls

| Key | Action |
|---|---|
| Arrows / WASD | Steer |
| P | Pause |
| Space / Enter | Restart after game over |
| Esc / Q | Quit (back to the menu in the app) |

### Blocks controls

| Key | Action |
|---|---|
| ← → / A D | Move |
| ↓ / S | Drop faster |
| ↑ / W / X | Rotate clockwise |
| Z | Rotate anticlockwise |
| Space | Drop to the bottom |
| P | Pause |
| Enter | Restart after game over |
| Esc / Q | Quit (back to the menu in the app) |

The next piece shows top right; the grey bar fills as you clear lines towards the next level.

## Troubleshooting

- **Game shows only on the computer:** close the Divoom app on your phone (the Ditoo takes one control connection at a time), then disconnect and reconnect the Ditoo in Bluetooth settings. On macOS with [blueutil](https://github.com/toy/blueutil): `blueutil --disconnect ADDRESS; blueutil --connect ADDRESS`.
- **"Could not connect" on macOS:** give your terminal (or the Ditoo Games app) Bluetooth access in System Settings → Privacy & Security → Bluetooth, then restart it.
- **Wrong address typed on Windows:** delete `.ditoo-games-address` in your user folder and start again.
- **"Connecting ..." takes ~20 seconds:** the previous game was killed without closing its connection, so the Ditoo has to time it out first. Quit with Esc/Q to avoid it.
- **Finding the address:** macOS `blueutil --paired`, Linux `bluetoothctl devices Paired`, Windows Device Manager → Bluetooth → the Ditoo → Properties → Details → Bluetooth device address.

## How it works

The games talk Divoom's Bluetooth protocol over RFCOMM channel 1. Each frame goes out as a one-frame animation (command `0x49`) because the Ditoo Plus ignores the still-image command (`0x44`). The next frame is sent only after the Ditoo acknowledges the previous one, so it never falls behind. Frames in between are skipped.

Protocol references: [hass-divoom](https://github.com/d03n3rfr1tz3/hass-divoom) and [node-divoom-timebox-evo](https://github.com/RomRider/node-divoom-timebox-evo/blob/master/PROTOCOL.md).

## Tests

```bash
.venv/bin/python -m unittest
```

## Releasing

Pushing a tag like `v0.2.0` makes GitHub Actions test the code, build the three apps with PyInstaller (`ditoo-games.spec`) and attach them to a release of that tag. To build the app for your own computer: `.venv/bin/pip install pyinstaller && .venv/bin/python -m PyInstaller ditoo-games.spec`; it lands in `dist/`.

## License

[MIT](LICENSE)
