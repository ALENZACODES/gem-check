# Governance

gem-check is maintained by John Khan (GitHub: ALENZACODES). It is not part of Quantum Village, and decisions about Uncut Gem hardware and firmware belong to Quantum Village.

## How decisions are made

1. Anything that changes the record format, the fit's refusal rules, or what the README claims starts as a public issue.
2. The issue stays open for at least 14 days so builders in other time zones can answer.
3. The maintainer decides, writes the decision and the reason in the issue, and records it in `CHANGES.md`.
4. If an NV physicist reviewer has raised an objection about physics, the change waits until the objection is answered in the issue.
5. Bug fixes and tests can be merged without the 14 day wait.

## What the maintainer will and will not do

- Will: keep the tests passing, answer issues, publish releases with a list of changes, and keep simulated and real data apart.
- Will not: publish a builder's data without their consent, store personal details, or claim a measurement the repository cannot reproduce.

## Data releases

- A shared collection of records is released with a version number and a list of what is in it.
- A builder can ask for their records to be left out of the next release. That is done without questions.
- Earlier releases under an open licence cannot be recalled. Builders are told this before they share.

## If the project stops

If no maintainer is active for six months, the repository is archived with a note saying so. The code and data stay public under their licences, and anyone may fork them.
