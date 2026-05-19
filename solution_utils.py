from fractions import Fraction

from display import fmt


def extract_solution(tab, basis, col_names, x_names):
    """Lit la solution primale courante pour les variables x1..xn."""
    x_vals = {name: Fraction(0) for name in x_names}
    for i, bv in enumerate(basis):
        if bv in x_vals:
            x_vals[bv] = tab[i+1][-1]
    return x_vals


def detect_degeneracy(tab, basis, tol=Fraction(0)):
    """Detecte si le sommet courant est dégénéré selon les RHS des variables de base."""
    zero_rhs_vars = []
    for i, bv in enumerate(basis, start=1):
        rhs = tab[i][-1]
        if is_zero(rhs, tol):
            zero_rhs_vars.append(bv)
    return len(zero_rhs_vars) > 0, zero_rhs_vars


def is_zero(val, tol=Fraction(0)):
    if isinstance(tol, float):
        tol = Fraction(str(tol))
    if isinstance(val, Fraction):
        return abs(val) <= tol
    return abs(Fraction(val)) <= tol


def format_solution_vector(x_vals, x_names):
    return "(" + ", ".join(fmt(x_vals[name]) for name in x_names) + ")"


def has_fractional_solution(x_vals):
    return any(v.denominator != 1 for v in x_vals.values())
