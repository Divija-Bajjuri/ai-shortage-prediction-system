from pathlib import Path

script_path = Path("scripts/train_model.py")
print("=== Contents of train_model.py ===")
print(script_path.read_text())