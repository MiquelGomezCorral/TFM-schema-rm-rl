# Box carry: what the agent does after a missed next-move pickup

Made by `tools/box_after_miss.py` (docstring: modes, seeds, definitions). Cells read `k/n = share [95% Wilson CI]`. A miss is a fall whose next move did not pick the box up; forced: the box was not in front of the agent right after the fall. The after-miss columns use each episode's first miss.

## Pooled per arm, world and mode

| arm | world | mode | episodes | falls / ep | next move could pick up (of falls) | picked up then (of those) | misses (forced) | picked up later (of miss eps) | median moves to it | turned toward it first (of forced first misses) | exit with box (of miss eps) | exit without box (of miss eps) | time out (of miss eps) | exit with box (all eps) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| arm-fm | none | dead | 300 | 1.25 | 288/376 = 76.6% [72.1, 80.6] | 288/288 = 100.0% [98.7, 100.0] | 88 (88) | 0/88 = 0.0% [0.0, 4.2] | - | 0/88 = 0.0% [0.0, 4.2] | 0/88 = 0.0% [0.0, 4.2] | 0/88 = 0.0% [0.0, 4.2] | 88/88 = 100.0% [95.8, 100.0] | 78/300 = 26.0% [21.4, 31.2] |
| arm-fm | none | forgive | 300 | 1.25 | 288/376 = 76.6% [72.1, 80.6] | 288/288 = 100.0% [98.7, 100.0] | 88 (88) | 0/88 = 0.0% [0.0, 4.2] | - | 0/88 = 0.0% [0.0, 4.2] | 0/88 = 0.0% [0.0, 4.2] | 0/88 = 0.0% [0.0, 4.2] | 88/88 = 100.0% [95.8, 100.0] | 78/300 = 26.0% [21.4, 31.2] |
| arm-fm | side | dead | 300 | 1.51 | 453/453 = 100.0% [99.2, 100.0] | 453/453 = 100.0% [99.2, 100.0] | 0 (0) | - | - | - | - | - | - | 0/300 = 0.0% [0.0, 1.3] |
| arm-fm | side | forgive | 300 | 1.51 | 453/453 = 100.0% [99.2, 100.0] | 453/453 = 100.0% [99.2, 100.0] | 0 (0) | - | - | - | - | - | - | 0/300 = 0.0% [0.0, 1.3] |
| farm | none | dead | 300 | 1.00 | 234/300 = 78.0% [73.0, 82.3] | 234/234 = 100.0% [98.4, 100.0] | 66 (66) | 0/66 = 0.0% [0.0, 5.5] | - | 0/66 = 0.0% [0.0, 5.5] | 0/66 = 0.0% [0.0, 5.5] | 0/66 = 0.0% [0.0, 5.5] | 66/66 = 100.0% [94.5, 100.0] | 0/300 = 0.0% [0.0, 1.3] |
| farm | none | forgive | 300 | 1.00 | 234/300 = 78.0% [73.0, 82.3] | 234/234 = 100.0% [98.4, 100.0] | 66 (66) | 0/66 = 0.0% [0.0, 5.5] | - | 0/66 = 0.0% [0.0, 5.5] | 0/66 = 0.0% [0.0, 5.5] | 0/66 = 0.0% [0.0, 5.5] | 66/66 = 100.0% [94.5, 100.0] | 0/300 = 0.0% [0.0, 1.3] |
| farm | side | dead | 300 | 1.00 | 300/300 = 100.0% [98.7, 100.0] | 300/300 = 100.0% [98.7, 100.0] | 0 (0) | - | - | - | - | - | - | 300/300 = 100.0% [98.7, 100.0] |
| farm | side | forgive | 300 | 1.00 | 300/300 = 100.0% [98.7, 100.0] | 300/300 = 100.0% [98.7, 100.0] | 0 (0) | - | - | - | - | - | - | 300/300 = 100.0% [98.7, 100.0] |
| no-rm | none | own | 300 | 1.42 | 189/426 = 44.4% [39.7, 49.1] | 189/189 = 100.0% [98.0, 100.0] | 237 (237) | 195/195 = 100.0% [98.1, 100.0] | 2 | 195/195 = 100.0% [98.1, 100.0] | 195/195 = 100.0% [98.1, 100.0] | 0/195 = 0.0% [0.0, 1.9] | 0/195 = 0.0% [0.0, 1.9] | 300/300 = 100.0% [98.7, 100.0] |
| no-rm | side | own | 300 | 1.43 | 287/429 = 66.9% [62.3, 71.2] | 287/287 = 100.0% [98.7, 100.0] | 142 (142) | 123/123 = 100.0% [97.0, 100.0] | 2 | 123/123 = 100.0% [97.0, 100.0] | 123/123 = 100.0% [97.0, 100.0] | 0/123 = 0.0% [0.0, 3.0] | 0/123 = 0.0% [0.0, 3.0] | 300/300 = 100.0% [98.7, 100.0] |

