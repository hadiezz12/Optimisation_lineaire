from fractions import Fraction


def fmt(f: Fraction) -> str:
    """Affiche une fraction : entier si denominateur=1, sinon p/q."""
    if f.denominator == 1:
        return str(f.numerator)
    return f"{f.numerator}/{f.denominator}"

def print_tableau(tab, basis, col_names, title=None):
    if title:
        print(f"\n{'-'*60}")
        print(f"  {title}")
        print(f"{'-'*60}")

    n_cols = len(col_names)

    # Largeur de chaque colonne (au moins 6)
    col_w = [max(6, len(name)) for name in col_names]
    rhs_w = 8
    label_w = max(4, max(len(b) for b in ["f"] + list(basis)))

    # En-tete
    header = " " * label_w + "  "
    for i, name in enumerate(col_names):
        header += name.center(col_w[i] + 2)
    header += " |  " + "RHS".center(rhs_w)
    print(header)

    # Ligne f
    f_row = "f".ljust(label_w) + "  "
    for i in range(n_cols):
        f_row += fmt(tab[0][i]).center(col_w[i] + 2)
    f_row += " |  " + fmt(tab[0][n_cols]).center(rhs_w)
    print(f_row)

    # Separateur
    sep_len = label_w + 2 + sum(c + 2 for c in col_w) + 4 + rhs_w
    print("-" * sep_len)

    # Lignes contraintes
    for r, row in enumerate(tab[1:]):
        label = basis[r].ljust(label_w) + "  "
        line = label
        for i in range(n_cols):
            line += fmt(row[i]).center(col_w[i] + 2)
        line += " |  " + fmt(row[n_cols]).center(rhs_w)
        print(line)

    print()

def print_operations(ops: list):
    """Affiche les operations de pivot."""
    for op in ops:
        print(f"  {op}")
    print()
