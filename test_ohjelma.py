"""Comprehensive pytest test suite for ohjelma.py.

Covers:
- ``calculate_conversion`` (pure logic): average, highest, lowest modes
  with normal, edge-case, and adversarial inputs.
- ``load_exchange_data``: valid files, malformed files, empty files,
  missing files, non-ASCII filenames/content.
- ``set_rate_average``, ``set_rate_highest``, ``set_rate_lowest``:
  return-value and stdout verification.
- ``convert_usd``: I/O wrapper with mocked input/output.
- ``main``: integration-level menu loop tests.
- Edge cases: float("inf"), float("-inf"), float("nan"), empty rate
  lists, single-element lists, very large numbers, negative amounts,
  non-ASCII characters (Chinese, Arabic, emoji), very long strings.
"""

import math
import os
import textwrap

import pytest

from ohjelma import (
    calculate_conversion,
    convert_usd,
    load_exchange_data,
    main,
    set_rate_average,
    set_rate_highest,
    set_rate_lowest,
)


# ---------------------------------------------------------------------------
# calculate_conversion — AVERAGE mode
# ---------------------------------------------------------------------------

class TestCalculateConversionAverage:
    """Tests for ``calculate_conversion`` with ``"AVERAGE"`` mode."""

    def test_basic_average(self):
        """Average of [1.0, 2.0, 3.0] is 2.0; 10 * 2.0 = 20.0."""
        assert calculate_conversion(10, [1.0, 2.0, 3.0], "AVERAGE") == 20.0

    def test_single_rate(self):
        """Single-element list: average equals the element itself."""
        assert calculate_conversion(5, [1.5], "AVERAGE") == 7.5

    def test_identical_rates(self):
        """All rates identical: average == max == min."""
        rates = [2.0, 2.0, 2.0, 2.0]
        result = calculate_conversion(10, rates, "AVERAGE")
        assert result == 20.0

    def test_zero_amount(self):
        """Converting 0 USD always yields 0."""
        assert calculate_conversion(0, [1.5, 2.5], "AVERAGE") == 0.0

    def test_negative_amount(self):
        """Negative USD amount (garbage-in) still computes."""
        result = calculate_conversion(-10, [2.0, 4.0], "AVERAGE")
        assert result == -30.0

    def test_rounding(self):
        """Result is rounded to exactly 2 decimal places."""
        # 1/3 ≈ 0.333...; 1.0 * 0.333... = 0.33 after rounding
        result = calculate_conversion(1.0, [1.0 / 3.0], "AVERAGE")
        assert result == 0.33

    def test_large_rate_list(self):
        """10 000 identical rates should still compute correctly."""
        rates = [1.25] * 10_000
        assert calculate_conversion(8, rates, "AVERAGE") == 10.0

    def test_very_large_amount(self):
        """Very large USD amount does not crash."""
        result = calculate_conversion(1e18, [2.0], "AVERAGE")
        assert result == 2e18

    def test_very_small_amount(self):
        """Very small positive amount."""
        result = calculate_conversion(1e-10, [2.0], "AVERAGE")
        assert result == 0.0  # rounds to 0.00

    def test_empty_rates_raises(self):
        """Empty rate list causes ZeroDivisionError (division by len=0)."""
        with pytest.raises(ZeroDivisionError):
            calculate_conversion(10, [], "AVERAGE")


# ---------------------------------------------------------------------------
# calculate_conversion — HIGHEST mode
# ---------------------------------------------------------------------------

class TestCalculateConversionHighest:
    """Tests for ``calculate_conversion`` with ``"HIGHEST"`` mode."""

    def test_basic_highest(self):
        assert calculate_conversion(10, [1.0, 3.0, 2.0], "HIGHEST") == 30.0

    def test_single_rate(self):
        assert calculate_conversion(5, [1.5], "HIGHEST") == 7.5

    def test_identical_rates(self):
        assert calculate_conversion(10, [2.0, 2.0], "HIGHEST") == 20.0

    def test_negative_rates(self):
        """Highest of negative rates: max([-3, -1, -2]) = -1."""
        assert calculate_conversion(10, [-3.0, -1.0, -2.0], "HIGHEST") == -10.0

    def test_empty_rates_raises(self):
        with pytest.raises(ValueError):
            calculate_conversion(10, [], "HIGHEST")


