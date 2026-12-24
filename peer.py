# SPDX-License-Identifier: GPL-3.0-only
"""Local process for RailRuntime's simulated hub. No hardware outputs."""
import argparse
from dataclasses import dataclass
import getpass
import http.client
import json
import queue
import sys
import threading
import time


@dataclass
class Channel:
    number: int
    target: dict
    value: str = "unknown"
    stuck: bool = False
    lost: bool = False
    request: int = 0
    desired: str = ""
    due: float = 0

    @property
    def points(self):
        return "turnout" in self.target

    def receive(self, message, now, delay):
        request = message.get("request", 0)
        if not request:
            self.request = 0
            self.desired = ""
        elif request != self.request:
            self.request = request
            self.desired = message["position"]
            self.due = now + delay
            print(f"CH {self.number} accepted {request} · {self.desired}", flush=True)

    def report(self, now):
        if self.desired and now >= self.due:
            if not self.stuck:
                self.value = self.desired
            self.desired = ""
        sample = {"number": self.number,
                  "value": "unknown" if self.lost or self.desired else self.value}
        if self.request:
            sample["ack"] = self.request
        return sample

    def set(self, command):
        if self.points and command in ("stuck", "free"):
            self.stuck = command == "stuck"
        elif command in ("lost", "restore"):
            self.lost = command == "lost"
        elif command == "unknown" or command in (
                ("normal", "reverse") if self.points else ("occupied", "clear")):
            self.value = command
        else:
            raise ValueError("Invalid command for this channel")


def exchange(port, credential, sequence, samples):
    # Always direct loopback. No redirects, cookies or proxy environment.
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        conn.request("POST", "/api/hub-peer", json.dumps({
            "sequence": sequence, "samples": samples,
        }), {"Content-Type": "application/json", "Authorization": "Bearer " + credential})
        response = conn.getresponse()
        if response.status != 200:
            raise ConnectionError(f"Server returned HTTP {response.status}")
        return json.loads(response.read(65536))
    finally:
        conn.close()


def commands(lines):
    for line in sys.stdin:
        lines.put(line.strip())
    lines.put("quit")


def run(args):
    if sys.stdin.isatty():
        code = getpass.getpass("One-use pairing code: ").strip()
    else:
        code = sys.stdin.readline().strip()
    if not code or not code.isascii() or not code.isprintable():
        raise ValueError("Missing pairing code")
    reply = exchange(args.port, code, 0, [])
    credential = reply.pop("secret")
    channels = {row["number"]: Channel(row["number"], row["target"])
                for row in reply["channels"]}
    for c in channels.values():
        # Simulated starting point only. Never infer an empty section.
        if c.points:
            c.value = "normal"
        print(f"CH {c.number} {json.dumps(c.target, ensure_ascii=True)} · {c.value}")
    print("Connected. Enter NUMBER VALUE, status or quit.", flush=True)
    lines = queue.Queue()
    threading.Thread(target=commands, args=(lines,), daemon=True).start()
    previous = None
    while True:
        now = time.monotonic()
        for row in reply["channels"]:
            channels[row["number"]].receive(row, now, args.delay)
        while not lines.empty():
            line = lines.get_nowait()
            if line == "quit":
                return
            if line == "status":
                previous = None
                continue
            try:
                number, command = line.split()
                channels[int(number)].set(command)
            except (KeyError, ValueError):
                print("Check channel and value. Use normal/reverse, stuck/free, "
                      "occupied/clear, lost/restore or unknown.", flush=True)
        samples = [c.report(now) for c in channels.values()]
        reply = exchange(args.port, credential, reply["sequence"], samples)
        if samples != previous:
            print("Reported", json.dumps(samples), flush=True)
            previous = samples
        time.sleep(0.4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--delay", type=float, default=1, help="throw delay in seconds (0–8)")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535 or not 0 <= args.delay <= 8:
        parser.error("check server port and delay")
    try:
        run(args)
    except KeyboardInterrupt:
        pass
    except (OSError, http.client.HTTPException, ValueError, KeyError):
        sys.exit("Connection failed or expired. Check the server and pair again in Devices.")


if __name__ == "__main__":
    main()
