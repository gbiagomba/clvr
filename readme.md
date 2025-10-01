# clvr — Command Line Vulnerability Reporter

> 🛡️ Structured, repeatable vulnerability documentation via CLI — export to Markdown + JSON

---

## 📚 Background / Lore

`clvr` was born from the chaos of bug bounty chaos and red team notes.  
It’s a terminal-first vulnerability reporter designed to streamline how security researchers, engineers, and bug bounty hunters document, validate, and share vulnerability reports — in both human-readable Markdown and structured JSON formats.

---

## 📑 Table of Contents

- [Features](#features)
- [Installation](#installation)
  - [Using Docker](#using-docker)
  - [Manual Install](#manual-install)
- [Usage](#usage)
  - [`clvr new`](#clvr-new)
  - [`clvr validate`](#clvr-validate)
- [Flags](#flags)
- [Using the Makefile](#using-the-makefile)
- [Contributing](#contributing)
- [License](#license)

---

## ✨ Features

- `clvr new` — Create new vulnerability reports via flags + interactive prompt
- `clvr validate` — JSON Schema validation
- Export to both:
  - `Markdown` for Obsidian/Notion/GitHub
  - `JSON` for automation, syncing, ingestion
- Future-ready: `tag`, `sync`, `ingest`, and `cvss` CLI expansions

---

## 💾 Installation

### Using Docker

```bash
# Build container
docker build -t clvr .

# Run interactively
docker run -it -v $(pwd):/home/clvr clvr new

# Validate an exported JSON
docker run -v $(pwd):/home/clvr clvr validate examples/2025-08-28-insecure-jwt-trust.json
```

### Manual Install

```bash
git clone https://github.com/yourusername/clvr.git
cd clvr
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
chmod +x cli/clvr.py
```

---

## 🚀 Usage

### `clvr new`

```bash
./cli/clvr.py new \
  --product "Acme App" \
  --vuln-name "Insecure JWT Trust" \
  --cvss-score 8.8 \
  --cvss-vector "CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:N"
```

Then fill out the prompts interactively to complete your report.  
Exports:  
- `examples/YYYY-MM-DD-slug.md`  
- `examples/YYYY-MM-DD-slug.json`

---

### `clvr validate`

```bash
./cli/clvr.py validate examples/2025-08-28-insecure-jwt-trust.json
```

---

## 🧩 Flags

| Flag            | Description                        |
|-----------------|------------------------------------|
| `--product`     | Product or application name        |
| `--vuln-name`   | Short title of the vulnerability   |
| `--cvss-score`  | CVSS base score (e.g. `8.8`)       |
| `--cvss-vector` | Full CVSS vector string            |

All other fields (executive summary, mitigation, etc.) are prompted interactively.

---

## 🛠 Using the `Makefile`

```bash
make build     # chmod +x for CLI
make run       # launch interactive wizard
make validate  # validate all JSON in examples/
make clean     # remove example output files
```

---

## 🧑‍💻 Contributing

- Fork and submit a PR
- Add test examples in `/examples`
- Extend with future commands: `sync`, `tag`, `ingest`, etc.

---

## 📜 License

`clvr` is licensed under GPL-3.0  
© 2025 Gilles Biagomba