# ---------------------------------------------------------------------------
# calculate_conversion — LOWEST mode
# ---------------------------------------------------------------------------

class TestCalculateConversionLowest:
    """Tests for ``calculate_conversion`` with ``"LOWEST"`` mode."""

    def test_basic_lowest(self):
        assert calculate_conversion(10, [1.0, 3.0, 2.0], "LOWEST") == 10.0

    def test_single_rate(self):
        assert calculate_conversion(5, [1.5], "LOWEST") == 7.5

    def test_negative_rates(self):
        assert calculate_conversion(10, [-3.0, -1.0, -2.0], "LOWEST") == -30.0

    def test_empty_rates_raises(self):
        with pytest.raises(ValueError):
            calculate_conversion(10, [], "LOWEST")


# ---------------------------------------------------------------------------
# calculate_conversion — unknown mode
# ---------------------------------------------------------------------------

class TestCalculateConversionUnknownMode:
    """Tests for unrecognised rate_mode values."""

    def test_unknown_mode_returns_none(self):
        assert calculate_conversion(10, [1.0], "MEDIAN") is None

    def test_empty_string_mode(self):
        assert calculate_conversion(10, [1.0], "") is None

    def test_lowercase_mode(self):
        """Mode check is case-sensitive; lowercase should return None."""
        assert calculate_conversion(10, [1.0], "average") is None

    def test_none_mode(self):
        assert calculate_conversion(10, [1.0], None) is None


# ---------------------------------------------------------------------------
# calculate_conversion — infinity and NaN
# ---------------------------------------------------------------------------

class TestCalculateConversionSpecialFloats:
    """Tests with ``float("inf")``, ``float("-inf")``, and ``float("nan")``."""

    def test_inf_in_rates_average(self):
        """Infinity in rates propagates to result."""
        result = calculate_conversion(1, [1.0, float("inf")], "AVERAGE")
        assert result == float("inf")

    def test_neg_inf_in_rates_average(self):
        result = calculate_conversion(1, [1.0, float("-inf")], "AVERAGE")
        assert result == float("-inf")

    def test_nan_in_rates_average(self):
        """NaN propagates: any arithmetic with NaN yields NaN."""
        result = calculate_conversion(1, [1.0, float("nan")], "AVERAGE")
        assert math.isnan(result)

    def test_inf_in_rates_highest(self):
        result = calculate_conversion(1, [1.0, float("inf")], "HIGHEST")
        assert result == float("inf")

    def test_neg_inf_in_rates_lowest(self):
        result = calculate_conversion(1, [1.0, float("-inf")], "LOWEST")
        assert result == float("-inf")

    def test_inf_amount_average(self):
        result = calculate_conversion(float("inf"), [2.0], "AVERAGE")
        assert result == float("inf")

    def test_nan_amount_average(self):
        result = calculate_conversion(float("nan"), [2.0], "AVERAGE")
        assert math.isnan(result)

    def test_inf_times_zero(self):
        """inf * 0 = nan per IEEE 754."""
        result = calculate_conversion(float("inf"), [0.0], "AVERAGE")
        assert math.isnan(result)

    def test_both_inf_rates(self):
        """[inf, -inf] average: inf + (-inf) = nan."""
        result = calculate_conversion(1, [float("inf"), float("-inf")], "AVERAGE")
        assert math.isnan(result)

    def test_nan_highest(self):
        """NaN comparisons in max() — behaviour is implementation-defined."""
        result = calculate_conversion(1, [float("nan"), 2.0], "HIGHEST")
        # Python's max returns nan if nan is first; result depends on order.
        # We just ensure it doesn't crash.
        assert isinstance(result, float)

    def test_nan_lowest(self):
        result = calculate_conversion(1, [float("nan"), 2.0], "LOWEST")
        assert isinstance(result, float)


