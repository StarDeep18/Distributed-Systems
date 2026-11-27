"""
INDIAN INCOME TAX RPC CLIENT
Name: DEEPAK BHARATHWAJ S
Roll No.: CH.SC.U4CSE24015
"""

from datetime import datetime, timezone, timedelta
from decimal import Decimal, InvalidOperation
import sys
import time
import xmlrpc.client

AUTHOR = "DEEPAK BHARATHWAJ S - CH.SC.U4CSE24015"

DEFAULT_PORT = 8000
MAX_RETRIES = 2


def read_amount(prompt):
    """Read a non-negative monetary amount."""

    while True:

        raw = (
            input(prompt)
            .strip()
            .replace(",", "")
            .replace("₹", "")
        )

        try:

            amount = Decimal(raw)

            if not amount.is_finite() or amount < 0:
                raise ValueError

            return float(amount)

        except (InvalidOperation, ValueError):

            print(
                "Please enter a valid non-negative amount "
                "(example: 850000)."
            )


def read_server_details():

    host = input(
        "Enter RPC server IP/hostname [127.0.0.1]: "
    ).strip()

    if not host:
        host = "127.0.0.1"

    port_text = input(
        f"Enter server port [{DEFAULT_PORT}]: "
    ).strip()

    try:

        port = (
            int(port_text)
            if port_text
            else DEFAULT_PORT
        )

        if not 1 <= port <= 65535:
            raise ValueError

    except ValueError:

        print(
            "Invalid port. Using default port 8000."
        )

        port = DEFAULT_PORT

    return host, port


def collect_tax_details():

    print("\n" + "=" * 58)
    print("            TAX REGIME SELECTION")
    print("=" * 58)

    print("1. New Tax Regime")
    print("   Standard deduction: Rs. 75,000")

    print("2. Old Tax Regime")
    print("   Standard deduction: Rs. 50,000")

    print("=" * 58)

    while True:

        choice = input(
            "Choose regime (1/2): "
        ).strip()

        if choice in {"1", "2"}:
            break

        print(
            "Invalid selection. Enter 1 or 2."
        )

    regime = (
        "new"
        if choice == "1"
        else "old"
    )

    gross_salary = read_amount(
        "Enter annual gross salary (Rs.): "
    )

    if regime == "old":

        deductions = read_amount(
            "Enter eligible deductions (Rs.) "
            "(80C, 80D, etc.): "
        )

    else:

        deductions = 0.0

        print(
            "Note: Chapter VI-A deductions are not "
            "applied in this simplified new-regime calculation."
        )

    return gross_salary, deductions, regime


def iso_utc(moment):

    return moment.astimezone(
        timezone.utc
    ).isoformat(
        timespec="milliseconds"
    )


def make_rpc_call(
    proxy,
    gross_salary,
    deductions,
    regime,
    clock_offset,
    simulate_skew=False
):
    """
    Make an RPC request.

    If time is rejected, estimate clock offset
    using server time and retry.
    """

    offset = clock_offset

    for attempt in range(
        1,
        MAX_RETRIES + 1
    ):

        sent_at = datetime.now(
            timezone.utc
        )

        request_time = (
            sent_at + offset
        )

        # Intentionally send incorrect
        # future timestamp for demonstration.
        if (
            simulate_skew
            and attempt == 1
        ):

            request_time += timedelta(
                days=5,
                hours=3
            )

        timestamp_text = iso_utc(
            request_time
        )

        print(
            f"\n[REQUEST {attempt}] "
            f"Client timestamp: {timestamp_text}"
        )

        try:

            response = proxy.calculate_tax(
                timestamp_text,
                gross_salary,
                deductions,
                regime
            )

        except (
            OSError,
            TimeoutError,
            xmlrpc.client.Error
        ) as exc:

            print(
                f"\n[CONNECTION/RPC ERROR] {exc}"
            )

            return None

        received_at = datetime.now(
            timezone.utc
        )

        if response.get(
            "status"
        ) == "TIME_INVALID":

            print(
                f"[SERVER] "
                f"{response.get('message', 'Clock rejected.')}"
            )

            try:

                server_time = datetime.fromisoformat(
                    response["server_time"]
                ).astimezone(
                    timezone.utc
                )

            except (
                KeyError,
                TypeError,
                ValueError
            ):

                print(
                    "[ERROR] Server returned an "
                    "invalid synchronization time."
                )

                return None

            midpoint = (
                sent_at
                + (
                    received_at - sent_at
                ) / 2
            )

            offset = (
                server_time - midpoint
            )

            print(
                "[SYNC] Estimated client/server "
                "clock offset."
            )

            simulate_skew = False

            time.sleep(0.15)

            continue

        return response

    print(
        "[FAILED] Maximum synchronization "
        "attempts reached."
    )

    return None


