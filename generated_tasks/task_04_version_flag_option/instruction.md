Add a new function `version_flag_option` to `src/click/decorators.py` and export it from `src/click/__init__.py`.

The function signature is `version_flag_option(version: str, *param_decls: str, **kwargs: t.Any) -> t.Callable[[FC], FC]`.

It should create a pre-configured flag option (similar to `help_option`) that, when invoked, prints the provided `version` string to stdout and exits the program. It must support `param_decls` (defaulting to `--version`) and pass extra `kwargs` to `option`. The flag should be eager, not expose its value, and have a default help text of "Show the version and exit.". The callback should check `ctx.resilient_parsing` before printing and exiting. Export the new function in `src/click/__init__.py` so it is accessible as `click.version_flag_option`.
