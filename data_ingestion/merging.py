import json
import os
import re

from map_reduction_and_llm_summarisation import call_llm
def clean_title(title):
    # Remove patterns like "Chapter 3:", "CHAPTER 3:", "Chapter 03:" from start
    title = re.sub(r'^[Cc][Hh][Aa][Pp][Tt][Ee][Rr]\s*\d+\s*:\s*', '', title).strip()
    return title
def assemble_book(input_folder="chapters", output_file="Textbook.md"):
    md_files = [f for f in os.listdir(input_folder) if f.endswith('.md')]
    md_files.sort()

    #  Extract title from each chapter
    chapter_titles = {}
    chapter_contents = {}
    for filename in md_files:
        filepath = os.path.join(input_folder, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        # title_match = re.search(r'^*+\s+(.*)', content, re.MULTILINE)
        title_match = re.search(r'^\*\*(.*?)\*\*', content, re.MULTILINE)
        if title_match:
            title = clean_title(title_match.group(1).strip())
        else:
            title = filename.replace("_chapter.md", "").replace("_", " ")
        title = title_match.group(1) if title_match else filename.replace(".md", "")
        chapter_titles[filename] = title
        chapter_contents[filename] = content

    #  LLM  order  logically
    titles_list = "\n".join([f"{fname} : {title}" for fname, title in chapter_titles.items()])
    
    order_prompt = f"""You are a textbook editor. Reorder these chapters into a logical pedagogical sequence.
Basic concepts and fundamentals must come first, advanced topics last.

Chapters:
{titles_list}

Return ONLY a JSON list of filenames in correct order . **do not lose any chapter*. No explanation, no extra text.
Format exactly like this: ["Chapter_01_chapter.md", "Chapter_05_chapter.md"]"""

    print("[*] Asking LLM for logical chapter order...")
    response = call_llm(order_prompt, temperature=0.2, top_p=0.9)
    try:
        ordered_files = json.loads(re.search(r'\[.*?\]', response, re.DOTALL).group())
        print(f"[*] LLM order: {ordered_files}")
    except Exception as e:
        print(f"[!] Could not parse LLM order, falling back to alphabetical. Error: {e}")
        ordered_files = md_files

    full_book_content = []
    table_of_contents = ["# Table of Contents\n"]

    for i, filename in enumerate(ordered_files, start=1):
        if filename not in chapter_contents:
            print(f"[!] Skipping unknown file: {filename}")
            continue
        
        content = chapter_contents[filename]
        title = chapter_titles[filename]
        chapter_header = f"# Chapter {i}: {title}\n\n"
        anchor = f"chapter-{i}-{title.lower().replace(' ', '-').replace('.', '')}"
        table_of_contents.append(f"- [Chapter {i}: {title}](#{anchor})")
        full_book_content.append(chapter_header + content)
        full_book_content.append("\n\n---\n\n")

    final_output = "\n".join(table_of_contents) + "\n\n" + "\n".join(full_book_content)
    with open(output_file, "w", encoding='utf-8') as f:
        f.write(final_output)
    
    print(f"[✓] Book assembled: {output_file}")



import subprocess
import os

# def md_to_pdf(input_md, output_pdf):
#     cmd = [
#         "pandoc", input_md,
#         "-o", output_pdf,
#         "--pdf-engine=xelatex",
#         "-V", "geometry:margin=1in",
#         "-V", "fontsize=12pt",
#         "-V", "linestretch=1.5",
#         "--highlight-style=tango"
#     ]
#     result = subprocess.run(cmd, capture_output=True, text=True)
#     if result.returncode == 0:
#         print(f"✅ PDF saved: {output_pdf}")
#     else:
#
#          print(f"❌ Error:\n{result.stderr}")


import markdown
from weasyprint import HTML
def md_to_pdf(input_md, output_pdf):
    

    # Read md file
    with open(input_md, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Convert md to html
    html_content = markdown.markdown(md_content, extensions=['tables', 'fenced_code'])

    # styled html
    html = f"""<html><head><style>
        body {{ font-family: Georgia, serif; margin: 60px; line-height: 1.6; }}
        h1 {{ color: #2c3e50; }} h2 {{ color: #34495e; }} h3 {{ color: #7f8c8d; }}
        code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 3px; }}
        hr {{ border: 1px solid #ccc; margin: 40px 0; }}
    </style></head><body>{html_content}</body></html>"""

    HTML(string=html).write_pdf(output_pdf)
    print(f"✅ PDF saved: {output_pdf}")