# ---------------------------------------------------------------------------
# set_rate_* functions
# ---------------------------------------------------------------------------

class TestSetRateFunctions:
    """Tests for rate-mode setter functions."""

    def test_set_rate_average_return(self, capsys):
        result = set_rate_average()
        assert result == ["AVERAGE"]
        captured = capsys.readouterr()
        assert "average" in captured.out.lower()

    def test_set_rate_highest_return(self, capsys):
        result = set_rate_highest()
        assert result == ["HIGHEST"]
        captured = capsys.readouterr()
        assert "highest" in captured.out.lower()

    def test_set_rate_lowest_return(self, capsys):
        result = set_rate_lowest()
        assert result == ["LOWEST"]
        captured = capsys.readouterr()
        assert "lowest" in captured.out.lower()

    def test_set_rate_average_returns_new_list(self):
        """Each call returns a fresh list, not a shared reference."""
        a = set_rate_average()
        b = set_rate_average()
        assert a is not b

    def test_set_rate_list_is_mutable(self):
        """Returned list can be mutated without side effects."""
        result = set_rate_average()
        result.append("EXTRA")
        fresh = set_rate_average()
        assert fresh == ["AVERAGE"]


# ---------------------------------------------------------------------------
# load_exchange_data — file-based tests
# ---------------------------------------------------------------------------

