"""Progress tracker for the CP coach. The state file is rewritten atomically on every call."""
import argparse
import datetime as dt
import json
import os
import random
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "coach" / "state.json"
STEPS = ["Restate", "Small cases", "Brute force", "Pattern", "Generalize",
         "Prove", "Code and stress test", "Reflect"]
INTERVALS = [1, 3, 7, 21, 60]
GATE_SIZE = 3


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_state():
    if STATE.exists():
        return load_json(STATE)
    return {"stage": 0, "current": None, "done": {}, "gate": None, "gate_seen": [], "contests": []}


def save_state(state):
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, STATE)


def today():
    return dt.date.today()


def curriculum():
    return load_json(ROOT / "coach" / "curriculum.json")["stages"]


def find_problem(pid):
    for stage in curriculum():
        for p in stage["problems"]:
            if p["id"] == pid:
                return p
    sys.exit(f"Unknown problem id: {pid}")


def need_current(state):
    if not state["current"]:
        sys.exit("No problem in progress. Run: next")
    return state["current"]


def journal(pid, text):
    with open(ROOT / "journal" / f"{pid}.md", "a", encoding="utf-8", newline="\n") as f:
        f.write(text)


def due_reviews(state):
    return sorted(pid for pid, d in state["done"].items()
                  if d["due"] and dt.date.fromisoformat(d["due"]) <= today())


def next_problem(state):
    for p in curriculum()[state["stage"]]["problems"]:
        if p["id"] not in state["done"]:
            return p
    return None


def cmd_status(state, args):
    stages = curriculum()
    stage = stages[state["stage"]]
    solved = sum(p["id"] in state["done"] for p in stage["problems"])
    print(f"Stage {state['stage']}: {stage['name']} ({solved}/{len(stage['problems'])} problems)")
    cur = state["current"]
    if cur:
        p = find_problem(cur["id"])
        print(f"\nIN PROGRESS: {p['id']} - {p['title']}  {p['where']}")
        print(f"Step {cur['step']}/8: {STEPS[cur['step'] - 1]} | hints used: {cur['hints']}")
        for a in cur["answers"]:
            print(f"  [{a['step']}. {STEPS[a['step'] - 1]}] {a['answer']}")
        print(f"OPEN QUESTION: {cur['ask'] or '(none saved)'}")
    if state["gate"]:
        print("\nGATE: " + ", ".join(f"{g['id']}={g['result'] or 'open'}" for g in state["gate"]))
    due = due_reviews(state)
    print(f"\nReviews due: {', '.join(due) or 'none'}")
    topics = {}
    for s in stages:
        for p in s["problems"]:
            if p["id"] in state["done"]:
                topics.setdefault(p["topic"], []).append(state["done"][p["id"]]["score"])
    for topic, scores in topics.items():
        print(f"Mastery {topic}: {sum(scores) // len(scores)}/100")
    print(f"Contests logged: {len(state['contests'])}")


def cmd_next(state, args):
    if state["current"]:
        sys.exit(f"{state['current']['id']} is still in progress. Finish it first.")
    p = find_problem(args.id) if args.id else next_problem(state)
    if p is None:
        sys.exit("Every problem in this stage is done. Run: gate")
    if p["id"] in state["done"]:
        sys.exit(f"{p['id']} is already done. Use review for it.")
    folder = ROOT / "problems" / p["id"]
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("sol.py", "brute.py"):
        if not (folder / name).exists():
            shutil.copy(ROOT / "templates" / "main.py", folder / name)
    state["current"] = {"id": p["id"], "step": 1, "hints": 0, "ask": "", "answers": [],
                        "started": today().isoformat()}
    save_state(state)
    journal(p["id"], f"# {p['title']}\n\n{p['where']}\n\nStarted {today()}\n")
    print(f"Started {p['id']} - {p['title']}\nStatement: {p['where']}\nFolder: {folder}")


def cmd_save(state, args):
    """Reads JSON on stdin: {"step": next step 1-8, "answer": what they said, "ask": next question}"""
    cur = need_current(state)
    data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    step = int(data.get("step", cur["step"]))
    if not 1 <= step <= 8:
        sys.exit("step must be 1-8")
    if not data.get("ask"):
        sys.exit("ask is required: it is the question shown on resume")
    answer = data.get("answer")
    answered = cur["step"]
    if answer:
        cur["answers"].append({"step": answered, "answer": answer})
    cur["step"], cur["ask"] = step, data["ask"]
    save_state(state)
    if answer:
        journal(cur["id"], f"\n## {answered}. {STEPS[answered - 1]}\n\n{answer}\n")
    print(f"Saved: step {step}/8 ({STEPS[step - 1]})")


