class CanBus:
    def __init__(self, channel="can0", bitrate=250000, interface="socketcan"):
        import can

        self.bus = can.interface.Bus(channel=channel, interface=interface, bitrate=bitrate)

    def send(self, arbitration_id, data, extended=True):
        import can

        msg = can.Message(arbitration_id=arbitration_id, data=bytes(data), is_extended_id=extended)
        self.bus.send(msg)

    def recv(self, timeout=0.1):
        msg = self.bus.recv(timeout)
        if msg is None:
            return None
        return (msg.arbitration_id, bytes(msg.data))

    def close(self):
        self.bus.shutdown()
