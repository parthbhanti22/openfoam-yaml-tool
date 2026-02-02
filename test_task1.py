"""
Test script to reproduce the FOSSEE Task 1 Sample Solution logic.
It verifies:
1. Building a Tree from YAML.
2. Adding a node.
3. Deleting a node.
4. Saving back to YAML.
"""

import os
from utils import TreeHelper

# Create a sample YAML for testing
SAMPLE_YAML = "task1_sample.yaml"
with open(SAMPLE_YAML, "w") as f:
    f.write('simulation:\n  gravity: 9.81\n  active: true\n')

print("--- Initial YAML ---")
print(open(SAMPLE_YAML).read())

manager = TreeHelper()

print("\n[1] Building Tree from YAML...")
manager.build_tree_from_yaml(SAMPLE_YAML)
manager.print_tree()

print("\n[2] Adding Node 'simulation.viscosity' = 0.01 ...")
manager.add_node("simulation.viscosity", 0.01)

print("\n[3] Deleting Node 'simulation.active' ...")
manager.delete_node("simulation.active")

print("\n[4] Saving Tree to YAML...")
manager.tree_to_yaml(SAMPLE_YAML)

print("\n--- Final YAML ---")
print(open(SAMPLE_YAML).read())

# Verification
with open(SAMPLE_YAML) as f:
    content = f.read()
    if "viscosity: 0.01" in content and "active" not in content:
        print("\n✅ SUCCESS: Task 1 verification passed!")
    else:
        print("\n❌ FAILURE: Output does not match expected result.")
