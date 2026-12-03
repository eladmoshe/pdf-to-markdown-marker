"""Smoke-test the installed local launchers without submitting a document."""
import argparse
import json
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PORTS = (3000, 8000)


def listeners(port):
    result = subprocess.run(
        ["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-Fn"],
        capture_output=True,
        text=True,
        check=False,
    )
    return {line[1:] for line in result.stdout.splitlines() if line.startswith("n")}


def check_launcher(script):
    for port in PORTS:
        if listeners(port):
            raise RuntimeError(f"Port {port} is already in use")

    with tempfile.TemporaryFile() as output:
        process = subprocess.Popen(
            ["bash", script],
            cwd=ROOT,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            deadline = time.monotonic() + 60
            while True:
                try:
                    with urlopen("http://127.0.0.1:8000/health", timeout=2) as response:
                        assert json.load(response)["status"] == "healthy"
                    frontend = Request("http://127.0.0.1:3000/", headers={"Accept": "text/html"})
                    with urlopen(frontend, timeout=2) as response:
                        assert response.status == 200
                    break
                except (URLError, TimeoutError):
                    if process.poll() is not None or time.monotonic() >= deadline:
                        output.seek(max(0, output.tell() - 4000))
                        raise RuntimeError(output.read().decode(errors="replace"))
                    time.sleep(0.25)

            for port in PORTS:
                assert listeners(port) == {f"127.0.0.1:{port}"}
            try:
                urlopen("http://127.0.0.1:3000/api/convert/transport-smoke", timeout=2)
            except HTTPError as error:
                assert error.code == 404
                assert error.headers.get_content_type() == "application/json"
                assert "detail" in json.load(error)
            else:
                raise AssertionError("Missing conversion job did not return an API 404")
        finally:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            process.wait(timeout=10)

    print(f"{script}: loopback listeners, frontend, backend health and API proxy verified")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run this smoke test without Python's -O option")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "launcher", nargs="?", choices=("start-dev.sh", "start-prod.sh")
    )
    args = parser.parse_args()
    launchers = (args.launcher,) if args.launcher else ("start-dev.sh", "start-prod.sh")
    for launcher in launchers:
        check_launcher(launcher)
