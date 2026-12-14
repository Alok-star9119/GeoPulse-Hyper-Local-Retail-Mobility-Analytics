"""Day 27: generate docs/architecture.md (data-flow diagram, layers, module list) from the code.

Usage
  python scripts/build_architecture.py

Output (committed): docs/architecture.md. GitHub renders the Mermaid diagram.
"""
from geopulse import architecture
from geopulse.config import PROJECT_ROOT


def main() -> None:
    out = PROJECT_ROOT / "docs" / "architecture.md"
    out.write_text(architecture.render(PROJECT_ROOT / "src" / "geopulse"), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
