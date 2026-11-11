# Local Docker recovery and PostgreSQL target

7 November 2026. Docker Desktop initially failed at the `dockerInference` Windows socket; the founder supplied the exact startup error. Installed Desktop was 4.59.0.217644. This is a local tool failure, not a Magnetron inference service.

Read [the related report in Docker's repository](https://github.com/docker/desktop-feedback/issues/448) and [official Desktop release notes](https://docs.docker.com/desktop/release-notes/). The report is user-provided reproduction evidence, not a universal fix guarantee.

Actions actually performed:

1. Stopped Desktop with its own CLI. Verified Docker frontend/backend processes had stopped.
2. Verified absolute paths remained under `C:\Users\prath\AppData\Local\Docker`. Preserved only the runtime-socket directory as `run.quarantine-20261107-060238`; no recursive deletion, factory reset, VHD, image, volume or business-data mutation.
3. Relaunch recreated its socket but did not make the engine available.
4. Downloaded Desktop 4.98.0 from the official Docker URL. SHA-256 matched the published Microsoft Winget manifest (`cd6273d9eaa4f07fa7593fc6813d37e1004381cebc3f26047a2554fa5db24388`), and Windows reported a valid Docker Inc. signature.
5. Handed license/admin prompts to the founder because the standard package command includes `--accept-license`. The founder confirmed the update and running engine.
6. Verified Desktop 4.98.0.245422 and Docker Engine 29.9.2. Explicit `desktop-linux` endpoint was `npipe:////./pipe/dockerDesktopLinuxEngine`; no ambient remote context was used.

The recovery succeeded after the founder's update. The quarantined runtime folder remains available; no automatic cleanup/deletion was performed. No diagnostics or support message was submitted anywhere.

PostgreSQL tests use the official PostgreSQL 18 Alpine image pinned at `sha256:123b17998ccaf47e53b502e8c6a1e79afd8f579c6f3eec83c563da026f957395`. The runner verifies the local named-pipe context, creates only an owned `magnetron-pg-…` container, binds database access to 127.0.0.1:55487, uses a generated process-local password, and stores database bytes in disposable container tmpfs. Credentials are never written to code or printed. Its exact owned container is removed in `finally`; no broad prune is used.

The first PostgreSQL run exposed an unquoted `offset` identifier in a check constraint. It was corrected in both the frozen migration and model, and all five PostgreSQL tests then passed. This demonstrates why SQLite tests alone were insufficient. No Neon database or production migration was involved.
