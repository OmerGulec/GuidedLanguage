from pathlib import Path

import pytest

from langs.ja.homographs import read_homographs


def test_a_condition_must_name_a_place_and_words(tmp_path: Path) -> None:
    rules = tmp_path / "homographs.tsv"
    for written in ("beside: 腹", "subject", "subject: "):
        rules.write_text(f"空く\tあく\tすく\t{written}\n", encoding="utf-8")
        with pytest.raises(ValueError, match="no such condition"):
            read_homographs(rules)