class TestLoadExchangeData:
    """Tests for ``load_exchange_data`` using temporary files."""

    def _write_csv(self, tmp_path, content, filename="data.csv"):
        """Helper: write *content* to a file and return the path string."""
        p = tmp_path / filename
        p.write_text(content, encoding="utf-8")
        return str(p)

    def test_valid_file(self, tmp_path, monkeypatch, capsys):
        csv = textwrap.dedent("""\
            Date;USD/EUR;USD/AUD;USD/GBP
            2024-01-01;0.85;1.45;0.79
            2024-01-02;0.86;1.46;0.80
        """)
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        assert dates == ["2024-01-01", "2024-01-02"]
        assert eur == [0.85, 0.86]
        assert aud == [1.45, 1.46]
        assert gbp == [0.79, 0.80]
        assert rates == ["AVERAGE"]
        assert "Data loaded successfully!" in capsys.readouterr().out

    def test_single_data_row(self, tmp_path, monkeypatch, capsys):
        csv = "Header\n2024-06-15;0.92;1.50;0.78\n"
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        assert len(dates) == 1
        assert dates[0] == "2024-06-15"

    def test_empty_fields_skipped(self, tmp_path, monkeypatch):
        """Rows with blank columns: those columns are silently skipped."""
        csv = "H\n2024-01-01;0.85;;0.79\n2024-01-02;;1.46;\n"
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, _ = load_exchange_data()
        assert eur == [0.85]
        assert aud == [1.46]
        assert gbp == [0.79]

    def test_missing_file(self, monkeypatch, capsys):
        """Non-existent file: returns empty lists, no crash."""
        monkeypatch.setattr("builtins.input", lambda _: "no_such_file.csv")
        dates, eur, aud, gbp, rates = load_exchange_data()
        assert dates == []
        assert eur == []
        assert rates == []  # rates NOT set on failure

    def test_empty_file(self, tmp_path, monkeypatch, capsys):
        """File with only a header line and no data rows."""
        path = self._write_csv(tmp_path, "Header\n")
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        # No data rows → empty lists, but file opens fine.
        # However dates is empty so dates[0] raises IndexError → except.
        assert dates == []
        assert rates == []  # except branch: AVERAGE not appended

    def test_non_numeric_value_in_column(self, tmp_path, monkeypatch):
        """Non-numeric rate causes ValueError → except branch."""
        csv = "H\n2024-01-01;abc;1.45;0.79\n"
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        # float("abc") raises → except → empty rates
        assert rates == []

    def test_too_few_columns(self, tmp_path, monkeypatch):
        """Row with fewer than 4 columns causes IndexError → except."""
        csv = "H\n2024-01-01;0.85\n"
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        assert rates == []

    def test_whitespace_around_values(self, tmp_path, monkeypatch):
        """Extra whitespace is stripped correctly."""
        csv = "H\n  2024-01-01 ; 0.85 ; 1.45 ; 0.79 \n"
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, _ = load_exchange_data()
        assert dates == ["2024-01-01"]
        assert eur == [0.85]

    def test_non_ascii_date_values(self, tmp_path, monkeypatch, capsys):
        """Chinese characters in the date column.

        Because ``load_exchange_data`` opens the file with the system
        default encoding (cp1252 on Windows), the bytes written as UTF-8
        are decoded differently.  The data still loads without crashing
        and the rates list is populated — but the string content may be
        mojibaked on non-UTF-8 locales.  This test documents that
        limitation.
        """
        csv = "H\n\u4e8c\u96f6\u4e8c\u56db\u5e74;0.85;1.45;0.79\n"
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        # On UTF-8 locales the date round-trips perfectly; on cp1252
        # it becomes a mojibaked string.  Either way the row is parsed.
        assert len(dates) == 1
        assert eur == [0.85]
        assert rates == ["AVERAGE"]

    def test_arabic_date_values(self, tmp_path, monkeypatch):
        """Arabic text in the date column (same encoding caveat as Chinese)."""
        csv = "H\n\u0627\u0644\u062a\u0627\u0631\u064a\u062e;0.90;1.50;0.80\n"
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, _, _, rates = load_exchange_data()
        assert len(dates) == 1
        assert eur == [0.90]

    def test_emoji_date_values(self, tmp_path, monkeypatch):
        """Emoji characters in the date column.

        Emoji encoded as UTF-8 contain bytes that are invalid in cp1252,
        so on Windows the file read raises ``UnicodeDecodeError`` which
        is caught by the bare ``except``, returning empty lists.
        On UTF-8 locales the data would load fine.
        """
        csv = "H\n\U0001f4c5\U0001f30d;0.90;1.50;0.80\n"
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        # Platform-dependent: either loads or falls into except branch.
        # We verify no crash and consistent state.
        assert isinstance(dates, list)
        assert isinstance(rates, list)
        if rates:
            assert rates == ["AVERAGE"]

    def test_non_ascii_filename(self, tmp_path, monkeypatch, capsys):
        """File with a Unicode filename can be loaded."""
        csv = "H\n2024-01-01;0.85;1.45;0.79\n"
        path = self._write_csv(tmp_path, csv, filename="\u6c47\u7387.csv")
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        assert dates == ["2024-01-01"]
        assert rates == ["AVERAGE"]

    def test_very_long_date_string(self, tmp_path, monkeypatch):
        """A date field with 10 000 characters does not crash."""
        long_date = "D" * 10_000
        csv = f"H\n{long_date};0.85;1.45;0.79\n"
        path = self._write_csv(tmp_path, csv)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        assert len(dates[0]) == 10_000
        assert rates == ["AVERAGE"]

    def test_very_long_filename(self, tmp_path, monkeypatch):
        """A very long filename that doesn't exist triggers the except."""
        long_name = "x" * 300 + ".csv"
        monkeypatch.setattr("builtins.input", lambda _: long_name)
        dates, eur, aud, gbp, rates = load_exchange_data()
        assert rates == []

    def test_large_file_many_rows(self, tmp_path, monkeypatch, capsys):
        """File with 1000 data rows loads correctly."""
        header = "H\n"
        rows = "".join(
            f"2024-01-{i:04d};0.85;1.45;0.79\n" for i in range(1000)
        )
        path = self._write_csv(tmp_path, header + rows)
        monkeypatch.setattr("builtins.input", lambda _: path)
        dates, eur, aud, gbp, rates = load_exchange_data()
        assert len(dates) == 1000
        assert len(eur) == 1000
        assert rates == ["AVERAGE"]


