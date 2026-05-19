from fractions import Fraction

from constants import DEFAULT_TOL
from display import fmt, print_operations, print_tableau
from gomory import choose_integer_cut, dual_simplex_step, generate_cut
from optimal_face import detect_optimal_face
from pivot_ops import choisir_entrant, choisir_sortant, pivot
from solution_utils import (
    detect_degeneracy,
    extract_solution,
    has_fractional_solution,
    is_zero,
)
from tableau import build_tableau, move_delta_out_of_basis, restore_phase2_f


def phase1(tab, basis, col_names, x_names, c_orig):
    """Effectue la Phase I et prepare la Phase II."""
    print("\n" + "="*60)
    print("  METHODE A DEUX PHASES")
    print("  Certains membres droits sont negatifs -> l'origine n'est pas")
    print("  un sommet admissible du domaine realisable.")
    print("="*60)

    n_cols = len(col_names)
    delta_name = "delta"

    for i in range(len(tab)):
        tab[i].insert(-1, Fraction(-1) if i > 0 else Fraction(0))
    col_names_phase1 = col_names + [delta_name]

    f_phase1 = [Fraction(0)] * (n_cols + 1) + [Fraction(0)]
    f_phase1[n_cols] = Fraction(-1)
    tab[0] = f_phase1

    most_neg = None
    most_neg_row = None
    for i in range(1, len(tab)):
        if most_neg is None or tab[i][-1] < most_neg:
            most_neg = tab[i][-1]
            most_neg_row = i

    print(f"\n  Pivot initial : delta entre dans la base, ligne {most_neg_row} ({basis[most_neg_row-1]}) sort")
    print(f"  Element pivot : {fmt(tab[most_neg_row][n_cols])} (coefficient de delta = -1)\n")

    ops = pivot(tab, most_neg_row, n_cols)
    print_operations(ops)
    basis[most_neg_row - 1] = delta_name

    result = simplex_standard(tab, basis, col_names_phase1, phase=1, tol=DEFAULT_TOL)

    delta_val = Fraction(0)
    if delta_name in basis:
        row_delta = basis.index(delta_name) + 1
        delta_val = tab[row_delta][-1]

    if delta_val > 0:
        print("-"*60)
        print(f"  delta* = {fmt(delta_val)} > 0")
        print("  -> PROBLEME INFAISABLE")
        print("  Le domaine realisable est vide.\n")
        return False, tab, basis, col_names_phase1

    print(f"  delta* = 0 -> Le domaine realisable est non vide. Passage en Phase II.\n")

    move_delta_out_of_basis(tab, basis, col_names_phase1)

    delta_col = col_names_phase1.index(delta_name)
    for row in tab:
        row.pop(delta_col)
    col_names_phase2 = [c for c in col_names_phase1 if c != delta_name]

    stop = restore_phase2_f(tab, basis, col_names_phase2, x_names, c_orig)
    print("  Ligne f reconstruite avec le critere original.")
    print_tableau(stop, basis, col_names_phase2, title="Tableau de Phase II (apres reconstruction de f)")

    return True, stop, basis, col_names_phase2


def simplex_standard(tab, basis, col_names, phase=None, tol=DEFAULT_TOL, visited_bases=None):
    """Solve le simplexe standard tant que possible."""
    if visited_bases is None:
        visited_bases = []

    bland_rule_active = False
    iter_num = 0
    while True:
        iter_num += 1
        titre = f"Tableau initial" if iter_num == 1 and phase is None else \
                f"Phase {phase} -- Iteration {iter_num}" if phase else \
                f"Iteration {iter_num}"
        print_tableau(tab, basis, col_names, title=titre)

        basis_key = tuple(basis)
        if basis_key in visited_bases:
            print("-> BASE DEJA RENCONTREE : risque de cyclage detecte.")
            if not bland_rule_active:
                bland_rule_active = True
                print("  Activation de la regle de Bland pour eviter le cyclage.")
        else:
            visited_bases.append(basis_key)

        degenerate, zero_base_vars = detect_degeneracy(tab, basis, tol)
        if degenerate:
            if not bland_rule_active:
                bland_rule_active = True
                print("-> DEGENERECENCE DETECTEE : RHS nul pour les variables de base suivantes :")
                print(f"   {zero_base_vars}")
                print("  Activation de la regle de Bland pour le pivot courant et suivants.")
            else:
                print("-> DEGENERECENCE PERSISTANTE : RHS nul pour")
                print(f"   {zero_base_vars}")
        elif bland_rule_active:
            bland_rule_active = False
            print("-> Sortie de la degenerescence : regle de Bland desactive.")

        if bland_rule_active:
            print("  Pivotage avec regle de Bland active.")
        else:
            print("  Pivotage standard (plus grand cout reduit).")

        j_in = choisir_entrant(tab, col_names, bland=bland_rule_active)
        if j_in is None:
            zero_nonbasic = []
            for j, name in enumerate(col_names):
                if name not in basis and is_zero(tab[0][j], tol):
                    zero_nonbasic.append(name)
            if zero_nonbasic:
                print("-> OPTIMALITE ATTEINTE (infinite de solutions optimales)")
                print(f"  Variables non-basiques a cout reduit nul : {zero_nonbasic}")
                print("  Le sommet courant est optimal mais l'optimum est atteint sur")
                print("  tout un ensemble (arete ou face) -- infinite de solutions.\n")
            else:
                print("-> OPTIMALITE ATTEINTE\n")
            return "optimal"

        i_out = choisir_sortant(tab, j_in, bland=bland_rule_active)
        if i_out is None:
            print(f"-> PROBLEME NON BORNE")
            print(f"  La colonne {col_names[j_in]} a tous ses coefficients <= 0 dans les")
            print(f"  lignes de contraintes -> pas d'optimum fini alors probléme non borne.\n")
            return "non_borne"

        p = tab[i_out][j_in]
        print(f"  Variable entrante : {col_names[j_in]}  (cout reduit = {fmt(tab[0][j_in])})")
        print(f"  Variable sortante : {basis[i_out-1]}  (ligne {i_out})")
        print(f"  Element pivot     : {fmt(p)}")
        if is_zero(tab[i_out][-1], tol):
            print("  PIVOT DEGENERE : la variable sortante a un second membre nul ; la valeur de f peut rester identique.")
        print("  Test du ratio minimum :")
        for i in range(1, len(tab)):
            a = tab[i][j_in]
            if a > 0:
                r = tab[i][-1] / a
                marker = " <- min" if i == i_out else ""
                print(f"    Ligne {i} ({basis[i-1]}) : {fmt(tab[i][-1])} / {fmt(a)} = {fmt(r)}{marker}")
            else:
                print(f"    Ligne {i} ({basis[i-1]}) : ratio ignore (coeff <= 0)")
        print()

        ops = pivot(tab, i_out, j_in)
        print_operations(ops)
        basis[i_out - 1] = col_names[j_in]


