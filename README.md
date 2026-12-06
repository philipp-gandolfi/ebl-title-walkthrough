# ebl-title-walkthrough

[![tests](https://github.com/philipp-gandolfi/ebl-title-walkthrough/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/ebl-title-walkthrough/actions/workflows/tests.yml)

**With a paper bill of lading, title moves when the paper moves. With an electronic one, two roles move separately: who holds title and who possesses the document. ebl-title-walkthrough models those rules as a checked state machine and walks one US export from issue to delivery, including the actions the rules refuse.**

Independent open-source project. Not affiliated with or endorsed by TradeTrust, IMDA or any carrier or bank. The model follows the publicly documented TradeTrust title escrow; it is not the contract code. Not legal advice.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/ebl-title-walkthrough?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `ebl-walk demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/ebl-title-walkthrough
cd ebl-title-walkthrough
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
ebl-walk demo
```

## What you will see

```text
Issued by Carrier (MODEL): beneficiary Shipper (Houston, MODEL), holder Shipper (Houston, MODEL), active
1. Shipper presents under the letter of credit: title and possession to the bank
   -> beneficiary Nominated bank (New York, MODEL), holder Nominated bank (New York, MODEL), active
2. Buyer tries to pass possession before it has it
   REFUSED: only the holder (Nominated bank (New York, MODEL)) can pass on possession
3. Buyer pays; the bank nominates the buyer as next beneficiary
   -> beneficiary Nominated bank (New York, MODEL), holder Nominated bank (New York, MODEL), nominee Buyer (Rotterdam, MODEL), active
4. The bank, as holder, endorses title to the nominee
   -> beneficiary Buyer (Rotterdam, MODEL), holder Nominated bank (New York, MODEL), active
5. The bank passes possession to the buyer
   -> beneficiary Buyer (Rotterdam, MODEL), holder Buyer (Rotterdam, MODEL), active
6. Buyer surrenders the document to the carrier to take delivery
   -> beneficiary Buyer (Rotterdam, MODEL), holder Buyer (Rotterdam, MODEL), with issuer
7. Bank tries to act on the surrendered document
   REFUSED: the document is with the issuer; wait for accept or reject
8. Carrier accepts the surrender and releases the cargo
   -> beneficiary Buyer (Rotterdam, MODEL), holder Buyer (Rotterdam, MODEL), closed
MODEL data: parties and shipment are invented.
```

## The problem

Exporters, forwarders and banks know the paper routine: endorse, hand over, surrender. With an electronic bill of lading, the same steps become actions with rules about who may do what. Getting one wrong delays the cargo or the payment, and the people who run the shipment rarely see the rules written down.

## What it does

`TitleEscrow` keeps two roles, **beneficiary** (holds title) and **holder** (possesses the document), and allows only these actions:

- the holder passes possession (`transfer_holder`)
- the beneficiary nominates the next beneficiary (`nominate`); the holder endorses title to that nominee (`transfer_beneficiary`)
- a party that is both beneficiary and holder transfers both at once (`transfer_owners`) or surrenders the document to the issuer (`surrender`)
- the issuer accepts the surrender, which closes the document, or rejects it, which restores it (`accept`, `reject`)

Every other attempt raises `Refused` with the reason. `ebl-walk demo` runs one invented shipment from Houston to Rotterdam under a letter of credit, including two refused attempts, and prints the state after each step. The tests check the rules, including a property test over random sequences of actions.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

A teaching model: no signatures, no blockchain, no registry, and no legal analysis of whether an electronic record counts as a bill of lading in a given jurisdiction. Check the action names and rules against the current TradeTrust documentation; versions of the contracts differ.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/ebl-title-walkthrough`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
