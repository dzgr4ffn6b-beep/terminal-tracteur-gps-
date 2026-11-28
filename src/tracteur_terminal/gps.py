import time
from dataclasses import dataclass


@dataclass
class Fix:
    lat: float = 0.0
    lon: float = 0.0
    quality: int = 0
    sats: int = 0
    hdop: float = 99.0
    speed_mps: float = 0.0
    course_deg: float = 0.0
    timestamp: float = 0.0
    rtk: bool = False


def nmea_checksum(body):
    c = 0
    for ch in body:
        c ^= ord(ch)
    return c


def make_sentence(body):
    return "$%s*%02X" % (body, nmea_checksum(body))


def valid_sentence(sentence):
    sentence = sentence.strip()
    if not sentence.startswith("$") or "*" not in sentence:
        return False
    body, _, chk = sentence[1:].partition("*")
    if len(chk) < 2:
        return False
    try:
        expected = int(chk[:2], 16)
    except ValueError:
        return False
    return nmea_checksum(body) == expected


def _f(value, default=0.0):
    try:
        if value is None or value == "":
            return default
        return float(value)
    except ValueError:
        return default


def _parse_lat(value, hemi):
    if not value:
        return None
    deg = int(float(value[:2]))
    minutes = float(value[2:])
    lat = deg + minutes / 60.0
    if hemi == "S":
        lat = -lat
    return lat


def _parse_lon(value, hemi):
    if not value:
        return None
    deg = int(float(value[:3]))
    minutes = float(value[3:])
    lon = deg + minutes / 60.0
    if hemi == "W":
        lon = -lon
    return lon


def parse_nmea(sentence):
    if not valid_sentence(sentence):
        return None
    body = sentence.strip()[1:].split("*")[0]
    parts = body.split(",")
    if not parts:
        return None
    talker_type = parts[0]
    mtype = talker_type[2:] if len(talker_type) >= 3 else talker_type
    if mtype == "GGA" and len(parts) >= 10:
        return {
            "type": "GGA",
            "time": parts[1],
            "lat": _parse_lat(parts[2], parts[3]),
            "lon": _parse_lon(parts[4], parts[5]),
            "quality": int(_f(parts[6])),
            "sats": int(_f(parts[7])),
            "hdop": _f(parts[8], 99.0),
        }
    if mtype == "RMC" and len(parts) >= 10:
        return {
            "type": "RMC",
            "status": parts[2],
            "lat": _parse_lat(parts[3], parts[4]),
            "lon": _parse_lon(parts[5], parts[6]),
            "speed_knots": _f(parts[7]),
            "course_deg": _f(parts[8]),
            "date": parts[9],
        }
    if mtype == "VTG" and len(parts) >= 8:
        return {
            "type": "VTG",
            "course_deg": _f(parts[1]),
            "speed_kmh": _f(parts[7]),
        }
    if mtype == "GSA" and len(parts) >= 18:
        return {
            "type": "GSA",
            "fix_type": int(_f(parts[2])),
            "hdop": _f(parts[16], 99.0),
        }
    return {"type": mtype}


class NmeaParser:
    def __init__(self):
        self.fix = Fix()

    def feed(self, text):
        results = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            msg = parse_nmea(line)
            if msg is None:
                continue
            results.append(msg)
            self._apply(msg)
        return results

    def _apply(self, msg):
        t = msg["type"]
        if t == "GGA":
            if msg.get("lat") is not None:
                self.fix.lat = msg["lat"]
                self.fix.lon = msg["lon"]
            self.fix.quality = msg["quality"]
            self.fix.sats = msg["sats"]
            self.fix.hdop = msg["hdop"]
            self.fix.timestamp = time.time()
            self.fix.rtk = self.fix.quality >= 4
        elif t == "RMC":
            if msg.get("status") == "A" and msg.get("lat") is not None:
                self.fix.lat = msg["lat"]
                self.fix.lon = msg["lon"]
                self.fix.speed_mps = msg["speed_knots"] * 0.514444
                if msg["course_deg"]:
                    self.fix.course_deg = msg["course_deg"]
                self.fix.timestamp = time.time()
        elif t == "VTG":
            if msg["course_deg"]:
                self.fix.course_deg = msg["course_deg"]
            self.fix.speed_mps = msg["speed_kmh"] / 3.6
        elif t == "GSA":
            self.fix.hdop = msg["hdop"]
