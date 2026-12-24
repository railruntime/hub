# Layout hub roadmap

## Now

Exercise [local process pairing](README.md#connect-a-local-process-to-dispatcher), independent point reports and timeout recovery with Dispatcher.

Run the host-only [turnout bench](README.md) and compare its decisions with the shared example in the protocol repository. Exercise a stuck turnout, occupied block, stale feedback, lost acknowledgement and reconnect.

## Next

- Rehearse the same cases in an optional server simulation. Preserve existing route checks and display requested and reported positions independently.
- Review stable bindings, peer identity, sample age, restart recovery and loss of supervision. Test replacement and backup restore before connecting a physical peer.
- Define independent local restrictions and emergency behavior before any hardware outputs. Actuator selection, sensing, transport, timing and control authority remain open.

[Current ecosystem priorities](https://github.com/railruntime/architecture/blob/main/ROADMAP.md)
