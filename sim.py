from model import step, seed_corrections, UNAWARE, MISINFO, CORRECTED
import copy
	 
def run_simulation(
	G,
	steps,
	correction_seed_interval,
	trust,
	correction_strength,
	self_correction_strength,
	correction_seed_frac
):
	history = []

	for t in range(steps):
		print(f"Running step {t}...")
		step(G, trust, correction_strength, self_correction_strength)
		
		if not t%correction_seed_interval:
			seed_corrections(G, correction_seed_frac)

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

def run_simulation_states(
	G,
	steps,
	correction_seed_interval,
	trust,
	correction_strength,
	self_correction_strength,
	correction_seed_frac
):
	states = []

	for t in range(steps):
		step(
			G,
			trust,
			correction_strength,
			self_correction_strength
		)

		if t % correction_seed_interval == 0:
			seed_corrections(G, correction_seed_frac)

		# snapshot graph
		states.append(copy.deepcopy(G))

	return states