# Growing Mosaic

problems/f1-mosaic/statement.md

Started 2027-01-01

## 1. Restate

Said each layer's size is the previous layer's size + 2 (correct rule for layer sizes). Did not yet say what the input and output are, what 'complete' rules out, or whether layer-by-layer is fast enough.

## 1. Restate

For T = 8, answered just '15' with no explanation. 15 is the size of layer 8, so possibly read T as a layer number instead of a tile count (not confirmed). Did not give layers built, leftover, or the 'Given ___, output ___' sentence.

## 1. Restate

Correct trace for T = 8: layer 1 uses 1 (7 left), layer 2 uses 3 (4 left), layer 3 needs 5 so not enough, answer 2. Understands T is a tile count and partial layers do not count. Needed the question re-explained with a T = 3 example first. Limits not discussed yet.

## 1. Restate

Limits: max T is 10^18; layer by layer builds about 10^8 layers in 10 seconds (both correct; not yet decided whether that is fast enough). Small cases T = 0..10: 0,1,1,1,2,2,2,2,2,3,3, all correct.

## 2. Small cases

Small cases: answer becomes 4 at T = 16; first wrote the cost as L1+L2+L3, then fixed it to L1+L2+L3+L4. Minimum tiles for 1..6 layers: 1,4,9,14,25,36 (14 was a slip for 16; the working shown was right, adding the next layer to the previous total). Pattern: k layers need k squared tiles, predicted 100 for 10 layers. Generalize: T = 50 gives 7, but first wrote L >= sqrt(T), then k = sqrt(T); after comparing 36, 49, 64 with 50, chose k*k <= T. Coach put it in the sentence 'largest whole k such that k*k <= T'. Proof: layer 10 has 19 tiles, layer k has 2k-1 (correct). Coach explained the induction idea and gave the base case. Still open: induction step, why the largest k is the answer, step 3 (brute.py and its work count), and whether layer by layer is fast enough for 10^18.
