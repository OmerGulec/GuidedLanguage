from contextlib import closing
from pathlib import Path

from core.events import Event, Payload, Retracted, Skipped
from pipeline.reads_wrong import listing
from store.accounts import create_account
from store.database import open_database
from store.events import append, reads_wrong
from store.texts import open_texts
from tests.history import at
from tests.packs import FIXTURE


def test_a_text_counts_once_for_each_learner_who_said_it_reads_wrong_and_did_not_undo_it(
    tmp_path: Path,
) -> None:
    db = open_database(tmp_path / "users.sqlite")
    owner = create_account(db, "owner@example.com", "pw", at(1, 9))
    other = create_account(db, "other@example.com", "pw", at(1, 9))
    assert owner is not None and other is not None

    def tell(account: int, *payloads: Payload) -> None:
        events = [Event(f"e{n}", at(1, 9 + n), "ours", p) for n, p in enumerate(payloads)]
        append(db, account, events, at(2, 9))

    tell(
        owner,
        Skipped("t1", "reads-wrong"),
        Skipped("t2", "reads-wrong"),
        Retracted("e1"),
        Skipped("t3", "another"),
        # From a second device, before it learned of the first.
        Skipped("t1", "reads-wrong"),
    )
    tell(other, Skipped("t1", "reads-wrong"), Skipped("t2", "reads-wrong"))

    assert reads_wrong(db) == {"t1": 2, "t2": 1}


def test_the_list_puts_the_most_flagged_first_with_where_each_source_has_it() -> None:
    with closing(open_texts(FIXTURE)) as texts:
        lines = listing({"mpc-A04104": 1, "rpc-10223": 2, "rpc-gone": 1}, texts)

    assert [line.split("\t")[:2] for line in lines] == [
        ["2", "rpc-10223"],
        ["1", "mpc-A04104"],
        ["1", "rpc-gone"],
    ]
    assert lines[0].endswith("/10223.json")
    assert lines[2].endswith("not in this pack")
