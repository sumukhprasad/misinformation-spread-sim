from model import UNAWARE, MISINFO, CORRECTED
from matplotlib.figure import Figure
import networkx as nx
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from sim import run_simulation_states
import tkinter as tk
from model import create_network
import threading

	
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
	fig = Figure(figsize=(6, 6))
	ax = fig.add_subplot(111)
	ax.clear()

	colors = [
		belief_to_color(G.nodes[n]["belief"])
		for n in G.nodes
	]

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
	loading = show_loading()

	def worker():
		global states, current_step, G

		G = create_network(
			n=300,
			density=density_slider.get()
		)

		states = run_simulation_states(
			G,
			steps=30,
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
	tk.Button(controls, text="next >>", command=next_step).pack(side="left")
	
	draw_current()
	
	
def show_loading():
	win = tk.Toplevel(root)
	win.title("Processing, please wait...")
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


trust_slider = tk.Scale(
	controls,
	from_=0,
	to=1,
	resolution=0.01,
	label="trust",
	orient="horizontal"
)
trust_slider.set(0.6)
trust_slider.pack()


correction_strength_slider = tk.Scale(
	controls,
	from_=0,
	to=1,
	resolution=0.01,
	label="correction_strength",
	orient="horizontal"
)
correction_strength_slider.set(0.6)
correction_strength_slider.pack()


self_correction_slider = tk.Scale(
	controls,
	from_=0,
	to=1,
	resolution=0.01,
	label="self_correction",
	orient="horizontal"
)
self_correction_slider.set(0.6)
self_correction_slider.pack()


density_slider = tk.Scale(
	controls,
	from_=0,
	to=1,
	resolution=0.01,
	label="density",
	orient="horizontal"
)
density_slider.set(0.6)
density_slider.pack()

run_btn = tk.Button(
	controls,
	text="run simulation",
	command=run_clicked
)
run_btn.pack(pady=10)