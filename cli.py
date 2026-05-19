from fractions import Fraction

from display import fmt
from primal_dual import apply_primal_dual_constraint
from solution_utils import format_solution_vector
from solver import solve


# -----------------------------------------------------------------------------
# Menu interactif
# -----------------------------------------------------------------------------

def saisir_fraction(prompt):
    """Lit une valeur numerique (entier ou fraction p/q) et retourne une Fraction."""
    while True:
        try:
            s = input(prompt).strip()
            if '/' in s:
                num, den = s.split('/')
                return Fraction(int(num.strip()), int(den.strip()))
            return Fraction(s)
        except Exception:
            print("  Valeur invalide. Entrez un entier, un decimal ou une fraction (ex: 3/2).")

def menu_interactif():
    """Menu principal pour saisir et resoudre un probleme de PL."""
    print("\n" + "#"*60)
    print("#  SOLVEUR SIMPLEXE                   #")
    print("#"*60)
    print()
    print()

    # --- Nombre de variables et contraintes ---
    while True:
        try:
            n = int(input("Nombre de variables de decision (x1..xn) : ").strip())
            if n < 1: raise ValueError
            break
        except ValueError:
            print("  Entrez un entier >= 1.")

    while True:
        try:
            m = int(input("Nombre de contraintes (toutes de type <=) : ").strip())
            if m < 1: raise ValueError
            break
        except ValueError:
            print("  Entrez un entier >= 1.")

    print()
    print("  Pour une contrainte >= : multipliez toute la ligne par -1 avant de saisir.")
    print()

    # --- Sens ---
    while True:
        sens = input("Sens de l'optimisation (max / min) : ").strip().lower()
        if sens in ("max", "min"):
            break
        print("  Repondre 'max' ou 'min'.")

    # --- Objectif ---
    print(f"\nCoefficients de la fonction objectif ({sens} c1*x1 + ... + cn*xn) :")
    c = []
    for j in range(n):
        c.append(saisir_fraction(f"  c{j+1} (coeff de x{j+1}) : "))

    # --- Contraintes ---
    print(f"\nSaisie des {m} contraintes :")
    A = []
    b = []
    for i in range(m):
        print(f"\n  Contrainte {i+1} :  a1*x1 + ... + an*xn <= b")
        row = []
        for j in range(n):
            row.append(saisir_fraction(f"    a{i+1}{j+1} (coeff de x{j+1}) : "))
        A.append(row)
        b.append(saisir_fraction(f"    b{i+1} (membre droit) : "))

    # --- Recap ---
    print("\n" + "="*60)
    print("  RECAPITULATIF DU PROBLEME")
    print("="*60)
    obj_str = " + ".join(f"{fmt(c[j])}*x{j+1}" for j in range(n))
    print(f"  {sens.upper()}  {obj_str}")
    print("  Sous les contraintes :")
    for i in range(m):
        contr_str = " + ".join(f"{fmt(A[i][j])}*x{j+1}" for j in range(n))
        print(f"    {contr_str}  <=  {fmt(b[i])}")
    print("  Contrainte d'integrite : x1, ..., xn entiers")
    print("  x1, ..., xn >= 0")
    print()

    confirm = input("Lancer la resolution ? (o/n) : ").strip().lower()
    if confirm not in ("o", "oui", "y", "yes"):
        print("Resolution annulee.")
        return

    metadata = solve(c, A, b, sens=sens)
    if metadata is None:
        return

    if metadata["normal_simplex"]:
        answer = input("\nVoulez-vous ajouter une nouvelle contrainte et utiliser la methode primale-duale ? (o/n) : ").strip().lower()
        if answer in ("o", "oui", "y", "yes"):
            alpha = {}
            print("\nSaisie de la nouvelle contrainte de type <= sur les variables originales x1..xn :")
            for name in metadata["x_names"]:
                alpha[name] = saisir_fraction(f"  Coefficient de {name} : ")
            beta = saisir_fraction("  Membre droit : ")

            sat, infeas, _, basis, col_names, x_vals, f_star, pivots = apply_primal_dual_constraint(
                metadata["tab"], metadata["basis"], metadata["col_names"], metadata["x_names"], alpha, beta
            )
            if infeas:
                print("\n(P') a un domaine vide : la nouvelle contrainte est incompatible.")
                return
            if sat:
                print("\nL'optimum courant satisfait deja la nouvelle contrainte.")
                return
            print(f"\nPrimal-dual termine en {pivots} pivot(s).")
            print(f"  x* = {format_solution_vector(x_vals, metadata['x_names'])}")
            print(f"  f* = {fmt(f_star)}")
    else:
        print("\nLe tableau final n'est pas un simplexe normal exploitable pour la methode primale-duale.")


if __name__ == "__main__":
    # Affiche le menu principal et execute la saisie interactive
    print("\n" + "#"*60)
    print("#"*60)

    while True:
        print("\n" + "="*60)
        print("  MENU PRINCIPAL")
        print("="*60)
        print("\n1. Saisir et résoudre un problème")
        print("0. Quitter")
        print("-"*60)

        choix = input("\nVotre choix : ").strip().lower()
        if choix == "1":
            menu_interactif()
        elif choix == "0":
            print("\nAu revoir !")
            break
        else:
            print("\nChoix invalide. Entrez 1 ou 0.")
