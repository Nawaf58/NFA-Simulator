import tkinter as tk
from tkinter import simpledialog, messagebox
from collections import defaultdict


class NFA:
    def __init__(self, states, alphabet, start_states, final_states, transitions):
        self.states = states
        self.alphabet = alphabet
        self.start_states = start_states
        self.final_states = final_states
        self.transitions = transitions

    def lambda_closure(self, states):
        stack = list(states)
        closure = set(states)
        while stack:
            state = stack.pop()
            for next_state in self.transitions.get((state, '#'), []):
                if next_state not in closure:
                    closure.add(next_state)
                    stack.append(next_state)
        return closure

    def move(self, states, symbol):
        next_states = set()
        for state in states:
            for next_state in self.transitions.get((state, symbol), []):
                next_states.add(next_state)
        return next_states


class NFAGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("NFA Input Tracing Tree")

        self.master.geometry("1200x700")
        self.master.minsize(800, 500)

        self.frame = tk.Frame(master)
        self.frame.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(self.frame, bg='white')
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.h_scroll = tk.Scrollbar(self.frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.v_scroll = tk.Scrollbar(self.frame, orient=tk.VERTICAL, command=self.canvas.yview)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas.configure(xscrollcommand=self.h_scroll.set, yscrollcommand=self.v_scroll.set)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Shift-MouseWheel>", self._on_shift_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel_linux_up)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel_linux_down)

        self.info_label = tk.Label(self.master, text="", font=("Arial", 14))
        self.info_label.pack(pady=10)

        self.trace_label = tk.Label(self.master, text="", font=("Consolas", 11), justify="left")
        self.trace_label.pack(pady=5)

        self.tree_levels = []
        self.nodes_by_id = {}
        self.radius = 20

        self.get_nfa_parameters()

    def _on_canvas_configure(self, event):
        self.canvas.config(scrollregion=self.canvas.bbox("all"))

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_shift_mousewheel(self, event):
        self.canvas.xview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_mousewheel_linux_up(self, event):
        self.canvas.yview_scroll(-1, "units")

    def _on_mousewheel_linux_down(self, event):
        self.canvas.yview_scroll(1, "units")

    def get_nfa_parameters(self):
        try:
            alphabet_str = simpledialog.askstring("Input", "Enter alphabet symbols separated by space:")
            self.alphabet = alphabet_str.split()

            num_states_str = simpledialog.askstring("Input", "Enter number of states:")
            num_states = int(num_states_str)
            self.states = set(range(1, num_states + 1))

            start_str = simpledialog.askstring("Input", "Enter start states separated by space:")
            self.start_states = set(map(int, start_str.split()))

            final_str = simpledialog.askstring("Input", "Enter final states separated by space:")
            self.final_states = set(map(int, final_str.split()))

            self.transitions = defaultdict(list)
            messagebox.showinfo("Transitions", "Enter transitions: from_state symbol to_state\nUse '#' for lambda. Cancel when done.")
            while True:
                trans = simpledialog.askstring("Transition", "Transition (Cancel to stop):")
                if trans is None:
                    break
                frm, sym, to = trans.split()
                frm, to = int(frm), int(to)
                self.transitions[(frm, sym)].append(to)

            self.input_string = simpledialog.askstring("Input", "Enter input string:") or ""

            self.nfa = NFA(self.states, self.alphabet, self.start_states, self.final_states, self.transitions)

            self.build_tree()
            self.draw_tree()
            self.update_trace_and_result()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def build_tree(self):
        self.tree_levels = []
        self.nodes_by_id = {}
        node_id = 0

        start_closure = self.nfa.lambda_closure(self.start_states)
        level0 = []
        for s in sorted(start_closure):
            node = {
                "id": node_id, "state": s,
                "parent": None, "symbol": None,
                "level": 0, "x": 0, "y": 0
            }
            self.nodes_by_id[node_id] = node
            level0.append(node)
            node_id += 1
        self.tree_levels.append(level0)

        for pos, sym in enumerate(self.input_string):
            prev = self.tree_levels[-1]
            new = []
            for parent in prev:
                nxt = self.nfa.move({parent["state"]}, sym)
                nxt = self.nfa.lambda_closure(nxt)
                for ns in sorted(nxt):
                    node = {
                        "id": node_id, "state": ns,
                        "parent": parent["id"], "symbol": sym,
                        "level": pos + 1, "x": 0, "y": 0
                    }
                    self.nodes_by_id[node_id] = node
                    new.append(node)
                    node_id += 1
            self.tree_levels.append(new)

    def draw_tree(self):
        self.canvas.delete("all")

        if not self.tree_levels:
            return

        y_start = 100
        y_step = 120
        x_step = 120

        max_nodes = max(len(level) for level in self.tree_levels) or 1
        canvas_width = max(1000, 200 + max_nodes * x_step)
        canvas_height = max(700, y_start + (len(self.tree_levels) + 1) * y_step)
        self.canvas.config(scrollregion=(0, 0, canvas_width, canvas_height))

        for li, level in enumerate(self.tree_levels):
            y = y_start + li * y_step
            count = len(level)
            if not count:
                continue

            total_width = (count - 1) * x_step
            left_x = (canvas_width - total_width) / 2

            for i, node in enumerate(level):
                x = left_x + i * x_step
                node["x"], node["y"] = x, y

                if node["state"] in self.final_states:
                    self.canvas.create_oval(
                        x - self.radius - 4, y - self.radius - 4,
                        x + self.radius + 4, y + self.radius + 4,
                        outline="black", width=2
                    )
                    self.canvas.create_oval(
                        x - self.radius, y - self.radius,
                        x + self.radius, y + self.radius,
                        fill="lightgray",
                        outline="black", width=2
                    )
                else:
                    self.canvas.create_oval(
                        x - self.radius, y - self.radius,
                        x + self.radius, y + self.radius,
                        fill="lightgray",
                        outline="black", width=2
                    )

                self.canvas.create_text(x, y, text=str(node["state"]), font=("Arial", 11))

        for level in self.tree_levels[1:]:
            for node in level:
                parent = self.nodes_by_id[node["parent"]]
                x1, y1 = parent["x"], parent["y"]
                x2, y2 = node["x"], node["y"]
                self.canvas.create_line(x1, y1 + self.radius, x2, y2 - self.radius, arrow=tk.LAST)

                if node["symbol"]:
                    self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2 - 10, text=node["symbol"], font=("Arial", 9))

        self._draw_level_headers(y_start, y_step)

    def _draw_level_headers(self, y_start, y_step):
        if not self.tree_levels:
            return
        x_label = 60
        self.canvas.create_text(x_label, y_start, text="λ", font=("Arial", 12, "bold"))
        for idx, sym in enumerate(self.input_string, start=1):
            y = y_start + idx * y_step
            self.canvas.create_text(x_label, y, text=sym, font=("Arial", 12, "bold"))

    def update_trace_and_result(self):
        traces = []
        if self.tree_levels:
            traces.append(f"λ : {set(node['state'] for node in self.tree_levels[0])}")
        for i in range(1, len(self.tree_levels)):
            sym = self.input_string[i - 1] if i - 1 < len(self.input_string) else "?"
            traces.append(f"{sym} : {set(node['state'] for node in self.tree_levels[i])}")

        self.trace_label.config(text="\n".join(traces))

        final_idx = min(len(self.tree_levels) - 1, len(self.input_string))
        final_states = {node["state"] for node in self.tree_levels[final_idx]}

        if final_states & self.final_states:
            self.info_label.config(text=f"Input Accepted ✅ Final states: {final_states}")
        else:
            self.info_label.config(text=f"Input Rejected ❌ Final states: {final_states}")


if __name__ == "__main__":
    root = tk.Tk()
    gui = NFAGUI(root)
    root.mainloop()
