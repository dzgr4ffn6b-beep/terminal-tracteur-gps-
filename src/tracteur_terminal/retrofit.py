class SectionRetrofit:
    def __init__(self, board, section_relays, tramline_relay=None):
        self.board = board
        self.section_relays = {int(k): v for k, v in section_relays.items()}
        self.tramline_relay = tramline_relay

    def apply(self, states):
        try:
            for idx, on in enumerate(states):
                relay = self.section_relays.get(idx)
                if relay is not None:
                    self.board.set(relay, on)
        except Exception:
            self.board.all_off()
            raise

    def set_tramline(self, on):
        if self.tramline_relay is not None:
            self.board.set(self.tramline_relay, on)

    def all_off(self):
        self.board.all_off()
