import argparse
import os
import sys

from PySide6.QtCore import QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from ..config import load_profile, load_tractor
from ..core import TerminalCore
from ..coverage import CoverageGrid
from ..guidance import Guidance
from ..hardware import RelayBoard, SimulatedChannel, SysfsGpioChannel
from ..isobus.mock import MockIsobusAdapter
from ..retrofit import SectionRetrofit
from ..sections import SectionController
from ..sim import SimulatedGpsSource
from .backend import Backend


def _channel(name, simulation):
    if simulation:
        return SimulatedChannel(name)
    pin = int(name[3:]) if name.startswith("gpio") else int(name)
    return SysfsGpioChannel(pin)


def build_core(profiles_dir, outil_file, simulation=False):
    tractor = load_tractor(os.path.join(profiles_dir, "tracteur_fiat90.toml"))
    profile = load_profile(os.path.join(profiles_dir, outil_file))
    coverage = CoverageGrid(cell_m=0.5)
    guidance = Guidance()
    controller = SectionController(profile["implement"], coverage, profile["tramline"])
    names = list(profile["section_relays"].values())
    if profile["tramline_relay"]:
        names.append(profile["tramline_relay"])
    board = RelayBoard({name: _channel(name, simulation) for name in names})
    retrofit = SectionRetrofit(board, profile["section_relays"], profile["tramline_relay"])
    adapter = MockIsobusAdapter()
    adapter.connect()
    core = TerminalCore(
        tractor, profile["implement"], profile["tramline"], coverage, guidance, controller, adapter, retrofit
    )
    return core, tractor, profile


def main():
    parser = argparse.ArgumentParser(description="Terminal tactile tracteur (ISOBUS + GPS + tronçons)")
    parser.add_argument("--simulation", action="store_true", help="GPS et relais simulés (démo sans matériel)")
    parser.add_argument("--outil", default="semoir_sulky.toml", help="profil d'outil dans profiles/")
    parser.add_argument(
        "--profils",
        default=os.path.join(os.path.dirname(__file__), "..", "..", "..", "profiles"),
        help="répertoire des profils TOML",
    )
    args = parser.parse_args()

    profiles_dir = os.path.abspath(args.profils)
    core, tractor, profile = build_core(profiles_dir, args.outil, args.simulation)

    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()
    backend = Backend(core)
    engine.rootContext().setContextProperty("backend", backend)

    if args.simulation:
        sim = SimulatedGpsSource(
            tractor["origine_lat"],
            tractor["origine_lon"],
            heading_deg=0.0,
            speed_mps=5.0,
            swath_m=profile["implement"].width_m,
        )
        timer = QTimer()
        timer.timeout.connect(lambda: core.on_fix(sim.next_fix()))
        timer.start(200)

    qml = os.path.abspath(os.path.join(os.path.dirname(__file__), "qml", "Main.qml"))
    engine.load(qml)
    if not engine.rootObjects():
        sys.exit(1)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
