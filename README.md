# Gem Check

Early prototype. Tools for saving and checking sweeps from [Uncut Gem](https://github.com/QuantumVillage/UncutGem), Quantum Village's open source NV diamond magnetometer.

**Everything this repository fits is SIMULATED.** I do not own an Uncut Gem sensor yet, and no real capture has gone through this code. The only real inputs are Quantum Village's published firmware files.

Not affiliated with or endorsed by Quantum Village.

## Why

The sensor prints one line `LOOP` and then 128 numbers per sweep. The serial output does not say which frequencies were swept. That depends on which table in `firmware/src/sweep_array.h` was compiled in. The published notebook assumes 2614 MHz plus 4 MHz per step. The table the current firmware actually uses (`sweepArr`) starts at 2854 MHz with 0.25 MHz steps. A capture saved without its frequency axis cannot be checked later.

## What is here

| Part | What it does |
|---|---|
| `gem_check/firmware.py` | Decodes the ADF4351 register tables in `sweep_array.h` back into frequencies. It assumes a 25 MHz reference. With that value the first five tables in the file match their code comments, apart from the two entries noted below. |
| `gem_check/serial_log.py` | Parses the serial output described in `uncut-gem.ino`, keeps complete sweeps and counts the ones it drops. |
| `gem_check/record.py` | A draft capture record: the raw sweeps, the frequency axis, units and build details (board revision, diamond, light source, amplifier gain, shielding and so on). Anything not given is stored as `UNKNOWN`, and a checksum guards the raw data. A `simulated` flag is required. |
| `gem_check/fit.py` | Fits one or two Lorentzian dips with a sloped baseline and weights each point by its standard error over the sweeps. It returns `ok`, `limited` or `refused`, always with reasons. |
| `gem_check/simulate.py` | Makes SIMULATED sweeps for testing: one dip pair at D ± sqrt(E² + (γB)²) plus noise. |

### What the fit refuses to do

It refuses or limits the result when:

- there are fewer than 5 sweeps;
- the frequency axis is `UNKNOWN`;
- the deepest dip is less than 5 times the noise of the mean;
- a dip sits at the edge of the sweep;
- the fit hits a parameter bound;
- the two dips are closer than one linewidth.

When it does report a field, it reports the projection along one NV axis class. That number comes from the dip splitting, after removing a zero field splitting you supply. The uncertainty is statistical only. The output lists these assumptions with every result.

## Something the decoder found in the real firmware

In `sweepArr4` (comment: "2614 start, 4MHz steps"), step 99 encodes 3002 MHz where 3010 is expected. Step 104 repeats step 103 at 3026 MHz, where 3030 is expected. `tests/test_gem_check.py` checks this against an excerpt of the published file.

`examples/axis_check.py` shows what this does to SIMULATED sweeps when the upper dip lands near those steps. Using the axis the comment implies moves the field estimate by about 0.02 to 0.04 mT. That is roughly ten times the statistical error the fit reports, so the answer is wrong while looking confident. Using the decoded axis removes most of the error. See `examples/axis_check_output.txt`.

The decoder also reports several later tables with 126 or 127 rows, and two whose decoded axis is not increasing. I have not checked those by hand, so treat their output as unverified.

## Use

```
pip install numpy scipy pytest
python -m pytest -q
python -m gem_check decode path/to/sweep_array.h
python -m gem_check parse serial.log path/to/sweep_array.h capture.json --table sweepArr --field board_revision=V2
python -m gem_check fit capture.json --zero-field-split 6
python -m gem_check simulate SIMULATED.json --b-mt 1.0
```

`examples/SIMULATED_capture_1mT.json` is a simulated capture in the draft record format, and `SIMULATED_capture_1mT.fit.json` is its fit output.

## Not done yet

- Running on a real capture.
- Multiple dip pairs from the four NV orientations.
- Drift and temperature handling.
- Reference checks against a coil or a gaussmeter.
- Physics review by someone who works on NV sensing.

The record format is a draft. It should be settled with Uncut Gem builders in public.

## Licence

AGPL-3.0, the same licence as Uncut Gem. `tests/fixtures/sweep_array_excerpt.h` is an excerpt of Quantum Village's AGPL-3.0 firmware, kept for tests.

John Khan, Toronto, Ontario.
