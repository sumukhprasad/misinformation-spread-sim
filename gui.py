from model import UNAWARE, MISINFO, CORRECTED
from matplotlib.figure import Figure
import networkx as nx
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from sim import run_simulation_states
import tkinter as tk
from model import create_network
import threading

pos = None
G = None
states = []
current_step = 0
canvas = None

def belief_to_color(b):
	if b == UNAWARE:
		return "gray"
	if b == MISINFO:
		return "red"
	return "green"


def draw_graph(G):
	global pos
	fig = Figure(figsize=(6, 6))
	ax = fig.add_subplot(111)
	ax.clear()

	colors = [
		belief_to_color(G.nodes[n]["belief"])
		for n in G.nodes
	]
	
	if pos is None:
		pos = nx.spring_layout(G, seed=42)

	nx.draw(
		G,
		pos,
		node_color=colors,
		ax=ax,
		node_size=20,
		with_labels=False
	)

	return fig

def run_clicked():
	pos = None
	loading = show_loading()
	
	try:
		assert n_nodes_entry.get() != ""
		assert steps_entry.get() != ""
		n = int(n_nodes_entry.get())
		steps = int(steps_entry.get())
	except:
		return

	def worker():
		global states, current_step, G

		G = create_network(
			n=n,
			density=density_slider.get()
		)

		states = run_simulation_states(
			G,
			steps=steps,
			correction_seed_interval=4,
			trust=trust_slider.get(),
			correction_strength=correction_strength_slider.get(),
			self_correction_strength=self_correction_slider.get(),
			correction_seed_frac=0.1
		)

		current_step = 0

		root.after(0, lambda: on_sim_done(loading))

	threading.Thread(target=worker).start()
	
def on_sim_done(loading):
	loading.destroy()
	open_playback_window()
	
	
def open_playback_window():
	tsteps = len(states)
	win = tk.Toplevel(root)
	win.title("simulation playback")

	frame = tk.Frame(win)
	frame.pack(fill="both", expand=True)

	controls = tk.Frame(win)
	controls.pack()

	def draw_current():
		global canvas

		fig = draw_graph(states[current_step])

		if canvas:
			canvas.get_tk_widget().destroy()

		canvas = FigureCanvasTkAgg(fig, master=frame)
		canvas.draw()
		canvas.get_tk_widget().pack(fill="both", expand=True)
		step_label.config(text=f"step {current_step+1} of {tsteps}")
	   
	def next_step():
		global current_step
		if current_step < len(states) - 1:
			current_step += 1
			draw_current()
	
	def prev_step():
		global current_step
		if current_step > 0:
			current_step -= 1
			draw_current()
	
	tk.Button(controls, text="<< prev", command=prev_step).pack(side="left")
	step_label = tk.Label(controls, text=f"step: 1 of {tsteps}", font=('Monaco', 12))
	step_label.pack(side="left", padx=10)
	tk.Button(controls, text="next >>", command=next_step).pack(side="left")
	
	
	draw_current()
	
	
def show_loading():
	win = tk.Toplevel(root)
	win.title("Processing simulation, please wait...")
	label = tk.Label(win, text="Processing simulation, please wait...")
	label.pack(padx=20, pady=20)
	win.update()
	return win


root = tk.Tk()
root.title("Window")

controls = tk.Frame(root)
controls.pack(side="left", fill="y")

viz = tk.Frame(root)
viz.pack(side="right", fill="both", expand=True)

param_frame = tk.LabelFrame(
    controls,
    text="simulation parameters",
    padx=10,
    pady=10
)
param_frame.pack(padx=10, pady=10, fill="x")

tk.Label(param_frame, text="Number of nodes:").pack(pady=2)
n_nodes_entry = tk.Entry(
    param_frame,
)
n_nodes_entry.pack(pady=5)

tk.Label(param_frame, text="Steps:").pack(pady=2)
steps_entry = tk.Entry(
    param_frame,
)
steps_entry.pack(pady=5)

trust_slider = tk.Scale(
    param_frame,
    from_=0.0,
    to=1.0,
    resolution=0.01,
    label="trust in neighbors",
    orient="horizontal",
    length=200
)
trust_slider.set(0.6)
trust_slider.pack(pady=5)


correction_strength_slider = tk.Scale(
    param_frame,
    from_=0.0,
    to=0.5,
    resolution=0.01,
    label="correction strength",
    orient="horizontal",
    length=200
)
correction_strength_slider.set(0.2)
correction_strength_slider.pack(pady=5)


self_correction_slider = tk.Scale(
    param_frame,
    from_=0.0,
    to=0.05,
    resolution=0.001,
    label="self-correction rate",
    orient="horizontal",
    length=200
)
self_correction_slider.set(0.01)
self_correction_slider.pack(pady=5)


density_slider = tk.Scale(
    param_frame,
    from_=0.01,
    to=0.15,
    resolution=0.01,
    label="network density",
    orient="horizontal",
    length=200
)
density_slider.set(0.05)
density_slider.pack(pady=5)

run_btn = tk.Button(
    controls,
    text="run simulation",
    command=run_clicked,
    font=("SF Pro Display", 11, "bold")
)
run_btn.pack(pady=15, fill="x")
run_btn.pack(pady=10)