import pytest
from hypothesis import given
from hypothesis import strategies as st

from ebl_walk.cli import main
from ebl_walk.escrow import Refused, TitleEscrow


def fresh() -> TitleEscrow:
    return TitleEscrow("D", "C", beneficiary="S", holder="S")


def test_only_holder_passes_possession() -> None:
    e = fresh()
    with pytest.raises(Refused):
        e.transfer_holder("X", "X")
    e.transfer_holder("S", "B")
    assert e.holder == "B" and e.beneficiary == "S"


def test_endorsement_needs_nomination_when_holder_is_not_beneficiary() -> None:
    e = fresh()
    e.transfer_holder("S", "B")
    with pytest.raises(Refused):
        e.transfer_beneficiary("B", "Y")
    e.nominate("S", "Y")
    e.transfer_beneficiary("B", "Y")
    assert e.beneficiary == "Y" and e.nominee is None


def test_transfer_owners_needs_both_roles() -> None:
    e = fresh()
    e.transfer_holder("S", "B")
    with pytest.raises(Refused):
        e.transfer_owners("S", "Z", "Z")


def test_surrender_freezes_until_issuer_decides() -> None:
    e = fresh()
    e.surrender("S")
    with pytest.raises(Refused):
        e.transfer_holder("S", "B")
    with pytest.raises(Refused):
        e.accept("S")
    e.reject("C")
    e.transfer_holder("S", "B")
    assert e.holder == "B"


def test_accepted_document_is_closed() -> None:
    e = fresh()
    e.surrender("S")
    e.accept("C")
    with pytest.raises(Refused):
        e.nominate("S", "Y")
    with pytest.raises(Refused):
        e.reject("C")


@given(st.lists(st.sampled_from(["S", "B", "Y", "C"]), max_size=12))
def test_holder_and_beneficiary_always_named(callers: list[str]) -> None:
    e = fresh()
    for i, c in enumerate(callers):
        try:
            if i % 3 == 0:
                e.transfer_holder(c, "B")
            elif i % 3 == 1:
                e.nominate(c, "Y")
            else:
                e.transfer_beneficiary(c, "Y")
        except Refused:
            pass
        assert e.holder and e.beneficiary


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert out.count("REFUSED") == 2 and "closed" in out
