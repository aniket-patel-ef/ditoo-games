import argparse
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from ditoo import device
from ditoo.device import Ditoo
from ditoo.protocol import divoom_packet

ACK = divoom_packet(bytes([0x04, 0x49, 0x55]))
FRAME_A = [(0, 0, 0)] * 256
FRAME_B = [(1, 1, 1)] * 256


class FakeLink:
    def __init__(self):
        self.writes = []
        self.incoming = b""
        self.broken = False

    def write(self, data):
        if self.broken:
            raise OSError("gone")
        self.writes.append(data)

    def read(self):
        data, self.incoming = self.incoming, b""
        return data

    def close(self):
        pass


class DitooTest(unittest.TestCase):
    def setUp(self):
        self.link = FakeLink()
        self.ditoo = Ditoo(self.link)
        self.ditoo.show(FRAME_A)
        self.ditoo.update()

    def test_next_frame_waits_for_the_ack(self):
        self.ditoo.show(FRAME_B)
        self.ditoo.update()
        self.assertEqual(len(self.link.writes), 1)
        self.link.incoming = ACK
        self.ditoo.update()
        self.assertEqual(len(self.link.writes), 2)

    def test_unchanged_frame_is_not_resent(self):
        self.link.incoming = ACK
        self.ditoo.update()
        self.assertEqual(len(self.link.writes), 1)

    def test_missing_ack_times_out(self):
        self.ditoo.show(FRAME_B)
        self.ditoo.sent_at -= Ditoo.ACK_TIMEOUT
        self.ditoo.update()
        self.assertEqual(len(self.link.writes), 2)

    def test_lost_link_falls_back_to_window_only(self):
        self.link.broken = True
        self.link.incoming = ACK
        self.ditoo.show(FRAME_B)
        self.ditoo.update()
        self.assertIsNone(self.ditoo.link)


class ConnectTest(unittest.TestCase):
    def setUp(self):
        self.saved = Path(tempfile.mkdtemp()) / "address"
        patches = [
            mock.patch.object(device, "SAVED_ADDRESS", self.saved),
            mock.patch.object(device, "_paired_devices", return_value=[("aa:bb", "Headphones")]),
            mock.patch.object(device, "_Link"),
            mock.patch("builtins.print"),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def connect(self, mac="auto"):
        return device.connect(argparse.Namespace(mac=mac, channel=1))

    def test_no_device_found_plays_in_the_window(self):
        with mock.patch("sys.stdin", None):
            self.assertIsNone(self.connect().link)
        device._Link.assert_not_called()

    def test_typed_address_is_used_and_remembered(self):
        stdin = mock.Mock(isatty=lambda: True)
        with mock.patch("sys.stdin", stdin), mock.patch("builtins.input", return_value="11:22:33:44:55:66"):
            self.assertIsNotNone(self.connect().link)
        device._Link.assert_called_once_with("11:22:33:44:55:66", 1)
        self.assertEqual(self.saved.read_text().strip(), "11:22:33:44:55:66")

    def test_failed_connection_plays_in_the_window(self):
        device._Link.side_effect = OSError("no route")
        self.assertIsNone(self.connect("11:22:33:44:55:66").link)


if __name__ == "__main__":
    unittest.main()