# ---------------------------------------------------------------------------
# convert_usd — I/O wrapper tests
# ---------------------------------------------------------------------------

class TestConvertUsd:
    """Tests for the ``convert_usd`` I/O wrapper."""

    def test_average_eur(self, monkeypatch, capsys):
        monkeypatch.setattr("builtins.input", lambda _: "100")
        convert_usd([0.85, 0.90], ["AVERAGE"], "EUR")
        out = capsys.readouterr().out
        # average = 0.875; 100 * 0.875 = 87.5
        assert "87.5" in out
        assert "EUR" in out

    def test_highest_aud(self, monkeypatch, capsys):
        monkeypatch.setattr("builtins.input", lambda _: "50")
        convert_usd([1.4, 1.5, 1.6], ["HIGHEST"], "AUD")
        out = capsys.readouterr().out
        assert "80.0" in out
        assert "AUD" in out

    def test_lowest_gbp(self, monkeypatch, capsys):
        monkeypatch.setattr("builtins.input", lambda _: "50")
        convert_usd([0.78, 0.80, 0.82], ["LOWEST"], "GBP")
        out = capsys.readouterr().out
        assert "39.0" in out
        assert "GBP" in out

    def test_non_numeric_input(self, monkeypatch, capsys):
        """Non-numeric input triggers the except branch — no crash."""
        monkeypatch.setattr("builtins.input", lambda _: "abc")
        convert_usd([0.85], ["AVERAGE"], "EUR")
        # Should just print a blank line, no traceback
        out = capsys.readouterr().out
        assert "USD" not in out

    def test_empty_rates_list_handled(self, monkeypatch, capsys):
        """Empty rate list causes exception, caught by except."""
        monkeypatch.setattr("builtins.input", lambda _: "100")
        convert_usd([], ["AVERAGE"], "EUR")
        # ZeroDivisionError caught → just prints newline
        out = capsys.readouterr().out
        assert "USD" not in out

    def test_emoji_currency_label(self, monkeypatch, capsys):
        """Emoji as currency label doesn't crash."""
        monkeypatch.setattr("builtins.input", lambda _: "10")
        convert_usd([2.0], ["AVERAGE"], "\U0001f4b0")
        out = capsys.readouterr().out
        assert "\U0001f4b0" in out

    def test_chinese_currency_label(self, monkeypatch, capsys):
        """Chinese characters as currency label."""
        monkeypatch.setattr("builtins.input", lambda _: "10")
        convert_usd([2.0], ["AVERAGE"], "\u4eba\u6c11\u5e01")
        out = capsys.readouterr().out
        assert "\u4eba\u6c11\u5e01" in out

    def test_arabic_currency_label(self, monkeypatch, capsys):
        """Arabic text as currency label."""
        monkeypatch.setattr("builtins.input", lambda _: "10")
        convert_usd([2.0], ["AVERAGE"], "\u062f\u0631\u0647\u0645")
        out = capsys.readouterr().out
        assert "\u062f\u0631\u0647\u0645" in out

    def test_very_long_currency_label(self, monkeypatch, capsys):
        """10 000-char currency label doesn't crash."""
        label = "X" * 10_000
        monkeypatch.setattr("builtins.input", lambda _: "1")
        convert_usd([1.0], ["AVERAGE"], label)
        out = capsys.readouterr().out
        assert label in out

    def test_inf_rate_in_convert(self, monkeypatch, capsys):
        """Infinity in rates propagates through the I/O wrapper."""
        monkeypatch.setattr("builtins.input", lambda _: "1")
        convert_usd([float("inf")], ["AVERAGE"], "EUR")
        out = capsys.readouterr().out
        assert "inf" in out.lower()

    def test_nan_rate_in_convert(self, monkeypatch, capsys):
        """NaN in rates propagates through the I/O wrapper."""
        monkeypatch.setattr("builtins.input", lambda _: "1")
        convert_usd([float("nan")], ["AVERAGE"], "EUR")
        out = capsys.readouterr().out
        assert "nan" in out.lower()


