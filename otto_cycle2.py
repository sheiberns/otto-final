"""Interactive air-standard Otto cycle calculator using only the standard library."""

import tkinter as tk
from tkinter import messagebox, ttk

GAMMA = 1.4
R_AIR = 0.287  # kJ/(kg K)
CV = R_AIR / (GAMMA - 1)
BLUE = "#1769aa"
PALE_BLUE = "#eaf3ff"


def calculate_cycle(ratio, p1, t1, q_in):
    """Calculate the four states and cycle performance."""
    v1 = R_AIR * t1 / p1
    v2 = v1 / ratio
    t2 = t1 * ratio ** (GAMMA - 1)
    p2 = p1 * ratio**GAMMA

    t3 = t2 + q_in / CV
    p3 = p2 * t3 / t2
    t4 = t3 / ratio ** (GAMMA - 1)
    p4 = p3 / ratio**GAMMA

    states = [
        (p1, v1, t1),
        (p2, v2, t2),
        (p3, v2, t3),
        (p4, v1, t4),
    ]
    heat_rejected = CV * (t4 - t1)
    net_work = q_in - heat_rejected
    efficiency = net_work / q_in * 100
    return states, heat_rejected, net_work, efficiency


class OttoCycleApp:
    def __init__(self, root):
        self.root = root
        root.title("Otto Cycle Simulator")
        root.geometry("1000x680")
        root.minsize(760, 560)
        root.configure(bg=PALE_BLUE)

        style = ttk.Style()
        style.configure("TFrame", background=PALE_BLUE)
        style.configure("TLabel", background=PALE_BLUE, foreground="#17324d")
        style.configure("TLabelframe", background=PALE_BLUE)
        style.configure("TLabelframe.Label", background=PALE_BLUE, foreground=BLUE)
        style.configure("Blue.TButton", background=BLUE, foreground="white")

        ttk.Label(root, text="Otto Cycle Simulator", font=("TkDefaultFont", 20, "bold"),
                  foreground=BLUE).pack(pady=(16, 2))
        ttk.Label(root, text="Air-standard model • constant specific heats • γ = 1.4").pack(
            pady=(0, 12)
        )

        content = ttk.Frame(root, padding=12)
        content.pack(fill="both", expand=True)
        left = ttk.Frame(content)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = ttk.Frame(content)
        right.pack(side="right", fill="both", expand=True)

        inputs = ttk.LabelFrame(left, text="Cycle inputs", padding=12)
        inputs.pack(fill="x")
        self.entries = {}
        for row, (key, label, default) in enumerate((
            ("ratio", "Compression ratio", "8.0"),
            ("pressure", "Initial pressure (kPa)", "100.0"),
            ("temperature", "Initial temperature (K)", "300.0"),
            ("heat", "Heat added (kJ/kg)", "800.0"),
        )):
            ttk.Label(inputs, text=label).grid(row=row, column=0, sticky="w", pady=5)
            entry = ttk.Entry(inputs, width=14)
            entry.insert(0, default)
            entry.grid(row=row, column=1, sticky="e", padx=(12, 0), pady=5)
            self.entries[key] = entry
        inputs.columnconfigure(0, weight=1)

        ttk.Button(left, text="Calculate cycle", style="Blue.TButton",
                   command=self.calculate).pack(fill="x", pady=10)

        results = ttk.LabelFrame(left, text="Results", padding=8)
        results.pack(fill="both", expand=True)
        self.output = tk.Text(results, height=16, wrap="none", font="TkFixedFont",
                              bg="white", fg="#17324d", relief="flat", padx=8, pady=8)
        self.output.pack(fill="both", expand=True)
        self.output.insert("1.0", "Enter values and click Calculate cycle.")
        self.output.configure(state="disabled")

        chart = ttk.LabelFrame(right, text="Pressure–volume diagram", padding=8)
        chart.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(chart, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.draw_empty_chart()
        root.bind("<Return>", lambda _event: self.calculate())

    def calculate(self):
        try:
            ratio = float(self.entries["ratio"].get())
            pressure = float(self.entries["pressure"].get())
            temperature = float(self.entries["temperature"].get())
            heat = float(self.entries["heat"].get())
            if ratio <= 1:
                raise ValueError("Compression ratio must be greater than 1.")
            if pressure <= 0 or temperature <= 0 or heat <= 0:
                raise ValueError("Pressure, temperature, and heat added must be positive.")
        except ValueError as error:
            messagebox.showerror("Check your inputs", str(error))
            return

        states, rejected, work, efficiency = calculate_cycle(
            ratio, pressure, temperature, heat
        )
        lines = [
            "STATE PROPERTIES (specific volume)",
            f"{'State':<7}{'P (kPa)':>12}{'v (m³/kg)':>15}{'T (K)':>12}",
        ]
        for number, (p, v, t) in enumerate(states, start=1):
            lines.append(f"{number:<7}{p:>12.2f}{v:>15.5f}{t:>12.2f}")
        lines.extend((
            "",
            "CYCLE SUMMARY",
            f"Heat added:       {heat:.2f} kJ/kg",
            f"Heat rejected:    {rejected:.2f} kJ/kg",
            f"Net work:         {work:.2f} kJ/kg",
            f"Thermal efficiency: {efficiency:.2f}%",
        ))
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", "\n".join(lines))
        self.output.configure(state="disabled")
        self.draw_pv_diagram(states)

    def draw_empty_chart(self):
        self.canvas.delete("all")
        self.canvas.create_text(200, 150, text="Calculate the cycle to draw its P–V diagram",
                               fill=BLUE, width=300)

    def draw_pv_diagram(self, states):
        canvas = self.canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 320)
        height = max(canvas.winfo_height(), 280)
        left, top, right, bottom = 64, 24, width - 24, height - 52
        pressures = [state[0] for state in states]
        volumes = [state[1] for state in states]
        max_p = max(pressures) * 1.12
        min_v, max_v = min(volumes) * 0.88, max(volumes) * 1.08

        def point(volume, pressure):
            x = left + (volume - min_v) / (max_v - min_v) * (right - left)
            y = bottom - pressure / max_p * (bottom - top)
            return x, y

        canvas.create_line(left, top, left, bottom, fill="#45627c", width=2)
        canvas.create_line(left, bottom, right, bottom, fill="#45627c", width=2)
        canvas.create_text((left + right) / 2, height - 18,
                           text="Specific volume (m³/kg)", fill="#17324d")
        canvas.create_text(16, (top + bottom) / 2, text="Pressure (kPa)",
                           angle=90, fill="#17324d")

        p1, v1, _ = states[0]
        p2, v2, _ = states[1]
        p3, _, _ = states[2]
        points = []
        for step in range(41):
            fraction = step / 40
            volume = v1 + (v2 - v1) * fraction
            pressure = p1 * (v1 / volume) ** GAMMA
            points.extend(point(volume, pressure))
        canvas.create_line(*points, fill=BLUE, width=3)

        x2, y2 = point(v2, p2)
        x3, y3 = point(v2, p3)
        canvas.create_line(x2, y2, x3, y3, fill=BLUE, width=3)

        points = []
        for step in range(41):
            fraction = step / 40
            volume = v2 + (v1 - v2) * fraction
            pressure = p3 * (v2 / volume) ** GAMMA
            points.extend(point(volume, pressure))
        canvas.create_line(*points, fill=BLUE, width=3)

        x4, y4 = point(v1, states[3][0])
        x1, y1 = point(v1, p1)
        canvas.create_line(x4, y4, x1, y1, fill=BLUE, width=3)
        for number, (pressure, volume, _temperature) in enumerate(states, start=1):
            x, y = point(volume, pressure)
            canvas.create_oval(x - 4, y - 4, x + 4, y + 4,
                               fill=BLUE, outline=BLUE)
            canvas.create_text(x + 12, y - 9, text=str(number), fill=BLUE,
                               font=("TkDefaultFont", 10, "bold"))


if __name__ == "__main__":
    window = tk.Tk()
    OttoCycleApp(window)
    window.mainloop()