def solve(c, A, b, sens="max", noms_vars=None):
    """Resout le probleme en appliquant toujours le critere entier si necessaire."""
    tab, basis, col_names, c_orig, x_names = build_tableau(c, A, b, sens, noms_vars)

    need_phase1 = any(row[-1] < 0 for row in tab[1:])
    if need_phase1:
        print("\n  Membres droits negatifs detectes -> Methode a deux phases requise.")
        faisable, tab, basis, col_names = phase1(tab, basis, col_names, x_names, c_orig)
        if not faisable:
            return None
        print("\n" + "="*60)
        print("  PHASE II -- Optimisation")
        print("="*60)
        result = simplex_standard(tab, basis, col_names, phase=2, tol=DEFAULT_TOL)
    else:
        result = simplex_standard(tab, basis, col_names, tol=DEFAULT_TOL)

    if result == "non_borne" or result != "optimal":
        return None

    print_tableau(tab, basis, col_names, title="Tableau final optimal (avant analyse de face optimale)")
    x_vals = extract_solution(tab, basis, col_names, x_names)

    infinite_optima, sommets, f_star, desc = detect_optimal_face(tab, basis, col_names, x_names)
    if infinite_optima:
        print("\n  INFINI D'OPTIMA DETECTE.")
        print(desc)

    cut_iter = 0
    if has_fractional_solution(x_vals):
        print("\n  Solution non entiere detectee, lancement des coupes de Gomory.")
        while True:
            result_coupe = choose_integer_cut(tab, basis, col_names, x_names)
            if result_coupe is None:
                print("\n  Toutes les variables de base sont entieres.\n")
                break

            cut_iter += 1
            cut_row, cut_var, val, frac = result_coupe
            print(f"\n{'-'*60}")
            print(f"  Coupe de Gomory #{cut_iter}")
            print(f"{'-'*60}")
            col_names = generate_cut(tab, basis, col_names, cut_row, cut_var, val, frac)
            print_tableau(tab, basis, col_names, title=f"Tableau apres ajout de la coupe #{cut_iter}")
            status = dual_simplex_step(tab, basis, col_names)
            if status == "infaisable":
                print("  -> PROBLEME ENTIER INFAISABLE\n")
                return None
            x_vals = extract_solution(tab, basis, col_names, x_names)
            if not has_fractional_solution(x_vals):
                print("\n  Solution entiere trouvee.\n")
                break

    f_star = -tab[0][-1]
    print_tableau(tab, basis, col_names, title="Tableau final entier")
    print("="*60)
    print("  SOLUTION OPTIMALE ENTIERE")
    print("="*60)
    x_str = ", ".join(f"{name} = {fmt(x_vals.get(name, Fraction(0)))}" for name in x_names)
    print(f"  x* = ({x_str})")
    if sens == "min":
        f_real = sum(c_orig[j] * x_vals.get(x_names[j], Fraction(0)) for j in range(len(x_names)))
        print(f"  f* = {fmt(f_real)}  (valeur MIN originale, entiere)")
    else:
        print(f"  f* = {fmt(f_star)}")

    if has_fractional_solution(x_vals):
        print("  XX ATTENTION : certaines variables ne sont pas entieres.")
    else:
        print("  OK Toutes les variables de decision sont entieres.")

    normal_simplex = not need_phase1 and cut_iter == 0 and not has_fractional_solution(x_vals)
    return {
        "tab": tab,
        "basis": basis,
        "col_names": col_names,
        "x_names": x_names,
        "c_orig": c_orig,
        "sens": sens,
        "x_vals": x_vals,
        "f_star": f_star,
        "normal_simplex": normal_simplex,
        "cut_iter": cut_iter,
    }
