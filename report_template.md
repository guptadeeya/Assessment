# ScoreMe MSME Pipeline Scheduling Assignment

## Task 1: NP-Hardness Proof

State the source problem you reduce from:

Construction:

Feasibility-preserving direction:

Completeness direction:

Polynomial size and runtime:

Notes for your proof:
- Make every generated task, edge, resource vector, capacity vector, and SLA
  window explicit.
- Explain why conflict avoidance, capacity, and windows are all active in the
  construction.
- Avoid a generic graph-colouring proof unless you also explain the other two
  constraint families.

## Task 2: Penalty Function

Base term:

Additional term(s):

Full expression:

Polynomial-time computability:

Operational motivation:

Monotonic meaning:

## Task 3: Algorithm Design

Algorithm name:

Structured pseudocode:

Line-level design justification:

Why this structure matches the problem:

Alternative 1 rejected:

Alternative 2 rejected:

## Task 4: Bound / Approximation Discussion

Feasibility guarantee:

Approximation ratio or bounded case:

Tight adversarial example:

If you cannot prove a full approximation ratio, be explicit about that and
prove the strongest valid property your algorithm actually has.

## Task 5: Implementation

Describe the files, how to run them, and how code corresponds to pseudocode.

## Task 6: Empirical Analysis

| Instance | Feasible | Penalty | Runtime ms | Optimal small only | Ratio |
| --- | --- | ---: | ---: | ---: | ---: |
| n=8,K=3,density=0.3,seed=1 | | | | | |
| n=10,K=4,density=0.4,seed=2 | | | | | |
| n=12,K=4,density=0.5,seed=3 | | | | | |
| n=50,K=8,density=0.25,seed=10 | | | | N/A | N/A |
| n=100,K=10,density=0.30,seed=11 | | | | N/A | N/A |
| n=150,K=12,density=0.35,seed=12 | | | | N/A | N/A |
| n=200,K=15,density=0.40,seed=20 | | | | N/A | N/A |
| n=200,K=5,density=0.60,seed=21 | | | | N/A | N/A |
| n=200,K=20,density=0.10,seed=22 | | | | N/A | N/A |

Chart 1: penalty vs n.

Chart 2: runtime vs n.

Anomalies and failures:

## Task 7: Design Journal

Write this in your own words after you have implemented and benchmarked.

Hardest design decision:

Empirical failure:

ScoreMe production system link:

What surprised me:
