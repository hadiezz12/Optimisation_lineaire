# Solveur Simplex

Un solveur de programmation linéaire complet en Python implémentant l'algorithme du Simplex avec des fonctionnalités avancées.

## 🎯 Fonctionnalités

- **Algorithme Simplex Primal-Dual** : Résolution efficace de problèmes de programmation linéaire
- **Méthode à Deux Phases** : Gestion automatique des problèmes avec domaines réalisables non-triviaux
- **Coupes de Gomory** : Support de la programmation en nombres entiers (mixed-integer linear programming)
- **Calculs Exacts** : Utilisation des fractions Python pour éviter les erreurs d'arrondi
- **Détection de Dégénérescence** : Identification des cas dégénérés
- **Analyse de Faces Optimales** : Détection et traitement des faces optimales du domaine réalisable
- **Interface Graphique (GUI)** : Interface utilisateur conviviale avec Tkinter
- **Interface Ligne de Commande (CLI)** : Mode interactif pour utilisateurs avancés

## 📋 Prérequis

- Python 3.7+
- Tkinter (généralement inclus avec Python)

## 🚀 Installation

1. Clonez le dépôt ou téléchargez les fichiers
2. Naviguez dans le répertoire du projet

```bash
cd simplex_solver
```

## 💻 Utilisation

### Option 1 : Interface Graphique (Recommandée)

```bash
python lancer.py
```

ou directement :

```bash
python gui.py
```

#### Étapes :
1. Définissez le nombre de variables et de contraintes
2. Choisissez le sens de l'optimisation (max / min)
3. Saisissez les coefficients de la fonction objectif
4. Saisissez les coefficients des contraintes (format : ax + by ≤ c)
5. Cliquez sur "Résoudre" pour obtenir la solution

**Note** : Pour les contraintes de type ≥, multipliez toute la ligne par -1 avant la saisie.

### Option 2 : Interface Ligne de Commande

```bash
python cli.py
```

Le menu interactif vous guidera pour saisir votre problème :
- Nombre de variables
- Nombre de contraintes
- Coefficients de l'objectif
- Coefficients des contraintes
- Membres droits

## 📁 Structure du Projet

```
simplex_solver/
├── lancer.py              # Point d'entrée principal (GUI)
├── gui.py                 # Interface graphique Tkinter
├── cli.py                 # Interface ligne de commande
├── solver.py              # Moteur de résolution (algorithme Simplex)
├── tableau.py             # Gestion du tableau Simplex
├── pivot_ops.py           # Opérations de pivot
├── gomory.py              # Coupes de Gomory (nombres entiers)
├── primal_dual.py         # Méthode primal-dual
├── optimal_face.py        # Détection de faces optimales
├── solution_utils.py      # Utilitaires de solution
├── display.py             # Formatage et affichage des résultats
├── constants.py           # Constantes du projet
└── README.md              # Ce fichier
```

## 📊 Exemple d'Utilisation (GUI)

**Problème** : Maximiser 3x₁ + 2x₂

Sous les contraintes :
- x₁ + x₂ ≤ 4
- 2x₁ + x₂ ≤ 7
- x₁, x₂ ≥ 0

**Procédure** :
1. Lancez `python lancer.py`
2. Définissez n=2 variables, m=2 contraintes
3. Choisissez "max" pour maximisation
4. Saisissez l'objectif : c₁=3, c₂=2
5. Saisissez les contraintes
6. Résolvez pour obtenir : x₁=3, x₂=1, valeur objectif=11

## 🔢 Formats d'Entrée

Les champs acceptent :
- **Entiers** : `5`, `-3`
- **Décimaux** : `2.5`, `0.75`
- **Fractions** : `3/2`, `7/4`

## 🛠️ Technologies Utilisées

- **Python 3** : Langage de programmation
- **Tkinter** : Interface graphique
- **Fractions** : Arithmétique exacte
- **Algorithme Simplex** : Optimisation linéaire

## 📝 Fonctionnalités Avancées

### Méthode à Deux Phases
Lorsque le domaine réalisable n'est pas trivial (p.ex., certains membres droits sont négatifs), la méthode à deux phases est automatiquement appliquée :
- **Phase I** : Trouve un point de base admissible
- **Phase II** : Optimise selon l'objectif original

### Coupes de Gomory
Pour les problèmes nécessitant des solutions en nombres entiers, l'algorithme applique automatiquement des coupes de Gomory pour raffiner progressivement la solution.

### Anti-Cyclage
La règle de Bland est implémentée pour détecter et prévenir le cyclage dans les cas dégénérés.

## 📈 Cas de Test

Le solveur gère :
- Problèmes simples en 2-3 variables
- Problèmes multi-dimensionnels
- Domaines réalisables vides
- Solutions infinies
- Cas dégénérés

## 🐛 Débogage

Les sorties détaillées incluent :
- État du tableau à chaque itération
- Variables entrantes/sortantes
- Opérations de pivot
- Détection de dégénérescence
- Faces optimales

## 📄 Licence

Projet académique - À usage libre

## 👨‍💻 Auteur

Développé comme projet de travaux dirigés (TD) en programmation linéaire.

## 💡 Conseils d'Utilisation

1. **Valeurs Simples** : Commencez avec des problèmes simples pour valider
2. **Fractions** : Utilisez les fractions (ex: 1/3) pour résultats exacts
3. **Contraintes ≥** : Multipliez par -1 pour convertir en contraintes ≤
4. **Pas de Limites Supérieures** : Les variables sont supposées positives (x ≥ 0)
5. **Console** : Activez le mode CLI pour voir les détails techniques

## ❓ FAQ

**Q: Comment gérer une contrainte de type ≥ ?**
R: Multipliez toute la ligne par -1. Par exemple, x + y ≥ 5 devient -x - y ≤ -5

**Q: Puis-je utiliser des nombres décimaux ?**
R: Oui, mais les fractions (ex: 1/3) donnent des résultats plus exacts.

**Q: Que signifie "dégénérescence détectée" ?**
R: Le problème a des solutions de base dégénérées. L'algorithme continue mais avec la règle de Bland activée.

---

**Version** : 1.0  
**Dernière mise à jour** : Mai 2026
