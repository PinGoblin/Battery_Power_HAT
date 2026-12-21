# Contributing

Contributions to the `power_hat` library and to the documentation are welcome: bug reports, corrections, new features and new examples. This page describes how to propose a change, the rules a change must meet, and how changes are reviewed and accepted.

By contributing, you agree that your contribution is licensed under the [MIT licence](LICENSE).

The libraries are tested without hardware. `tests/sim.py` simulates the BQ25798 charger and the STUSB4500 USB-C controller at register level, `battery/tests/bt_sim.py` simulates the pack's INA226 monitor, and the tests drive those simulators.

## Repository layout

| Folder | Contents |
|---|---|
| `power_hat/`, `tests/`, `micropython/` | The PinGoblin 2S Battery Power HAT+ library (`power-hat`) |
| `battery/` | The battery library (`pingoblin-battery`): its own `pyproject.toml`, `pingoblin_battery/`, `tests/`, `micropython/` and stub allowlist |

`battery/` is self-contained: Its code and tests never import `power_hat`, so it can move to its own repository unchanged. The root `pyproject.toml` packages a copy of it with `power_hat` (from `battery/pingoblin_battery`), so one install from a tag gets matching versions of both. After a split, replace that with a normal dependency on `pingoblin-battery`, and point `micropython/package.json` at the new repository.

| Contribution | How |
|---|---|
| Report a bug | Open an issue with the **Bug report** template. |
| Request a feature | Open an issue with the **Feature request** template before writing code. |
| Fix a typo or an error in the documentation | Open a pull request directly. |
| Fix a bug | Open a pull request that refers to the issue. |
| Add a feature or change the interface | Agree the design in the issue first, then open a pull request. |
| Report a hardware problem | Open an issue. The schematic and PCB files are not in this repository; hardware changes are made by PinGoblin. |

### Bug reports

Include:

- The product and board version, printed on the board (for example PinGoblin 2S Battery Power HAT+, Ver 1.4).
- The host: Raspberry Pi model and OS version, or MicroPython board and firmware version.
- The library version: `python3 -c "import power_hat; print(power_hat.__version__)"`.
- The battery pack and cell type.
- The output of `power-hat status` and `journalctl -u power-hat -n 50`.
- The steps that reproduce the problem, the expected result and the actual result.

## Workflow

