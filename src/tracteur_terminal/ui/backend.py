from PySide6.QtCore import Property, QObject, Signal, Slot


class Backend(QObject):
    update = Signal()
    isobusEvent = Signal(object)

    def __init__(self, core, parent=None):
        super().__init__(parent)
        self.core = core
        self._x = 0.0
        self._y = 0.0
        self._heading = 0.0
        self._xte = 0.0
        self._pass = 1
        self._quality = 0
        self._sats = 0
        self._hdop = 99.0
        self._rtk = False
        self._states = []
        self._master = True
        self._worked = []
        self._mode = "idle"
        self._has_line = False
        self._line_a = [0.0, 0.0]
        self._line_b = [0.0, 0.0]
        self._tractor_name = core.tractor["nom"]
        self._outil_name = core.implement.name
        self._ecus = list(core.adapter.ecus())
        core.on_event = self._on_event

    def _on_event(self, event):
        if event.get("type") == "update":
            self._x = event["x"]
            self._y = event["y"]
            self._heading = event["heading_deg"]
            self._xte = event["xte_m"] if event["xte_m"] is not None else 0.0
            self._pass = event["pass_index"]
            self._quality = event["fix_quality"]
            self._sats = event["sats"]
            self._hdop = event["hdop"]
            self._rtk = event["rtk"]
            self._states = list(event["states"])
            self._master = event["master_on"]
            self._mode = self.core.guidance.mode
            self._has_line = self.core.guidance.line is not None
            if self.core.guidance.point_a is not None:
                self._line_a = list(self.core.guidance.point_a)
            if self.core.guidance.line is not None:
                self._line_b = [self.core.guidance.line.bx, self.core.guidance.line.by]
            self._worked = self.core.coverage.worked_cell_centers()
            self.update.emit()
        else:
            self._ecus = list(self.core.adapter.ecus())
            self.isobusEvent.emit(event)

    @Slot()
    def setPointA(self):
        self.core.guidance.set_point_a(*self.core.last_xy)

    @Slot()
    def setPointB(self):
        self.core.guidance.set_point_b(*self.core.last_xy)

    @Slot()
    def resetGuidance(self):
        self.core.guidance.reset()

    @Slot(bool)
    def setMaster(self, on):
        self.core.set_master(on)

    @Slot(int)
    def toggleSection(self, index):
        self.core.toggle_section(index)

    @Slot()
    def emergencyStop(self):
        self.core.emergency_stop()

    x = Property(float, lambda self: self._x, notify=update)
    y = Property(float, lambda self: self._y, notify=update)
    headingDeg = Property(float, lambda self: self._heading, notify=update)
    xteM = Property(float, lambda self: self._xte, notify=update)
    passIndex = Property(int, lambda self: self._pass, notify=update)
    fixQuality = Property(int, lambda self: self._quality, notify=update)
    sats = Property(int, lambda self: self._sats, notify=update)
    hdop = Property(float, lambda self: self._hdop, notify=update)
    rtk = Property(bool, lambda self: self._rtk, notify=update)
    states = Property("QVariantList", lambda self: self._states, notify=update)
    masterOn = Property(bool, lambda self: self._master, notify=update)
    workedCells = Property("QVariantList", lambda self: self._worked, notify=update)
    guidanceMode = Property(str, lambda self: self._mode, notify=update)
    hasLine = Property(bool, lambda self: self._has_line, notify=update)
    lineA = Property("QVariantList", lambda self: self._line_a, notify=update)
    lineB = Property("QVariantList", lambda self: self._line_b, notify=update)
    tractorName = Property(str, lambda self: self._tractor_name, constant=True)
    outilName = Property(str, lambda self: self._outil_name, constant=True)
    ecuList = Property("QVariantList", lambda self: self._ecus, notify=update)
    ecuCount = Property(int, lambda self: len(self._ecus), notify=update)
