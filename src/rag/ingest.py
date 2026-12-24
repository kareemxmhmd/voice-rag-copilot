import re
from pathlib import Path
from src.config import data_dir

KB_DIR = Path("data/kb")


def get_role(file_name, heading):
     if "churn" in file_name or heading.startswith("Internal"):
          return "internal_ops"
     return "customer"

def load_chunks():
     chunks = []
     for path in sorted(data_dir.glob("*.md")):
          text = path.read_text(encoding="utf-8")
          title = text.splitlines()[0].lstrip("# ")
          parts = re.split(r"(?m)^(?=##)", text)

          for i, part in enumerate(parts):
               lines = part.strip().splitlines()
               heading = lines[0].lstrip("# ")
               body = "\n".join(lines[1:]).strip()
               if i == 0:
                    heading = "Overview"
               if not body:
                   continue

               chunks.append({
                    "text": f"{title} > {heading}\n{body}",
                    "source": path.name,
                    "role": get_role(path.name, heading),
               })
     return chunks


if __name__ == "__main__":
    chunks = load_chunks()
    print("Total chunks:", len(chunks))
    for c in chunks:
        print(c["role"], "|", c["source"], "|", c["text"].splitlines()[0])