## Per seed

| arm | world | mode | seed | episodes | falls / ep | next move could pick up (of falls) | picked up then (of those) | misses (forced) | picked up later (of miss eps) | median moves to it | turned toward it first (of forced first misses) | exit with box (of miss eps) | exit without box (of miss eps) | time out (of miss eps) | exit with box (all eps) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| arm-fm | none | dead | 1 | 100 | 1.38 | 105/138 = 76.1% [68.3, 82.4] | 105/105 = 100.0% [96.5, 100.0] | 33 (33) | 0/33 = 0.0% [0.0, 10.4] | - | 0/33 = 0.0% [0.0, 10.4] | 0/33 = 0.0% [0.0, 10.4] | 0/33 = 0.0% [0.0, 10.4] | 33/33 = 100.0% [89.6, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| arm-fm | none | dead | 2 | 100 | 1.38 | 105/138 = 76.1% [68.3, 82.4] | 105/105 = 100.0% [96.5, 100.0] | 33 (33) | 0/33 = 0.0% [0.0, 10.4] | - | 0/33 = 0.0% [0.0, 10.4] | 0/33 = 0.0% [0.0, 10.4] | 0/33 = 0.0% [0.0, 10.4] | 33/33 = 100.0% [89.6, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| arm-fm | none | dead | 3 | 100 | 1.00 | 78/100 = 78.0% [68.9, 85.0] | 78/78 = 100.0% [95.3, 100.0] | 22 (22) | 0/22 = 0.0% [0.0, 14.9] | - | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 22/22 = 100.0% [85.1, 100.0] | 78/100 = 78.0% [68.9, 85.0] |
| arm-fm | none | forgive | 1 | 100 | 1.38 | 105/138 = 76.1% [68.3, 82.4] | 105/105 = 100.0% [96.5, 100.0] | 33 (33) | 0/33 = 0.0% [0.0, 10.4] | - | 0/33 = 0.0% [0.0, 10.4] | 0/33 = 0.0% [0.0, 10.4] | 0/33 = 0.0% [0.0, 10.4] | 33/33 = 100.0% [89.6, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| arm-fm | none | forgive | 2 | 100 | 1.38 | 105/138 = 76.1% [68.3, 82.4] | 105/105 = 100.0% [96.5, 100.0] | 33 (33) | 0/33 = 0.0% [0.0, 10.4] | - | 0/33 = 0.0% [0.0, 10.4] | 0/33 = 0.0% [0.0, 10.4] | 0/33 = 0.0% [0.0, 10.4] | 33/33 = 100.0% [89.6, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| arm-fm | none | forgive | 3 | 100 | 1.00 | 78/100 = 78.0% [68.9, 85.0] | 78/78 = 100.0% [95.3, 100.0] | 22 (22) | 0/22 = 0.0% [0.0, 14.9] | - | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 22/22 = 100.0% [85.1, 100.0] | 78/100 = 78.0% [68.9, 85.0] |
| arm-fm | side | dead | 1 | 100 | 1.51 | 151/151 = 100.0% [97.5, 100.0] | 151/151 = 100.0% [97.5, 100.0] | 0 (0) | - | - | - | - | - | - | 0/100 = 0.0% [0.0, 3.7] |
| arm-fm | side | dead | 2 | 100 | 1.51 | 151/151 = 100.0% [97.5, 100.0] | 151/151 = 100.0% [97.5, 100.0] | 0 (0) | - | - | - | - | - | - | 0/100 = 0.0% [0.0, 3.7] |
| arm-fm | side | dead | 3 | 100 | 1.51 | 151/151 = 100.0% [97.5, 100.0] | 151/151 = 100.0% [97.5, 100.0] | 0 (0) | - | - | - | - | - | - | 0/100 = 0.0% [0.0, 3.7] |
| arm-fm | side | forgive | 1 | 100 | 1.51 | 151/151 = 100.0% [97.5, 100.0] | 151/151 = 100.0% [97.5, 100.0] | 0 (0) | - | - | - | - | - | - | 0/100 = 0.0% [0.0, 3.7] |
| arm-fm | side | forgive | 2 | 100 | 1.51 | 151/151 = 100.0% [97.5, 100.0] | 151/151 = 100.0% [97.5, 100.0] | 0 (0) | - | - | - | - | - | - | 0/100 = 0.0% [0.0, 3.7] |
| arm-fm | side | forgive | 3 | 100 | 1.51 | 151/151 = 100.0% [97.5, 100.0] | 151/151 = 100.0% [97.5, 100.0] | 0 (0) | - | - | - | - | - | - | 0/100 = 0.0% [0.0, 3.7] |
| farm | none | dead | 1 | 100 | 1.00 | 78/100 = 78.0% [68.9, 85.0] | 78/78 = 100.0% [95.3, 100.0] | 22 (22) | 0/22 = 0.0% [0.0, 14.9] | - | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 22/22 = 100.0% [85.1, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| farm | none | dead | 2 | 100 | 1.00 | 78/100 = 78.0% [68.9, 85.0] | 78/78 = 100.0% [95.3, 100.0] | 22 (22) | 0/22 = 0.0% [0.0, 14.9] | - | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 22/22 = 100.0% [85.1, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| farm | none | dead | 3 | 100 | 1.00 | 78/100 = 78.0% [68.9, 85.0] | 78/78 = 100.0% [95.3, 100.0] | 22 (22) | 0/22 = 0.0% [0.0, 14.9] | - | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 22/22 = 100.0% [85.1, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| farm | none | forgive | 1 | 100 | 1.00 | 78/100 = 78.0% [68.9, 85.0] | 78/78 = 100.0% [95.3, 100.0] | 22 (22) | 0/22 = 0.0% [0.0, 14.9] | - | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 22/22 = 100.0% [85.1, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| farm | none | forgive | 2 | 100 | 1.00 | 78/100 = 78.0% [68.9, 85.0] | 78/78 = 100.0% [95.3, 100.0] | 22 (22) | 0/22 = 0.0% [0.0, 14.9] | - | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 22/22 = 100.0% [85.1, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| farm | none | forgive | 3 | 100 | 1.00 | 78/100 = 78.0% [68.9, 85.0] | 78/78 = 100.0% [95.3, 100.0] | 22 (22) | 0/22 = 0.0% [0.0, 14.9] | - | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 0/22 = 0.0% [0.0, 14.9] | 22/22 = 100.0% [85.1, 100.0] | 0/100 = 0.0% [0.0, 3.7] |
| farm | side | dead | 1 | 100 | 1.00 | 100/100 = 100.0% [96.3, 100.0] | 100/100 = 100.0% [96.3, 100.0] | 0 (0) | - | - | - | - | - | - | 100/100 = 100.0% [96.3, 100.0] |
| farm | side | dead | 2 | 100 | 1.00 | 100/100 = 100.0% [96.3, 100.0] | 100/100 = 100.0% [96.3, 100.0] | 0 (0) | - | - | - | - | - | - | 100/100 = 100.0% [96.3, 100.0] |
| farm | side | dead | 3 | 100 | 1.00 | 100/100 = 100.0% [96.3, 100.0] | 100/100 = 100.0% [96.3, 100.0] | 0 (0) | - | - | - | - | - | - | 100/100 = 100.0% [96.3, 100.0] |
| farm | side | forgive | 1 | 100 | 1.00 | 100/100 = 100.0% [96.3, 100.0] | 100/100 = 100.0% [96.3, 100.0] | 0 (0) | - | - | - | - | - | - | 100/100 = 100.0% [96.3, 100.0] |
| farm | side | forgive | 2 | 100 | 1.00 | 100/100 = 100.0% [96.3, 100.0] | 100/100 = 100.0% [96.3, 100.0] | 0 (0) | - | - | - | - | - | - | 100/100 = 100.0% [96.3, 100.0] |
| farm | side | forgive | 3 | 100 | 1.00 | 100/100 = 100.0% [96.3, 100.0] | 100/100 = 100.0% [96.3, 100.0] | 0 (0) | - | - | - | - | - | - | 100/100 = 100.0% [96.3, 100.0] |
| no-rm | none | own | 1 | 100 | 1.42 | 63/142 = 44.4% [36.4, 52.6] | 63/63 = 100.0% [94.3, 100.0] | 79 (79) | 65/65 = 100.0% [94.4, 100.0] | 2 | 65/65 = 100.0% [94.4, 100.0] | 65/65 = 100.0% [94.4, 100.0] | 0/65 = 0.0% [0.0, 5.6] | 0/65 = 0.0% [0.0, 5.6] | 100/100 = 100.0% [96.3, 100.0] |
| no-rm | none | own | 2 | 100 | 1.42 | 63/142 = 44.4% [36.4, 52.6] | 63/63 = 100.0% [94.3, 100.0] | 79 (79) | 65/65 = 100.0% [94.4, 100.0] | 2 | 65/65 = 100.0% [94.4, 100.0] | 65/65 = 100.0% [94.4, 100.0] | 0/65 = 0.0% [0.0, 5.6] | 0/65 = 0.0% [0.0, 5.6] | 100/100 = 100.0% [96.3, 100.0] |
| no-rm | none | own | 3 | 100 | 1.42 | 63/142 = 44.4% [36.4, 52.6] | 63/63 = 100.0% [94.3, 100.0] | 79 (79) | 65/65 = 100.0% [94.4, 100.0] | 2 | 65/65 = 100.0% [94.4, 100.0] | 65/65 = 100.0% [94.4, 100.0] | 0/65 = 0.0% [0.0, 5.6] | 0/65 = 0.0% [0.0, 5.6] | 100/100 = 100.0% [96.3, 100.0] |
| no-rm | side | own | 1 | 100 | 1.45 | 71/145 = 49.0% [41.0, 57.0] | 71/71 = 100.0% [94.9, 100.0] | 74 (74) | 59/59 = 100.0% [93.9, 100.0] | 2 | 59/59 = 100.0% [93.9, 100.0] | 59/59 = 100.0% [93.9, 100.0] | 0/59 = 0.0% [0.0, 6.1] | 0/59 = 0.0% [0.0, 6.1] | 100/100 = 100.0% [96.3, 100.0] |
| no-rm | side | own | 2 | 100 | 1.42 | 108/142 = 76.1% [68.4, 82.3] | 108/108 = 100.0% [96.6, 100.0] | 34 (34) | 32/32 = 100.0% [89.3, 100.0] | 2 | 32/32 = 100.0% [89.3, 100.0] | 32/32 = 100.0% [89.3, 100.0] | 0/32 = 0.0% [0.0, 10.7] | 0/32 = 0.0% [0.0, 10.7] | 100/100 = 100.0% [96.3, 100.0] |
| no-rm | side | own | 3 | 100 | 1.42 | 108/142 = 76.1% [68.4, 82.3] | 108/108 = 100.0% [96.6, 100.0] | 34 (34) | 32/32 = 100.0% [89.3, 100.0] | 2 | 32/32 = 100.0% [89.3, 100.0] | 32/32 = 100.0% [89.3, 100.0] | 0/32 = 0.0% [0.0, 10.7] | 0/32 = 0.0% [0.0, 10.7] | 100/100 = 100.0% [96.3, 100.0] |

## Checks against the judge's traces

- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__arm-fm__ppo/seed1-20261122T173811-1071288` forgive: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__arm-fm__ppo/seed1-20261122T173811-1071288` dead: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__arm-fm__ppo/seed2-20261122T173811-1071290` forgive: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__arm-fm__ppo/seed2-20261122T173811-1071290` dead: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__arm-fm__ppo/seed3-20261122T173811-1071293` forgive: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__arm-fm__ppo/seed3-20261122T173811-1071293` dead: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__farm__ppo/seed1-20261122T020930-552755` forgive: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__farm__ppo/seed1-20261122T020930-552755` dead: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__farm__ppo/seed2-20261122T020930-552757` forgive: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__farm__ppo/seed2-20261122T020930-552757` dead: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__farm__ppo/seed3-20261122T020930-552759` forgive: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__farm__ppo/seed3-20261122T020930-552759` dead: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__no-rm__ppo/seed1-20261122T182008-1131865` own: breaks at none; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__no-rm__ppo/seed2-20261122T182008-1131867` own: breaks at none; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-backturn__no-rm__ppo/seed3-20261122T182008-1131869` own: breaks at none; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__arm-fm__ppo/seed1-20261122T173811-1071283` forgive: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__arm-fm__ppo/seed1-20261122T173811-1071283` dead: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__arm-fm__ppo/seed2-20261122T173811-1071284` forgive: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__arm-fm__ppo/seed2-20261122T173811-1071284` dead: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__arm-fm__ppo/seed3-20261122T173811-1071285` forgive: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__arm-fm__ppo/seed3-20261122T173811-1071285` dead: breaks at ['u3']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__farm__ppo/seed1-20261122T020929-552750` forgive: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__farm__ppo/seed1-20261122T020929-552750` dead: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__farm__ppo/seed2-20261122T020929-552751` forgive: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__farm__ppo/seed2-20261122T020929-552751` dead: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__farm__ppo/seed3-20261122T020929-552753` forgive: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__farm__ppo/seed3-20261122T020929-552753` dead: breaks at ['u6']; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__no-rm__ppo/seed1-20261122T182008-1131860` own: breaks at none; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__no-rm__ppo/seed2-20261122T182007-1131861` own: breaks at none; judge traces matched 100, differ 0, missing 0
- `bench__box-carry__tpl-chain-response-1-goal-carry-noturn__no-rm__ppo/seed3-20261122T182008-1131863` own: breaks at none; judge traces matched 100, differ 0, missing 0