def cmd_hint(state, args):
    cur = need_current(state)
    if cur["hints"] >= 4:
        sys.exit("All 4 hint levels are used.")
    cur["hints"] += 1
    save_state(state)
    print(f"Hint level {cur['hints']}/4 recorded")


def cmd_finish(state, args):
    cur = need_current(state)
    if args.result == "solved" and cur["step"] != 8:
        sys.exit("A solved problem must reach step 8 (Reflect) first.")
    score = 100 - 15 * cur["hints"] if args.result == "solved" else 30
    due = (today() + dt.timedelta(days=INTERVALS[0])).isoformat()
    state["done"][cur["id"]] = {"result": args.result, "score": score, "hints": cur["hints"],
                                "mistake": args.mistake, "level": 0, "due": due,
                                "finished": today().isoformat()}
    state["current"] = None
    save_state(state)
    journal(cur["id"], f"\nResult: {args.result}, score {score}. Mistake type: {args.mistake}\n")
    print(f"{cur['id']}: {args.result}, score {score}, first review {due}")


def cmd_review(state, args):
    d = state["done"].get(args.id) or sys.exit(f"{args.id} is not finished yet.")
    if args.result == "pass":
        d["level"] += 1
        d["score"] = min(100, d["score"] + 10)
    else:
        d["level"] = 0
        d["score"] = max(0, d["score"] - 20)
    d["due"] = None if d["level"] >= len(INTERVALS) else \
        (today() + dt.timedelta(days=INTERVALS[d["level"]])).isoformat()
    save_state(state)
    print(f"{args.id}: next review {d['due'] or 'never, retired'}")


def cmd_gate(state, args):
    if not args.id:
        if next_problem(state):
            sys.exit("Finish this stage's problems before its gate.")
        gate = state["gate"] or []
        if not gate or any(g["result"] for g in gate):
            pool = [p for p in load_json(ROOT / "coach" / "gate_pool.json")[state["stage"]]
                    if p["id"] not in state["gate_seen"]]
            if len(pool) < GATE_SIZE:
                sys.exit("Gate pool is used up; add problems to coach/gate_pool.json.")
            state["gate"] = [dict(p, result=None) for p in random.sample(pool, GATE_SIZE)]
            state["gate_seen"] += [g["id"] for g in state["gate"]]
            save_state(state)
        for g in state["gate"]:
            print(f"{g['id']} - {g['title']}  {g['where']}")
        return
    g = next((g for g in state["gate"] or [] if g["id"] == args.id), None)
    if g is None or args.result is None:
        sys.exit("Usage: gate ID pass|fail, for a problem in the open gate")
    g["result"] = args.result
    results = [x["result"] for x in state["gate"]]
    if all(results):
        if results.count("pass") == GATE_SIZE:
            state["gate"] = None
            if state["stage"] + 1 < len(curriculum()):
                state["stage"] += 1
                print(f"Gate passed. Now in stage {state['stage']}.")
            else:
                print("Final gate passed.")
        else:
            state["gate"] = None
            print("Gate not passed. Review the misses, then run gate for 3 fresh problems.")
    save_state(state)
    print(f"Recorded {args.id}: {args.result}")


def cmd_contest(state, args):
    state["contests"].append({"date": today().isoformat(), "name": args.name,
                              "solved": args.solved, "total": args.total, "note": args.note})
    save_state(state)
    print("Contest logged")


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    p = sub.add_parser("next"); p.add_argument("id", nargs="?")
    sub.add_parser("save", help=cmd_save.__doc__)
    sub.add_parser("hint")
    p = sub.add_parser("finish"); p.add_argument("result", choices=["solved", "assisted"])
    p.add_argument("--mistake", default="none")
    p = sub.add_parser("review"); p.add_argument("id"); p.add_argument("result", choices=["pass", "fail"])
    p = sub.add_parser("gate"); p.add_argument("id", nargs="?")
    p.add_argument("result", nargs="?", choices=["pass", "fail"])
    p = sub.add_parser("contest"); p.add_argument("name"); p.add_argument("solved", type=int)
    p.add_argument("total", type=int); p.add_argument("--note", default="")
    args = ap.parse_args()
    globals()["cmd_" + args.cmd](load_state(), args)


if __name__ == "__main__":
    main()
