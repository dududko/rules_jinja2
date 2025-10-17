"""Implementation of jinja2_template rule."""

def _jinja2_template_impl(ctx):
    """Implementation function for jinja2_template rule.

    Args:
        ctx: Rule context.

    Returns:
        DefaultInfo provider with generated files.
    """

    # Get the template file
    template = ctx.file.template

    # Get output file
    output = ctx.outputs.out

    # Collect all data files (context files)
    data_files = ctx.files.data

    # Build arguments for the renderer script
    args = ctx.actions.args()
    args.add("--template", template.path)
    args.add("--output", output.path)

    # Add data files (JSON/YAML context)
    for data_file in data_files:
        args.add("--data", data_file.path)

    # Add substitutions as key=value pairs
    for key, value in ctx.attr.substitutions.items():
        args.add("--subst", "{}={}".format(key, value))

    # Create list of all input files
    inputs = [template] + data_files

    # Run the Python renderer script
    ctx.actions.run(
        inputs = inputs,
        outputs = [output],
        executable = ctx.executable._renderer,
        arguments = [args],
        mnemonic = "Jinja2Template",
        progress_message = "Rendering Jinja2 template %s" % template.short_path,
    )

    return [
        DefaultInfo(
            files = depset([output]),
            runfiles = ctx.runfiles(files = [output]),
        ),
    ]

jinja2_template = rule(
    implementation = _jinja2_template_impl,
    attrs = {
        "template": attr.label(
            doc = "The Jinja2 template file to render.",
            allow_single_file = True,
            mandatory = True,
        ),
        "out": attr.output(
            doc = "The output file to generate.",
            mandatory = True,
        ),
        "data": attr.label_list(
            doc = "Data files (JSON or YAML) to use as template context. Multiple files will be merged.",
            allow_files = [".json", ".yaml", ".yml"],
            default = [],
        ),
        "substitutions": attr.string_dict(
            doc = "Dictionary of key-value pairs to substitute in the template.",
            default = {},
        ),
        "_renderer": attr.label(
            default = Label("//jinja2/private:render_template"),
            executable = True,
            cfg = "exec",
        ),
    },
    doc = """Renders a Jinja2 template file with provided context data.

    This rule takes a Jinja2 template and renders it using context from JSON/YAML
    files and/or direct string substitutions.

    Example:
        jinja2_template(
            name = "my_config",
            template = "config.yaml.j2",
            out = "config.yaml",
            data = ["context.json"],
            substitutions = {
                "version": "1.0.0",
                "author": "John Doe",
            },
        )
    """,
)
