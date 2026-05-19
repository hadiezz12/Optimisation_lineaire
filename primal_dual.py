from fractions import Fraction

from constants import DEFAULT_TOL
from display import fmt, print_operations, print_tableau
from pivot_ops import pivot
from solution_utils import extract_solution, is_zero


def normalize_constraint(alpha, beta, relation):
    if relation == ">=":
        return {name: -coef for name, coef in alpha.items()}, -beta
    return alpha, beta


def constraint_satisfied(alpha, beta, x_vals, tol=DEFAULT_TOL):
    value = sum(alpha.get(name, Fraction(0)) * x_vals.get(name, Fraction(0)) for name in alpha)
    return value <= beta + tol


def substitute_constraint(alpha, beta, tab, basis, col_names, tol=DEFAULT_TOL):
    coeffs = [Fraction(0)] * len(col_names)
    rhs = Fraction(beta)

    for var, coef in alpha.items():
        if coef == 0:
            continue
        if var not in col_names:
            raise ValueError(f"Variable inconnue dans la contrainte : {var}")

        j = col_names.index(var)
        if var in basis:
            row = tab[basis.index(var) + 1]
            rhs -= coef * row[-1]
            for k in range(len(col_names)):
                if k == j:
                    continue
                coeffs[k] -= coef * row[k]
        else:
            coeffs[j] += coef

    for k, name in enumerate(col_names):
        if name in basis and is_zero(coeffs[k], tol):
            coeffs[k] = Fraction(0)

    return coeffs, rhs


def apply_primal_dual_constraint(tab, basis, col_names, x_names, alpha, beta, tol=DEFAULT_TOL):
    x_vals = extract_solution(tab, basis, col_names, x_names)
    lhs = sum(alpha.get(name, Fraction(0)) * x_vals.get(name, Fraction(0)) for name in alpha)

    if all(coef == 0 for coef in alpha.values()):
        if beta >= -tol:
            return True, False, tab, basis, col_names, x_vals, -tab[0][-1], 0
        return False, True, tab, basis, col_names, x_vals, -tab[0][-1], 0

    if lhs <= beta + tol:
        return True, False, tab, basis, col_names, x_vals, -tab[0][-1], 0

    coeffs, rhs = substitute_constraint(alpha, beta, tab, basis, col_names, tol=tol)

    if rhs >= -tol:
        return True, False, tab, basis, col_names, x_vals, -tab[0][-1], 0

    new_slack = f"gamma{len([name for name in col_names if name.startswith('gamma')]) + 1}"
    for row in tab:
        row.insert(-1, Fraction(0))
    col_names.append(new_slack)
    new_row = coeffs + [Fraction(1)] + [rhs]
    tab.append(new_row)
    basis.append(new_slack)

    print_tableau(tab, basis, col_names, title="Tableau apres ajout de la nouvelle contrainte")

    pivots = 0
    while True:
        neg_rows = [i for i in range(1, len(tab)) if tab[i][-1] < -tol]
        if not neg_rows:
            break

        leaving = min(neg_rows, key=lambda i: (tab[i][-1], i))
        row = tab[leaving]
        candidates = []
        for j in range(len(col_names)):
            if col_names[j] in basis:
                continue
            if row[j] < -tol:
                candidates.append((abs(tab[0][j] / row[j]), j))

        if not candidates:
            return False, True, tab, basis, col_names, x_vals, -tab[0][-1], pivots

        candidates.sort(key=lambda item: (item[0], item[1]))
        entering = candidates[0][1]
        print(f"  Pivot primale-duale #{pivots+1} : sortante = {basis[leaving-1]} (ligne {leaving}), entrante = {col_names[entering]}")
        print(f"  Coefficient pivot = {fmt(row[entering])}")
        print(f"  Ratio choisi = {fmt(candidates[0][0])}")
        print()

        ops = pivot(tab, leaving, entering)
        print_operations(ops)
        basis[leaving - 1] = col_names[entering]
        pivots += 1

        print_tableau(tab, basis, col_names, title=f"Tableau apres pivot primale-duale #{pivots}")

        if not is_zero(tab[leaving][entering] - 1, tol):
            raise RuntimeError("Pivot incorrect : la colonne entrante n'a pas été normalisée à 1.")
        for i in range(len(tab)):
            if i != leaving and not is_zero(tab[i][entering], tol):
                raise RuntimeError("Pivot incorrect : la colonne entrante n'est pas nulle sur les autres lignes.")

    x_vals = extract_solution(tab, basis, col_names, x_names)
    f_star = -tab[0][-1]
    return False, False, tab, basis, col_names, x_vals, f_star, pivots
