"""Local turnout rehearsal. No network, hardware or train outputs."""
from dataclasses import dataclass
from time import monotonic

ROUTES = {"main": "normal", "siding": "reverse"}
VALUES = {"points": {"normal", "reverse", "unknown"},
          "block": {"clear", "occupied", "unknown"}}


@dataclass(frozen=True)
class Reading:
    value: str
    sequence: int
    received: float


class Trial:
    """Single simulated peer and a conservative two-route test harness."""

    def __init__(self, clock=monotonic, lifetime=10):
        self.clock = clock
        self.lifetime = lifetime
        self.session = 0
        self.snapshot = 0
        self.interrupted = True
        self.request_id = 0
        self.route = None
        self.bound = False
        self.readings = {}
        self.pending = False
        self.deadline = 0
        self.started = False

    def bind(self):
        # Explicit operator reconciliation creates a new combined connection
        # and boot epoch. Never reuse outstanding commands across this boundary.
        self.disconnect()
        self.session += 1
        self.bound = True

    def disconnect(self):
        self.bound = False
        self.readings.clear()
        self.interrupted = True
        self.pending = False
        self.started = False
        # Keep the reservation until explicit release after fresh feedback.

    def report(self, session, snapshot, channel, sequence, value):
        if snapshot != self.snapshot:
            raise ValueError("wrong snapshot")
        if not self.bound or session != self.session:
            raise ValueError("offline or wrong session")
        if channel not in VALUES or value not in VALUES[channel]:
            raise ValueError("invalid sensor or reading")
        previous = self.readings.get(channel)
        if type(sequence) is not int or sequence <= (previous.sequence if previous else 0):
            raise ValueError("old or duplicate report")
        self.readings[channel] = Reading(value, sequence, self.clock())

    def observe(self, channel, value):
        previous = self.readings.get(channel)
        seq = previous.sequence + 1 if previous else 1
        self.report(self.session, self.snapshot, channel, seq, value)
        return dict(session=self.session, snapshot=self.snapshot, channel=channel, sequence=seq, value=value)

    def read(self, channel):
        sample = self.readings.get(channel)
        if sample and self.clock() - sample.received < self.lifetime:
            return sample.value
        return "unknown"

    def request(self, route):
        if route not in ROUTES:
            raise ValueError("choose main or siding")
        if self.route:
            raise ValueError("reserved by " + self.route)
        if self.read("block") != "clear" or self.read("points") == "unknown":
            raise ValueError("need known points and a clear block")
        self.route = route
        self.interrupted = False
        self.request_id += 1
        self.pending = True
        self.refresh()
        self.deadline = self.clock() + self.lifetime
        return dict(session=self.session, request=self.request_id,
                    channel="turnout", target=ROUTES[route], ttl_seconds=self.lifetime)

    def acknowledge(self, session, request):
        if (not self.pending or session != self.session or request != self.request_id
                or self.clock() >= self.deadline):
            raise ValueError("no matching live request")
        self.pending = False
        # Demand new observations after acceptance, even for unchanged points.
        self.refresh()
        return dict(session=session, request=request, accepted=True)

    def refresh(self):
        self.snapshot += 1
        self.readings.clear()

    def reason(self):
        if not self.bound:
            return "offline"
        if not self.route:
            return "idle"
        if self.started:
            return "already started"
        if self.pending:
            return "expired" if self.clock() >= self.deadline else "awaiting acknowledgement"
        if self.interrupted:
            return "interrupted"
        for key, expected in (("points", ROUTES[self.route]), ("block", "clear")):
            value = self.read(key)
            if value == "unknown":
                return key + " unknown"
            if value != expected:
                return key + " " + value
        return "ready"

    def start(self):
        reason = self.reason()
        if reason != "ready":
            raise ValueError(reason)
        self.started = True
        self.refresh()

    def release(self):
        if not self.route or (self.pending and self.clock() < self.deadline):
            raise ValueError("no reservation or request still pending")
        if self.read("block") != "clear" or self.read("points") == "unknown":
            raise ValueError("need known points and a clear block")
        if self.pending and any(r.received < self.deadline for r in self.readings.values()):
            raise ValueError("need new readings after request expiry")
        if self.started and self.read("points") != ROUTES[self.route]:
            raise ValueError("check alignment before release")
        self.route = None
        self.pending = self.started = False

    def status(self):
        return dict(session=self.session, snapshot=self.snapshot, reserved=self.route,
                    requested=ROUTES.get(self.route), points=self.read("points"),
                    block=self.read("block"), state=self.reason())
