# The Token Jar

A jar holds W white and B black tokens. While at least two tokens remain, remove any two:

- if they have the same colour, put one **white** token back;
- if they have different colours, put one **black** token back.

There are always enough spare tokens. Can the order of removals change the colour of the last token? Find that colour, or report that it depends on the choices.

**Input:** two integers W and B (0 ≤ W, B ≤ 10^18, W + B ≥ 1).

**Output:** `WHITE`, `BLACK` or `DEPENDS`.

| Input | Output |
|---|---|
| 1 0 | WHITE |
| 1 1 | BLACK |
| 0 2 | WHITE |
