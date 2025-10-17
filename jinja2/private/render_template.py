#!/usr/bin/env python3
"""Script to render Jinja2 templates with context from JSON/YAML files."""

import argparse
import json
import os
import sys
from pathlib import Path

try:
    import jinja2
    import yaml
except ImportError as e:
    print(f"Error: Required module not found: {e}", file=sys.stderr)
    print("Please ensure jinja2 and PyYAML are installed.", file=sys.stderr)
    sys.exit(1)


def load_data_file(filepath):
    """Load data from JSON or YAML file.

    Args:
        filepath: Path to the data file.

    Returns:
        Dictionary containing the loaded data.

    Raises:
        ValueError: If the file format is not supported or cannot be parsed.
    """
    path = Path(filepath)
    suffix = path.suffix.lower()

    try:
        with open(filepath, 'r') as f:
            if suffix == '.json':
                return json.load(f)
            elif suffix in ['.yaml', '.yml']:
                return yaml.safe_load(f)
            else:
                raise ValueError(f"Unsupported file format: {suffix}")
    except Exception as e:
        raise ValueError(f"Failed to load {filepath}: {e}")


def merge_contexts(*contexts):
    """Merge multiple context dictionaries.

    Later contexts override earlier ones for duplicate keys.

    Args:
        *contexts: Variable number of dictionaries to merge.

    Returns:
        Merged dictionary.
    """
    result = {}
    for ctx in contexts:
        if ctx:
            result.update(ctx)
    return result


def render_template(template_path, output_path, context):
    """Render a Jinja2 template with the given context.

    Args:
        template_path: Path to the template file.
        output_path: Path where the rendered output should be written.
        context: Dictionary containing template variables.
    """
    # Set up Jinja2 environment
    template_dir = os.path.dirname(template_path)
    template_name = os.path.basename(template_path)

    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(template_dir or '.'),
        undefined=jinja2.StrictUndefined,  # Fail on undefined variables
        keep_trailing_newline=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )

    # Load and render template
    try:
        template = env.get_template(template_name)
        rendered = template.render(context)
    except jinja2.UndefinedError as e:
        print(f"Error: Undefined variable in template: {e}", file=sys.stderr)
        sys.exit(1)
    except jinja2.TemplateSyntaxError as e:
        print(f"Error: Template syntax error at line {e.lineno}: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error rendering template: {e}", file=sys.stderr)
        sys.exit(1)

    # Write output
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(output_path, 'w') as f:
        f.write(rendered)


def parse_substitution(subst_str):
    """Parse a substitution string in the format 'key=value'.

    Args:
        subst_str: String in the format 'key=value'.

    Returns:
        Tuple of (key, value).

    Raises:
        ValueError: If the format is invalid.
    """
    parts = subst_str.split('=', 1)
    if len(parts) != 2:
        raise ValueError(f"Invalid substitution format: {subst_str}")
    return parts[0], parts[1]


def main():
    parser = argparse.ArgumentParser(
        description='Render Jinja2 templates with context from data files.'
    )
    parser.add_argument(
        '--template',
        required=True,
        help='Path to the Jinja2 template file'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to the output file'
    )
    parser.add_argument(
        '--data',
        action='append',
        default=[],
        help='Path to a JSON or YAML data file (can be specified multiple times)'
    )
    parser.add_argument(
        '--subst',
        action='append',
        default=[],
        help='Substitution in the format key=value (can be specified multiple times)'
    )

    args = parser.parse_args()

    # Load all data files
    contexts = []
    for data_file in args.data:
        try:
            contexts.append(load_data_file(data_file))
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    # Parse substitutions
    substitutions = {}
    for subst in args.subst:
        try:
            key, value = parse_substitution(subst)
            substitutions[key] = value
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    # Merge all contexts (data files first, then substitutions override)
    context = merge_contexts(*contexts, substitutions)

    # Render template
    render_template(args.template, args.output, context)

    print(f"Successfully rendered template to {args.output}")


if __name__ == '__main__':
    main()
