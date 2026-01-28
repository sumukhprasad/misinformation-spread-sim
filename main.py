from model import create_network
from sim import run_simulation

G = create_network(n=5000, density=0.06)

history = run_simulation(
    G,
    steps=30,
    correction_seed_interval=4,
    trust=0.6,
    correction_strength=0.3,
    self_correction_strength=0.01,
    correction_seed_frac=0.1
)

for h in history:
    print(h)