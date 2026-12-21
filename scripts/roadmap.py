"""Build the Roadmap section of README.md from roadmap.md.

roadmap.md has three sections. Goals in Now and Next are plain list items.
A finished goal moves to Done with the date it was reached:

    ## Now
    - CS50 SQL final project

    ## Next
    - ETL project

    ## Done
    - 19-12-2026 | AWS Cloud Essentials | Getting Started with AWS Cloud Essentials (AWS Skill Builder)

In Done the second part is the short label shown on the board and the
third part, which is optional, is the longer text used in the table.
"""
import re
from datetime import datetime

SHOWN_DONE = 3
DONE_LINE = re.compile(r"^(\d{2}-\d{2}-\d{4})\s*\|\s*([^|]+?)\s*(?:\|\s*(.+))?$")

CLASSES = """    classDef head fill:#161b22,stroke:#30363d,color:#e6edf3
    classDef done fill:#238636,stroke:#2ea043,color:#ffffff
    classDef now fill:#9e6a03,stroke:#d29922,color:#ffffff
    classDef next fill:#30363d,stroke:#8b949e,color:#e6edf3"""


def parse(text):
    sections = {"now": [], "next": [], "done": []}
    current = None
    for line in text.splitlines():
        line = line.strip()
        heading = re.match(r"^##\s+(\w+)", line)
        if heading:
            name = heading.group(1).lower()
            current = name if name in sections else None
        elif current and line.startswith("- "):
            sections[current].append(line[2:].strip())

    done = []
    for item in sections["done"]:
        match = DONE_LINE.match(item)
        if not match:
            print(f"Pomijam wpis w Done bez daty: {item}")
            continue
        when = datetime.strptime(match[1], "%d-%m-%Y").date()
        done.append({"date": when, "label": match[2], "text": match[3] or match[2]})
    done.sort(key=lambda d: d["date"], reverse=True)
    return sections["now"], sections["next"], done


def _label(text):
    # Double quotes would end the Mermaid label early
    return text.replace('"', "'")


def build_roadmap(text):
    now, upcoming, done = parse(text)
    shown = done[:SHOWN_DONE]
    columns = [
        [(f"d{i}", d["label"]) for i, d in enumerate(shown, 1)],
        [(f"n{i}", t) for i, t in enumerate(now, 1)],
        [(f"x{i}", t) for i, t in enumerate(upcoming, 1)],
    ]

    lines = ["```mermaid", "block-beta", "    columns 3",
             '    h1["✅ Done"] h2["🔄 Now"] h3["⏳ Next"]']
    for row in range(max(len(c) for c in columns)):
        cells = []
        for column in columns:
            if row < len(column):
                node, label = column[row]
                cells.append(f'{node}["{_label(label)}"]')
            else:
                cells.append("space")
        lines.append("    " + " ".join(cells))

    lines += ["", CLASSES, "    class h1,h2,h3 head"]
    for column, name in zip(columns, ("done", "now", "next")):
        if column:
            lines.append(f"    class {','.join(node for node, _ in column)} {name}")
    lines.append("```")

    if done:
        lines += ["", "<details>", f"<summary><b>Done ({len(done)})</b></summary>", "",
                  "| Date | Milestone |", "| :--- | :--- |"]
        for d in done:
            lines.append(f"| {d['date'].strftime('%d-%m-%Y')} | {d['text'].replace('|', '/')} |")
        lines += ["", "</details>"]
    return "\n".join(lines)
