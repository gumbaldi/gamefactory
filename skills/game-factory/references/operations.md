# Deployment, maintenance and security

Use this when a game offers anything over a network. New security holes are found every day. The goal: one command deploys the game, and one sentence to any agent ("please fix all current security issues") gets it patched, tested and reported.

| Game | What is needed |
|---|---|
| Static browser game (files only) | One small web server container, TLS in front, one short operations page |
| Multiplayer, server decides the state | The same, plus limits on clients and updates between matches |
| High-score or account service | The same, plus data: backup, restore, privacy |
| Offline game from a store | No server part: not needed. Still list engine and libraries, watch their advisories and ship an update when a hole matters |

## Have fewer parts

Every part you add has to be patched for years. Prefer static files. Add no database, no accounts and no personal data unless the game needs them. Every library and every extra service needs a reason.

## The IT operations role

IT operations is asked at the concept: where does the game run, which data does it keep, how does a fix reach players, what does it cost, who does the work? Before each release it reviews the result against [the list below](#review-before-release). It does not approve its own work: someone else checks, or you say that nobody did. A small project does this as a step, without an extra agent.

## The operations page

Copy the [template](operations-template.md) into the game as `docs/operations.md`, unless the project has its own form. It holds the inventory, the exact commands and the patch routine, for an agent that does not have these skills. Link it from the game's entry point (`AGENTS.md` or the file it already uses) with a line such as "Deployment, updates and security fixes: `docs/operations.md`". Without this link the one-sentence request does not work. Try every command once on a separate test copy with its own name, port and data, or mark it as not run. On the live host, start, restore, stop and roll back only with the owner's permission.

## Deploy

- **One command** builds and starts everything. A Compose file is the default for one host. A game does not need a cluster. Keep to common Compose features, so that rootless engines (Podman, rootless Docker) can run it too.
- **Configuration and secrets** come from outside the image: environment variables or mounted files. Never put a secret into the image, a build argument or the repository. List the names of the secrets on the page, not their values.
- **TLS** (encrypted HTTPS and WSS) ends at a reverse proxy in front. Publish the game port only to the proxy, for example `127.0.0.1:8080:8080`. A published port can get past the host firewall. Docker before version 28 can also expose a port bound to `127.0.0.1` to the local network. A proxy that runs in a container shares a container network with the game instead.
- **Health check:** a cheap request that fails when the game cannot serve players. Put it in the Compose file: some engines ignore it in an image. An engine restarts a container that exits, not necessarily an unhealthy one, so someone must look. Check that the game comes back after a restart of the host: rootless Podman needs its `podman-restart` service and a user session that stays active.
- **Logs** go to standard output, without secrets and with as little about players as possible. Limit their size.
- **Data** lives in a named volume, never in the container. Back it up before every change that touches it and keep a copy on another machine. A backup counts only after one restore has been tried.
- **Rollback:** give every release its own image tag and keep the previous one. New data formats must stay readable by the previous version, or the rollback needs the backup.
- **Matches in memory** end at a restart. Deploy at a quiet time, or stop new matches first and wait.

## Harden the container

| Setting | Why |
|---|---|
| Small, maintained base image with a version tag and a digest (the fingerprint of one exact build) | Fewer packages with holes; every build uses the same base |
| Multi-stage build | Compilers and package managers stay out of the running image. Some runtime images bring their own package manager: remove it or choose a smaller variant |
| Non-root user | A break-in does not start as administrator |
| Read-only file system, `tmpfs` for temporary files | An attacker cannot replace the program |
| Drop all capabilities (special root rights), `no-new-privileges` | No way back to more rights |
| Limits for memory, processor and process count | One flood does not take the host down |
| Only the needed port; never the container engine's socket | The socket gives control of the whole host |

Do not switch off the engine's default security profile. Check in the running container: a rootless engine can report limits that the host does not enforce. Write on the page what is missing.

A digest freezes the base image, including its holes. So renew the digest and rebuild regularly, **even when the game did not change**. Keep build and test dependencies out of the running image, and build with exactly the versions in the lock file (`npm ci`, or a requirements file with hashes).

## Browser games

- **Headers:** `X-Content-Type-Options: nosniff`, a `Content-Security-Policy` that allows only your own sources and says in `frame-ancestors` who may embed the game (WebAssembly also needs `'wasm-unsafe-eval'` in `script-src`), and `Referrer-Policy`. The proxy adds `Strict-Transport-Security` once HTTPS works everywhere.
- **Threaded web exports** need [cross-origin isolation](https://web.dev/articles/coop-coep): `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`. Then files from other sites load only if those sites allow it. Test in the browser that `crossOriginIsolated` is `true`.
- **Cache rules** must let a patched build reach players. Send `Cache-Control: no-cache` (ask again before use) for the start page and every file with a fixed name. Cache for a long time only files whose name changes with their content. A service worker can keep an old build alive: test the update.
- **The engine is part of your game.** A web export carries the engine's runtime. A hole in it is fixed by updating the engine and its export templates, then exporting again.
- **Never trust the browser client.** The server checks every message: size, format, rate, allowed action. It limits connections per address and in total, rooms and idle time, and checks the `Origin` header of WebSockets. Behind a proxy, take the client address only from your own proxy. A score sent by a client can be faked: check plausibility and tell the owner what that does not catch. See [network](network.md#transport-and-queues).

## Keep it patched

The [template](operations-template.md) holds the routine, the urgency table and the steps after a break-in.

- **Inventory** everything that can have a hole, also what no tool sees: the engine inside an export, code copied into the repository, the reverse proxy, the host.
- **Scan the image, not only your libraries.** A library audit does not see the system packages of the base image, and an image scan may not see the runtime itself. Even the newest base image can lag behind its distribution.
- **Release lines end.** A runtime that gets no more fixes is a hole that no patch closes. Note the end date.
- **Separate security patches from feature upgrades,** one kind of change per commit, so that a rollback removes only what broke.
- **A clean scan is not proof of safety.** It says nothing about your own code or a wrong setting. Name what was not checked.

### Scanners and bots

A scanner reports known holes, for example [OSV-Scanner](https://google.github.io/osv-scanner/) or Grype, or the package manager's own audit (`npm audit`). Without installing anything, [OSV](https://google.github.io/osv.dev/post-v1-query/), an open database of known holes, answers for one package and version. An update bot such as Dependabot or Renovate proposes updates; they get the same tests as any other change.

These tools can be attacked too. In March 2026 releases, images and CI tags of the scanner Trivy [were replaced with ones that stole secrets](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) (CVE-2026-33634). So:

- pin a tool to a version **and** a checksum or digest, not to a tag that can move,
- run it without credentials and without the container engine's socket,
- check a serious finding against a second source,
- do not take a release on its first day, unless it is the fix you urgently need.

### Regular check

Suggest a rhythm, for instance monthly and at once for urgent news, and a reminder: a calendar entry, a scheduled job that opens an issue, code host alerts or release feeds. Set up only what the owner asks for.

## Review before release

- One command builds and starts from a fresh clone.
- Settings of [the table above](#harden-the-container) are checked in the running container, not only in the file.
- No secret in repository, image or log. Only the needed port is reachable.
- Health check, restart with data, backup with restore, and rollback were tried.
- A patched build reaches a browser that has the old one.
- The operations page is linked, its commands work, and its last check has a date.

## Sources

In our own words from the [OWASP Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html) (CC BY-SA 4.0), [Docker's build practices](https://docs.docker.com/build/building/best-practices/) and the [Podman documentation](https://docs.podman.io/en/latest/). Tools change: check their current documentation.
