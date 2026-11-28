class IsobusAdapter:
    def connect(self):
        raise NotImplementedError

    def disconnect(self):
        raise NotImplementedError

    def ecus(self):
        raise NotImplementedError

    def send_section_states(self, states):
        raise NotImplementedError

    def send_working_set_master(self, active):
        raise NotImplementedError

    def send_rate(self, rate_percent):
        raise NotImplementedError

    def on_event(self, callback):
        raise NotImplementedError
