"""Bluetooth link to a Divoom Ditoo, and a frame sender paced by the device's acks."""
import select
import socket
import subprocess
import sys
import time
from pathlib import Path

from ditoo.protocol import ACK_ANIMATION, animation_packets

DEVICE_NAMES = ("Ditoo", "Divoom", "Pixoo", "Timoo", "Tivoo")
SAVED_ADDRESS = Path.home() / ".ditoo-games-address"

if sys.platform == "darwin":
    import objc
    from Foundation import NSDate, NSObject, NSRunLoop
    import IOBluetooth

    class _Receiver(NSObject):
        def init(self):
            self = objc.super(_Receiver, self).init()
            if self is None:
                return None
            self.buf = bytearray()
            self.closed = False
            return self

        def rfcommChannelData_data_length_(self, chan, data, length):
            self.buf += bytes(data[:length])

        def rfcommChannelClosed_(self, chan):
            self.closed = True

    def _pump(seconds=0.002):
        NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(seconds))

    class _Link:
        """macOS has no Bluetooth sockets, so RFCOMM goes through IOBluetooth."""

        def __init__(self, address, channel):
            device = IOBluetooth.IOBluetoothDevice.deviceWithAddressString_(address)
            if device is None:
                raise OSError(f"no Bluetooth device {address}")
            self.rx = _Receiver.alloc().init()
            res, self.chan = device.openRFCOMMChannelSync_withChannelID_delegate_(None, channel, self.rx)
            if res != 0 or self.chan is None:
                raise OSError(f"IOBluetooth error {res & 0xFFFFFFFF:#x}")

        def write(self, data):
            res = self.chan.writeSync_length_(data, len(data))
            if res != 0:
                raise OSError(f"IOBluetooth write error {res & 0xFFFFFFFF:#x}")

        def read(self):
            _pump()
            if self.rx.closed:
                raise OSError("the device closed the channel")
            data = bytes(self.rx.buf)
            self.rx.buf.clear()
            return data

        def close(self):
            self.chan.closeChannel()
            _pump(0.2)

    def _paired_devices():
        return [(d.addressString(), d.name() or "") for d in IOBluetooth.IOBluetoothDevice.pairedDevices() or []]

else:
    class _Link:
        """Linux (BlueZ) and Windows (Python 3.9+) speak RFCOMM through the socket module."""

        def __init__(self, address, channel):
            self.sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
            self.sock.settimeout(10)
            self.sock.connect((address.replace("-", ":"), channel))
            self.sock.settimeout(3)

        def write(self, data):
            self.sock.sendall(data)

        def read(self):
            data = b""
            while select.select([self.sock], [], [], 0)[0]:
                chunk = self.sock.recv(1024)
                if not chunk:
                    raise OSError("the device closed the connection")
                data += chunk
            return data

        def close(self):
            self.sock.close()

    def _paired_devices():
        if not sys.platform.startswith("linux"):
            return []
        for cmd in (["bluetoothctl", "devices", "Paired"], ["bluetoothctl", "paired-devices"]):
            try:
                out = subprocess.run(cmd, capture_output=True, text=True, timeout=5).stdout
            except (OSError, subprocess.TimeoutExpired):
                continue
            found = [line.split(" ", 2)[1:] for line in out.splitlines() if line.startswith("Device ")]
            if found:
                return [(f[0], f[1] if len(f) > 1 else "") for f in found]
        return []


class Ditoo:
    """Shows 16x16 frames, sending the newest one each time the device acks the last."""

    ACK_TIMEOUT = 0.5

    def __init__(self, link=None):
        self.link = link
        self.rx = bytearray()
        self.latest = self.sent = None
        self.sent_at = 0.0
        self.acked = True

    def show(self, pixels):
        self.latest = pixels

    def update(self):
        if not self.link:
            return
        try:
            self.rx += self.link.read()
            if ACK_ANIMATION in self.rx:
                self.acked = True
                del self.rx[:self.rx.rfind(ACK_ANIMATION) + len(ACK_ANIMATION)]
            elif len(self.rx) > 1024:
                del self.rx[:-8]

            if self.latest is None or self.latest == self.sent:
                return
            if not self.acked and time.monotonic() - self.sent_at < self.ACK_TIMEOUT:
                return
            for packet in animation_packets(self.latest):
                self.link.write(packet)
            self.sent, self.sent_at, self.acked = self.latest, time.monotonic(), False
        except OSError as e:
            print(f"Lost the Ditoo ({e}); carrying on in the window only.")
            self.link = None

    def close(self):
        if self.link:
            self.link.close()
            self.link = None


def add_arguments(parser):
    parser.add_argument("--mac", default="auto",
                        help="'auto' (first paired Divoom device), the Ditoo's Bluetooth address, or 'none'")
    parser.add_argument("--channel", type=int, default=1, help="RFCOMM channel (default 1)")


def _remembered_address():
    """Where paired devices can't be listed (Windows), ask for the address once and keep it."""
    if SAVED_ADDRESS.exists():
        return SAVED_ADDRESS.read_text().strip() or None
    if not (sys.stdin and sys.stdin.isatty()):
        return None
    address = input("No paired Ditoo found. Type its Bluetooth address (like 11:22:33:44:55:66), "
                    "or press Enter to play without it: ").strip()
    if address:
        SAVED_ADDRESS.write_text(address + "\n")
    return address or None


def connect(args):
    """A Ditoo to draw on; without a connection it draws nothing and the games carry on in the window."""
    if args.mac.lower() == "none":
        return Ditoo()
    address, name = args.mac, ""
    if args.mac.lower() == "auto":
        matches = [(a, n) for a, n in _paired_devices() if any(key in n for key in DEVICE_NAMES)]
        if matches:
            address, name = matches[0]
        else:
            address = _remembered_address()
            if not address:
                print("No paired Ditoo found; playing in the window only. Pair it over Bluetooth, "
                      "or pass --mac with its address.")
                return Ditoo()
    print(f"Connecting to {name or address} on RFCOMM channel {args.channel} ...")
    try:
        link = _Link(address, args.channel)
    except OSError as e:
        print(f"Could not connect to the Ditoo ({e}); playing in the window only. Check it is on and connected, "
              "the Divoom phone app is not connected to it, and this app has Bluetooth access.")
        if SAVED_ADDRESS.exists():
            print(f"The address came from {SAVED_ADDRESS}; delete that file to type another.")
        return Ditoo()
    print("Connected.")
    return Ditoo(link)
