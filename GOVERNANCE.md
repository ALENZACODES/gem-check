# Governance

gem-check is maintained by John Khan (GitHub: ALENZACODES). It is not part of Quantum Village, and decisions about Uncut Gem hardware and firmware belong to Quantum Village.

Version 1, adopted November 27 2026. Today nobody else has shared a record or joined a decision, so these rules have not been used yet. They say who will hold which decisions once people do. The maintainer can change these rules only through the process below, so the contributor block applies to changes in this file too.

## Who decides what

| Decision | Who decides |
|---|---|
| Whether a builder's record is shared, under which licence, and whether it stays in the next release | That builder, alone |
| Changes to the record format | Contributors (below) and the maintainer; two contributors can block |
| Record format 1.0 (leaving `-draft`) | At least three contributors other than the maintainer must agree in the issue |
| Fit and refusal rules | The maintainer, but a physics objection from the NV physicist reviewer, or from two contributors, holds the change until it is answered in the issue |
| What to work on next | Contributors rank open issues in a pinned priorities issue each quarter; the maintainer works from the top and says in the issue why if he skips one |
| Whether any of this moves into Uncut Gem | Quantum Village maintainers; if they take it, their rules replace these |

A contributor is anyone who has shared at least one record in a release, or who has had a change merged. Uncut Gem maintainers count as contributors from the start.

## How a change is made

1. Anything that changes the record format, the fit's refusal rules, these governance rules, or what the README claims starts as a public issue.
2. The issue stays open for at least 14 days so builders in other time zones can answer.
3. A record format or governance change does not go ahead if two or more contributors object in the issue and the objection is not resolved. The maintainer cannot override that.
4. Otherwise the maintainer decides, writes the decision and the reason in the issue, and records it in `CHANGES.md`.
5. Bug fixes and tests can be merged without the 14 day wait.

## What the maintainer will and will not do

- Will: keep the tests passing, answer issues, publish releases with a list of changes, keep simulated and real data apart, and run `privacy_warnings` on every record before a release.
- Will not: publish a builder's data without their consent, store contact details or locations, or claim a measurement the repository cannot reproduce.

## Data releases

- A shared collection of records is released with a version number and a list of what is in it.
- A builder can ask for their records to be left out of the next release. That is done without questions.
- Earlier releases under an open licence cannot be recalled. Builders are told this before they share.

## If the project stops

If no maintainer is active for six months, the repository is archived with a note saying so. The code and data stay public under their licences, and anyone may fork them. Contributors may name a new maintainer in an issue.
