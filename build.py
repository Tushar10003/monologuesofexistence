import glob
import json
import os
import re


def parse_blog_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        raw = f.read().strip()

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

    html_blocks = []
    for block in re.split(r"\r?\n\s*\r?\n", body_text.strip()):
        block = block.strip()
        if not block:
            continue

        lines = [line.strip() for line in block.splitlines() if line.strip()]

        if block.startswith("## "):
            html_blocks.append(f"<h3>{block[3:].strip()}</h3>")
        elif block.startswith("Image:"):
            img_url = block.split(":", 1)[1].strip()
            html_blocks.append(f'<img src="{img_url}" alt="{meta["title"]}" />')
        elif block.startswith("Quote:"):
            quote_text = " ".join(
                (line.split(":", 1)[1].strip() if idx == 0 and line.startswith("Quote:") else line)
                for idx, line in enumerate(lines)
            )
            html_blocks.append(f"<blockquote>{quote_text}</blockquote>")
        elif all(line.startswith("> ") for line in lines):
            quote_text = " ".join(line[2:].strip() for line in lines)
            html_blocks.append(f"<blockquote>{quote_text}</blockquote>")
        elif all(line.startswith(("- ", "* ")) for line in lines):
            items = "".join(f"<li>{line[2:].strip()}</li>" for line in lines)
            html_blocks.append(f"<ul>{items}</ul>")
        else:
            paragraph = " ".join(lines)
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
