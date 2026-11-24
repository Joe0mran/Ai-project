# Alpha-Beta Pruning Experiment

## Experiment setup

- Algorithm: Minimax
- Comparison: Alpha-Beta Pruning ON vs OFF
- Positions: 5
- Search depths: 1, 2, 3
- Total comparisons: 15
- Root player: Player 1 (AI)

## Results

| Position | Depth | Nodes OFF | Seconds OFF | Best Move OFF | Nodes ON | Seconds ON | Best Move ON | Same Move |
|---|---:|---:|---:|---|---:|---:|---|---|
| P1 | 1 | 54 | 0.007177 | ('move', (1, 4)) | 54 | 0.000977 | ('move', (1, 4)) | YES |
| P1 | 2 | 2699 | 0.264203 | ('move', (1, 4)) | 169 | 0.054925 | ('move', (1, 4)) | YES |
| P1 | 3 | 126946 | 5.569520 | ('move', (1, 4)) | 3383 | 0.239787 | ('move', (1, 4)) | YES |
| P2 | 1 | 57 | 0.006438 | ('move', (2, 6)) | 57 | 0.000954 | ('move', (2, 6)) | YES |
| P2 | 2 | 2955 | 0.201667 | ('move', (2, 6)) | 221 | 0.079253 | ('move', (2, 6)) | YES |
| P2 | 3 | 146563 | 6.165888 | ('move', (2, 6)) | 3724 | 0.274602 | ('move', (2, 6)) | YES |
| P3 | 1 | 59 | 0.005052 | ('move', (3, 7)) | 59 | 0.001411 | ('move', (3, 7)) | YES |
| P3 | 2 | 3221 | 0.209634 | ('move', (3, 7)) | 225 | 0.068679 | ('move', (3, 7)) | YES |
| P3 | 3 | 165343 | 6.506014 | ('wall', ('H', 5, 0)) | 4116 | 0.486371 | ('wall', ('H', 5, 0)) | YES |
| P4 | 1 | 83 | 0.013656 | ('move', (4, 2)) | 83 | 0.002127 | ('move', (4, 2)) | YES |
| P4 | 2 | 6507 | 0.449212 | ('move', (4, 2)) | 327 | 0.177225 | ('move', (4, 2)) | YES |
| P4 | 3 | 487535 | 31.280947 | ('move', (4, 2)) | 7431 | 1.378208 | ('move', (4, 2)) | YES |
| P5 | 1 | 73 | 0.007414 | ('move', (5, 5)) | 73 | 0.001436 | ('move', (5, 5)) | YES |
| P5 | 2 | 4991 | 0.305769 | ('move', (5, 5)) | 287 | 0.104186 | ('move', (5, 5)) | YES |
| P5 | 3 | 323406 | 16.595268 | ('move', (5, 5)) | 4938 | 0.814507 | ('move', (5, 5)) | YES |

## Conclusion

- All best moves match: YES
- Compare the node counts and execution times to evaluate pruning.

## Depth Experiment

Games per depth: 10

| Depth | Games | AI Wins | Win Rate | AI Moves | Total Time (s) | Avg Time/Move (s) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 10 | 100.0% | 70 | 0.1467 | 0.002095 |
| 2 | 10 | 10 | 100.0% | 70 | 9.7281 | 0.138972 |
| 3 | 10 | 10 | 100.0% | 70 | 35.2931 | 0.504187 |
