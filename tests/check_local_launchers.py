"""Smoke-test the installed local launchers without submitting a document."""
import argparse
import json
import os
import signal
import subprocess
import tempfile
import time
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
PORTS = (3000, 8000)
open_loopback = build_opener(ProxyHandler({})).open


def listeners(port):
    result = subprocess.run(
        ["lsof", "-w", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-Fn"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode not in (0, 1) or result.stderr:
        raise RuntimeError(f"lsof could not check port {port}: {result.stderr}")
    return {line[1:] for line in result.stdout.splitlines() if line.startswith("n")}


def signal_group(process, sig):
    try:
        os.killpg(process.pid, sig)
    except ProcessLookupError:
        pass


def wait_for_ports_to_close(timeout):
    deadline = time.monotonic() + timeout
    while any(listeners(port) for port in PORTS):
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.1)
    return True


def stop_launcher(process):
    signal_group(process, signal.SIGTERM)
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        signal_group(process, signal.SIGKILL)
        process.wait(timeout=5)
    if not wait_for_ports_to_close(5):
        signal_group(process, signal.SIGKILL)
        if not wait_for_ports_to_close(5):
            raise RuntimeError("Launcher ports remain in use after shutdown")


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
                    with open_loopback("http://127.0.0.1:8000/health", timeout=2) as response:
                        assert json.load(response)["status"] == "healthy"
                    frontend = Request("http://127.0.0.1:3000/", headers={"Accept": "text/html"})
                    with open_loopback(frontend, timeout=2) as response:
                        assert response.status == 200
                    break
                except (URLError, OSError, HTTPException) as error:
                    if isinstance(error, HTTPError):
                        error.close()
                    if process.poll() is not None or time.monotonic() >= deadline:
                        output.seek(max(0, output.tell() - 4000))
                        raise RuntimeError(output.read().decode(errors="replace"))
                    time.sleep(0.25)

            for port in PORTS:
                assert listeners(port) == {f"127.0.0.1:{port}"}
            with open_loopback("http://127.0.0.1:8000/openapi.json", timeout=2) as response:
                assert "/api/convert" in json.load(response)["paths"]
            try:
                with open_loopback("http://127.0.0.1:3000/api/convert/transport-smoke", timeout=2):
                    raise AssertionError("Missing conversion job did not return an API 404")
            except HTTPError as error:
                with error:
                    assert error.code == 404
                    assert error.headers.get_content_type() == "application/json"
                    assert "detail" in json.load(error)
        finally:
            stop_launcher(process)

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
