import networkx as nx
import random


UNAWARE = 0
MISINFO = 1
CORRECTED = 2


def create_network(
	n=100,
	density=0.05,
	misinfo_seed_frac=0.05
):
	G = nx.erdos_renyi_graph(n, density)

	for node in G.nodes:
		G.nodes[node]["belief"] = UNAWARE
		G.nodes[node]["skepticism"] = random.random()
		G.nodes[node]["fact_check"] = random.random()

	seeds = random.sample(
		list(G.nodes),
		int(n * misinfo_seed_frac)
	)

	for s in seeds:
		G.nodes[s]["belief"] = MISINFO

	return G
	
def step(
	G,
	trust=0.6,
	correction_strength=0.3,
	self_correction_strength=0.01
):
	updates = {}

	for node in G.nodes:
		belief = G.nodes[node]["belief"]

		for nbr in G.neighbors(node):
			nbr_data = G.nodes[nbr]

			# misinfo spread
			if belief == MISINFO and nbr_data["belief"] == UNAWARE:
				p = (1 - nbr_data["skepticism"]) * trust
				if random.random() < p:
					updates[nbr] = MISINFO
			
			# self-correction
			if belief == MISINFO:
				p = (
					G.nodes[node]["fact_check"]
					* G.nodes[node]["skepticism"]
					* self_correction_strength  # base self-correction rate
				)
				if random.random() < p:
					updates[node] = CORRECTED

			# correction spread
			if belief == CORRECTED and nbr_data["belief"] == MISINFO:
				p = (
					nbr_data["fact_check"]
					* nbr_data["skepticism"]
					* correction_strength
				)
				if random.random() < p:
					updates[nbr] = CORRECTED

	for node, new_state in updates.items():
		G.nodes[node]["belief"] = new_state

def seed_corrections(G, frac=0.1):
	candidates = [
		n for n in G.nodes
		if G.nodes[n]["belief"] == MISINFO
	]

	seeds = random.sample(
		candidates,
		int(len(candidates) * frac)
	)

	for s in seeds:
		G.nodes[s]["belief"] = CORRECTED
	   
	 
def run_simulation(G, steps=20, correction_seed_interval=4, **params):
	history = []

	for t in range(steps):
		print(f"Running step {t}...")
		step(G, **params)
		
		if not t%correction_seed_interval:
			seed_corrections(G, **params)

		counts = {
			"unaware": 0,
			"misinfo": 0,
			"corrected": 0
		}

		for node in G.nodes:
			b = G.nodes[node]["belief"]
			if b == UNAWARE:
				counts["unaware"] += 1
			elif b == MISINFO:
				counts["misinfo"] += 1
			else:
				counts["corrected"] += 1

		history.append(counts)

	return history



G = create_network(n=5000, density=0.06)
history = run_simulation(G, steps=20)
for h in history:
	print(h)