
from PIL import Image
from pathlib import Path
import json

source = Path("priv art")
destination = Path("low-res art")
manifest = Path(".art_manifest.json")

destination.mkdir(exist_ok=True)

# Load previous filename-to-number assignments
if manifest.exists():
    assignments = json.loads(manifest.read_text())
else:
    assignments = {}

# Find the next available number
existing_numbers = [
    int(f.stem[3:])
    for f in destination.glob("art*.webp")
    if f.stem[3:].isdigit()
]

next_number = max(
    existing_numbers + list(assignments.values()),
    default=0
) + 1

# Process only new originals
for file in sorted(source.iterdir()):
    if file.suffix.lower() not in [
        ".jpg", ".jpeg", ".png", ".webp"
    ]:
        continue

    if file.name not in assignments:
        assignments[file.name] = next_number
        next_number += 1

    number = assignments[file.name]
    output = destination / f"art{number}.webp"

    with Image.open(file) as img:
        img.thumbnail((1200, 1200))
        img.save(output, "WEBP", quality=72)

    print(f"Generated: {output}")

# Save assignments locally
manifest.write_text(json.dumps(assignments, indent=4))

print("Done!")
