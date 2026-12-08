import glob
import json
import os
import re

def parse_blog_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        raw = f.read().strip()

    # Split metadata header from body at the first blank line
    parts = re.split(r"\r?\n\s*\r?\n", raw, maxsplit=1)
    header_lines = parts[0].splitlines()
    body_text = parts[1] if len(parts) > 1 else ""

    meta = {
        "title": "Untitled Blog",
        "subtitle": "",
        "date": "",
        "cover": ""
    }

    for line in header_lines:
        if ":" in line:
            key, val = line.split(":", 1)
            key = key.strip().lower()
            if key in meta:
                meta[key] = val.strip()

    # Convert plain text blocks into clean HTML
    html_blocks = []
    for block in re.split(r"\r?\n\s*\r?\n", body_text.strip()):
        block = block.strip()
        if not block:
            continue
        if block.startswith("## "):
            html_blocks.append(f"<h3>{block[3:].strip()}</h3>")
        elif block.startswith("Image:"):
            img_url = block.split(":", 1)[1].strip()
            html_blocks.append(f'<img src="{img_url}" alt="{meta["title"]}" />')
        else:
            paragraph = " ".join(line.strip() for line in block.splitlines())
            html_blocks.append(f"<p>{paragraph}</p>")

    slug = os.path.splitext(os.path.basename(filepath))[0]
    return {
        "id": slug,
        "title": meta["title"],
        "subtitle": meta["subtitle"],
        "date": meta["date"],
        "coverImage": meta["cover"],
        "content": "\n      ".join(html_blocks)
    }

def main():
    txt_files = sorted(glob.glob("blogs/*.txt"), reverse=True)
    posts = [parse_blog_file(fp) for fp in txt_files]

    output = "window.BLOG_POSTS = " + json.dumps(posts, indent=2, ensure_ascii=False) + ";\n"
    with open("blogs.js", "w", encoding="utf-8") as f:
        f.write(output)

    print(f"Built {len(posts)} blog(s) into blogs.js")

if __name__ == "__main__":
    main()