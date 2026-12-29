import tkinter as tk
import json
import math
import threading
import time
import gc
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageTk
from cncjs_api import CNCjsAPI

state = ("Disconnected", None, "", 0, 0)
history = deque(maxlen=4000)


def read_cncjs():
    global state

    api = CNCjsAPI()

    while True:
        try:
            c = api.get_controllers()[0]
            controller = c["controller"]
            status = controller["state"]["status"]
            pos = status["wpos"]
            sender = c["sender"]

            settings = controller.get(
                "settings", {}
            ).get("settings", {})

            report_units = settings.get("$13", 0)
            factor = 25.4 if float(report_units) == 1 else 1

            xyz = tuple(
                float(pos[a]) * factor for a in ("x", "y", "z")
            )

            state = (
                status["activeState"],
                xyz,
                sender["name"],
                sender["received"],
                sender["total"]
            )

            time.sleep(0.25)

        except Exception:
            state = ("Disconnected", None, "", 0, 0)
            api.token = None
            time.sleep(2)


def segment_points(s):
    axes = ("x", "y", "z")

    start = tuple(float(s["start"][a]) for a in axes)
    end = tuple(float(s["end"][a]) for a in axes)

    if "center" not in s:
        return [start, end]

    center = tuple(float(s["center"][a]) for a in axes)

    u, v, n = {
        "G17": (0, 1, 2),
        "G18": (2, 0, 1),
        "G19": (1, 2, 0)
    }.get(s.get("plane"), (0, 1, 2))

    a0 = math.atan2(
        start[v] - center[v],
        start[u] - center[u]
    )

    a1 = math.atan2(
        end[v] - center[v],
        end[u] - center[u]
    )

    radius = math.hypot(
        start[u] - center[u],
        start[v] - center[v]
    )

    if radius < 0.000001:
        return [start, end]

    if s["motion"] == "G2":
        sweep = -((a0 - a1) % math.tau)
        if abs(sweep) < 0.000001:
            sweep = -math.tau
    else:
        sweep = (a1 - a0) % math.tau
        if abs(sweep) < 0.000001:
            sweep = math.tau

    count = max(2, math.ceil(
        abs(sweep) / math.radians(5)
    ))

    result = [start]

    for i in range(1, count):
        t = i / count
        angle = a0 + sweep * t
        p = [0.0, 0.0, 0.0]

        p[u] = center[u] + radius * math.cos(angle)
        p[v] = center[v] + radius * math.sin(angle)
        p[n] = start[n] + (end[n] - start[n]) * t

        result.append(tuple(p))

    result.append(end)
    return result


root = tk.Tk()
root.configure(bg="#111827")
root.overrideredirect(True)

root.geometry(
    f"{root.winfo_screenwidth()}x"
    f"{root.winfo_screenheight()}+0+0"
)

root.bind("<Escape>", lambda e: root.destroy())

left = tk.Frame(root, bg="#1e293b", width=300)
left.pack(side="left", fill="y", padx=5, pady=5)
left.pack_propagate(False)

status_label = tk.Label(
    left, text="CONNECTING",
    font=("DejaVu Sans", 19, "bold"),
    bg="#1e293b", fg="#4ade80"
)
status_label.pack(pady=12)

labels = []

for axis in ("X", "Y", "Z"):
    tk.Label(
        left, text=axis,
        font=("DejaVu Sans", 22, "bold"),
        bg="#1e293b", fg="#94a3b8"
    ).pack(pady=(10, 0))

    label = tk.Label(
        left, text="---",
        font=("DejaVu Sans Mono", 30),
        bg="#1e293b", fg="white"
    )
    label.pack()
    labels.append(label)

tk.Label(
    left, text="WORK POSITION - MM",
    bg="#1e293b", fg="#94a3b8"
).pack(pady=6)

job_label = tk.Label(
    left, text="",
    font=("DejaVu Sans", 12),
    wraplength=280,
    bg="#1e293b", fg="white"
)
job_label.pack(pady=5)

tk.Button(
    left, text="CLEAR LIVE TRACE",
    command=history.clear,
    font=("DejaVu Sans", 13)
).pack(fill="x", padx=10, pady=10)

canvas = tk.Canvas(
    root, bg="#0b111b",
    highlightthickness=0
)
canvas.pack(side="right", fill="both", expand=True)

root.update_idletasks()

width = canvas.winfo_width()
height = canvas.winfo_height()

# Load and render the planned geometry once.

with open(Path.home() / "planned-toolpath.json") as f:
    plan = json.load(f)

plan_name = plan["name"]

xmin = ymin = float("inf")
xmax = ymax = float("-inf")

for segment in plan["segments"]:
    for x, y, z in segment_points(segment):
        xmin = min(xmin, x)
        xmax = max(xmax, x)
        ymin = min(ymin, y)
        ymax = max(ymax, y)

scale = min(
    (width - 40) / max(xmax - xmin, 1),
    (height - 40) / max(ymax - ymin, 1)
)

cx = (xmin + xmax) / 2
cy = (ymin + ymax) / 2


def project(x, y):
    return (
        width / 2 + (x - cx) * scale,
        height / 2 - (y - cy) * scale
    )


image = Image.new("RGB", (width, height), "#0b111b")
draw = ImageDraw.Draw(image)

for segment in plan["segments"]:
    pixels = [
        project(x, y)
        for x, y, z in segment_points(segment)
    ]

    color = (
        "#57788f"
        if segment["motion"] == "G0"
        else "#c5d0dc"
    )

    if len(pixels) > 1:
        draw.line(pixels, fill=color, width=1)

background = ImageTk.PhotoImage(image)
canvas.create_image(0, 0, image=background, anchor="nw")

# Release the decoded geometry and image objects.

del plan, image, draw
gc.collect()

# Create the two dynamic layers.

trace = canvas.create_line(
    0, 0, 0, 0,
    fill="#4ade80", width=2
)

tool = canvas.create_oval(
    0, 0, 0, 0,
    fill="#60a5fa", outline="white", width=2
)


def refresh():
    status, xyz, job, received, total = state

    status_label.config(text=status.upper())

    if xyz is None or job != plan_name:
        history.clear()
        canvas.itemconfigure(trace, state="hidden")
        canvas.itemconfigure(tool, state="hidden")

        if xyz is None:
            for label in labels:
                label.config(text="---")

        job_label.config(
            text="Disconnected" if xyz is None
            else "Generate new toolpath"
        )

    else:
        x, y, z = xyz

        for label, value in zip(labels, xyz):
            label.config(text=f"{value:.3f}")

        percent = 100 * received / total if total else 0

        job_label.config(
            text=f"{job}\n{percent:.1f}% acknowledged"
        )

        if not history or history[-1] != (x, y):
            history.append((x, y))

        if len(history) > 1:
            coords = [
                value
                for px, py in history
                for value in project(px, py)
            ]

            canvas.coords(trace, *coords)
            canvas.itemconfigure(trace, state="normal")
        else:
            canvas.itemconfigure(trace, state="hidden")

        tx, ty = project(x, y)

        canvas.coords(
            tool, tx - 5, ty - 5,
            tx + 5, ty + 5
        )

        canvas.itemconfigure(tool, state="normal")

    root.after(100, refresh)


threading.Thread(target=read_cncjs, daemon=True).start()

refresh()
root.mainloop()
