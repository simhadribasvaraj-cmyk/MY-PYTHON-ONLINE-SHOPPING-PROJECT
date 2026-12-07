import os
import subprocess
import sys
from pathlib import Path


def main():
    project_dir = Path(__file__).resolve().parent
    python = sys.executable
    cli_process = None
    gui_process = None

    try:
        if os.name == "nt":
            cli_process = subprocess.Popen(
                [python, "main.py"],
                cwd=project_dir,
                creationflags=subprocess.CREATE_NEW_CONSOLE,
            )
        else:
            cli_process = subprocess.Popen(
                [python, "main.py"],
                cwd=project_dir,
                start_new_session=True,
            )

        gui_process = subprocess.Popen(
            [python, "app.py"],
            cwd=project_dir,
        )
        gui_process.wait()
    except FileNotFoundError as exc:
        raise SystemExit(f"Unable to start the application: {exc}")
    finally:
        if cli_process is not None and cli_process.poll() is None:
            cli_process.terminate()


if __name__ == "__main__":
    main()
