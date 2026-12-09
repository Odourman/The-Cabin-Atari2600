# B1 balance disposition – separate from implementation qualification

PARTIAL; no human-validated optimum. Normal56/Expert84 must return to MAIN for explicit acceptance, not be silently promoted. B1 is a conditional technical reference for separately authorized audio work. Preserve RC0 and B1 frozen.

| Native reproduced witness (effective RNG163) | RC0 | B1 |
|---|---:|---:|
| Normal 18000-frame run: first life | >=18000 | 8127 |
| Normal total rank cuts | 44 | 45 |
| Expert no-door first life | >=9000 | 8224 |
| Expert no-door rank cuts | 4 | 12 |
| Active Expert first life | >=18000 | >=18000 |
| Active Expert rank cuts | 227 | 144 |
| Active Expert rank hits | 456 | 289 |

All are independent executions, but reproduce previously observed effective starts and trajectories. In the active Expert replay, rank cuts decline 36.56%, hits 36.62%; this is strategy-specific, not a general survival or ease estimate. After first cut, feedback input and RNG trajectories can differ, so no causality inference from holding input fixed. No-door B1 has lower observed overlap incidence (511 vs5926 frames) yet shorter survival, a counterexample to using overlap alone as a balance score.

New native cohorts (1800 steps after matched measured reset start, per-arm state-feedback tapes): Normal active183 cuts24→18, Normal no-door13 2→1, Expert movement240 3→3, Expert active34 22→15. All eight arms survive; one diagnostic injection before native replay. True console reset without injection confirmed Normal183 and Expert34 exactly on protected state offsets and cut counts. Those two confirmations are not new unique states beyond the corresponding cohorts.

48 paired assembled-model simulations (96 arms), six archived reset starts, four strategies, two policy seeds, max9000 steps. 65 offsets calibrated on 512 transitions per ROM. No claim of natural reachability of all paths or independent random sampling. A first-death endpoint is right-censored at horizon. Earlier B1 first death in1 pair, later4, equal43; deaths12 RC0 vs9 B1. Active Normal and Expert cuts722→562 /668→439; movement Normal96→99 /Expert89→96; no-door Normal44→40 /Expert27→18. Passive no cuts and same endpoints. The policy dependence is material, and the adverse native no-door and Normal witnesses remain.

Bounded local escape search at recorded B1 death states uses all 18 legal stick/FIRE actions, validated against four captured transitions per witness. Normal 1 step before death: no live endpoint, 2 steps:54, 3:402. No-door Expert 1/2/3 steps:0. Bounded model only; neither proves global unavoidable death. Further evaluation should separately compare matched start, fixed tape vs feedback policies, passage/monster pressure over time, probability of entering dead-end states, censored survival, and human playtest when explicitly released. No more parameter optimization authorized here.
