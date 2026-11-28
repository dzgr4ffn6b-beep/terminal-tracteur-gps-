from .adapter import IsobusAdapter


class MockIsobusAdapter(IsobusAdapter):
    def __init__(self, name="ECU-Sim-Sulky"):
        self.name = name
        self.connected = False
        self.sent = []
        self._callbacks = []

    def connect(self):
        self.connected = True
        self._emit({"type": "connected", "ecu": self.name})

    def disconnect(self):
        self.connected = False
        self._emit({"type": "disconnected"})

    def ecus(self):
        return [self.name] if self.connected else []

    def send_section_states(self, states):
        self.sent.append(("sections", list(states)))
        self._emit({"type": "section_states", "states": list(states)})

    def send_working_set_master(self, active):
        self.sent.append(("master", bool(active)))
        self._emit({"type": "master", "active": bool(active)})

    def send_rate(self, rate_percent):
        self.sent.append(("rate", float(rate_percent)))
        self._emit({"type": "rate", "rate": float(rate_percent)})

    def on_event(self, callback):
        self._callbacks.append(callback)

    def _emit(self, event):
        for cb in list(self._callbacks):
            cb(event)
