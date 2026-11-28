import os


class OutputChannel:
    def set(self, on):
        raise NotImplementedError

    def get(self):
        raise NotImplementedError


class SimulatedChannel(OutputChannel):
    def __init__(self, name=""):
        self.name = name
        self.state = False
        self.history = []

    def set(self, on):
        self.state = bool(on)
        self.history.append(self.state)

    def get(self):
        return self.state


class SysfsGpioChannel(OutputChannel):
    ROOT = "/sys/class/gpio"

    def __init__(self, pin_bcm, active_high=True):
        self.pin = int(pin_bcm)
        self.active_high = active_high
        if not os.path.isdir(os.path.join(self.ROOT, "gpio%d" % self.pin)):
            with open(os.path.join(self.ROOT, "export"), "w") as f:
                f.write(str(self.pin))
        self._write("direction", "out")
        self.set(False)

    def _write(self, name, value):
        with open(os.path.join(self.ROOT, "gpio%d" % self.pin, name), "w") as f:
            f.write(value)

    def set(self, on):
        level = "1" if (bool(on) == self.active_high) else "0"
        self._write("value", level)

    def get(self):
        with open(os.path.join(self.ROOT, "gpio%d" % self.pin, "value")) as f:
            return f.read().strip() == "1"


class RelayBoard:
    def __init__(self, channels=None):
        self.channels = dict(channels or {})

    def add(self, name, channel):
        self.channels[name] = channel

    def set(self, name, on):
        self.channels[name].set(on)

    def get(self, name):
        return self.channels[name].get()

    def all_off(self):
        for ch in self.channels.values():
            ch.set(False)
