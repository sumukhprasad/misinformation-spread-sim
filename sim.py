from model import step, seed_corrections, UNAWARE, MISINFO, CORRECTED

	 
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