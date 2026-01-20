import subprocess
import sys

def run():
    subprocess.run(
        [
            sys.executable, "-m", "streamlit", "run",
            "streamlit_app.py",
            "--server.port", "8501",
        ],
    )


if __name__ == "__main__":
    run()
