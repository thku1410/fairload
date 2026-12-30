"""
Toy demo for the Building AI course project "FairLoad".
All data is synthetic. No real case, person or organisation data is used.

Setting: four regional care-navigator teams. Every team handles all three
care-management programmes (mental health, cardiac, renal). Each case comes
from a region, and normally goes to that region's team.

Step 1: estimate the workload of each new case with linear regression
        (learned from synthetic "historical" cases).
Step 2: assign cases to teams with simulated annealing so that workload
        is balanced, while cases stay in their home region whenever
        possible. Moving a case to another region is allowed but costs extra.
"""
import math
import random
import numpy as np

random.seed(1)
np.random.seed(1)

N_TEAMS = 4                                   # one team per region
PROGRAMMES = ["mental", "cardiac", "renal"]
CAPACITY = np.array([40.0, 40.0, 40.0, 40.0]) # hours per week (synthetic)
# how strongly cases arrive in each region (synthetic, deliberately uneven)
REGION_SHARE = [0.32, 0.26, 0.24, 0.18]
# penalty for handling a case outside its home region
# (neighbouring regions are cheaper than distant ones)
REGION_PENALTY = np.array([[0, 1, 2, 3],
                           [1, 0, 1, 2],
                           [2, 1, 0, 1],
                           [3, 2, 1, 0]])

# ---------- step 1: workload estimation -------------------------------
# features: intercept, number of documents, number of parties involved,
#           mental-health programme (0/1), renal programme (0/1)
def make_cases(n):
    docs = np.random.randint(1, 15, n)
    parties = np.random.randint(1, 5, n)
    prog = np.random.choice(PROGRAMMES, n)
    region = np.random.choice(N_TEAMS, n, p=REGION_SHARE)
    X = np.column_stack([np.ones(n), docs, parties,
                         (prog == "mental").astype(float),
                         (prog == "renal").astype(float)])
    return X, prog, region

X_hist, _, _ = make_cases(300)
true_coef = np.array([0.5, 0.3, 0.6, 1.5, 0.8])
y_hist = X_hist @ true_coef + np.random.normal(0, 0.5, len(X_hist))   # hours

coef = np.linalg.lstsq(X_hist, y_hist, rcond=None)[0]
print("learned coefficients:", np.round(coef, 2))

X_new, prog_new, region_new = make_cases(26)
effort = np.maximum(0.5, X_new @ coef)

# ---------- step 2: allocation with simulated annealing ---------------
def team_load(assign):
    load = np.zeros(N_TEAMS)
    for case, team in enumerate(assign):
        load[team] += effort[case]
    return load

def cost(assign):
    utilisation = team_load(assign) / CAPACITY
    balance = np.std(utilisation) * 100                  # lower is better
    region = sum(REGION_PENALTY[region_new[c], t] for c, t in enumerate(assign))
    return balance + 3 * region          # weight 3: staying in the region matters

def report(title, assign):
    load = team_load(assign)
    moved = sum(1 for c, t in enumerate(assign) if t != region_new[c])
    print(title, "| cost %.1f | cases outside home region: %d" % (cost(assign), moved))
    for t in range(N_TEAMS):
        print("  team %d: %5.1f h of %d h (%3.0f%%)" % (t + 1, load[t], CAPACITY[t], 100 * load[t] / CAPACITY[t]))

# baseline: every case goes strictly to its home region
baseline = list(region_new)
report("strictly by region", baseline)

assign = list(baseline)
current = cost(assign)
steps = 20000
for step in range(steps):
    T = 2 * max(0, (steps - step * 1.2) / steps) ** 3
    case = random.randrange(len(assign))
    old_team = assign[case]
    assign[case] = random.randrange(N_TEAMS)
    new = cost(assign)
    if new < current or (T > 0 and random.random() < math.exp(-(new - current) / T)):
        current = new
    else:
        assign[case] = old_team

report("FairLoad proposal ", assign)
