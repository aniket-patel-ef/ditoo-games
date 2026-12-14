import unittest

from ditoo.protocol import animation_packets, divoom_frame, divoom_packet

BLACK, RED = (0, 0, 0), (255, 0, 0)


class ProtocolTest(unittest.TestCase):
    def test_packet_has_length_checksum_and_markers(self):
        self.assertEqual(divoom_packet(bytes([0x46])), bytes([0x01, 0x03, 0x00, 0x46, 0x49, 0x00, 0x02]))

    def test_two_colours_pack_one_bit_per_pixel(self):
        pixels = [BLACK] * 256
        pixels[1] = pixels[9] = RED
        frame = divoom_frame(pixels, time_ms=500)
        self.assertEqual(frame[:7], bytes([0xAA, 45, 0, 0xF4, 0x01, 0x00, 2]))
        self.assertEqual(frame[7:13], bytes(BLACK + RED))
        data = frame[13:]
        self.assertEqual(len(data), 32)
        self.assertEqual(data[0], 0b00000010)
        self.assertEqual(data[1], 0b00000010)

    def test_three_colours_use_two_bits(self):
        pixels = [BLACK] * 256
        pixels[1], pixels[2] = (1, 1, 1), (2, 2, 2)
        frame = divoom_frame(pixels)
        self.assertEqual(frame[6], 3)
        data = frame[7 + 9:]
        self.assertEqual(len(data), 64)
        self.assertEqual(data[0], 0b00100100)

    def test_large_frames_split_into_indexed_0x49_chunks(self):
        pixels = [(i, 0, 0) for i in range(256)]
        frame = divoom_frame(pixels)
        packets = animation_packets(pixels)
        total = len(frame)
        self.assertEqual(len(packets), -(-total // 200))
        for index, packet in enumerate(packets):
            self.assertEqual(packet[3:7], bytes([0x49, total & 0xFF, total >> 8, index]))
        self.assertEqual(b"".join(p[7:-3] for p in packets), frame)


if __name__ == "__main__":
    unittest.main()
