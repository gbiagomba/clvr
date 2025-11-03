#!/usr/bin/env python3

import argparse
import json
import importlib
import sys
from pathlib import Path
from datetime import date
import re
from jsonschema import validate, ValidationError

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "vuln.schema.json"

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

def validate_report_object(report: dict):
    """Validate report dictionary against JSON schema."""
    try:
        with open(SCHEMA_PATH, encoding="utf-8") as f:
            schema = json.load(f)
        validate(instance=report, schema=schema)
    except ValidationError as e:
        raise ValueError(f"Report validation failed: {e.message}")
    except Exception as e:
        raise ValueError(f"Schema validation error: {e}")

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

def export(report, title):
    """Export report to JSON and Markdown files."""
    try:
        slug = f"{date.today()}-{slugify(title)}"
        json_path = Path("examples") / f"{slug}.json"
        md_path = Path("examples") / f"{slug}.md"
        json_path.parent.mkdir(exist_ok=True)

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(render_markdown(report))
        print(f"✅ Exported: {json_path}, {md_path}")
    except Exception as e:
        raise RuntimeError(f"Export failed: {e}")

def run_ai_mode(args):
    """Run AI-assisted vulnerability report generation."""
    try:
        # Sanitize and validate seed file path
        seed_path = sanitize_path(args.seed)
        if not seed_path.exists():
            raise FileNotFoundError(f"Seed file not found: {args.seed}")

        with open(seed_path, encoding="utf-8") as f:
            seed_content = f.read()

        if not seed_content.strip():
            raise ValueError("Seed file is empty")

        # Dynamically import the provider
        provider_name = args.provider.lower()
        if provider_name == "chatgpt":
            provider_name = "openai"

        try:
            module = importlib.import_module(f"cli.providers.{provider_name}")
        except ImportError as e:
            raise ImportError(f"Failed to load provider '{provider_name}': {e}")

        # Find provider class
        provider_classes = [c for c in dir(module) if c.endswith("Provider") and c != "AIProvider"]
        if not provider_classes:
            raise ValueError(f"No provider class found in module '{provider_name}'")

        provider_class = getattr(module, provider_classes[0])

        # Initialize and call .generate()
        print(f"🤖 Generating report using {args.provider}...")
        try:
            provider = provider_class(api_key=args.api_key) if args.api_key else provider_class()
        except ValueError as e:
            print(f"\n❌ {e}")
            sys.exit(1)

        result = provider.generate(seed_content)

        # Convert result to dict if needed
        if isinstance(result, str):
            try:
                # Try to extract JSON from markdown code blocks if present
                json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', result, re.DOTALL)
                if json_match:
                    result = json_match.group(1)
                report = json.loads(result)
            except json.JSONDecodeError as e:
                raise RuntimeError(f"AI output could not be parsed as JSON: {e}\n\nOutput:\n{result}")
        else:
            report = result

        # Validate and export
        validate_report_object(report)
        export(report, report["title"])
        print("✅ AI-generated report created successfully!")

    except (FileNotFoundError, ValueError, ImportError, RuntimeError) as e:
        print(f"\n❌ {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
