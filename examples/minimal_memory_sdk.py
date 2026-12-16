import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sdk.genesis_memory import Memory

m = Memory()
m.add("2023-05-03", "Maria", "I adopted a dog named Pixie.")
m.add("2023-05-04", "John", "My car broke down again.")
m.add("2023-06-01", "Maria", "I started agility training with Pixie.")
print("\n".join(m.search("What is Maria's dog called?", k=2)))
