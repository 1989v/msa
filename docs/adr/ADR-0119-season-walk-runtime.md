<!-- source: portal-fe/public/games/_src/season-walk/server.mjs -->
# ADR-0119: Season Walk standalone runtime

- Status: Accepted, 2026-12-14.
- Related: ADR-0019, ADR-0031, ADR-0104.

## Decision

Run the approved seasonal 3D walk in a dedicated Node 24 container from the private games submodule, under `_src/season-walk`. Serve only its public directory at `/games/season-walk/`; keep the existing frontend and relative `/api/lanterns` protocol. Bundle Three.js and its license under the same prefix. No preview directories or unrelated game files are served.

A single process owns three isolated venue rooms (namgang, hangang, cheonggye). Flights expire after 180 seconds and presence after 8 seconds. Each room has at most 256 flights, 128 visitors and bounded rate counters. Only public UUID, position, appearance and lantern design travel to the server; private wish text remains in the browser. Room state, rate counters and transient source addresses stay in memory, never in files, logs or a database. Restarting discards all transient room state. No platform account or backend dependency is added.

Production enforces the configured exact public origin and Host. Request bodies are JSON, limited to 2048 bytes; paths, static extensions, symlink containment, payload keys and request rates are validated. The ingress overwrites X-Real-IP; the app trusts a valid IP in that header only when its public origin is configured, with a dedicated NetworkPolicy restricting inbound traffic to ingress-nginx. X-Forwarded-For is never used. Health endpoints remain available for kubelet probes. No request logging or telemetry is added. Existing browser weather requests to Open-Meteo remain as approved runtime behavior; the Node server makes no outbound requests.

OCI uses one replica with Recreate so two independently owned rooms never overlap. The container runs without root, disk writes, elevated capabilities or service account tokens; resource limits and live/ready probes constrain the runtime. A dedicated TLS ingress routes only game.1989v.com and this prefix, using existing origin-pull protection.

CI compares the pinned private games revisions. Changes confined to `_src/season-walk/` build only season-walk; mixed public game changes retain their existing portal-fe/woodland builds and public declaration handling. The image workflow writes the image tag automatically. Source/workflow publication precedes activation of the OCI resources so Argo never starts an image that has not been built.

## Consequences

Visitors in the same venue see transient public lanterns and presence across clients. Deployment interrupts those rooms briefly and clears them; there is no persistent shared state or horizontal scaling. This direct URL is intentionally separate from the public game catalog. The existing portal, Woodland runtime and their deployment behavior are preserved.