def display_receipt(response):

    if not response:
        return

    if response.get(
        "status"
    ) != "SUCCESS":

        print(
            f"\n[FAILED] "
            f"{response.get('message', 'Unknown server error.')}"
        )

        return

    result = response["result"]

    print("\n" + "=" * 62)
    print("           TAX CALCULATION RECEIPT")
    print("=" * 62)

    print(
        f"Author / Register No. : {AUTHOR}"
    )

    print(
        f"Financial Year        : "
        f"{result['financial_year']}"
    )

    print(
        f"Tax Regime            : "
        f"{result['regime_used']}"
    )

    print(
        f"Verified Server Time  : "
        f"{response['server_time']}"
    )

    print("-" * 62)

    print(
        f"Gross Annual Salary   : "
        f"Rs. {result['gross_annual_salary']:,.2f}"
    )

    print(
        f"Standard Deduction    : "
        f"Rs. {result['standard_deduction']:,.2f}"
    )

    print(
        f"Deductions Claimed    : "
        f"Rs. {result['deductions_claimed']:,.2f}"
    )

    print(
        f"Taxable Income        : "
        f"Rs. {result['taxable_income']:,.2f}"
    )

    print(
        f"Tax Before Rebate     : "
        f"Rs. {result['tax_before_rebate']:,.2f}"
    )

    print(
        f"Rebate                : "
        f"Rs. {result['rebate']:,.2f}"
    )

    print(
        f"Tax After Rebate      : "
        f"Rs. {result['base_tax_after_rebate']:,.2f}"
    )

    print(
        f"Health & Edu Cess 4%  : "
        f"Rs. {result['cess_4_percent']:,.2f}"
    )

    print("-" * 62)

    print(
        f"TOTAL TAX PAYABLE     : "
        f"Rs. {result['total_tax_payable']:,.2f}"
    )

    print("-" * 62)

    print(
        f"Note: {result['calculation_note']}"
    )

    print(
        "This is an educational estimate, "
        "not an official tax assessment."
    )

    print("=" * 62)


def main():

    print("=" * 62)

    print(
        "      INDIAN INCOME TAX CALCULATOR - XML-RPC CLIENT"
    )

    print(
        "             FINANCIAL YEAR 2026-27"
    )

    print(AUTHOR)

    print("=" * 62)

    host, port = read_server_details()

    endpoint = (
        f"http://{host}:{port}/RPC2"
    )

    try:

        transport = xmlrpc.client.Transport()

        transport.timeout = 10

        proxy = xmlrpc.client.ServerProxy(
            endpoint,
            allow_none=True,
            use_builtin_types=True,
            transport=transport,
        )

        proxy.system.listMethods()

    except (
        OSError,
        TimeoutError,
        xmlrpc.client.Error
    ) as exc:

        print(
            f"\n[CONNECTION FAILED] "
            f"Cannot connect to {endpoint}"
        )

        print(
            f"Reason: {exc}"
        )

        print(
            "Check that the server is running "
            "and the port is reachable."
        )

        return

    gross_salary, deductions, regime = (
        collect_tax_details()
    )

    skew_choice = input(
        "\nSimulate an incorrect client clock "
        "to demonstrate synchronization? (y/N): "
    ).strip().lower()

    simulate_skew = (
        skew_choice == "y"
    )

    response = make_rpc_call(
        proxy,
        gross_salary,
        deductions,
        regime,
        clock_offset=timedelta(0),
        simulate_skew=simulate_skew,
    )

    display_receipt(response)


if __name__ == "__main__":

    try:

        main()

    except KeyboardInterrupt:

        print(
            "\n[CLIENT] Program interrupted by user."
        )

        sys.exit(0)