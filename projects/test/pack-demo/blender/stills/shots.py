"""Scenes come from ../../plan.json (essay/blender/lib/plan_scenes.py). Written by V-Me Studio: edit plan.json or the Plan tab, not this file."""
import os, sys
PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ROOT = PROJ
while not os.path.isdir(os.path.join(ROOT, "essay", "blender", "lib")): ROOT = os.path.dirname(ROOT)
sys.path.append(os.path.join(ROOT, "essay", "blender", "lib"))
import plan_scenes
SHOTS, STATE, reset, PLAN = plan_scenes.shots(PROJ)
