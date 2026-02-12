\# Currency Exchange Tests



This repository contains a refactored version of a legacy CLI currency exchange application and a comprehensive pytest test suite created for a university assignment about \*\*test generation and documentation\*\*.



\## Assignment context



> Select a piece of code (≥ 50 lines, ≥ 4 functions).  

> Generate comprehensive unit test code and documentation compliant with standards (e.g. Python PEP 8 and PEP 287).  

> Make sure the tests cover edge cases most AI tools usually miss (non‑ASCII characters such as Chinese/Arabic, very long string inputs, ±infinity for floats, etc.).



\- \*\*Original code:\*\* `ohjelma.py` (legacy version, not included here)  

\- \*\*Refactored code:\*\* `ohjelma.py` (current version)  

\- \*\*Tests:\*\* `test\_ohjelma.py`  

\- \*\*Sample data:\*\* `test1.csv`



\## What the program does



The application is a CLI \*\*USD currency exchange rate converter\*\*:



\- Loads semicolon‑separated CSV data (dates, USD→EUR, USD→AUD, USD→GBP).

\- Lets the user choose the rate mode: \*\*average\*\*, \*\*highest\*\*, or \*\*lowest\*\*.

\- Converts a user‑provided USD amount to \*\*EUR\*\*, \*\*AUD\*\*, or \*\*GBP\*\* based on the selected mode.



\### Main functions (refactored)



\- `load\_exchange\_data(filename)`:  

&nbsp; Loads exchange rate data from a semicolon‑delimited CSV file into lists of dates and rates.



\- `set\_rate\_average()`, `set\_rate\_highest()`, `set\_rate\_lowest()`:  

&nbsp; Return a simple mode indicator used by the conversion logic.



\- `calculate\_conversion(amount, rates, mode)`:  

&nbsp; Pure function that computes the converted amount based on the selected mode (average / highest / lowest).



\- `convert\_usd(currency\_rates, rate\_mode, currency\_label)`:  

&nbsp; Thin I/O wrapper that prompts for a USD amount, calls `calculate\_conversion()`, and prints the result.



\- `main()`:  

&nbsp; Menu loop (load data, select mode, convert USD to EUR/AUD/GBP, quit).



All functions and the module have \*\*PEP 287‑style docstrings\*\*, and the code follows \*\*PEP 8\*\* naming and style conventions.



\## Tools used



\- \*\*Claude Code (Windows desktop app, Claude Pro)\*\* as an agentic coding tool:

&nbsp; - Analysed the original `ohjelma.py`.

&nbsp; - Proposed a refactoring plan (PEP 8, docstrings, better testability).

&nbsp; - Refactored the code and generated an initial pytest test suite.

&nbsp; - Ran `pytest` and iteratively fixed failing tests and edge cases.



The prompts followed a workflow like:



1\. Analyse `ohjelma.py`, list functions and issues.

2\. Propose a step‑by‑step refactoring and testing plan.

3\. Refactor to PEP 8 + PEP 287, keep behaviour unchanged.

4\. Generate `test\_ohjelma.py` with explicit edge cases (Unicode, long strings, infinities, etc.).

5\. Run tests, inspect failures, and adjust tests to reflect real Windows/encoding behaviour.



\## Tests and edge cases



The test suite in `test\_ohjelma.py` contains \*\*99 tests\*\* covering:



\- \*\*Normal behaviour\*\*

&nbsp; - Data loading from CSV (valid file, single row, multiple rows).

&nbsp; - Rate mode setters (AVERAGE / HIGHEST / LOWEST).

&nbsp; - Conversion for average/highest/lowest with known inputs.

&nbsp; - Main menu flow: load → set mode → convert → quit.



\- \*\*Edge cases for numeric logic\*\*

&nbsp; - Empty rate lists (average → division by zero scenarios).

&nbsp; - Single‑element and all‑identical rate lists.

&nbsp; - Negative rates and negative USD amounts.

&nbsp; - Very large USD amounts.

&nbsp; - Floating‑point precision checks.



\- \*\*Special float values\*\*

&nbsp; - `float("inf")`, `float("-inf")`, `float("nan")` in:

&nbsp;   - rate lists

&nbsp;   - USD amounts

&nbsp; - Mixed combinations of `inf`, `-inf`, and `nan`.



\- \*\*File and encoding edge cases\*\*

&nbsp; - Missing file.

&nbsp; - Empty file and file with only a header.

&nbsp; - Non‑numeric values in rate columns.

&nbsp; - Too few columns in a row.

&nbsp; - Whitespace and blank fields.

&nbsp; - Non‑ASCII characters in file names and contents:

&nbsp;   - Chinese characters

&nbsp;   - Arabic characters

&nbsp;   - Emoji



&nbsp; On Windows, `open(filename, "r")` without an explicit encoding uses the system default (cp1252), so:

&nbsp; - Chinese/Arabic characters are read as mojibake but do not crash.

&nbsp; - Emoji may cause `UnicodeDecodeError`, which is caught and results in empty lists.  

&nbsp; The tests document this \*\*encoding limitation\*\* instead of pretending the program handles Unicode correctly.



\- \*\*Menu and input robustness\*\*

&nbsp; - Invalid menu choices (out‑of‑range numbers, non‑numeric input).

&nbsp; - Conversion before data load.

&nbsp; - Missing file when loading data.

&nbsp; - Very long string inputs for filenames and USD amounts.

&nbsp; - Unicode digits (e.g. Arabic numeral `١`) and their effect on control flow.



The tests use \*\*pytest\*\*, `monkeypatch`, and `capsys` to simulate user input and capture output.



\## How to run



Requirements:



\- Python 3.10+  

\- `pytest`



Install pytest (if needed):



```bash

pip install pytest



Tests were executed with python -m pytest -q on Windows 11 (Python 3.10.11); all 99 tests passed.



