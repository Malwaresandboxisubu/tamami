import subprocess
import shlex
import json


def run_url_in_sandbox(url: str, mode: str = "safe", timeout: int = 20) -> dict:
    """
    mode:
      - safe      -> ağ kapalı
      - connected -> ağ açık (kısıtlı)
    """

    if mode == "connected":
        network_flag = ""
        allow_fetch = "-e ALLOW_FETCH=true"
    else:
        network_flag = "--network=none"
        allow_fetch = ""

    command = (
        f"docker run --rm "
        f"{network_flag} "
        f"--read-only "
        f"--memory=256m "
        f"--cpus=0.5 "
        f"{allow_fetch} "
        f"url-sandbox {shlex.quote(url)}"
    )

    try:
        proc = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Sandbox timeout"
        }

    if proc.returncode != 0:
        return {
            "success": False,
            "error": proc.stderr.strip()
        }

    try:
        data = json.loads(proc.stdout)
        return {
            "success": True,
            "data": data
        }
    except json.JSONDecodeError:
        return {
            "success": False,
            "error": "JSON parse edilemedi",
            "raw_output": proc.stdout
        }
