from fractions import Fraction

from display import print_operations
from pivot_ops import pivot

# -----------------------------------------------------------------------------
# Solveur principal
# -----------------------------------------------------------------------------

def build_tableau(c, A, b, sens="max", noms_vars=None):
    """Construit le tableau initial pour le simplexe."""
    n = len(c)
    m = len(A)
    c_orig = [Fraction(v) for v in c]
    A_frac = [[Fraction(v) for v in row] for row in A]
    b_frac = [Fraction(v) for v in b]

    if sens == "min":
        c = [-Fraction(v) for v in c]
        print("Probleme MIN -> conversion en MAX (coefficients objectif neges)")
    else:
        c = [Fraction(v) for v in c]

    if noms_vars:
        x_names = list(noms_vars)
    else:
        x_names = [f"x{i+1}" for i in range(n)]

    y_names = [f"y{i+1}" for i in range(m)]
    tab = []
    f_row = c[:] + [Fraction(0)] * m + [Fraction(0)]
    tab.append(f_row)

    for i in range(m):
        row = A_frac[i][:] + [Fraction(1) if j == i else Fraction(0) for j in range(m)] + [b_frac[i]]
        tab.append(row)

    basis = y_names[:]
    col_names = x_names + y_names
    return tab, basis, col_names, c_orig, x_names


def restore_phase2_f(tab, basis, col_names, x_names, c_orig):
    """Reconstruit la ligne f avec le critere original."""
    c_orig_map = {name: coef for name, coef in zip(x_names, c_orig)}
    new_f = [Fraction(0)] * len(tab[0])

    for j, name in enumerate(col_names):
        c_v = c_orig_map.get(name, Fraction(0))
        total = Fraction(0)
        for r, bv in enumerate(basis):
            c_bv = c_orig_map.get(bv, Fraction(0))
            total += c_bv * tab[r+1][j]
        new_f[j] = c_v - total

    rhs = Fraction(0)
    for r, bv in enumerate(basis):
        c_bv = c_orig_map.get(bv, Fraction(0))
        rhs -= c_bv * tab[r+1][-1]
    new_f[-1] = rhs

    tab[0] = new_f
    return tab


def move_delta_out_of_basis(tab, basis, col_names):
    """Fait sortir delta de la base si elle est degenerée et que delta=0."""
    if "delta" not in basis:
        return

    row_delta = basis.index("delta") + 1
    pivot_col = None
    for j, name in enumerate(col_names):
        if name != "delta" and name not in basis and tab[row_delta][j] != 0:
            pivot_col = j
            break

    if pivot_col is not None:
        print(f"  Delta degeneré en base, pivot dummy sur {col_names[pivot_col]} (ligne {row_delta})")
        ops = pivot(tab, row_delta, pivot_col)
        print_operations(ops)
        basis[row_delta - 1] = col_names[pivot_col]
    else:
        print("  Aucune colonne non-basique non nulle trouvee sur la ligne de delta. Aucun pivot effectue.")
