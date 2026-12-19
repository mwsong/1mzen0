
"""
For image processing(converting raw images to web-ready smaller ones)and gallery generation(generating gallery.json)
"""
from PIL import Image #opens/edits/resizes/saves images
from pillow_heif import register_heif_opener #some heic images
from pathlib import Path
from urllib.parse import quote 
import json

#heic/heif support
register_heif_opener()

#dirs
SOURCE = Path("priv art")
DESTINATION = Path("low-res art")
print("Current working directory:", Path.cwd())
print("Source folder path:", SOURCE.resolve())
print("Source folder exists:", SOURCE.exists())

if SOURCE.exists():
    print("Folders inside priv art:", [p.name for p in SOURCE.iterdir()])

MANIFEST = Path(".art_manifest.json") #original filenames memory
CAPTIONS = Path("captions.json")#stores captions (for later)
GALLERY = Path("gallery.json")#stores info for displaying artwork
TAGS = Path("tags.json") #for horses

CATEGORIES = [
    "digital",
    "mixed",
    "photoshop",
    "photographs",
    "tattoo",
    "traditional",
    "crafts"
]

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp",
    ".bmp", ".tif", ".tiff",
    ".heic", ".heif"
}

DESTINATION.mkdir(exist_ok=True)

for category in CATEGORIES:
    (DESTINATION / category).mkdir(exist_ok=True)

artworks = []

# process project images
PROJECT_SOURCE = Path("priv projects")
PROJECT_DESTINATION = DESTINATION / "projects"

PROJECT_DESTINATION.mkdir(exist_ok=True)

if PROJECT_SOURCE.exists():
    for project_folder in PROJECT_SOURCE.iterdir():
        if not project_folder.is_dir():
            continue

        project_name = project_folder.name
        output_folder = PROJECT_DESTINATION / project_name
        output_folder.mkdir(exist_ok=True)

        files = sorted(
            file for file in project_folder.iterdir()
            if file.is_file()
            and file.suffix.lower() in IMAGE_EXTENSIONS
        )
        for file in files:
            output_name = file.stem + ".webp"
            output_path = output_folder / output_name

            with Image.open(file) as img:
                img.thumbnail((700, 700), Image.Resampling.LANCZOS)
                if "A" in img.getbands():
                    img = img.convert("RGBA")
                else:
                    img = img.convert("RGB")

                img.save(output_path, "WEBP", quality=55, method=6)

            image_url = quote(
                f"low-res art/projects/{project_name}/{output_name}",
                safe="/-_."
            )
            artworks.append({
                "id": f"projects/{project_name}/{file.name}",
                "category": "general",
                "src": image_url,
                "caption": file.stem.replace("_", " ").replace("-", " "),
                "alt": file.stem.replace("_", " ").replace("-", " "),
                "tags": []
            })

            print(f"Generated project image: {output_path}")
else:
    print("No project source folder found.")
    
# load previous filename assignments
if MANIFEST.exists():
    assignments = json.loads(MANIFEST.read_text())
else:
    assignments = {}

#load captions
if CAPTIONS.exists():
    captions = json.loads(CAPTIONS.read_text())
else:
    captions = {}
#load tags
if TAGS.exists():
    tags_data = json.loads(TAGS.read_text())
else:
    tags_data = {}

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

        original_key = f"{category}/{file.name}"

        #assign filename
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

        #cnvert/resize
        with Image.open(file) as img:

            img.thumbnail((700, 700), Image.Resampling.LANCZOS)

            #preserving transparency
            if "A" in img.getbands():
                img = img.convert("RGBA")
            else:
                img = img.convert("RGB")

            img.save(output_path, "WEBP", quality=55, method=6)

        caption = captions.get(
            original_key,
            file.stem.replace("_", " ").replace("-", " ")
        )
        
        tags = tags_data.get(original_key, [])

        image_url = quote(
            f"low-res art/{category}/{output_name}",
            safe="/-_."
        )

        artworks.append({
            "id": original_key,
            "category": category,
            "src": image_url,
            "caption": caption,
            "alt": caption,
            "tags": tags
        })

        print(f"Generated: {output_path}")

MANIFEST.write_text(
    json.dumps(assignments, indent=4)
)

GALLERY.write_text(
    json.dumps(
        {"artworks": artworks},
        indent=4
    )
)

print()
print(f"Yippee processed all {len(artworks)} artworks!")
