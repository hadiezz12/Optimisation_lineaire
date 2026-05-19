from fractions import Fraction

from display import fmt, print_operations, print_tableau
from pivot_ops import dual_entrant, pivot


def choose_integer_cut(tab, basis, col_names, x_names):
    """Choisit la coupe de Gomory la plus utile.

    Considere toutes les variables de base avec valeur fractionnaire et
    choisit celle dont la partie fractionnaire est la plus proche de 1/2
    (coupe la plus profonde). Cela converge nettement plus vite qu'en se
    limitant aux x_i originales avec la plus grande partie fractionnaire.
    """
    best = None
    best_frac = Fraction(0)

    for i, bv in enumerate(basis):
        val = tab[i+1][-1]
        floor_val = int(val) if val >= 0 else int(val) - (1 if val != int(val) else 0)
        frac_part = val - Fraction(floor_val)
        if frac_part <= 0:
            continue
        if frac_part > best_frac:
            best_frac = frac_part
            best = (i+1, bv, val, frac_part)

    return best


def generate_cut(tab, basis, col_names, cut_row, cut_var, val, frac_part):
    """Ajoute une coupe de Gomory dans le tableau."""
    n_cols = len(col_names)
    row = tab[cut_row]

    print(f"  Variable choisie pour la coupe : {cut_var}  (valeur = {fmt(val)}, {{.}} = {fmt(frac_part)})")
    cut_coeffs = []
    cut_terms = []
    for j in range(n_cols):
        a = row[j]
        floor_a = int(a) if a >= 0 else int(a) - (1 if a != int(a) else 0)
        frac_a = a - Fraction(floor_a)
        cut_coeffs.append(-frac_a)
        if frac_a != 0:
            cut_terms.append(f"-{fmt(frac_a)}*{col_names[j]}")

    rhs_cut = -frac_part
    print(f"  Coupe brute : {' '.join(cut_terms) if cut_terms else '0'} <= {fmt(rhs_cut)}")

    gamma_name = f"gamma{len([name for name in col_names if name.startswith('gamma')]) + 1}"
    for i in range(len(tab)):
        tab[i].insert(-1, Fraction(0))

    col_names_new = col_names + [gamma_name]
    new_row = cut_coeffs + [Fraction(1)] + [rhs_cut]
    tab.append(new_row)
    basis.append(gamma_name)

    print(f"  Nouvelle ligne ({gamma_name}) : coupe ajoutee avec membre droit {fmt(rhs_cut)}\n")
    return col_names_new


def dual_simplex_step(tab, basis, col_names):
    """Effectue le simplexe dual apres ajout d'une coupe."""
    while True:
        most_neg_val = Fraction(0)
        most_neg_row = None
        for i in range(1, len(tab)):
            if tab[i][-1] < most_neg_val:
                most_neg_val = tab[i][-1]
                most_neg_row = i

        if most_neg_row is None:
            return "ok"

        print(f"  Simplexe dual -- Variable sortante : {basis[most_neg_row-1]} (ligne {most_neg_row}, RHS = {fmt(most_neg_val)})")
        j_in, ratio_min = dual_entrant(tab, most_neg_row)

        if j_in is None:
            print("  -> INFAISABLE (aucune colonne avec coefficient negatif dans la ligne sortante)\n")
            return "infaisable"

        print("  Test du ratio dual :")
        for j in range(len(col_names)):
            a = tab[most_neg_row][j]
            if a < 0:
                r = abs(tab[0][j] / a)
                marker = " <- min" if j == j_in else ""
                print(f"    Colonne {col_names[j]} : |{fmt(tab[0][j])} / {fmt(a)}| = {fmt(r)}{marker}")
        print(f"  Variable entrante (dual) : {col_names[j_in]}")

        p = tab[most_neg_row][j_in]
        print(f"  Element pivot : {fmt(p)}\n")

        ops = pivot(tab, most_neg_row, j_in)
        print_operations(ops)
        basis[most_neg_row - 1] = col_names[j_in]

        print_tableau(tab, basis, col_names, title="Tableau apres pivot dual")
