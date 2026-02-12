"""ACME(tm) US Dollar Exchange Rate Application.

:synopsis: Loads currency exchange rate data from a semicolon-delimited
    CSV file and converts USD amounts to EUR, AUD, or GBP using
    average, highest, or lowest historical rates.
"""


def load_exchange_data():
    """Load currency exchange rate data from a user-specified CSV file.

    Prompts the user for a filename, reads a semicolon-delimited file
    (skipping the header row), and parses columns into separate lists
    for dates and three currency pairs.

    The file is expected to have four semicolon-separated columns::

        date ; USD/EUR ; USD/AUD ; USD/GBP

    Empty fields in any column are silently skipped for that column.

    :returns: A tuple of ``(dates, usd_eur, usd_aud, usd_gbp, rates)``
        where each currency list contains floats, *dates* contains
        strings, and *rates* defaults to ``["AVERAGE"]``.
    :rtype: tuple[list[str], list[float], list[float], list[float], list[str]]
    """
    dates = []
    usd_eur = []
    usd_aud = []
    usd_gbp = []
    rates = []
    filename = input("Give name of the data file: ")
    try:
        with open(filename, "r") as readfile:
            readfile.readline()
            for row in readfile:
                line = row.split(";")
                if line[0].strip() != "":
                    dates.append(line[0].strip())
                if line[1].strip() != "":
                    usd_eur.append(float(line[1].strip()))
                if line[2].strip() != "":
                    usd_aud.append(float(line[2].strip()))
                if line[3].strip() != "":
                    usd_gbp.append(float(line[3].strip()))
        print("Data loaded successfully!")
        print(
            "Currency exchange data is from "
            + str(len(dates))
            + " days between "
            + str(dates[0])
            + " and "
            + str(dates[len(dates) - 1])
            + "."
        )
        rates.append("AVERAGE")
        print()
    except Exception:
        print()
    return (dates, usd_eur, usd_aud, usd_gbp, rates)


def set_rate_average():
    """Set the conversion mode to use the average exchange rate.

    :returns: A single-element list ``["AVERAGE"]``.
    :rtype: list[str]
    """
    rates = []
    rates.append("AVERAGE")
    print("Using the average currency exchange rate.")
    print()
    return rates


def set_rate_highest():
    """Set the conversion mode to use the highest exchange rate.

    :returns: A single-element list ``["HIGHEST"]``.
    :rtype: list[str]
    """
    rates = []
    rates.append("HIGHEST")
    print("Using the highest currency exchange rate.")
    print()
    return rates


def set_rate_lowest():
    """Set the conversion mode to use the lowest exchange rate.

    :returns: A single-element list ``["LOWEST"]``.
    :rtype: list[str]
    """
    rates = []
    rates.append("LOWEST")
    print("Using the lowest currency exchange rate.")
    print()
    return rates


def calculate_conversion(amount, currency_rates, rate_mode):
    """Calculate a currency conversion from USD using the given rates and mode.

    This is the pure-logic core extracted for testability. It performs
    the same arithmetic that the original ``sub5``/``sub6``/``sub7``
    functions performed inline.

    :param float amount: The USD amount to convert.
    :param list[float] currency_rates: Historical exchange rates.
    :param str rate_mode: One of ``"AVERAGE"``, ``"HIGHEST"``, or
        ``"LOWEST"``.
    :returns: The converted amount rounded to 2 decimal places, or
        *None* if *rate_mode* is not recognised.
    :rtype: float or None
    """
    if rate_mode == "AVERAGE":
        return round(amount * (sum(currency_rates) / len(currency_rates)), 2)
    if rate_mode == "HIGHEST":
        return round(amount * max(currency_rates), 2)
    if rate_mode == "LOWEST":
        return round(amount * min(currency_rates), 2)
    return None


def convert_usd(currency_rates, rates, currency_label):
    """Prompt the user for a USD amount and print the conversion result.

    This is a unified replacement for the original ``sub5``, ``sub6``,
    and ``sub7`` functions, which were identical except for the currency
    label.

    :param list[float] currency_rates: Historical exchange rates for
        the target currency.
    :param list[str] rates: A single-element list whose first element
        is the rate mode (``"AVERAGE"``, ``"HIGHEST"``, or ``"LOWEST"``).
    :param str currency_label: The target currency code to display
        (e.g. ``"EUR"``, ``"AUD"``, ``"GBP"``).
    """
    try:
        usd = float(input("Give USD to convert: "))
        result = calculate_conversion(usd, currency_rates, rates[0])
        if result is not None:
            print(
                str(usd)
                + " USD in "
                + currency_label
                + " is "
                + str(result)
                + " "
                + currency_label
            )
        print()
    except Exception:
        print()


def main():
    """Run the interactive menu loop for the exchange rate application.

    Displays a numbered menu and dispatches to the appropriate function
    based on user input.  The loop continues until the user enters ``0``.
    """
    days = []
    eur = []
    aud = []
    gbp = []
    rate = ["AVERAGE"]

    while True:
        print("ACME(tm) US DOLLAR EXCHANGE RATE APP")
        print("1) LOAD currency exchange rate data from a file")
        print("2) USE AVERAGE exchange rate")
        print("3) USE HIGHEST exchange rate")
        print("4) USE LOWEST exchange rate")
        print("5) CONVERT USD TO EUR")
        print("6) CONVERT USD TO AUD")
        print("7) CONVERT USD TO GBP")
        print("0) QUIT program")
        number = input("Choose what to do: ")
        try:
            if number.isnumeric():
                number = int(number)
                if number == 0:
                    print()
                    break
                elif number == 1:
                    days, eur, aud, gbp, rate = load_exchange_data()
                elif number == 2:
                    rate = set_rate_average()
                elif number == 3:
                    rate = set_rate_highest()
                elif number == 4:
                    rate = set_rate_lowest()
                elif number == 5:
                    convert_usd(eur, rate, "EUR")
                elif number == 6:
                    convert_usd(aud, rate, "AUD")
                elif number == 7:
                    convert_usd(gbp, rate, "GBP")
                else:
                    print()
                    continue
        except Exception:
            print()
            continue


if __name__ == "__main__":
    main()
