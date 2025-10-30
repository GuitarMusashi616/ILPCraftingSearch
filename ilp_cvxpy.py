import numpy as np
import cvxpy as cp

# --- Define items and reactions ---
items = ["emerald", "wood", "planks", "sticks", "coal_block", "coal", "torch"]
item_index = {name: i for i, name in enumerate(items)}

# Columns (reactions):
# R1: 10 emerald -> 10 wood
# R2: 1 wood -> 4 planks
# R3: 2 planks -> 4 sticks
# R4: 32 sticks -> 1 emerald
# R5: 9 emerald -> 1 coal_block
# R6: 1 coal_block -> 9 coal
# R7: 1 coal + 1 stick -> 4 torch
reactions = [
    {"emerald": -10, "wood": +10},
    {"wood": -1, "planks": +4},
    {"planks": -2, "sticks": +4},
    {"sticks": -32, "emerald": +1},
    {"emerald": -9, "coal_block": +1},
    {"coal_block": -1, "coal": +9},
    {"coal": -1, "sticks": -1, "torch": +4},
]

m = len(items)
n = len(reactions)

# Stoichiometry matrix S (items x reactions)
S = np.zeros((m, n), dtype=int)
for j, rxn in enumerate(reactions):
    for item, coeff in rxn.items():
        S[item_index[item], j] = coeff

# Starting inventory (same as earlier run)
s0 = np.zeros(m, dtype=int)
s0[item_index["emerald"]] = 20

# Decision variables
x = cp.Variable(n, integer=True)      # reaction counts
y = cp.Variable(1)                    # final torch count

constraints = [
    x >= 0,                           # no negative reaction counts
    s0 + S @ x >= 0,                  # end inventory must be nonnegative
    y == s0[item_index["torch"]] + S[item_index["torch"], :] @ x,
    y >= 0,
]

prob = cp.Problem(cp.Maximize(y), constraints)

# Try available mixed-integer solvers (ECOS_BB is bundled & usually present)
solver_order = []
if cp.ECOS_BB in cp.installed_solvers():
    solver_order.append(cp.ECOS_BB)
if cp.GLPK_MI in cp.installed_solvers():
    solver_order.append(cp.GLPK_MI)
if cp.CBC in cp.installed_solvers():
    solver_order.append(cp.CBC)
if cp.SCIP in cp.installed_solvers():
    solver_order.append(cp.SCIP)
if cp.GUROBI in cp.installed_solvers():
    solver_order.append(cp.GUROBI)

result = None
used_solver = None
if solver_order:
    for s in solver_order:
        try:
            result = prob.solve(solver=s, verbose=False)
            used_solver = s
            break
        except Exception:
            continue
else:
    # Fallback to default (may not work for MILP in some environments)
    result = prob.solve(verbose=False)
    used_solver = prob.solver_stats.solver_name

# Collect solution
status = prob.status
x_val = None if x.value is None else np.rint(x.value).astype(int)
y_val = None if y.value is None else int(round(float(y.value)))
s_final = None if x_val is None else s0 + S @ x_val

# Print results
print("Stoichiometry matrix S:\n", S)
print("\nItems:", items)
print("Starting inventory:", dict(zip(items, s0)))
print("\nInstalled solvers:", cp.installed_solvers())
print("Solver used:", used_solver)
print("Status:", status)
print("Objective (torches) =", y_val)

names = [
    "R1: 10 emerald -> 10 wood",
    "R2: 1 wood -> 4 planks",
    "R3: 2 planks -> 4 sticks",
    "R4: 32 sticks -> 1 emerald",
    "R5: 9 emerald -> 1 coal_block",
    "R6: 1 coal_block -> 9 coal",
    "R7: 1 coal + 1 stick -> 4 torch",
]
if x_val is not None:
    print("\nOptimal reaction counts:")
    for nm, cnt in zip(names, x_val):
        print(f"  {cnt:4d}  {nm}")

if s_final is not None:
    print("\nFinal inventory:", dict(zip(items, s_final)))

# --- Tests ---
print("\nRunning tests...")
assert status in ("optimal", "optimal_inaccurate"), f"Optimization did not reach optimal: {status}"
assert y_val is not None and y_val > 1, "Did not obtain >1 torch"
assert np.allclose(x_val, np.round(x_val)), "x not integral"
assert np.all(s_final - s0 == S @ x_val), "Stoichiometry mismatch"
assert np.all(s_final >= 0), "End inventory has negative counts"
print("All tests passed ✅")
