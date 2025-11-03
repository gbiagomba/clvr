#!/usr/bin/env python3

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path
import re
from jsonschema import validate, ValidationError

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "vuln.schema.json"
OUTPUT_DIR = Path("examples")

def slugify(text):
    """Convert text to a safe filename slug."""
    if not text or not isinstance(text, str):
        raise ValueError("Text must be a non-empty string")
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def sanitize_path(file_path):
    """Validate and sanitize file paths to prevent path traversal attacks."""
    try:
        path = Path(file_path).resolve()
        # Ensure path doesn't traverse outside current directory
        Path.cwd() / path.relative_to(Path.cwd())
        return path
    except (ValueError, OSError):
        raise ValueError(f"Invalid or unsafe file path: {file_path}")

def validate_cvss_score(score):
    """Validate CVSS score is within valid range."""
    try:
        score_float = float(score)
        if not 0.0 <= score_float <= 10.0:
            raise ValueError("CVSS score must be between 0.0 and 10.0")
        return score_float
    except (TypeError, ValueError) as e:
        raise ValueError(f"Invalid CVSS score: {e}")

def validate_cvss_vector(vector):
    """Validate CVSS vector string format."""
    if not isinstance(vector, str):
        raise ValueError("CVSS vector must be a string")
    # Basic CVSS v3.x pattern validation
    pattern = r'^CVSS:3\.[01]/[A-Z]{2}:[NAPLH]/[A-Z]{2}:[LH]/[A-Z]{2}:[LH]/[A-Z]{2}:[NR]/[A-Z]{2}:[NUR]/[A-Z]{2}:[NCH]/[A-Z]{2}:[NCH]/[A-Z]{2}:[NCH]$'
    if not re.match(pattern, vector):
        raise ValueError("Invalid CVSS vector format. Expected CVSS:3.x/... format")
    return vector

def prompt_input(prompt, required=True, validator=None):
    """Prompt for user input with optional validation."""
    while True:
        try:
            value = input(f"{prompt.strip()} ").strip()
            if not required and not value:
                return value
            if not value:
                print("This field is required.")
                continue
            if validator:
                value = validator(value)
            return value
        except ValueError as e:
            print(f"Invalid input: {e}")
        except (KeyboardInterrupt, EOFError):
            print("\nOperation cancelled.")
            sys.exit(0)

def interactive_prompt(args):
    """Interactive prompt for vulnerability report creation."""
    print("\n--- Interactive Vulnerability Report ---")
    try:
        title = args.vuln_name or prompt_input("Vulnerability Title:")
        cvss_score = args.cvss_score or prompt_input(
            "CVSS Score (0.0-10.0):",
            validator=validate_cvss_score
        )
        cvss_vector = args.cvss_vector or prompt_input(
            "CVSS Vector (e.g., CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H):",
            validator=validate_cvss_vector
        )
        cvss_justification = prompt_input("Justification for CVSS:")

        exec_summary = prompt_input("Executive Summary:")
        tech_analysis = prompt_input("Technical Analysis:")
        impact = prompt_input("Impact Assessment:")
        affected = prompt_input("Affected Assets (comma-separated):").split(",")
        rem_strategy = prompt_input("Remediation Strategy:")
        rem_code = prompt_input("Optional Code/Config Fix:", required=False) or ""
        references = prompt_input("References (comma-separated URLs):", required=False).split(",")
        validated = prompt_input("Have you validated the code? (y/n):").lower().startswith("y")

        return {
            "title": title,
            "cvss": {
                "score": float(cvss_score),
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
    except Exception as e:
        print(f"\n❌ Error during interactive prompt: {e}")
        sys.exit(1)

def export(report, title):
    """Export report to JSON and Markdown files."""
    try:
        slug = f"{date.today()}-{slugify(title)}"
        json_path = OUTPUT_DIR / f"{slug}.json"
        md_path = OUTPUT_DIR / f"{slug}.md"
        OUTPUT_DIR.mkdir(exist_ok=True)

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"✅ JSON exported to {json_path}")

        with open(md_path, "w", encoding="utf-8") as f:
            f.write(render_markdown(report))
        print(f"✅ Markdown exported to {md_path}")
    except Exception as e:
        print(f"❌ Export failed: {e}")
        sys.exit(1)

def render_markdown(r):
    """Render vulnerability report as Markdown."""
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
    """Validate a JSON report against the schema."""
    try:
        safe_path = sanitize_path(path)
        if not safe_path.exists():
            print(f"❌ File not found: {path}")
            return False

        with open(safe_path, encoding="utf-8") as f:
            data = json.load(f)
        with open(SCHEMA_PATH, encoding="utf-8") as f:
            schema = json.load(f)
        validate(instance=data, schema=schema)
        print(f"✅ Validation passed for {path}")
        return True
    except ValidationError as e:
        print(f"❌ Validation failed: {e.message}")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="clvr",
        description="Command Line Vulnerability Reporter - Structure and document security vulnerabilities"
    )
    subparsers = parser.add_subparsers(dest="command")

    # clvr ai
    ai_cmd = subparsers.add_parser("ai", help="Generate report using AI providers")
    ai_cmd.add_argument("--provider", required=True,
                       choices=["chatgpt", "gemini", "claude", "ollama"],
                       help="AI provider to use")
    ai_cmd.add_argument("--seed", required=True, help="Path to markdown seed file")
    ai_cmd.add_argument("--api-key", help="API key (or use environment variable)")

    # clvr new
    new_cmd = subparsers.add_parser("new", help="Create new vulnerability report")
    new_cmd.add_argument("--product", help="Product name")
    new_cmd.add_argument("--vuln-name", help="Vulnerability name")
    new_cmd.add_argument("--cvss-score", type=float, help="CVSS score (0.0-10.0)")
    new_cmd.add_argument("--cvss-vector", help="CVSS vector string")

    # clvr export
    export_cmd = subparsers.add_parser("export", help="Export existing JSON report to Markdown")
    export_cmd.add_argument("file", help="Path to JSON file")

    # clvr validate
    validate_cmd = subparsers.add_parser("validate", help="Validate JSON report against schema")
    validate_cmd.add_argument("file", help="Path to JSON file")

    args = parser.parse_args()

    try:
        if args.command == "new":
            report = interactive_prompt(args)
            export(report, report["title"])
        elif args.command == "validate":
            success = validate_report(args.file)
            sys.exit(0 if success else 1)
        elif args.command == "export":
            safe_path = sanitize_path(args.file)
            with open(safe_path, encoding="utf-8") as f:
                report = json.load(f)
            if validate_report(args.file):
                export(report, report["title"])
        elif args.command == "ai":
            from cli.ai_logic import run_ai_mode
            run_ai_mode(args)
        else:
            parser.print_help()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
