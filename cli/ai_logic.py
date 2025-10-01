#!/usr/bin/env python3

import argparse
import json
import importlib
from pathlib import Path
from datetime import date
import re
from jsonschema import validate, ValidationError

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "vuln.schema.json"

def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def validate_report_object(report: dict):
    with open(SCHEMA_PATH) as f:
        schema = json.load(f)
    validate(instance=report, schema=schema)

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

def export(report, title):
    slug = f"{date.today()}-{slugify(title)}"
    json_path = Path("examples") / f"{slug}.json"
    md_path = Path("examples") / f"{slug}.md"
    json_path.parent.mkdir(exist_ok=True)

    with open(json_path, "w") as f:
        json.dump(report, f, indent=2)
    with open(md_path, "w") as f:
        f.write(render_markdown(report))
    print(f"✅ Exported: {json_path}, {md_path}")

def run_ai_mode(args):
    seed_path = Path(args.seed)
    if not seed_path.exists():
        raise FileNotFoundError(f"Seed file not found: {seed_path}")
    with open(seed_path) as f:
        seed_content = f.read()

    # Dynamically import the provider
    provider_name = args.provider.lower()
    module = importlib.import_module(f"cli.providers.{provider_name}")
    class_name = [c for c in dir(module) if c.endswith("Provider")][0]
    provider_class = getattr(module, class_name)

    # Initialize and call .generate()
    provider = provider_class(api_key=args.api_key) if args.api_key else provider_class()
    result = provider.generate(seed_content)

    # Convert result to dict if needed
    if isinstance(result, str):
        try:
            report = json.loads(result)
        except Exception as e:
            raise RuntimeError(f"AI output could not be parsed: {e}")
    else:
        report = result

    validate_report_object(report)
    export(report, report["title"])