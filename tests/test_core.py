import os
import unittest

from tracteur_terminal.config import load_profile, load_tractor
from tracteur_terminal.core import TerminalCore
from tracteur_terminal.coverage import CoverageGrid
from tracteur_terminal.guidance import Guidance
from tracteur_terminal.hardware import RelayBoard, SimulatedChannel
from tracteur_terminal.isobus.mock import MockIsobusAdapter
from tracteur_terminal.retrofit import SectionRetrofit
from tracteur_terminal.sections import SectionController
from tracteur_terminal.sim import SimulatedGpsSource

PROFILES = os.path.join(os.path.dirname(__file__), "..", "profiles")


def build_core():
    tractor = load_tractor(os.path.join(PROFILES, "tracteur_fiat90.toml"))
    profile = load_profile(os.path.join(PROFILES, "semoir_sulky.toml"))
    coverage = CoverageGrid(cell_m=0.5)
    guidance = Guidance()
    controller = SectionController(profile["implement"], coverage, profile["tramline"])
    board = RelayBoard({name: SimulatedChannel(name) for name in profile["section_relays"].values()})
    retrofit = SectionRetrofit(board, profile["section_relays"], profile["tramline_relay"])
    adapter = MockIsobusAdapter()
    adapter.connect()
    events = []
    core = TerminalCore(
        tractor, profile["implement"], profile["tramline"], coverage, guidance, controller,
        adapter, retrofit, on_event=events.append,
    )
    return core, adapter, board, events, tractor, profile


class TestCore(unittest.TestCase):
    def test_fix_flow(self):
        core, adapter, board, events, tractor, profile = build_core()
        sim = SimulatedGpsSource(tractor["origine_lat"], tractor["origine_lon"], heading_deg=0.0, swath_m=3.0)
        states = None
        for _ in range(10):
            states = core.on_fix(sim.next_fix())
        self.assertEqual(states, [True] * 6)
        self.assertTrue(adapter.sent)
        self.assertEqual(adapter.sent[-1][0], "sections")
        self.assertTrue(board.get("gpio17"))
        self.assertEqual(len(events), 10)
        self.assertEqual(events[-1]["type"], "update")
        self.assertGreater(events[-1]["worked_cells"], 0)

    def test_coverage_cuts_sections_on_second_pass(self):
        core, adapter, board, events, tractor, profile = build_core()
        guidance = core.guidance
        sim = SimulatedGpsSource(tractor["origine_lat"], tractor["origine_lon"], heading_deg=0.0, swath_m=3.0, field_length_m=40.0, step_m=2.0, passes=2)
        guidance.set_point_a(0.0, -1000.0)
        guidance.set_point_b(0.0, 1000.0)
        for _ in range(60):
            core.on_fix(sim.next_fix())
        pass_index = events[-1]["pass_index"]
        self.assertGreaterEqual(pass_index, 2)
        self.assertLess(sum(core.last_states), 6)

    def test_master_off(self):
        core, adapter, board, events, tractor, profile = build_core()
        sim = SimulatedGpsSource(tractor["origine_lat"], tractor["origine_lon"])
        core.on_fix(sim.next_fix())
        core.set_master(False)
        states = core.on_fix(sim.next_fix())
        self.assertEqual(states, [False] * 6)
        self.assertFalse(board.get("gpio17"))
        self.assertIn(("master", False), adapter.sent)

    def test_emergency_stop(self):
        core, adapter, board, events, tractor, profile = build_core()
        sim = SimulatedGpsSource(tractor["origine_lat"], tractor["origine_lon"])
        core.on_fix(sim.next_fix())
        core.emergency_stop()
        self.assertFalse(board.get("gpio17"))
        self.assertEqual(adapter.sent[-1], ("sections", [False] * 6))

    def test_toggle_section(self):
        core, adapter, board, events, tractor, profile = build_core()
        core.toggle_section(0)
        sim = SimulatedGpsSource(tractor["origine_lat"], tractor["origine_lon"])
        states = core.on_fix(sim.next_fix())
        self.assertFalse(states[0])
        self.assertTrue(states[1])


class TestConfig(unittest.TestCase):
    def test_profile_sulky(self):
        profile = load_profile(os.path.join(PROFILES, "semoir_sulky.toml"))
        self.assertAlmostEqual(profile["implement"].width_m, 3.0)
        self.assertEqual(len(profile["implement"].sections), 6)
        self.assertIsNotNone(profile["tramline"])
        self.assertEqual(profile["tramline"].interval_passes, 8)
        self.assertEqual(len(profile["section_relays"]), 6)
        self.assertEqual(profile["tramline_relay"], "gpio5")

    def test_profile_herse(self):
        profile = load_profile(os.path.join(PROFILES, "herse_12m.toml"))
        self.assertAlmostEqual(profile["implement"].width_m, 12.0)
        self.assertIsNone(profile["tramline"])

    def test_tractor(self):
        tractor = load_tractor(os.path.join(PROFILES, "tracteur_fiat90.toml"))
        self.assertIn("Fiat", tractor["nom"])
        self.assertAlmostEqual(tractor["origine_lat"], 48.8566)


if __name__ == "__main__":
    unittest.main()
