# Capture record format, version 0.4-draft

This is a proposal. It is meant to be argued over in public issues by people who build and use Uncut Gem sensors, and it will change. `gem_check/record.py` writes and reads it.

## Goal

Anyone should be able to take a saved capture, months later and on another machine, and redo the analysis. That needs the raw readings, the frequency of every step, and enough about the build to know what was measured. Nothing is guessed: a detail that was not given is stored as the string `UNKNOWN`.

## Fields

| Field | Required | Meaning |
|---|---|---|
| `schema_version` | yes | `"0.4-draft"` for this version. Readers also accept `"0.3-draft"` (no `diamond_form`) and `"0.2-draft"` (no `microwave_setting`). |
| `simulated` | yes | `true` for made up data. Simulated and real data are never mixed in one record. |
| `sweeps` | yes | List of sweeps. Each sweep is the list of readings as printed by the firmware (128 integers in mV for current firmware). Never edited. |
| `sweeps_sha256` | yes | SHA-256 of `sweeps` written as compact JSON. A record whose sweeps do not match is rejected on load. |
| `n_sweeps` | yes | Number of sweeps. |
| `frequency_mhz` | yes | One frequency per step, or `UNKNOWN`. The fit refuses to run when it is `UNKNOWN`. |
| `units` | yes | Units of the readings and of the frequency axis. |
| `build` | yes | The build details below. Every key is present; unknown ones are `UNKNOWN`. |
| `source` | yes | Where the data came from: a capture by the builder, or a published file with repository, path, commit, date and caveats. `UNKNOWN` if not given. |
| `notes` | no | Free text. |

### Build details

| Key | Example | Why it matters |
|---|---|---|
| `board_revision` | `V2` | Board changes move gains and noise. |
| `firmware_commit` | git SHA | Ties the record to the exact code. |
| `sweep_table` | `sweepArr` | Which table in `sweep_array.h` was compiled in. This sets the frequency axis. |
| `diamond_source` | supplier and part | Diamonds differ in NV density and strain. |
| `diamond_form` | `single_crystal`, `microdiamond_powder`, `nanodiamond` | A field projection along one NV axis is only defined for a single crystal. For any other form, or `UNKNOWN`, the fit reports the splitting only. |
| `light_source` | LED part, current | Light level changes contrast and linewidth. Keep it fixed across a session and its control runs. |
| `microwave_setting` | ADF4351 output power register, amplifier, antenna loop | Microwave power broadens the dips and changes contrast, so the no magnet splitting only carries over to runs at the same light and microwave settings. |
| `photodiode` | part | |
| `amplifier_gain` | resistor values | Changed in some builds (see Uncut Gem PR #11). |
| `shielding` | `none`, `foil box` | |
| `magnet_setup` | `none`, magnet and distance, coil and current | |
| `condition` | `light_off_baseline`, `microwave_off`, `no_magnet`, `coil_current_mA=20` | Control runs are how electronic artefacts are told apart from resonances. |
| `temperature_c` | `21.5` | Resonances move with temperature. |
| `builder` | handle or name the builder chose | Credit. A handle is fine. |
| `licence` | `CC-BY-4.0` | What others may do with the data. |

### What a record must not hold

No street address, location, serial port names that reveal a user name, or other personal details. A builder who wants credit gives a handle. Location is left out on purpose. `builder` is optional. Before sharing, `gem_check.record.privacy_warnings` flags notes or build fields that look like an email address, phone number, coordinates, a home folder or a link; the builder decides what to change.

## Consent and licence

A builder shares a record by choice and picks its licence. The suggested licence for shared data is CC BY 4.0. Data copied from another project keeps that project's licence and says so in `licence` and `source` (the records in `data/real/` are AGPL-3.0 because they come from Uncut Gem's repository).

Open licences cannot be withdrawn. A builder can ask for a record to be left out of future releases of a shared collection, and that will be done, but copies already downloaded under an open licence stay usable by whoever has them. Builders are told this before they share.

## Versioning

- The version is `MAJOR.MINOR` with `-draft` until builders agree on a first stable version.
- A change that only adds an optional field raises MINOR.
- A change that renames, removes or changes the meaning of a field raises MAJOR, and gem-check keeps a reader for the older version.
- Every change is proposed in a public issue and noted in `CHANGES.md` with the reason.

## Changes

- 0.4-draft: added `diamond_form`, because low cost builds often use randomly oriented microdiamonds, where there is no single NV axis. Optional field, so MINOR.
- 0.3-draft: added `microwave_setting`, because linewidth, contrast and the no magnet splitting depend on light and microwave power (Dréau et al. 2011). Optional field, so MINOR.
- 0.2-draft: added `source`, so published data can carry its repository, commit and caveats. Added `microwave_off` to the suggested conditions after the light off comparison in `examples/real_capture_report.txt`.
- 0.1-draft: first version.

## Open questions for builders

- Should a record hold one sweep table only, or a list of segments?
- Is 128 integers per sweep fixed, or should the record allow other lengths?
- Should light off and microwave off controls be separate records linked by an id, or part of one record?
