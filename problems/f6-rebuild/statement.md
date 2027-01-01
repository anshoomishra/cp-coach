# Rebuild the Tree

You are given the preorder and inorder traversals of one binary tree whose values are all distinct. Print its postorder traversal. The values are **not** in any sorted order. This is a fresh attempt at the problem in `dsa/tree/wrong-solutions`.

**Input:** n (1 ≤ n ≤ 200000), then n integers (preorder), then n integers (inorder). Values are between -10^9 and 10^9. The tree may be a single long chain.

**Output:** n integers, the postorder traversal.

| Input | Output |
|---|---|
| 1<br>7<br>7 | 7 |
| 3<br>5 9 2<br>9 5 2 | 9 2 5 |
| 3<br>1 2 3<br>3 2 1 | 3 2 1 |
