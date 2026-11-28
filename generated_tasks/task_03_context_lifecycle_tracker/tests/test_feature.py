import click
from click import ContextLifecycleTracker


def test_tracker_init():
    tracker = ContextLifecycleTracker()
    assert tracker.events == []
    assert tracker.created_count == 0
    assert tracker.destroyed_count == 0
    assert tracker.is_balanced is True


def test_tracker_record_created():
    tracker = ContextLifecycleTracker()

    @click.command()
    def mycmd():
        pass

    with mycmd.make_context("mycmd", []):
        pass

    # Manually create a context to test
    ctx = mycmd.make_context("mycmd", [])
    tracker.record_created(ctx)
    assert tracker.created_count == 1
    assert tracker.events[0] == ("created", "mycmd")


def test_tracker_record_destroyed():
    tracker = ContextLifecycleTracker()

    @click.command()
    def mycmd():
        pass

    ctx = mycmd.make_context("mycmd", [])
    tracker.record_created(ctx)
    tracker.record_destroyed(ctx)
    assert tracker.destroyed_count == 1
    assert tracker.events[1] == ("destroyed", "mycmd")
    assert tracker.is_balanced is True


def test_tracker_unbalanced():
    tracker = ContextLifecycleTracker()

    @click.command()
    def mycmd():
        pass

    ctx = mycmd.make_context("mycmd", [])
    tracker.record_created(ctx)
    assert tracker.is_balanced is False
    assert tracker.created_count == 1
    assert tracker.destroyed_count == 0


def test_tracker_summary():
    tracker = ContextLifecycleTracker()
    assert tracker.summary() == "created=0, destroyed=0, balanced=True"

    @click.command()
    def mycmd():
        pass

    ctx = mycmd.make_context("mycmd", [])
    tracker.record_created(ctx)
    tracker.record_destroyed(ctx)
    assert tracker.summary() == "created=1, destroyed=1, balanced=True"


def test_tracker_multiple_events():
    tracker = ContextLifecycleTracker()

    @click.command()
    def cmd1():
        pass

    @click.command()
    def cmd2():
        pass

    ctx1 = cmd1.make_context("cmd1", [])
    ctx2 = cmd2.make_context("cmd2", [])
    tracker.record_created(ctx1)
    tracker.record_created(ctx2)
    tracker.record_destroyed(ctx1)
    assert tracker.created_count == 2
    assert tracker.destroyed_count == 1
    assert tracker.is_balanced is False
    tracker.record_destroyed(ctx2)
    assert tracker.is_balanced is True
    assert len(tracker.events) == 4
