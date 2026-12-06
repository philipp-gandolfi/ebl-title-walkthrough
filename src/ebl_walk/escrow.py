"""A title escrow for one electronic bill of lading, as a checked state machine.

Modeled on the publicly documented TradeTrust title escrow: a beneficiary (who holds title)
and a holder (who possesses the document). It is a teaching model in Python, not the
smart-contract code; check behavior against the TradeTrust documentation before relying on it.
"""

from __future__ import annotations

from dataclasses import dataclass, field


class Refused(Exception):
    """The action is not allowed for this caller in this state."""


@dataclass
class TitleEscrow:
    document: str
    issuer: str
    beneficiary: str
    holder: str
    nominee: str | None = None
    surrendered: bool = False
    shredded: bool = False
    log: list[str] = field(default_factory=list)

    def _active(self) -> None:
        if self.shredded:
            raise Refused("the document has been accepted by the issuer and is no longer active")
        if self.surrendered:
            raise Refused("the document is with the issuer; wait for accept or reject")

    def _record(self, text: str) -> None:
        self.log.append(text)

    def transfer_holder(self, caller: str, new_holder: str) -> None:
        self._active()
        if caller != self.holder:
            raise Refused(f"only the holder ({self.holder}) can pass on possession")
        self.holder = new_holder
        self._record(f"{caller} passed possession to {new_holder}")

    def nominate(self, caller: str, nominee: str) -> None:
        self._active()
        if caller != self.beneficiary:
            raise Refused(f"only the beneficiary ({self.beneficiary}) can nominate")
        self.nominee = nominee
        self._record(f"{caller} nominated {nominee} as the next beneficiary")

    def transfer_beneficiary(self, caller: str, new_beneficiary: str) -> None:
        self._active()
        if caller != self.holder:
            raise Refused(f"only the holder ({self.holder}) can endorse a new beneficiary")
        if caller != self.beneficiary and new_beneficiary != self.nominee:
            raise Refused("the new beneficiary must be the one the beneficiary nominated")
        self.beneficiary = new_beneficiary
        self.nominee = None
        self._record(f"{caller} endorsed title to {new_beneficiary}")

    def transfer_owners(self, caller: str, new_beneficiary: str, new_holder: str) -> None:
        self._active()
        if caller != self.beneficiary or caller != self.holder:
            raise Refused("only a party that is both beneficiary and holder can transfer both")
        self.beneficiary, self.holder, self.nominee = new_beneficiary, new_holder, None
        self._record(
            f"{caller} transferred title to {new_beneficiary} and possession to {new_holder}"
        )

    def surrender(self, caller: str) -> None:
        self._active()
        if caller != self.beneficiary or caller != self.holder:
            raise Refused("only a party that is both beneficiary and holder can surrender")
        self.surrendered = True
        self._record(f"{caller} surrendered the document to {self.issuer}")

    def accept(self, caller: str) -> None:
        if caller != self.issuer or not self.surrendered or self.shredded:
            raise Refused("only the issuer can accept, and only a surrendered document")
        self.shredded = True
        self._record(f"{caller} accepted the surrender; the document is closed")

    def reject(self, caller: str) -> None:
        if caller != self.issuer or not self.surrendered or self.shredded:
            raise Refused("only the issuer can reject, and only a surrendered document")
        self.surrendered = False
        self._record(f"{caller} rejected the surrender; title returns to {self.beneficiary}")

    def state(self) -> str:
        status = "closed" if self.shredded else "with issuer" if self.surrendered else "active"
        nominee = f", nominee {self.nominee}" if self.nominee else ""
        return f"beneficiary {self.beneficiary}, holder {self.holder}{nominee}, {status}"
