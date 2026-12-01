import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from benchmarks import BENCHMARKS


class SimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("RISC vs CICS (CISC) Architecture Performance Comparison Simulator v2")
        self.root.geometry("1040x740")
        self.root.configure(bg="#1e1e2e")
        self.last_result = None

        self._setup_styles()

        # Header
        tk.Label(
            root,
            text="RISC vs CICS (CISC) Architecture Performance Comparison Simulator",
            font=("Segoe UI", 16, "bold"),
            bg="#1e1e2e",
            fg="#cdd6f4",
            pady=6,
        ).pack()

        tk.Label(
            root,
            text="Classical 5-Stage Pipelined RISC vs. Multi-Cycle Microcoded CISC  |  Live Execution & Hazard Modeling",
            font=("Segoe UI", 9),
            bg="#1e1e2e",
            fg="#a6adc8",
        ).pack()

        # Controls Panel
        ctrl = tk.Frame(root, bg="#313244", padx=14, pady=10)
        ctrl.pack(fill="x", padx=18, pady=8)

        # Row 0: Benchmark & Clocks
        tk.Label(ctrl, text="Benchmark:", bg="#313244", fg="#cdd6f4", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, padx=4, sticky="w")
        self.bench_var = tk.StringVar(value=list(BENCHMARKS.keys())[0])
        bench_cb = ttk.Combobox(ctrl, textvariable=self.bench_var, values=list(BENCHMARKS.keys()), state="readonly", width=26)
        bench_cb.grid(row=0, column=1, padx=6)
        bench_cb.bind("<<ComboboxSelected>>", lambda e: self.run_sim())

        tk.Label(ctrl, text="RISC Clock (GHz):", bg="#313244", fg="#89b4fa", font=("Segoe UI", 9, "bold")).grid(row=0, column=2, padx=6)
        self.risc_clk = tk.DoubleVar(value=2.0)
        tk.Scale(ctrl, from_=0.5, to=4.0, resolution=0.1, orient="horizontal", variable=self.risc_clk,
                 command=lambda v: self.run_sim(), bg="#313244", fg="#cdd6f4", highlightthickness=0, length=115).grid(row=0, column=3)

        tk.Label(ctrl, text="CISC Clock (GHz):", bg="#313244", fg="#f38ba8", font=("Segoe UI", 9, "bold")).grid(row=0, column=4, padx=6)
        self.cisc_clk = tk.DoubleVar(value=1.5)
        tk.Scale(ctrl, from_=0.5, to=4.0, resolution=0.1, orient="horizontal", variable=self.cisc_clk,
                 command=lambda v: self.run_sim(), bg="#313244", fg="#cdd6f4", highlightthickness=0, length=115).grid(row=0, column=5)

        tk.Button(ctrl, text="Export Report", command=self.export_report, bg="#89b4fa", fg="#11111b",
                  font=("Segoe UI", 9, "bold"), padx=10, pady=4, relief="flat", cursor="hand2").grid(row=0, column=6, padx=10)

        # Row 1: Custom Input Array
        tk.Label(ctrl, text="Custom Array (optional):", bg="#313244", fg="#cdd6f4", font=("Segoe UI", 9, "bold")).grid(row=1, column=0, padx=4, pady=(8, 0), sticky="w")
        self.custom_entry = tk.Entry(ctrl, bg="#181825", fg="#cdd6f4", insertbackground="#cdd6f4", relief="flat", width=42, font=("Consolas", 10))
        self.custom_entry.grid(row=1, column=1, columnspan=3, padx=6, pady=(8, 0), sticky="we")
        self.custom_entry.insert(0, "10, 20, 30, 40, 50, 60, 70, 80")

        tk.Button(ctrl, text="Run with Input", command=self.run_sim, bg="#a6e3a1", fg="#11111b",
                  font=("Segoe UI", 9, "bold"), padx=12, pady=3, relief="flat", cursor="hand2").grid(row=1, column=4, padx=6, pady=(8, 0), sticky="w")

        tk.Button(ctrl, text="Reset Default", command=self.reset_input, bg="#45475a", fg="#cdd6f4",
                  font=("Segoe UI", 9), padx=8, pady=3, relief="flat", cursor="hand2").grid(row=1, column=5, padx=4, pady=(8, 0), sticky="w")

        # Verified Banner
        self.verify_lbl = tk.Label(root, text="", font=("Segoe UI", 10, "bold"), bg="#1e1e2e", fg="#a6e3a1")
        self.verify_lbl.pack(pady=4)

        # Tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=(2, 14))

        # --- TAB 1: Dashboard ---
        tab1 = tk.Frame(self.notebook, bg="#1e1e2e")
        self.notebook.add(tab1, text="  Performance Dashboard  ")

        cols = ("Metric", "RISC (Pipelined)", "CISC (Microcoded)", "Winner / Advantage")
        self.tree = ttk.Treeview(tab1, columns=cols, show="headings", height=8, style="Dark.Treeview")
        widths = [240, 200, 200, 260]
        for c, w in zip(cols, widths):
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center", width=w)
        self.tree.pack(fill="x", padx=10, pady=8)

        self.canvas = tk.Canvas(tab1, bg="#181825", height=260, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        self.canvas.bind("<Configure>", lambda e: self.redraw_last_charts())

        # --- TAB 2: Assembly & Trace ---
        tab2 = tk.Frame(self.notebook, bg="#1e1e2e")
        self.notebook.add(tab2, text="  Assembly Code & Execution Trace  ")

        pane = tk.Frame(tab2, bg="#1e1e2e")
        pane.pack(fill="both", expand=True, padx=10, pady=10)
        pane.columnconfigure(0, weight=1)
        pane.columnconfigure(1, weight=1)
        pane.rowconfigure(1, weight=1)

        tk.Label(pane, text="RISC Assembly & Pipeline Trace (Load/Store + Stalls)", bg="#1e1e2e", fg="#89b4fa", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 4))
        tk.Label(pane, text="CISC Assembly & Microcoded Trace (Variable-Length)", bg="#1e1e2e", fg="#f38ba8", font=("Segoe UI", 10, "bold")).grid(row=0, column=1, sticky="w", padx=(10, 0), pady=(0, 4))

        self.risc_text = tk.Text(pane, bg="#181825", fg="#cdd6f4", font=("Consolas", 9), relief="flat", padx=8, pady=8)
        self.risc_text.grid(row=1, column=0, sticky="nsew")

        self.cisc_text = tk.Text(pane, bg="#181825", fg="#cdd6f4", font=("Consolas", 9), relief="flat", padx=8, pady=8)
        self.cisc_text.grid(row=1, column=1, sticky="nsew", padx=(10, 0))

        self.root.after(120, self.run_sim)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background="#181825", foreground="#cdd6f4", fieldbackground="#181825", rowheight=26, font=("Segoe UI", 9))
        style.configure("Dark.Treeview.Heading", background="#313244", foreground="#cdd6f4", font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Dark.Treeview", background=[("selected", "#45475a")])
        style.configure("TNotebook", background="#1e1e2e", borderwidth=0)
        style.configure("TNotebook.Tab", background="#313244", foreground="#cdd6f4", padding=[12, 6], font=("Segoe UI", 9, "bold"))
        style.map("TNotebook.Tab", background=[("selected", "#89b4fa")], foreground=[("selected", "#11111b")])

    def reset_input(self):
        self.custom_entry.delete(0, tk.END)
        self.run_sim()

    def _parse_custom_input(self):
        raw = self.custom_entry.get().strip()
        if not raw:
            return None
        try:
            vals = [int(x.strip()) for x in raw.split(",") if x.strip()]
            if len(vals) < 2 or len(vals) > 25:
                raise ValueError("Enter between 2 and 25 integers.")
            return vals
        except ValueError as e:
            messagebox.showerror("Invalid Input", f"Use comma-separated integers (2–25 numbers).\nDetails: {e}")
            return None

    def run_sim(self):
        custom_arr = self._parse_custom_input()
        bench_name = self.bench_var.get()
        res = BENCHMARKS[bench_name](custom_arr)
        self.last_result = res

        r = res["risc"]
        c = res["cisc"]
        r_ghz = self.risc_clk.get()
        c_ghz = self.cisc_clk.get()
        r_time = round(r["cycles"] / r_ghz, 2)
        c_time = round(c["cycles"] / c_ghz, 2)
        speedup = round(c_time / r_time, 2)

        self.verify_lbl.config(
            text=f"Verified Match: {res['verified_output']}   |   RISC ({r_ghz:.1f} GHz) Speedup over CISC ({c_ghz:.1f} GHz): {speedup}x"
        )

        # Update Table
        for row in self.tree.get_children():
            self.tree.delete(row)

        rows = [
            ("Static Code Size (Bytes)", r["code_bytes"], c["code_bytes"], "CISC (Higher Code Density)" if c["code_bytes"] < r["code_bytes"] else "RISC"),
            ("Instructions Executed (IC)", r["ic"], c["ic"], "CISC (Fewer Instructions)" if c["ic"] < r["ic"] else "RISC"),
            ("Average CPI", r["cpi"], c["cpi"], "RISC (Pipelined ~1.x)" if r["cpi"] < c["cpi"] else "CISC"),
            ("Pipeline Stalls / Flushes", r["stalls"], c["stalls"], "CISC (Non-pipelined)" if c["stalls"] < r["stalls"] else "Tie"),
            ("Total Clock Cycles", r["cycles"], c["cycles"], "RISC (Fewer Cycles)" if r["cycles"] < c["cycles"] else "CISC"),
            ("Data Memory Reads", r["mem_reads"], c["mem_reads"], "Equal" if r["mem_reads"] == c["mem_reads"] else ("RISC" if r["mem_reads"] < c["mem_reads"] else "CISC")),
            ("Data Memory Writes", r["mem_writes"], c["mem_writes"], "Equal" if r["mem_writes"] == c["mem_writes"] else ("RISC" if r["mem_writes"] < c["mem_writes"] else "CISC")),
            ("Execution Time (ns)", r_time, c_time, f"RISC ({speedup}x Faster)" if r_time < c_time else "CISC Faster"),
        ]
        for item in rows:
            self.tree.insert("", "end", values=item)

        # Update Assembly & Trace Tab
        self.risc_text.delete("1.0", tk.END)
        self.risc_text.insert(tk.END, "=== STATIC RISC ASSEMBLY (4 Bytes/Inst) ===\n")
        for idx, inst in enumerate(res["risc_asm"]):
            self.risc_text.insert(tk.END, f"  {idx:>2}: {inst}\n")
        self.risc_text.insert(tk.END, "\n=== CYCLE-BY-CYCLE EXECUTION TRACE ===\n")
        self.risc_text.insert(tk.END, "\n".join(r["trace"]))

        self.cisc_text.delete("1.0", tk.END)
        self.cisc_text.insert(tk.END, "=== STATIC CISC ASSEMBLY (2-6 Bytes/Inst) ===\n")
        for idx, inst in enumerate(res["cisc_asm"]):
            self.cisc_text.insert(tk.END, f"  {idx:>2}: {inst}\n")
        self.cisc_text.insert(tk.END, "\n=== CYCLE-BY-CYCLE EXECUTION TRACE ===\n")
        self.cisc_text.insert(tk.END, "\n".join(c["trace"]))

        self.redraw_last_charts()

    def redraw_last_charts(self):
        if not self.last_result:
            return
        r = self.last_result["risc"]
        c = self.last_result["cisc"]
        r_time = round(r["cycles"] / self.risc_clk.get(), 2)
        c_time = round(c["cycles"] / self.cisc_clk.get(), 2)

        metrics = [
            ("Total Cycles", r["cycles"], c["cycles"]),
            ("Average CPI", r["cpi"], c["cpi"]),
            ("Code Size (B)", r["code_bytes"], c["code_bytes"]),
            ("Exec Time (ns)", r_time, c_time),
        ]

        self.canvas.delete("all")
        self.canvas.update_idletasks()
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 100:
            w = 960
        if h < 100:
            h = 250

        # Gridlines
        base_y = h - 38
        top_y = 44
        max_bar_h = max(base_y - top_y, 60)
        for frac in (0.25, 0.5, 0.75, 1.0):
            gy = base_y - frac * max_bar_h
            self.canvas.create_line(20, gy, w - 20, gy, fill="#313244", dash=(3, 4))
        self.canvas.create_line(20, base_y, w - 20, base_y, fill="#585b70", width=2)

        # Legend
        self.canvas.create_rectangle(24, 12, 38, 24, fill="#89b4fa", outline="")
        self.canvas.create_text(44, 18, text="RISC (Pipelined)", anchor="w", fill="#cdd6f4", font=("Segoe UI", 9, "bold"))
        self.canvas.create_rectangle(170, 12, 184, 24, fill="#f38ba8", outline="")
        self.canvas.create_text(190, 18, text="CISC (Microcoded)", anchor="w", fill="#cdd6f4", font=("Segoe UI", 9, "bold"))

        group_w = w / len(metrics)
        for idx, (label, r_val, c_val) in enumerate(metrics):
            cx = idx * group_w + group_w / 2
            max_val = max(r_val, c_val, 1)

            r_h = (r_val / max_val) * max_bar_h
            c_h = (c_val / max_val) * max_bar_h

            self.canvas.create_rectangle(cx - 46, base_y - r_h, cx - 5, base_y, fill="#89b4fa", outline="")
            self.canvas.create_text(cx - 25, base_y - r_h - 10, text=str(r_val), fill="#89b4fa", font=("Segoe UI", 9, "bold"))

            self.canvas.create_rectangle(cx + 5, base_y - c_h, cx + 46, base_y, fill="#f38ba8", outline="")
            self.canvas.create_text(cx + 25, base_y - c_h - 10, text=str(c_val), fill="#f38ba8", font=("Segoe UI", 9, "bold"))

            self.canvas.create_text(cx, base_y + 18, text=label, fill="#cdd6f4", font=("Segoe UI", 9, "bold"))

    def export_report(self):
        if not self.last_result:
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Report", "*.txt")], title="Save Simulation Report")
        if not path:
            return
        res = self.last_result
        r, c = res["risc"], res["cisc"]
        r_ghz, c_ghz = self.risc_clk.get(), self.cisc_clk.get()
        r_time = round(r["cycles"] / r_ghz, 2)
        c_time = round(c["cycles"] / c_ghz, 2)
        speedup = round(c_time / r_time, 2)

        report = (
            f"RISC vs CICS (CISC) Architecture Performance Comparison Report\n"
            f"==============================================================\n"
            f"Benchmark       : {res['name']}\n"
            f"Input Used      : {res['input_used']}\n"
            f"Verified Output : {res['verified_output']}\n"
            f"Clocks          : RISC = {r_ghz:.1f} GHz | CISC = {c_ghz:.1f} GHz\n"
            f"Speedup         : {speedup}x (RISC over CISC)\n\n"
            f"{'Metric':<28} | {'RISC':<12} | {'CISC':<12}\n"
            f"{'-'*58}\n"
            f"{'Static Code Size (Bytes)':<28} | {r['code_bytes']:<12} | {c['code_bytes']:<12}\n"
            f"{'Instructions Executed':<28} | {r['ic']:<12} | {c['ic']:<12}\n"
            f"{'Average CPI':<28} | {r['cpi']:<12} | {c['cpi']:<12}\n"
            f"{'Pipeline Stalls/Flushes':<28} | {r['stalls']:<12} | {c['stalls']:<12}\n"
            f"{'Total Clock Cycles':<28} | {r['cycles']:<12} | {c['cycles']:<12}\n"
            f"{'Execution Time (ns)':<28} | {r_time:<12} | {c_time:<12}\n"
        )
        with open(path, "w", encoding="utf-8") as f:
            f.write(report)
        messagebox.showinfo("Exported", f"Report saved to:\n{path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = SimulatorGUI(root)
    root.mainloop()
