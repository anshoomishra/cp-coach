# cp-coach

A Socratic coach for competitive programming that runs in Claude Code. It asks questions; you go from small cases to a general rule, prove it, code it and stress-test it. Your place is saved after every answer.

## Use it

Open Claude Code in this folder and type `/coach`. It resumes at the exact question you left.

| Command | What it does |
|---|---|
| `/coach` | Resume, or start the next problem |
| `/coach hint` | One hint, in 4 levels; each lowers your score by 15 |
| `/coach review` | Work through reviews that are due |
| `/coach contest` | Run and log a timed contest |
| `/coach status` | Stage, mastery and due reviews |
| `/coach pause` | Save and commit |

## A day (2-3 hours)

1. Reviews that are due, 20 min.
2. One or two new problems, 80-100 min.
3. One easier problem against the clock, 20-40 min.

Once a week, replace a day with a timed contest, and use the next day to finish what you missed.

## Stages

0. Foundations: proof, counting, complexity (6 original problems)
1. Contest core
2. Maths
3. Graphs and structures
4. Dynamic programming
5. Advanced

Stages 1-5 link to Codeforces problems. Each stage ends with a gate: 3 unseen problems, no hints, each one proved.

## Without Claude

```
python tools/coach.py status
python tools/stress.py f1-mosaic
```

Your code goes in `problems/ID/`, and `journal/ID.md` collects your answers.
