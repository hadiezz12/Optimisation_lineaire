import contextlib
import io
import tkinter as tk
from fractions import Fraction
from tkinter import messagebox, scrolledtext, ttk

from display import fmt
from primal_dual import apply_primal_dual_constraint
from solution_utils import format_solution_vector
from solver import solve


def parse_fraction(s: str) -> Fraction:
    s = s.strip()
    if not s:
        raise ValueError("valeur vide")
    if '/' in s:
        num, den = s.split('/')
        return Fraction(int(num.strip()), int(den.strip()))
    return Fraction(s)


class SimplexGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Solveur Simplexe -- Interface graphique")
        root.geometry("1150x780")
        root.minsize(900, 650)

        self.entry_c: list[ttk.Entry] = []
        self.entry_A: list[list[ttk.Entry]] = []
        self.entry_b: list[ttk.Entry] = []
        self.sens_var = tk.StringVar(value="max")
        self.n_var = tk.IntVar(value=2)
        self.m_var = tk.IntVar(value=2)
        self.metadata = None

        self._build_setup_frame()
        self._build_constraints_frame()
        self._build_action_frame()
        self._build_output_frame()
        self._regenerate_fields()

    # ------------------------------------------------------------------
    # Construction de l'interface
    # ------------------------------------------------------------------

    def _build_setup_frame(self):
        frame = ttk.LabelFrame(self.root, text="Configuration du probleme")
        frame.pack(fill="x", padx=10, pady=(10, 5))

        ttk.Label(frame, text="Variables de decision (n) :").grid(row=0, column=0, padx=5, pady=8, sticky="w")
        ttk.Spinbox(frame, from_=1, to=20, textvariable=self.n_var, width=5).grid(row=0, column=1, padx=5, pady=8)

        ttk.Label(frame, text="Contraintes (m, type <=) :").grid(row=0, column=2, padx=5, pady=8, sticky="w")
        ttk.Spinbox(frame, from_=1, to=20, textvariable=self.m_var, width=5).grid(row=0, column=3, padx=5, pady=8)

        ttk.Label(frame, text="Sens :").grid(row=0, column=4, padx=(20, 5), pady=8, sticky="w")
        ttk.Radiobutton(frame, text="max", value="max", variable=self.sens_var).grid(row=0, column=5, padx=2)
        ttk.Radiobutton(frame, text="min", value="min", variable=self.sens_var).grid(row=0, column=6, padx=2)

        ttk.Button(frame, text="Generer les champs", command=self._regenerate_fields).grid(
            row=0, column=7, padx=15, pady=8
        )

        hint = ttk.Label(
            frame,
            text="  Astuce : pour une contrainte >=, multipliez toute la ligne par -1 avant la saisie.",
            foreground="#555",
        )
        hint.grid(row=1, column=0, columnspan=8, padx=5, pady=(0, 8), sticky="w")

    def _build_constraints_frame(self):
        outer = ttk.LabelFrame(self.root, text="Saisie de l'objectif et des contraintes")
        outer.pack(fill="x", padx=10, pady=5)

        canvas = tk.Canvas(outer, height=220, highlightthickness=0)
        scrollbar_y = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        scrollbar_x = ttk.Scrollbar(outer, orient="horizontal", command=canvas.xview)
        self.scrollable_frame = ttk.Frame(canvas)
        self.scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

    def _build_action_frame(self):
        frame = ttk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=5)

        ttk.Button(frame, text="Resoudre", command=self._on_solve).pack(side="left", padx=5)
        ttk.Button(frame, text="Effacer la sortie", command=self._clear_output).pack(side="left", padx=5)
        ttk.Button(
            frame,
            text="Ajouter contrainte primale-duale",
            command=self._on_primal_dual,
        ).pack(side="left", padx=5)
        ttk.Button(frame, text="Quitter", command=self.root.destroy).pack(side="right", padx=5)

    def _build_output_frame(self):
        frame = ttk.LabelFrame(self.root, text="Sortie du solveur")
        frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        self.output = scrolledtext.ScrolledText(
            frame, font=("Consolas", 10), wrap="none", background="#1e1e1e", foreground="#dcdcdc",
            insertbackground="#dcdcdc",
        )
        self.output.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # Construction dynamique des champs de saisie
    # ------------------------------------------------------------------

    def _regenerate_fields(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.entry_c = []
        self.entry_A = []
        self.entry_b = []

        n = max(1, self.n_var.get())
        m = max(1, self.m_var.get())

        # Ligne d'objectif
        ttk.Label(self.scrollable_frame, text="Objectif :", font=("Segoe UI", 10, "bold")).grid(
            row=0, column=0, padx=6, pady=4, sticky="w"
        )
        for j in range(n):
            ttk.Label(self.scrollable_frame, text=f"c{j+1} =").grid(row=0, column=1 + 2*j, padx=2, pady=4)
            entry = ttk.Entry(self.scrollable_frame, width=7, justify="center")
            entry.insert(0, "0")
            entry.grid(row=0, column=2 + 2*j, padx=2, pady=4)
            self.entry_c.append(entry)

        # Lignes de contraintes
        for i in range(m):
            row_idx = i + 1
            ttk.Label(self.scrollable_frame, text=f"C{i+1} :", font=("Segoe UI", 10, "bold")).grid(
                row=row_idx, column=0, padx=6, pady=4, sticky="w"
            )
            row_entries = []
            for j in range(n):
                ttk.Label(self.scrollable_frame, text=f"a{i+1},{j+1} =").grid(
                    row=row_idx, column=1 + 2*j, padx=2, pady=4
                )
                entry = ttk.Entry(self.scrollable_frame, width=7, justify="center")
                entry.insert(0, "0")
                entry.grid(row=row_idx, column=2 + 2*j, padx=2, pady=4)
                row_entries.append(entry)
            self.entry_A.append(row_entries)

            ttk.Label(self.scrollable_frame, text="<=").grid(row=row_idx, column=1 + 2*n, padx=8, pady=4)
            entry_b = ttk.Entry(self.scrollable_frame, width=7, justify="center")
            entry_b.insert(0, "0")
            entry_b.grid(row=row_idx, column=2 + 2*n, padx=2, pady=4)
            self.entry_b.append(entry_b)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _clear_output(self):
        self.output.delete("1.0", tk.END)

    def _append_output(self, text: str):
        self.output.insert(tk.END, text)
        self.output.see(tk.END)

    def _collect_problem(self):
        try:
            c = [parse_fraction(e.get()) for e in self.entry_c]
            A = [[parse_fraction(e.get()) for e in row] for row in self.entry_A]
            b = [parse_fraction(e.get()) for e in self.entry_b]
        except Exception as ex:
            messagebox.showerror("Erreur de saisie", f"Valeur invalide : {ex}")
            return None
        return c, A, b

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def _on_solve(self):
        data = self._collect_problem()
        if data is None:
            return
        c, A, b = data
        sens = self.sens_var.get()

        buf = io.StringIO()
        metadata = None
        with contextlib.redirect_stdout(buf):
            try:
                metadata = solve(c, A, b, sens=sens)
            except Exception as ex:
                buf.write(f"\n\nERREUR LORS DE LA RESOLUTION : {ex}\n")

        self._clear_output()
        self._append_output(buf.getvalue())
        self.metadata = metadata

        if metadata is None:
            messagebox.showinfo(
                "Resolution",
                "Le solveur n'a pas trouve de solution finale (voir le journal pour les details).",
            )

    def _on_primal_dual(self):
        if self.metadata is None:
            messagebox.showinfo(
                "Indisponible",
                "Lancez d'abord une resolution complete avant d'ajouter une contrainte primale-duale.",
            )
            return
        if not self.metadata.get("normal_simplex"):
            messagebox.showinfo(
                "Indisponible",
                "Le tableau final n'est pas un simplexe normal exploitable pour la methode primale-duale.",
            )
            return

        dlg = tk.Toplevel(self.root)
        dlg.title("Nouvelle contrainte primale-duale")
        dlg.transient(self.root)
        dlg.grab_set()

        ttk.Label(
            dlg,
            text="Saisie de la nouvelle contrainte de type <= sur les variables x1..xn :",
            font=("Segoe UI", 10, "bold"),
        ).pack(padx=12, pady=(12, 6))

        form = ttk.Frame(dlg)
        form.pack(padx=12, pady=4)

        entries = {}
        for j, name in enumerate(self.metadata["x_names"]):
            ttk.Label(form, text=f"Coefficient de {name} :").grid(row=j, column=0, padx=4, pady=3, sticky="w")
            e = ttk.Entry(form, width=10, justify="center")
            e.insert(0, "0")
            e.grid(row=j, column=1, padx=4, pady=3)
            entries[name] = e

        row_beta = len(self.metadata["x_names"])
        ttk.Label(form, text="Membre droit (beta) :").grid(row=row_beta, column=0, padx=4, pady=3, sticky="w")
        entry_beta = ttk.Entry(form, width=10, justify="center")
        entry_beta.insert(0, "0")
        entry_beta.grid(row=row_beta, column=1, padx=4, pady=3)

        def run():
            try:
                alpha = {
                    name: parse_fraction(entries[name].get()) for name in self.metadata["x_names"]
                }
                beta = parse_fraction(entry_beta.get())
            except Exception as ex:
                messagebox.showerror("Erreur de saisie", f"Valeur invalide : {ex}")
                return

            dlg.destroy()
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                try:
                    sat, infeas, _, basis, col_names, x_vals, f_star, pivots = apply_primal_dual_constraint(
                        self.metadata["tab"],
                        self.metadata["basis"],
                        self.metadata["col_names"],
                        self.metadata["x_names"],
                        alpha,
                        beta,
                    )
                    if infeas:
                        print("\n(P') a un domaine vide : la nouvelle contrainte est incompatible.")
                    elif sat:
                        print("\nL'optimum courant satisfait deja la nouvelle contrainte.")
                    else:
                        print(f"\nPrimal-dual termine en {pivots} pivot(s).")
                        print(f"  x* = {format_solution_vector(x_vals, self.metadata['x_names'])}")
                        print(f"  f* = {fmt(f_star)}")
                except Exception as ex:
                    print(f"\nERREUR : {ex}")

            self._append_output("\n" + "#"*60 + "\n")
            self._append_output("#  Methode primale-duale\n")
            self._append_output("#"*60 + "\n")
            self._append_output(buf.getvalue())

        button_frame = ttk.Frame(dlg)
        button_frame.pack(pady=12)
        ttk.Button(button_frame, text="Appliquer", command=run).pack(side="left", padx=6)
        ttk.Button(button_frame, text="Annuler", command=dlg.destroy).pack(side="left", padx=6)


def main():
    root = tk.Tk()
    try:
        style = ttk.Style(root)
        if "vista" in style.theme_names():
            style.theme_use("vista")
    except Exception:
        pass
    SimplexGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
