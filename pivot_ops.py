from fractions import Fraction

from display import fmt

# -----------------------------------------------------------------------------
# Operation de pivot
# -----------------------------------------------------------------------------

def pivot(tab, pivot_row, pivot_col):
    """
    Effectue un pivot sur l'element tab[pivot_row][pivot_col].
    Renvoie la liste des operations elementaires effectuees.
    """
    ops = []
    p = tab[pivot_row][pivot_col]
    n_rows = len(tab)
    n_cols = len(tab[0])

    # 1. Normaliser la ligne pivot
    ops.append(f"L{pivot_row} <- L{pivot_row} / {fmt(p)}")
    for j in range(n_cols):
        tab[pivot_row][j] = tab[pivot_row][j] / p

    # 2. Eliminer dans toutes les autres lignes
    for k in range(n_rows):
        if k == pivot_row:
            continue
        coeff = tab[k][pivot_col]
        if coeff == 0:
            continue
        row_label = "f" if k == 0 else f"L{k}"
        sign = "+" if -coeff > 0 else "-"
        abs_c = abs(coeff)
        if abs_c == 1:
            ops.append(f"L{k if k!=0 else 'f'} <- L{k if k!=0 else 'f'} - {fmt(coeff)}*L{pivot_row}")
        else:
            ops.append(f"L{'f' if k==0 else k} <- L{'f' if k==0 else k} - {fmt(coeff)}*L{pivot_row}")
        for j in range(n_cols):
            tab[k][j] = tab[k][j] - coeff * tab[pivot_row][j]

    return ops

# -----------------------------------------------------------------------------
# Simplexe standard (une iteration)
# -----------------------------------------------------------------------------

def choisir_entrant(tab, col_names, bland=False):
    """
    Choisit la colonne entrante : plus grand cout reduit positif.
    Si bland=True : plus petit indice parmi ceux > 0.
    Retourne l'indice ou None si optimal.
    """
    f_row = tab[0]
    n_cols = len(f_row) - 1  # sans RHS

    best_idx = None
    best_val = Fraction(0)

    for j in range(n_cols):
        if f_row[j] > 0:
            if bland:
                return j  # Regle de Bland : premier positif
            if f_row[j] > best_val:
                best_val = f_row[j]
                best_idx = j

    return best_idx

def choisir_sortant(tab, pivot_col, bland=False):
    """
    Test du ratio minimum. Retourne l'indice de ligne sortante (1-indexe dans tab)
    ou None si non borne.
    """
    min_ratio = None
    min_row = None

    for i in range(1, len(tab)):
        a = tab[i][pivot_col]
        if a > 0:
            ratio = tab[i][-1] / a
            if min_ratio is None or ratio < min_ratio or (ratio == min_ratio and bland and i < min_row):
                min_ratio = ratio
                min_row = i

    return min_row

# -----------------------------------------------------------------------------
# Simplexe dual (pour coupes de Gomory)
# -----------------------------------------------------------------------------

def dual_entrant(tab, leaving_row):
    """
    Test du ratio dual : parmi les colonnes ou le coefficient de la ligne
    sortante est < 0, choisir celle qui minimise |c_j / a_{leaving,j}|.
    Retourne (indice_col, ratio_min) ou (None, None) si infaisable.
    """
    f_row = tab[0]
    n_cols = len(f_row) - 1
    row = tab[leaving_row]

    best_j = None
    best_ratio = None

    for j in range(n_cols):
        if row[j] < 0:
            ratio = abs(f_row[j] / row[j])
            if best_ratio is None or ratio < best_ratio:
                best_ratio = ratio
                best_j = j

    return best_j, best_ratio
