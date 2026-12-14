# Ditoo Games

Snake and a falling-blocks puzzle for the 16×16 pixel display of a Divoom Ditoo / Ditoo Plus, played from your computer over Bluetooth. A small window on the computer mirrors the display and takes your keyboard input.

Not affiliated with Divoom.

## Platform support

| OS | Status | Bluetooth via |
|---|---|---|
| macOS | Tested with a Ditoo Plus | IOBluetooth (PyObjC) |
| Linux | Should work, untested | Python's built-in RFCOMM sockets (BlueZ) |
| Windows | Should work, untested | Python's built-in RFCOMM sockets (Python 3.9+) |

## Install

You need Python 3.10+ and a Ditoo that is paired and connected to the computer over Bluetooth.

```bash
git clone https://github.com/aniket-patel-ef/ditoo-games.git
cd ditoo-games
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

On Windows use `py -m venv .venv` and `.venv\Scripts\pip install -r requirements.txt`, and replace `.venv/bin/python` with `.venv\Scripts\python` below.

**macOS:** the terminal app you run the games from needs Bluetooth access (System Settings → Privacy & Security → Bluetooth). macOS asks the first time.

## Play

Run from the repo folder:

```bash
.venv/bin/python -m snake
.venv/bin/python -m blocks
```

Click the game window so it gets your keys. Both games count down 3-2-1 on the Ditoo before starting.

| Option | Meaning |
|---|---|
| `--mac auto` | Use the first paired Divoom device (default; macOS and Linux) |
| `--mac 11-22-33-44-55-66` | Use this Bluetooth address (needed on Windows) |
| `--mac none` | Window only, no device |
| `--channel 1` | RFCOMM channel (default 1) |

### Snake controls

| Key | Action |
|---|---|
| Arrows / WASD | Steer |
| P | Pause |
| Space / Enter | Restart after game over |
| Esc / Q | Quit |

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
| Esc / Q | Quit |

The next piece shows top right; the grey bar fills as you clear lines towards the next level.

## Troubleshooting

- **Game shows only on the computer:** close the Divoom app on your phone (the Ditoo takes one control connection at a time), then disconnect and reconnect the Ditoo in Bluetooth settings. On macOS with [blueutil](https://github.com/toy/blueutil): `blueutil --disconnect ADDRESS; blueutil --connect ADDRESS`.
- **"Could not connect" on macOS:** give your terminal Bluetooth access, then restart the terminal.
- **"Connecting ..." takes ~20 seconds:** the previous game was killed without closing its connection, so the Ditoo has to time it out first. Quit with Esc/Q to avoid it.
- **Finding the address:** macOS `blueutil --paired`, Linux `bluetoothctl devices Paired`, Windows Device Manager → Bluetooth → the Ditoo → Properties → Details → Bluetooth device address.

## How it works

The games talk Divoom's Bluetooth protocol over RFCOMM channel 1. Each frame goes out as a one-frame animation (command `0x49`) because the Ditoo Plus ignores the still-image command (`0x44`). The next frame is sent only after the Ditoo acknowledges the previous one, so it never falls behind. Frames in between are skipped.

Protocol references: [hass-divoom](https://github.com/d03n3rfr1tz3/hass-divoom) and [node-divoom-timebox-evo](https://github.com/RomRider/node-divoom-timebox-evo/blob/master/PROTOCOL.md).

## Tests

```bash
.venv/bin/python -m unittest
```
