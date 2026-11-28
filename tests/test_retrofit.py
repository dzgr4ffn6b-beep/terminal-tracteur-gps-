import unittest

from tracteur_terminal.hardware import RelayBoard, SimulatedChannel
from tracteur_terminal.retrofit import SectionRetrofit


class FailingChannel(SimulatedChannel):
    def set(self, on):
        raise IOError("relais en défaut")


class TestSectionRetrofit(unittest.TestCase):
    def setUp(self):
        self.board = RelayBoard({
            "gpio17": SimulatedChannel("gpio17"),
            "gpio27": SimulatedChannel("gpio27"),
            "gpio22": SimulatedChannel("gpio22"),
        })
        self.retrofit = SectionRetrofit(self.board, {0: "gpio17", 1: "gpio27", 2: "gpio22"}, tramline_relay="gpio5")

    def test_apply(self):
        self.retrofit.apply([True, False, True])
        self.assertTrue(self.board.get("gpio17"))
        self.assertFalse(self.board.get("gpio27"))
        self.assertTrue(self.board.get("gpio22"))

    def test_apply_unknown_index_ignored(self):
        self.retrofit.apply([True, True, True, True])
        self.assertTrue(self.board.get("gpio22"))

    def test_failure_turns_all_off(self):
        self.board.add("gpio17", FailingChannel("gpio17"))
        with self.assertRaises(IOError):
            self.retrofit.apply([True, True, True])
        self.assertFalse(self.board.get("gpio27"))
        self.assertFalse(self.board.get("gpio22"))

    def test_tramline_relay(self):
        self.board.add("gpio5", SimulatedChannel("gpio5"))
        self.retrofit.set_tramline(True)
        self.assertTrue(self.board.get("gpio5"))

    def test_all_off(self):
        self.retrofit.apply([True, True, True])
        self.retrofit.all_off()
        self.assertFalse(self.board.get("gpio17"))


if __name__ == "__main__":
    unittest.main()
