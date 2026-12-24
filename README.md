# RailRuntime — Layout hub

Coordinate embedded devices and enforce local movement restrictions independently of server availability.

## Status

A desktop simulation exercises one turnout and one block shared by the main and siding routes. No hardware, server connection or embedded firmware is required. It issues no physical commands and provides no train protection.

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
