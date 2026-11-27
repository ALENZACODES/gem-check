# Contributing

Thank you for looking. This is a small project and every report helps.

## Ways to help

- **Share a capture.** Save the serial output of your Uncut Gem, run `python -m gem_check parse`, fill in what you know about your build, and open an issue with the JSON attached. Unknown details stay `UNKNOWN`; please do not guess. Read "Consent and licence" in `RECORD-FORMAT.md` first.
- **Share a control run.** A sweep with the light off, or with the microwave output off, from the same device is the most useful thing you can send. It shows which dips come from the electronics.
- **Check the physics.** If you work on NV sensing, the fit and its refusal rules need review. Open an issue with what is wrong and why.
- **Report a bug or a wrong number.** Include the command, the input file and the output.
- **Propose a change to the record format.** Open an issue first. Format changes follow `GOVERNANCE.md`.

## Code

- Python 3.9 or later, numpy and scipy only in the package. matplotlib and Pillow are used only by `examples/` and `scripts/`.
- Every change comes with a test. `python -m pytest -q` must pass. CI runs it on each push and pull request.
- Simulated data is labelled SIMULATED in file names, records and plots. Real data says where it came from.
- No new result is claimed in the README unless a test or a script in the repository produces it.

## Conduct

Be kind and specific. Disagree with the idea, not the person. The maintainer may close comments that are abusive.

## Licence

Code contributions are under AGPL-3.0, the licence of this repository and of Uncut Gem. Data you share is under the licence you choose in the record.
