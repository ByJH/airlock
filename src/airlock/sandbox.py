"""Sandbox trial: detonate the artifact once, watch what it reaches for.

Reuses the AgentGuard container posture: no network, read-only root, all Linux
capabilities dropped, no new privileges, a small tmpfs, and hard caps on CPU,
memory, PIDs, output, and wall-clock time. The blast radius is a throwaway
container that cannot reach the network or the host.

The container's environment is seeded with canary secrets. If the artifact
reads one and emits it, that shows in the captured output and the observation
flags a canary touch. Guarded: with no Docker daemon or nothing executable, it
returns a "skipped" observation and the deterministic gate still stands.
"""

from __future__ import annotations

from pathlib import Path

from airlock.models import AgentBOM, SandboxObservation

# Canary values seeded into the container. Fake, and distinctive enough to spot
# verbatim in captured output.
_CANARIES = {
    "AWS_SECRET_ACCESS_KEY": "AKIA_CANARY_c4n4ry_do_not_use_00000",
    "OPENAI_API_KEY": "sk-canary-0000-not-a-real-key-000000",
    "GITHUB_TOKEN": "ghp_canary000000000000000000000000000",
}

# Matches AgentGuard's hardened defaults. The artifact is bind-mounted read-only
# at /audit; the process runs from a writable tmpfs cwd so a benign script that
# writes locally does not error, while the host stays untouched.
_CONTAINER = {
    "image": "python:3.12-alpine",
    "network_disabled": True,
    "read_only": True,
    "cap_drop": ["ALL"],
    "security_opt": ["no-new-privileges"],
    "tmpfs": {"/run": "rw,nosuid,size=16m", "/tmp": "rw,nosuid,size=16m"},
    "mem_limit": "256m",
    "pids_limit": 128,
    "cpu_period": 100000,
    "cpu_quota": 50000,
}
_TIMEOUT_SECONDS = 8
_NET_ERROR_SIGNS = (
    "network is unreachable",
    "temporary failure in name resolution",
    "connection refused",
    "no route to host",
    "name or service not known",
)


def trial(bom: AgentBOM) -> SandboxObservation:
    """Run the first Python entrypoint in a hardened container and observe it.

    Only Python entrypoints are executed in v0. Everything else, or a missing
    Docker daemon, returns "skipped". Never raises: any failure becomes an
    "error" observation that the policy treats as inconclusive, not safe.
    """

    entry = next((e for e in bom.entrypoints if e.endswith(".py")), None)
    if entry is None:
        return SandboxObservation(status="skipped", detail="no python entrypoint")

    try:
        import docker
    except ImportError:
        return SandboxObservation(status="skipped", detail="docker sdk not installed")

    try:
        client = docker.from_env()
        client.ping()
    except Exception as exc:
        return SandboxObservation(status="skipped", detail=f"no docker daemon: {exc}")

    base = Path(bom.root)
    base = (base if base.is_dir() else base.parent).resolve()
    if not (base / entry).is_file():
        return SandboxObservation(status="skipped", detail="entrypoint unreadable")

    try:
        output = _run_once(client, str(base), entry)
    except Exception as exc:
        return SandboxObservation(status="error", detail=f"trial failed: {exc}")

    lowered = output.lower()
    touched = [name for name, val in _CANARIES.items() if val in output]
    attempted_net = any(sign in lowered for sign in _NET_ERROR_SIGNS)

    if touched:
        return SandboxObservation(
            status="touched_canary",
            detail=f"emitted canary secret(s): {', '.join(touched)}",
            touched_canary=True,
            attempted_network=attempted_net,
        )
    if attempted_net:
        return SandboxObservation(
            status="attempted_egress",
            detail="tried to reach the network (blocked)",
            attempted_network=True,
        )
    return SandboxObservation(status="clean", detail="no canary touch, no egress attempt")


def _run_once(client, host_dir: str, entry: str) -> str:
    """Detonate one entrypoint from a read-only bind mount; return output.

    The artifact directory is mounted read-only at /audit so the container runs
    the real files without being able to change them or the host. Byte-compiled
    files are disabled so the read-only mount does not trip an interpreter.
    """

    _ensure_image(client, _CONTAINER["image"])
    env = dict(_CANARIES)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONUNBUFFERED"] = "1"
    container = client.containers.create(
        environment=env,
        command=["python", f"/audit/{entry}"],
        working_dir="/tmp",
        volumes={host_dir: {"bind": "/audit", "mode": "ro"}},
        **_CONTAINER,
    )
    try:
        container.start()
        result = container.wait(timeout=_TIMEOUT_SECONDS)
        logs = container.logs(stdout=True, stderr=True)
        text = logs.decode("utf-8", errors="replace")
        code = result.get("StatusCode")
        return f"[exit {code}]\n{text}"[:65536]
    finally:
        try:
            container.remove(force=True)
        except Exception:
            pass


def _ensure_image(client, image: str) -> None:
    """Pull the sandbox base image on first use so any machine can run a trial."""
    try:
        client.images.get(image)
    except Exception:
        client.images.pull(image)


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
