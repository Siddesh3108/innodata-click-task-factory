Create a new class `ContextLifecycleTracker` in `src/click/core.py` (append at the end of the file, after the existing `__getattr__` function). This class should track the lifecycle of Click contexts. It must have:

1. A `__init__` method that initializes an empty list `self.events` to store lifecycle events.
2. A `record_created` method that takes a `Context` object and appends a tuple `("created", context.command_path)` to `self.events`.
3. A `record_destroyed` method that takes a `Context` object and appends a tuple `("destroyed", context.command_path)` to `self.events`.
4. A `created_count` property that returns the number of "created" events.
5. A `destroyed_count` property that returns the number of "destroyed" events.
6. A `is_balanced` property that returns `True` if `created_count == destroyed_count`, else `False`.
7. A `summary` method that returns a string formatted as `"created={created_count}, destroyed={destroyed_count}, balanced={is_balanced}"`.

Also export `ContextLifecycleTracker` from `src/click/__init__.py` by adding it to the module-level imports or via the `__getattr__` mechanism so that `from click import ContextLifecycleTracker` works. Do NOT modify any existing classes or functions.