1. **Fork** the repository and create a branch from `main`. Name it after the change: `fix/…`, `feat/…`, `docs/…` or `tests/…`.
2. **Make one change per pull request.** Put the code, its tests and its documentation in the same pull request.
3. **Run the checks** in [Checks before a pull request](#checks-before-a-pull-request).
4. **Open a pull request** against `main` and complete the checklist in the template.
5. **CI runs** on every pull request. Every job must pass.
6. **Review:** A maintainer reviews the pull request. Answer each comment with a change or a reply. Push further commits to the same branch; do not open a new pull request.
7. **Merge:** A maintainer merges the pull request once CI passes and the review is approved. The documentation site is rebuilt and published from `main` automatically.

## Acceptance criteria

A pull request is merged only when all of these are met.

| Criterion | Check |
|---|---|
| CI passes | Tests on CPython 3.8, 3.10, 3.12 and 3.13; MicroPython scenarios; type stubs; fault code page; packaging; documentation build. |
| Test coverage | 95 % branch coverage or more. Every new or changed behaviour has a test. |
| No warnings | Warnings are errors in the test suite. |
| Interface | Every public change has a docstring, a matching `.pyi` stub and an entry on its API reference page. |
| Documentation | Every page, docstring and test that states a changed figure or behaviour is updated in the same pull request. |
| Style | The code follows [Code rules](#code-rules) and the text follows [Documentation style](#documentation-style). |
| Scope | One change per pull request, with a clear title and description. |

## Code rules

### Portability

The same modules run on CPython 3.7 or later and on MicroPython 1.20 or later.

- No third-party packages.
- Modules that MicroPython installs import only `sys`, `time`, `json` and `micropython` from outside the package. `cli.py` and `pimon.py` are Raspberry Pi only.
- No walrus operator, no `match` statements and no type annotations in `.py` files. Annotations go in the matching `.pyi` stub.
- Every module has a `.pyi` stub, and every public name in `__init__.py` is exported in `__init__.pyi`.

### Docstrings

- Google style: A one-line summary, then `Args`, `Returns`, `Raises` and a short `Example` where relevant.
- Every `Example` block runs in the test suite against the register simulator.
- Refer to other objects with cross-references, for example `` [`poll()`][power_hat.board.Power.poll] ``.

### Errors

- Never pass an error silently. Raise a specific exception from `power_hat.bus` (`PowerError` or a subclass) or a standard exception such as `ValueError`.
- The message states the cause and the action to take. Example: `"BQ25798 charger not answering at 0x6B: check that the PinGoblin 2S Battery Power HAT+ is seated on the header and I2C is enabled"`.
- Raise an error once per event. When the cause clears, the next call works without a reset call.
- Refuse invalid configuration in code, with a message that gives the valid values.

### Faults

- Add a new fault to the catalogue in `power_hat/faults.py`, with its severity, source, meaning and action.
- Regenerate the fault code page with `python3 tools/gen_faults_md.py`. The tests fail if `docs/api/faults.md` is out of date.
- Add a test that raises the fault and a test that clears it.

### Examples

- Every script in `examples/` handles the library's exceptions and prints their message.
- Every script runs without hardware with `--mock`. `tests/test_examples.py` runs each one.

## Documentation style

The documentation in `docs/` is the source of truth for the user manuals and the API guide. Edit it in this repository; CI builds and publishes the site.

### Readers

- Write for customers who scan the page. Put the key fact in the heading, the table or the first line of a section.
- Write only what the reader needs to do or know. Leave out anything they already know.
- Customer pages contain no design notes, development status, test methods or build details. Those belong in this file or in the code.

### Language

- Professional manual tone: Plain, direct sentences. No contractions, rhetorical questions, filler ("note that", "simply", "in order to", "please") or marketing language.
- Australian English spelling: colour, behaviour, metre.
- Capitalise the first word after a colon: "Connect power: A battery to J3".
- A space between a number and its unit (5.1 V, 3 A, 25 °C), and an en dash for ranges (6.0–8.4 V).
- Give definitive figures and state their scope: "5 A continuous, 10 A peak (200 ms)".
- Use each product's full name every time:

    | Product | Name |
    |---|---|
    | HAT | PinGoblin 2S Battery Power HAT+ |
    | Battery packs | PinGoblin Battery Pack DUAL, PinGoblin Battery Pack QUAD |
    | Series adapter | PinGoblin 2S to 6S Battery Pack Series Adapter |

    Never use internal or development names. Do not name retailers or suppliers.

### Structure

- Headings and table headers are short nouns: "Description", not "What it does".
- Use ✓ and ✗ in tables, never "Yes" and "No".
- Mark every connection **(Required)** or **(Optional)**, and give the minimum connections as a short list.
- Troubleshooting pages are tables with the columns Symptom | Likely cause | Fix. Each fix is an action the customer can take.
- An action that can damage the product or the host gets a danger box on the page and a bold line on the safety page.
- State plainly what is not user-serviceable and what the customer does instead.
- Diagram and image labels use the same names and figures as the page.

### Building the site

CI builds the site with `mkdocs build --strict` on every pull request and publishes it from `main`. To preview a change locally:

```sh
pip install -r requirements-docs.txt
mkdocs serve
```

## Checks before a pull request

```sh
python -m unittest discover -s tests
python -m unittest discover -s battery/tests
```

### Commit messages

- A summary line of 72 characters or fewer, in the imperative: "Add charge timer fault", not "Added charge timer fault".
- A prefix for the area where it helps: "Docs:", "Pack renders:", "CLI:".
- A body that explains what changed and why, when the summary alone does not.

## Testing

```sh
micropython tests/scenarios.py
(cd battery && micropython tests/bt_scenarios.py)
```

| Runner | Command | Notes |
|---|---|---|
| pytest | `python -m pytest` | Recommended. Needs `requirements-test.txt` |
| Standard library | `python -m unittest discover -s tests` | No packages needed. Property tests use a seeded random sampler instead of Hypothesis |
| MicroPython | `micropython tests/scenarios.py` | End-to-end scenarios |

For an HTML coverage report: `python -m coverage html`, then open `htmlcov/index.html`.

| File | Covers |
|---|---|
| `test_compat.py` | The CPython/MicroPython layer: signed values, clamping, clocks, and the MicroPython code paths. |
| `test_bus.py` | `I2CDevice` register and bit-field helpers, error wrapping, `LinuxI2C` (with `/dev/i2c-N` mocked) and `open_bus`. |
| `test_faults.py` | Every catalogue entry is well formed, has advice when needed, and is raised by `board.py`; `Fault` formatting; the fault codes page is up to date. |
| `test_battery.py` | The OCV table, coulomb counting, rest correction, capacity learning, resistance tracking and the state file round trip. |
| `test_bq25798.py` | Every charger setting: round trip, step rounding and clamping; every on/off setting changes exactly one bit; status, fault and flag decoding; ADC decoding; ship-FET control. |
| `test_stusb4500.py` | PDO and contract decoding, status and events, sink PDO editing, NVM read, write, time-out and encoding. |
| `test_board.py` | The `Power` class: missing and returning chips, configuration and repair after a charger reset, power-off decisions, USB-C PD, **every fault rule** (raised after its debounce time and cleared again), callbacks, the state file, I²C errors in the middle of a poll, and the report. |
| `test_pimon.py` | Raspberry Pi 5 monitoring with `vcgencmd` mocked: throttle bits, `EXT5V_V`, non-Pi systems and time-outs. |
| `test_cli.py` | Every `power-hat` command and its environment variables. |
| `test_packaging.py` | One version everywhere; the MicroPython file list; a matching `.pyi` stub and an API page for every module; no CPython-only imports or syntax in the modules MicroPython installs. |
| `test_properties.py` | Invariants for any input (Hypothesis): register fields, setting ranges, NVM encoding, the battery model's bounds, and a fuzz test that `poll()` never raises whatever the chips report. |
| `test_scenarios.py` | Runs each end-to-end scenario in `scenarios.py` as its own test. |
| `test_examples.py` | Every `Example:` in the docstrings runs on the simulator, and every script in `examples/` runs with `--mock`. |

### MicroPython RAM figures

The free-RAM figures on the [MicroPython notes](https://pingoblin.github.io/Battery_Power_HAT/api/guide/micropython/) page are measured by the `micropython` CI job on the unix port of MicroPython 1.25 (`tools/mp_mem.py`, `tools/mp_heap.sh`): Import the library, create a `Power` on the register simulator and poll it twice. The 32-bit build stands in for RP2040, RP2350 and ESP32 boards. The job summary of every pull request shows the latest figures; update the page if they change.

### Examples

Every example in `examples/` runs without hardware with `--mock`, using the register simulator in `tests/sim.py`. `tests/test_examples.py` runs each one that way.

## Releases

Set the new version in `pyproject.toml`, `power_hat/__init__.py` and `micropython/package.json`, check them with `python3 tools/check_packaging.py v2.1.0`, then push a tag such as `v2.1.0`. GitHub builds the `.mpy` files and publishes a release with `power_hat-mpy-2.1.0.zip` (both packages) and `pingoblin_battery-mpy-<version>.zip` attached.

The battery library has its own version, in `battery/pyproject.toml`, `battery/pingoblin_battery/__init__.py` and `battery/micropython/package.json`; `tools/check_packaging.py` checks that those three agree. Raise it whenever `battery/` changes.

## Fault codes page

1. Set the new version in `pyproject.toml`, `power_hat/__init__.py` and `micropython/package.json`.
2. Check them: `python3 tools/check_packaging.py v2.1.0`.
3. Push a tag such as `v2.1.0`. CI builds the `.mpy` files and publishes a release with `power_hat-mpy-2.1.0.zip` attached.
