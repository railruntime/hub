# RailRuntime — Layout hub

Coordinate embedded devices and enforce local movement restrictions independently of server availability.

## Status

A desktop simulation exercises one turnout and one block shared by the main and siding routes. No hardware, server connection or embedded firmware is required. It issues no physical commands and provides no train protection.

## Connect a local process to Dispatcher

Use Python 3.10+ and a matching native RailRuntime server on the same computer. In **Devices → Layout hubs**, assign channels, resolve wiring changes and reset simulation faults and detector timers. Disconnect the hub and select **Pair local process** as an administrator.

```sh
python3 -B peer.py --port 8080 --delay 1
```

Paste the private code at the prompt within two minutes. The delay controls simulated throw time in seconds (0–8). The process prints its channel assignments. Each new run starts points at normal and detectors at unknown.

For a turnout on channel 1 and a detector on channel 2, enter one command per line.

| Input | Effect |
| --- | --- |
| `2 clear`, `2 occupied` | Report a section reading |
| `1 stuck`, `1 free` | Hold the old position during throws or allow future throws |
| `1 normal`, `1 reverse` | Set simulated point feedback directly |
| `2 lost`, `2 restore` | Hide or restore feedback on either kind of channel |
| `2 unknown` | Set an indeterminate reading on either kind of channel |
| `status`, `quit` | Print the next snapshot or stop polling |

Try a throw in Dispatcher with the points stuck. Check the actual position after acknowledgement. Quit and wait five seconds for unknown readings. Pair again with a fresh code to recover. **Reconnect** selects the server's built-in simulator. See the protocol repository's `HUB_PEER.md` for the local exchange.

## Try a stuck turnout

With Python 3.10 or newer, run these commands from this repository.

```sh
python3 -B bench.py --demo
python3 -B -m unittest -v
python3 -B bench.py
```

The demo emits a JSON trace. In the interactive bench, paste these lines together to avoid the ten-second timeout.

```text
bind
points normal
block clear
request siding
ack
points normal
block clear
start
request main
points reverse
block clear
start
```

The first start fails because the turnout stayed normal. The siding reservation also blocks the main route. The second start records permission only after fresh reverse and clear readings. Both sensors then require another observation before manual release.

Try `disconnect`, then `bind`. Even fresh readings cannot resume the interrupted route. Enter `points reverse`, `block clear` and `release` to free it. Use `status` to see expiry and `quit` to exit. State lives only in memory.

The protocol repository contains the proposed TURNOUT.md semantics and turnout.jsonl trace. The session models one explicitly bound peer. Authentication, delayed delivery and persistent recovery remain open.

[Component roadmap](ROADMAP.md) · [System proposal](https://github.com/railruntime/architecture/blob/main/SYSTEM_CONTEXT.md) · [Contributing](https://github.com/railruntime/.github/blob/main/CONTRIBUTING.md)

## License

[![License: GPL-3.0-only](https://img.shields.io/badge/license-GPL--3.0--only-blue.svg)](LICENSE)

RailRuntime firmware and supporting code are licensed under [GNU GPL version 3 only](LICENSE) (`GPL-3.0-only`). No linking exception is granted. Review the exact SDK, radio libraries and corresponding source before distributing a binary. See the [firmware checklist](https://github.com/railruntime/architecture/blob/main/LICENSE_REVIEW.md#firmware-distribution).

General documentation, including this README, is [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt). Third-party materials retain their own terms. See the [brand policy](https://github.com/railruntime/branding/blob/main/BRAND_USAGE.md) for names and marks.
