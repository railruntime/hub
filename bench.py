"""Run the turnout rehearsal with Python 3.10+."""
import argparse
import json

from turnout import Trial

HELP = """bind | disconnect | status | quit
points normal|reverse|unknown    block clear|occupied|unknown
request main|siding             ack | start | release
report SESSION SNAPSHOT points|block SEQUENCE VALUE
Wait ten seconds to expire readings. Press Enter to refresh status."""

DEMO = """bind
points normal
block clear
request siding
ack
request main
points normal
block clear
start
points reverse
start
block occupied
release
disconnect
bind
report 1 3 block 2 clear
points reverse
block clear
start
release"""


def execute(trial, line):
    match line.split():
        case ["bind"]:
            trial.bind()
        case ["disconnect"]:
            trial.disconnect()
        case ["request", route]:
            return trial.request(route)
        case ["ack"]:
            return trial.acknowledge(trial.session, trial.request_id)
        case ["points" | "block" as key, value]:
            return trial.observe(key, value)
        case ["report", session, snapshot, key, seq, value]:
            trial.report(int(session), int(snapshot), key, int(seq), value)
        case ["start"]:
            trial.start()
        case ["release"]:
            trial.release()
        case [] | ["status"]:
            pass
        case _:
            raise ValueError(HELP)


def step(trial, line):
    result = {"action": line}
    try:
        event = execute(trial, line)
        if event:
            result["event"] = event
    except ValueError as error:
        result["rejected"] = str(error)
    result["status"] = trial.status()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="print JSON lines")
    trial = Trial()
    if parser.parse_args().demo:
        for line in DEMO.splitlines():
            print(json.dumps(step(trial, line)))
        return
    print(HELP)
    while True:
        try:
            line = input("> ").strip()
        except (KeyboardInterrupt, EOFError):
            break
        if line == "quit":
            break
        result = step(trial, line)
        if "rejected" in result:
            print("Rejected:", result["rejected"])
        if "event" in result:
            print(result["event"])
        print("  ".join(f"{key}={value if value is not None else '-'}" for key, value in result["status"].items()))


if __name__ == "__main__":
    main()