# ---------------------------------------------------------------------------
# main — integration tests
# ---------------------------------------------------------------------------

class TestMainIntegration:
    """Integration tests driving the full menu loop via mocked input."""

    def test_quit_immediately(self, monkeypatch, capsys):
        """Entering 0 exits the loop cleanly."""
        monkeypatch.setattr("builtins.input", lambda _: "0")
        main()
        out = capsys.readouterr().out
        assert "ACME" in out

    def test_invalid_choice_then_quit(self, monkeypatch, capsys):
        """Non-numeric input is ignored, then 0 quits."""
        inputs = iter(["abc", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()
        out = capsys.readouterr().out
        assert out.count("ACME") == 2

    def test_out_of_range_choice_then_quit(self, monkeypatch, capsys):
        """Choice 9 (out of range) loops back, then 0 quits."""
        inputs = iter(["9", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()
        out = capsys.readouterr().out
        assert out.count("ACME") == 2

    def test_set_mode_then_quit(self, monkeypatch, capsys):
        """Set rate mode to highest, then quit."""
        inputs = iter(["3", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()
        out = capsys.readouterr().out
        assert "highest" in out.lower()

    def test_load_and_convert(self, tmp_path, monkeypatch, capsys):
        """Full workflow: load file → set mode → convert → quit."""
        csv = "H\n2024-01-01;0.85;1.45;0.79\n2024-01-02;0.90;1.50;0.80\n"
        path = tmp_path / "rates.csv"
        path.write_text(csv, encoding="utf-8")
        inputs = iter([
            "1", str(path),   # load data
            "3",              # set highest
            "5", "100",       # convert USD to EUR (highest=0.90 → 90.0)
            "0",              # quit
        ])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()
        out = capsys.readouterr().out
        assert "Data loaded successfully!" in out
        assert "90.0" in out

    def test_convert_before_load_no_crash(self, monkeypatch, capsys):
        """Converting before loading data doesn't crash (empty list → except)."""
        inputs = iter(["5", "100", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()
        # Should not raise; the except in convert_usd catches it
        out = capsys.readouterr().out
        assert "ACME" in out

    def test_load_missing_file_then_quit(self, monkeypatch, capsys):
        """Loading a nonexistent file doesn't crash the menu loop."""
        inputs = iter(["1", "nonexistent.csv", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()
        out = capsys.readouterr().out
        assert out.count("ACME") >= 2

    def test_emoji_input_choice(self, monkeypatch, capsys):
        """Emoji as menu input is handled gracefully (not numeric → skip)."""
        inputs = iter(["\U0001f600", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()
        out = capsys.readouterr().out
        assert "ACME" in out

    def test_chinese_input_choice(self, monkeypatch, capsys):
        """Chinese character input is not numeric → ignored."""
        inputs = iter(["\u4e00", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()

    def test_arabic_input_choice(self, monkeypatch, capsys):
        """Arabic numeral \u0661 — ``str.isnumeric()`` returns True and
        ``int("\u0661")`` succeeds (returns 1) in Python, so it dispatches
        to ``load_exchange_data`` which prompts for a filename.  We supply
        a nonexistent file so it falls into the except branch gracefully.
        """
        inputs = iter(["\u0661", "nonexistent.csv", "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()

    def test_very_long_input_choice(self, monkeypatch, capsys):
        """10 000-char input doesn't crash."""
        inputs = iter(["X" * 10_000, "0"])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()

    def test_all_modes_cycle(self, tmp_path, monkeypatch, capsys):
        """Cycle through all three modes and convert in each."""
        csv = "H\n2024-01-01;0.80;1.40;0.75\n2024-01-02;0.90;1.60;0.85\n"
        path = tmp_path / "rates.csv"
        path.write_text(csv, encoding="utf-8")
        inputs = iter([
            "1", str(path),     # load
            "2",                # average
            "5", "100",         # EUR avg: (0.80+0.90)/2=0.85 → 85.0
            "3",                # highest
            "6", "100",         # AUD highest: 1.60 → 160.0
            "4",                # lowest
            "7", "100",         # GBP lowest: 0.75 → 75.0
            "0",
        ])
        monkeypatch.setattr("builtins.input", lambda _: next(inputs))
        main()
        out = capsys.readouterr().out
        assert "85.0" in out
        assert "160.0" in out
        assert "75.0" in out


# ---------------------------------------------------------------------------
# Floating-point edge cases — parametrized
# ---------------------------------------------------------------------------

class TestFloatingPointEdgeCases:
    """Parametrized tests covering tricky float scenarios."""

    @pytest.mark.parametrize("amount,rates,mode,expected", [
        (0.1 + 0.2, [1.0], "AVERAGE", 0.3),
        (1.0, [0.1, 0.2], "AVERAGE", 0.15),
        (100, [0.015], "AVERAGE", 1.5),
    ])
    def test_float_precision_rounding(self, amount, rates, mode, expected):
        """Rounding to 2 decimals handles IEEE 754 artefacts."""
        assert calculate_conversion(amount, rates, mode) == expected

    @pytest.mark.parametrize("mode", ["AVERAGE", "HIGHEST", "LOWEST"])
    def test_zero_rate_all_modes(self, mode):
        """A rate of 0.0 yields 0.0 for any mode."""
        assert calculate_conversion(100, [0.0], mode) == 0.0

    @pytest.mark.parametrize("mode", ["AVERAGE", "HIGHEST", "LOWEST"])
    def test_negative_rate(self, mode):
        """Negative rate produces negative result."""
        result = calculate_conversion(10, [-2.0], mode)
        assert result == -20.0

    @pytest.mark.parametrize("mode", ["HIGHEST", "LOWEST"])
    def test_mixed_inf_and_normal(self, mode):
        """inf mixed with normal values: max → inf, min → normal."""
        rates = [1.0, float("inf")]
        result = calculate_conversion(1, rates, mode)
        if mode == "HIGHEST":
            assert result == float("inf")
        else:
            assert result == 1.0

    @pytest.mark.parametrize("mode", ["HIGHEST", "LOWEST"])
    def test_mixed_neg_inf_and_normal(self, mode):
        """-inf mixed with normal values."""
        rates = [1.0, float("-inf")]
        result = calculate_conversion(1, rates, mode)
        if mode == "LOWEST":
            assert result == float("-inf")
        else:
            assert result == 1.0

    @pytest.mark.parametrize("mode", ["AVERAGE", "HIGHEST", "LOWEST"])
    def test_all_inf_rates(self, mode):
        """All rates are inf."""
        result = calculate_conversion(1, [float("inf"), float("inf")], mode)
        assert result == float("inf")

    @pytest.mark.parametrize("mode", ["AVERAGE", "HIGHEST", "LOWEST"])
    def test_all_neg_inf_rates(self, mode):
        """All rates are -inf."""
        result = calculate_conversion(1, [float("-inf"), float("-inf")], mode)
        assert result == float("-inf")

    @pytest.mark.parametrize("mode", ["AVERAGE", "HIGHEST", "LOWEST"])
    def test_all_nan_rates(self, mode):
        """All rates are NaN — result is NaN for any mode."""
        result = calculate_conversion(1, [float("nan"), float("nan")], mode)
        assert math.isnan(result)
