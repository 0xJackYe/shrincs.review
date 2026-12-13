"""Compile all local Lean proofs in a disposable output directory."""
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent


def main():
    lean = os.environ.get("LEAN", "lean")
    with tempfile.TemporaryDirectory() as temp:
        env = dict(os.environ, LEAN_PATH=temp)
        for name in ("Counters", "Intent", "Recovery", "Wallet", "Merkle", "Index", "Blocks"):
            command = [lean, "-j1", "-M1000", "-DwarningAsError=true",
                       "-o", str(Path(temp) / (name + ".olean")), name + ".lean"]
            result = subprocess.run(command, env=env, cwd=HERE, text=True,
                                    stdout=subprocess.PIPE)
            output = result.stdout
            print(output, end="")
            result.check_returncode()
            if "sorryAx" in output:
                raise RuntimeError("Incomplete proof")


if __name__ == "__main__":
    main()
