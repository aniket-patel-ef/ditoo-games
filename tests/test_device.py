import unittest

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


if __name__ == "__main__":
    unittest.main()
