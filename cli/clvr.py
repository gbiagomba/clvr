#!/usr/bin/env python3

import argparse
import json
import os
from datetime import date
from pathlib import Path
import re
import sys
from jsonschema import validate, ValidationError

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "vuln.schema.json"

def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def prompt_input(prompt, required=True):
    while True:
        value = input(f"{prompt.strip()} ").strip()
        if not required or value:
            return value
        print("This field is required.")

def interactive_prompt(args):
    print("\n--- Interactive Vulnerability Report ---")
    title = args.vuln_name or prompt_input("Vulnerability Title:")
    cvss_score = args.cvss_score or float(prompt_input("CVSS Score:"))
    cvss_vector = args.cvss_vector or prompt_input("CVSS Vector:")
    cvss_justification = prompt_input("Justification for CVSS:")

    exec_summary = prompt_input("Executive Summary:")
    tech_analysis = prompt_input("Technical Analysis:")
    impact = prompt_input("Impact Assessment:")
    affected = prompt_input("Affected Assets (comma-separated):").split(",")
    rem_strategy = prompt_input("Remediation Strategy:")
    rem_code = prompt_input("Optional Code/Config Fix:")
    references = prompt_input("References (comma-separated URLs):").split(",")
    validated = prompt_input("Have you validated the code? (y/n):").lower().startswith("y")

    return {
        "title": title,
        "cvss": {
            "score": cvss_score,
            "vector": cvss_vector,
            "justification": cvss_justification,
        },
        "executive_summary": exec_summary,
        "technical_analysis": tech_analysis,
        "impact_assessment": impact,
        "affected_assets": [a.strip() for a in affected if a.strip()],
        "remediation": {
            "strategy": rem_strategy,
            "code_fix": rem_code
        },
        "references": [r.strip() for r in references if r.strip()],
        "validated": validated
    }

def export(report, title):
    slug = f"{date.today()}-{slugify(title)}"
    json_path = Path("examples") / f"{slug}.json"
    md_path = Path("examples") / f"{slug}.md"
    os.makedirs("examples", exist_ok=True)

    with open(json_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"✅ JSON exported to {json_path}")

    with open(md_path, "w") as f:
        f.write(render_markdown(report))
    print(f"✅ Markdown exported to {md_path}")

def render_markdown(r):
    return f"""# {r['title']}

**CVSS Score**: {r['cvss']['score']}  
**Vector**: `{r['cvss']['vector']}`  
**Justification**: {r['cvss']['justification']}

---

## 🧾 Executive Summary
{r['executive_summary']}

---

## 🧠 Technical Analysis
{r['technical_analysis']}

---

## 🎯 Impact Assessment
{r['impact_assessment']}

---

## 🔍 Affected Assets
{chr(10).join(['- ' + a for a in r['affected_assets']])}

---

## 🛠 Remediation Strategy
**Strategy**: {r['remediation']['strategy']}  
**Code Fix**: `{r['remediation']['code_fix']}`

---

## 🔗 References
{chr(10).join(['- ' + ref for ref in r['references']])}

---

## ✅ Validated
{"Yes" if r['validated'] else "No"}
"""

def validate_report(path):
    try:
        with open(path) as f:
            data = json.load(f)
        with open(SCHEMA_PATH) as f:
            schema = json.load(f)
        validate(instance=data, schema=schema)
        print(f"✅ Validation passed for {path}")
    except ValidationError as e:
        print(f"❌ Validation failed: {e.message}")
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    parser = argparse.ArgumentParser(prog="clvr")
    subparsers = parser.add_subparsers(dest="command")

    # clvr ai
    ai_cmd = subparsers.add_parser("ai")
    ai_cmd.add_argument("--provider", required=True, help="chatgpt, gemini, claude, or ollama")
    ai_cmd.add_argument("--seed", required=True, help="Path to markdown seed file")
    ai_cmd.add_argument("--api-key", help="API key if needed (or use env var)")

    # clvr new
    new_cmd = subparsers.add_parser("new")
    new_cmd.add_argument("--product", help="Product name")
    new_cmd.add_argument("--vuln-name", help="Vulnerability name")
    new_cmd.add_argument("--cvss-score", type=float)
    new_cmd.add_argument("--cvss-vector")

    # clvr export
    export_cmd = subparsers.add_parser("export")
    export_cmd.add_argument("file", help="Path to JSON file")

    # clvr validate
    validate_cmd = subparsers.add_parser("validate")
    validate_cmd.add_argument("file", help="Path to JSON file")

    args = parser.parse_args()

    if args.command == "new":
        report = interactive_prompt(args)
        export(report, report["title"])
    elif args.command == "validate":
        validate_report(args.file)
    elif args.command == "export":
        try:
            with open(args.file) as f:
                report = json.load(f)
            validate_report(args.file)  # safety first
            export(report, report["title"])
        except Exception as e:
            print(f"❌ Export failed: {e}")
    elif args.command == "ai":
        from cli.ai_logic import run_ai_mode
        run_ai_mode(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()