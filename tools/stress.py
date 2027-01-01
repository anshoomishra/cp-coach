"""Compare problems/ID/sol.py with brute.py on random small inputs made by gen.py.

    python tools/stress.py ID [--trials 300] [--timeout 5]
    python tools/stress.py ID --time input.txt     time sol.py on one file

gen.py is called as: gen.py SEED SIZE, and prints one input.
"""
import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(path, args=(), stdin="", timeout=5):
    try:
        r = subprocess.run([sys.executable, str(path), *map(str, args)], input=stdin,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, f"timed out after {timeout}s"
    return (r.stdout.split(), None) if r.returncode == 0 else (None, r.stderr.strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id")
    ap.add_argument("--trials", type=int, default=300)
    ap.add_argument("--timeout", type=float, default=5)
    ap.add_argument("--time", metavar="FILE")
    a = ap.parse_args()
    folder = ROOT / "problems" / a.id
    sol, brute, gen = (folder / n for n in ("sol.py", "brute.py", "gen.py"))
    if a.time:
        data = Path(a.time).read_text()
        t = time.perf_counter()
        _, err = run(sol, stdin=data, timeout=max(a.timeout, 30))
        print(err or f"{time.perf_counter() - t:.2f}s (includes Python startup)")
        sys.exit(bool(err))
    for f in (sol, brute, gen):
        if not f.exists():
            sys.exit(f"Missing {f}")
    worst = None
    for seed in range(a.trials):
        size = 1 + seed * 8 // a.trials
        r = subprocess.run([sys.executable, str(gen), str(seed), str(size)], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"gen.py failed:\n{r.stderr}")
        data = r.stdout
        if worst and len(data) >= len(worst[0]):
            continue
        want, err = run(brute, stdin=data, timeout=a.timeout)
        if err:
            sys.exit(f"brute.py failed: {err}\nInput:\n{data}")
        if not want:
            sys.exit("brute.py printed nothing. Write the brute force first.")
        got, err = run(sol, stdin=data, timeout=a.timeout)
        if err or got != want:
            worst = (data, " ".join(want), err or " ".join(got))
    if worst:
        print(f"MISMATCH. Smallest failing input found:\n{worst[0]}\nExpected: {worst[1]}\nGot: {worst[2]}")
        sys.exit(1)
    print(f"OK: {a.trials} random tests agree. This is evidence, not a proof.")


if __name__ == "__main__":
    main()
