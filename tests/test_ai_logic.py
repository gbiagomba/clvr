#!/usr/bin/env python3
"""Unit tests for AI logic module."""

import unittest
import sys
import json
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from cli import ai_logic


class TestSlugifyAI(unittest.TestCase):
    """Test the slugify function in AI logic."""

    def test_basic_slugify(self):
        """Test basic text to slug conversion."""
        self.assertEqual(ai_logic.slugify("SQL Injection"), "sql-injection")

    def test_empty_raises(self):
        """Test empty string raises ValueError."""
        with self.assertRaises(ValueError):
            ai_logic.slugify("")


class TestValidateReportObject(unittest.TestCase):
    """Test report object validation."""

    def test_valid_report(self):
        """Test validation with a valid report."""
        valid_report = {
            "title": "Test Vulnerability",
            "cvss": {
                "score": 7.5,
                "vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N",
                "justification": "Test justification"
            },
            "executive_summary": "Test summary",
            "technical_analysis": "Test analysis",
            "impact_assessment": "Test impact",
            "affected_assets": ["Asset1"],
            "remediation": {
                "strategy": "Test strategy",
                "code_fix": "Test fix"
            },
            "references": ["https://example.com"],
            "validated": True
        }
        # Should not raise any exception
        try:
            ai_logic.validate_report_object(valid_report)
        except ValueError as e:
            self.fail(f"Valid report raised ValueError: {e}")

    def test_invalid_report_missing_field(self):
        """Test validation with missing required field."""
        invalid_report = {
            "title": "Test Vulnerability",
            # Missing other required fields
        }
        with self.assertRaises(ValueError):
            ai_logic.validate_report_object(invalid_report)


class TestSanitizePathAI(unittest.TestCase):
    """Test path sanitization in AI logic."""

    def test_valid_path(self):
        """Test valid path returns Path object."""
        path = ai_logic.sanitize_path("README.md")
        self.assertIsInstance(path, Path)


if __name__ == "__main__":
    unittest.main()
