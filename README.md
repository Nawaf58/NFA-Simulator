# Interactive NFA Simulator & Tracing Tree Visualizer

A Python GUI application built with Tkinter that simulates Nondeterministic Finite Automata (NFA) with support for $\lambda$-transitions (represented as `#`). It interactively constructs and renders an execution tracing tree showing all nondeterministic paths and acceptance states level by level.

---

## Features

* **Interactive Automaton Setup:** Dynamic GUI dialogs to define states, alphabet, start/final states, and transitions via Tkinter.
* **$\lambda$-Closure Support:** Full computation of $\lambda$-transitions (using `#` as the null symbol) across start and intermediate states.
* **Graphical Tracing Tree:** Visual level-by-level tree display showing state propagation, transition symbols, and double-circle rendering for accepting/final states.
* **Canvas Controls:** Supports horizontal/vertical scrolling and mouse wheel navigation.
* **Textual & Visual Verification:** Simultaneous display of level-wise active state sets and final acceptance status (Accepted ✅ / Rejected ❌).

---

## Data Structures & Algorithmic Design

* **Set & List (`NFA` Core):** Tracks alphabet, active states, and stack-based $\lambda$-closure expansions.
* **Dictionary (`defaultdict`):** Maps `(state, symbol)` transition pairs to reachable state lists in $O(1)$ lookup time.
* **Level-Based Node Tree (`NFAGUI`):** Structures node hierarchies with parent references, canvas coordinates, and depth tracking for canvas rendering.

---

## Project Structure

```text
├── main.py              # Tkinter GUI implementation and NFA simulation engine
├── report.pdf           # Project documentation and performance study
└── README.md
```

---

## Getting Started

### Prerequisites

* Python 3.8+
* `tkinter` (included with standard Python installations on Windows/macOS)

### Running the Simulator

Execute the script:

```bash
python main.py
```

### Input Guide

When prompted by the dialog boxes:
1. **Alphabet:** Enter symbols separated by spaces (e.g., `a b`).
2. **Number of States:** Enter total state count $N$ (states are indexed $1, 2, \dots, N$).
3. **Start & Final States:** Enter state numbers separated by spaces (e.g., `1` for start, `3` for final).
4. **Transitions:** Enter transitions in the format `from_state symbol to_state` (e.g., `1 a 2` or `1 # 3`). Click **Cancel** when done.
5. **Input String:** Enter the string to evaluate (e.g., `ab`).

---

## Authors

* **Mohammed al Bassam**
* **Nawaf al Beshr**
* **Faisal al Jammaz**
