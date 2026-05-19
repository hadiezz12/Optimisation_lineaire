from fractions import Fraction

from display import fmt, print_operations, print_tableau
from pivot_ops import pivot
from solution_utils import extract_solution, format_solution_vector, is_zero


def force_iteration_on_zero_reduced_cost(tab, basis, col_names, x_names, entering_col, tol=Fraction(0)):
    entering_name = col_names[entering_col]
    if not is_zero(tab[0][entering_col], tol):
        raise ValueError(f"La colonne {entering_name} n'a pas un coef nul dans la ligne f.")

    candidates = []
    for i in range(1, len(tab)):
        a = tab[i][entering_col]
        if a > tol:
            candidates.append((tab[i][-1] / a, i))

    if not candidates:
        direction = {name: Fraction(0) for name in x_names}
        for i, bv in enumerate(basis):
            if bv in x_names:
                direction[bv] = -tab[i+1][entering_col]
        if entering_name in x_names:
            direction[entering_name] = Fraction(1)

        return {
            "type": "ray",
            "entering": entering_name,
            "direction": direction,
            "description": f"Variable hors-base {entering_name} peut croître indéfiniment sans changer f.",
        }

    ratio, leaving_row = min(candidates, key=lambda x: (x[0], x[1]))
    leaving_name = basis[leaving_row - 1]

    print(f"  Itération forcée : variable entrante = {entering_name}")
    print(f"  Coefficients de la colonne : {[fmt(tab[i][entering_col]) for i in range(1, len(tab))]}")
    print(f"  Ratios possibles : {[fmt(tab[i][-1] / tab[i][entering_col]) if tab[i][entering_col] > tol else 'inf' for i in range(1, len(tab))]}")
    print(f"  Variable sortante = {leaving_name} (ligne {leaving_row})")
    print(f"  Pivot = {fmt(tab[leaving_row][entering_col])}\n")

    ops = pivot(tab, leaving_row, entering_col)
    print_operations(ops)
    basis[leaving_row - 1] = entering_name
    print_tableau(tab, basis, col_names, title=f"Tableau d'analyse forcée sur {entering_name}")

    new_x = extract_solution(tab, basis, col_names, x_names)
    f_new = -tab[0][-1]

    return {
        "type": "pivot",
        "entering": entering_name,
        "leaving": leaving_name,
        "new_x": new_x,
        "f_new": f_new,
        "degenerate": False,
    }


def detect_optimal_face(tab, basis, col_names, x_names, tol=Fraction(0)):
    zero_columns = [j for j, name in enumerate(col_names) if name not in basis and is_zero(tab[0][j], tol)]
    current_x = extract_solution(tab, basis, col_names, x_names)
    f_star = -tab[0][-1]

    if not zero_columns:
        return False, [current_x], f_star, "Optimum unique."

    print("\nDetection d'une face optimale :")
    print(f"  Variables hors-base avec coef nul dans la ligne f : {[col_names[j] for j in zero_columns]}")
    sommets = [current_x]
    descriptions = []
    first_desc = f"Sommet 1 : x = {format_solution_vector(current_x, x_names)}, f* = {fmt(f_star)}"
    descriptions.append(first_desc)

    for idx, j in enumerate(zero_columns, start=2):
        col_name = col_names[j]
        tab_copy = [row[:] for row in tab]
        basis_copy = basis[:]
        result = force_iteration_on_zero_reduced_cost(tab_copy, basis_copy, col_names, x_names, j, tol=tol)

        if result["type"] == "ray":
            direction = result["direction"]
            direction_str = ", ".join(f"{name} = {fmt(direction[name])}" for name in x_names)
            desc = (
                f"Rayon non borné détecté pour {col_name} : "
                f"{format_solution_vector(current_x, x_names)} + t * ({direction_str}) , t >= 0"
            )
            return True, [current_x], f_star, desc

        new_x = result["new_x"]
        if not is_zero(result["f_new"] - f_star, tol):
            raise RuntimeError("Bug : la valeur de f a changé après l'itération forcée.")

        sommet_desc = f"Sommet {idx} : x = {format_solution_vector(new_x, x_names)}, f* = {fmt(result['f_new'])}"
        if new_x == current_x:
            sommet_desc += " (dégénérescence : même sommet)"

        descriptions.append(sommet_desc)
        sommets.append(new_x)

    if len(sommets) == 2:
        ensemble = f"{{ λ × {format_solution_vector(sommets[0], x_names)} + (1−λ) × {format_solution_vector(sommets[1], x_names)} : λ ∈ [0,1] }}"
    else:
        points = " + ".join(f"λ{i+1} × {format_solution_vector(sommets[i], x_names)}" for i in range(len(sommets)))
        ensemble = f"{{ {points} : λ_i ≥ 0, somme(λ_i)=1 }}"

    full_desc = "\n".join(descriptions) + "\nEnsemble des optima : " + ensemble
    return True, sommets, f_star, full_desc
