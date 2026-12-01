
from PIL import Image
from pillow_heif import register_heif_opener
from pathlib import Path
from urllib.parse import quote
import json

# Enable HEIC / HEIF support
register_heif_opener()

# Folders
SOURCE = Path("priv art")
DESTINATION = Path("low-res art")
print("Current working directory:", Path.cwd())
print("Source folder path:", SOURCE.resolve())
print("Source folder exists:", SOURCE.exists())

if SOURCE.exists():
    print("Folders inside priv art:", [p.name for p in SOURCE.iterdir()])

MANIFEST = Path(".art_manifest.json")
CAPTIONS = Path("captions.json")
GALLERY = Path("gallery.json")

# Categories included in the image galleries
CATEGORIES = [
    "digital",
    "mixed",
    "photoshop",
    "photographs",
    "tattoo",
    "traditional",
    "crafts"
]

# Supported image formats
IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp",
    ".bmp", ".tif", ".tiff",
    ".heic", ".heif"
}

# Create destination folders
DESTINATION.mkdir(exist_ok=True)

for category in CATEGORIES:
    (DESTINATION / category).mkdir(exist_ok=True)

# Load previous filename assignments
if MANIFEST.exists():
    assignments = json.loads(MANIFEST.read_text())
else:
    assignments = {}

# Load captions
if CAPTIONS.exists():
    captions = json.loads(CAPTIONS.read_text())
else:
    captions = {}

artworks = []

# Process each category
for category in CATEGORIES:

    source_folder = SOURCE / category
    output_folder = DESTINATION / category

    if not source_folder.exists():
        print(f"Missing folder: {source_folder}")
        continue

    files = sorted(
        file for file in source_folder.iterdir()
        if file.is_file()
        and file.suffix.lower() in IMAGE_EXTENSIONS
    )

    for file in files:

        # Unique original identifier
        original_key = f"{category}/{file.name}"

        # Assign a stable output filename
        if original_key not in assignments:

            existing_numbers = [
                int(Path(name).stem.split("-")[-1])
                for name in assignments.values()
                if isinstance(name, str)
                and name.startswith(f"{category}-")
                and Path(name).stem.split("-")[-1].isdigit()
            ]

            next_number = max(existing_numbers, default=0) + 1

            assignments[original_key] = (
                f"{category}-{next_number:03d}.webp"
            )

        output_name = assignments[original_key]
        output_path = output_folder / output_name

        # Convert and resize
        with Image.open(file) as img:

            img.thumbnail(
                (1400, 1400),
                Image.Resampling.LANCZOS
            )

            # Preserve transparency when present
            if "A" in img.getbands():
                img = img.convert("RGBA")
            else:
                img = img.convert("RGB")

            img.save(
                output_path,
                "WEBP",
                quality=78,
                method=6
            )

        # Caption or fallback to filename
        caption = captions.get(
            original_key,
            file.stem.replace("_", " ").replace("-", " ")
        )

        # Website URL
        image_url = quote(
            f"low-res art/{category}/{output_name}",
            safe="/-_."
        )

        artworks.append({
            "id": original_key,
            "category": category,
            "src": image_url,
            "caption": caption,
            "alt": caption
        })

        print(f"Generated: {output_path}")

# Save filename assignments
MANIFEST.write_text(
    json.dumps(assignments, indent=4)
)

# Save website artwork catalog
GALLERY.write_text(
    json.dumps(
        {"artworks": artworks},
        indent=4
    )
)

print()
print(f"Done! Processed {len(artworks)} artworks.")
