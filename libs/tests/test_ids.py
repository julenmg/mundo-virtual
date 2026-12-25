import re
from uuid import UUID

import pytest

from common.ids import derive_id, derive_traceparent


def test_ids_are_stable_across_versions() -> None:
    # Recorded games depend on these exact values: changing them breaks every recording.
    assert derive_id(1, "transfer", "key-1") == UUID("4868f30f-7c8a-8005-9b74-e714d67b3ff2")
    assert (
        derive_traceparent(1, "action", 7)
        == "00-154ed672305a1d24cc44c285e38620aa-ce402be5c77c50ca-01"
    )


def test_seed_and_every_part_change_the_id() -> None:
    ids = {
        derive_id(1, "transfer", "a"),
        derive_id(2, "transfer", "a"),
        derive_id(1, "account", "a"),
        derive_id(1, "transfer", "b"),
        derive_id(1, "transfer"),
    }
    assert len(ids) == 5


def test_parts_are_not_ambiguous() -> None:
    assert derive_id(1, "ab", "c") != derive_id(1, "a", "bc")
    assert derive_id(1, 1) != derive_id(1, "1")


def test_an_id_needs_something_to_name() -> None:
    with pytest.raises(ValueError, match="part"):
        derive_id(1)


def test_traceparent_follows_the_w3c_format() -> None:
    assert re.fullmatch(r"00-[0-9a-f]{32}-[0-9a-f]{16}-01", derive_traceparent(1, "action", 1))
