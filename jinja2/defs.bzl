"""Public API for rules_jinja2.

This module exports all public rules and functions for generating code
from Jinja2 templates.
"""

load("//jinja2/private:jinja2_template.bzl", _jinja2_template = "jinja2_template")

# Export the public API
jinja2_template = _jinja2_template
