# Fewest Coins

You have unlimited coins of n given values. Pay exactly A using as few coins as possible. This is a fresh attempt at the idea in `dsa/dp/1D/coinchange.py`.

**Input:** n and A (1 ≤ n ≤ 100, 0 ≤ A ≤ 10000), then n distinct coin values (1 ≤ c_i ≤ 10000).

**Output:** the fewest coins, or -1 if A cannot be paid exactly.

| Input | Output |
|---|---|
| 3 6<br>1 3 4 | 2 |
| 1 3<br>2 | -1 |
| 2 0<br>5 7 | 0 |
