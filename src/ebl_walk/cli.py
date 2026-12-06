"""Command line: ebl-walk demo."""

from __future__ import annotations

import argparse
from collections.abc import Callable

from ebl_walk import __version__
from ebl_walk.escrow import Refused, TitleEscrow

SHIPPER = "Shipper (Houston, MODEL)"
BANK = "Nominated bank (New York, MODEL)"
BUYER = "Buyer (Rotterdam, MODEL)"
CARRIER = "Carrier (MODEL)"


def story() -> list[tuple[str, Callable[[TitleEscrow], None]]]:
    return [
        (
            "Shipper presents under the letter of credit: title and possession to the bank",
            lambda e: e.transfer_owners(SHIPPER, BANK, BANK),
        ),
        (
            "Buyer tries to pass possession before it has it",
            lambda e: e.transfer_holder(BUYER, BUYER),
        ),
        (
            "Buyer pays; the bank nominates the buyer as next beneficiary",
            lambda e: e.nominate(BANK, BUYER),
        ),
        (
            "The bank, as holder, endorses title to the nominee",
            lambda e: e.transfer_beneficiary(BANK, BUYER),
        ),
        ("The bank passes possession to the buyer", lambda e: e.transfer_holder(BANK, BUYER)),
        (
            "Buyer surrenders the document to the carrier to take delivery",
            lambda e: e.surrender(BUYER),
        ),
        (
            "Bank tries to act on the surrendered document",
            lambda e: e.transfer_holder(BANK, SHIPPER),
        ),
        ("Carrier accepts the surrender and releases the cargo", lambda e: e.accept(CARRIER)),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ebl-walk")
    parser.add_argument("--version", action="version", version=f"ebl-walk {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="walk one MODEL shipment from issue to delivery")
    parser.parse_args(argv)

    escrow = TitleEscrow("eBL MODEL-0001", CARRIER, beneficiary=SHIPPER, holder=SHIPPER)
    print(f"Issued by {CARRIER}: {escrow.state()}")
    for n, (label, action) in enumerate(story(), start=1):
        try:
            action(escrow)
            print(f"{n}. {label}\n   -> {escrow.state()}")
        except Refused as why:
            print(f"{n}. {label}\n   REFUSED: {why}")
    print("MODEL data: parties and shipment are invented.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
