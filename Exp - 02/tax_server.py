"""
INDIAN INCOME TAX RPC SERVER
Name: DEEPAK BHARATHWAJ S
Roll No.: CH.SC.U4CSE24015
"""

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from socketserver import ThreadingMixIn
from xmlrpc.server import SimpleXMLRPCServer, SimpleXMLRPCRequestHandler
import logging
import os
import socket

AUTHOR = "DEEPAK BHARATHWAJ S - CH.SC.U4CSE24015"

HOST = os.getenv("TAX_RPC_HOST", "0.0.0.0")
PORT = int(os.getenv("TAX_RPC_PORT", "8000"))

TIME_TOLERANCE_SECONDS = Decimal(
    os.getenv("TIME_TOLERANCE_SECONDS", "10")
)

MONEY = Decimal("0.01")
ZERO = Decimal("0")


class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2", "/")


class ThreadedXMLRPCServer(ThreadingMixIn, SimpleXMLRPCServer):
    daemon_threads = True
    allow_reuse_address = True


def utc_now():
    """Return an aware UTC datetime."""
    return datetime.now(timezone.utc)


def timestamp_now():
    return utc_now().isoformat(timespec="milliseconds")


def to_decimal(value, field_name):
    """Convert an XML-RPC numeric value to Decimal safely."""
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid number.")

    if not number.is_finite():
        raise ValueError(f"{field_name} must be a finite number.")

    if number < ZERO:
        raise ValueError(f"{field_name} cannot be negative.")

    return number


def progressive_tax(taxable_income, slabs):
    """Calculate tax progressively using upper-limit and rate pairs."""

    tax = ZERO
    lower_limit = ZERO

    for upper_limit, rate in slabs:

        if taxable_income <= lower_limit:
            break

        amount_in_slab = min(taxable_income, upper_limit) - lower_limit

        if amount_in_slab > ZERO:
            tax += amount_in_slab * rate

        lower_limit = upper_limit

    if taxable_income > lower_limit:
        tax += (taxable_income - lower_limit) * slabs[-1][1]

    return tax


def calculate_indian_tax(gross_salary, deductions, regime):

    gross_salary = to_decimal(
        gross_salary,
        "Gross annual salary"
    )

    deductions = to_decimal(
        deductions,
        "Deductions"
    )

    regime = str(regime).strip().lower()

    if regime not in {"new", "old"}:
        raise ValueError(
            "Invalid regime. Select 'new' or 'old'."
        )

    if regime == "new":

        standard_deduction = Decimal("75000")

        taxable_income = max(
            ZERO,
            gross_salary - standard_deduction
        )

        slabs = [
            (Decimal("400000"), Decimal("0.00")),
            (Decimal("800000"), Decimal("0.05")),
            (Decimal("1200000"), Decimal("0.10")),
            (Decimal("1600000"), Decimal("0.15")),
            (Decimal("2000000"), Decimal("0.20")),
            (Decimal("2400000"), Decimal("0.25")),
            (Decimal("Infinity"), Decimal("0.30")),
        ]

        tax_before_rebate = progressive_tax(
            taxable_income,
            slabs
        )

        if taxable_income <= Decimal("1200000"):

            rebate = min(
                tax_before_rebate,
                Decimal("60000")
            )

        else:

            excess_over_threshold = (
                taxable_income - Decimal("1200000")
            )

            marginal_relief = max(
                ZERO,
                tax_before_rebate - excess_over_threshold
            )

            rebate = min(
                Decimal("60000"),
                marginal_relief
            )

        tax_after_rebate = max(
            ZERO,
            tax_before_rebate - rebate
        )

        deductions_used = ZERO

        deduction_note = (
            "User-entered deductions are not applied under "
            "this simplified new-regime calculation."
        )

    else:

        standard_deduction = Decimal("50000")

        deductions_used = deductions

        taxable_income = max(
            ZERO,
            gross_salary
            - standard_deduction
            - deductions_used
        )

        slabs = [
            (Decimal("250000"), Decimal("0.00")),
            (Decimal("500000"), Decimal("0.05")),
            (Decimal("1000000"), Decimal("0.20")),
            (Decimal("Infinity"), Decimal("0.30")),
        ]

        tax_before_rebate = progressive_tax(
            taxable_income,
            slabs
        )

        rebate = (
            min(
                tax_before_rebate,
                Decimal("12500")
            )
            if taxable_income <= Decimal("500000")
            else ZERO
        )

        tax_after_rebate = max(
            ZERO,
            tax_before_rebate - rebate
        )

        deduction_note = (
            "Entered deductions are subtracted from salary income."
        )

    cess = tax_after_rebate * Decimal("0.04")

    total_tax = tax_after_rebate + cess

    def money(value):
        return float(
            value.quantize(
                MONEY,
                rounding=ROUND_HALF_UP
            )
        )

    return {
        "financial_year": "2026-27",
        "regime_used": regime.upper(),
        "gross_annual_salary": money(gross_salary),
        "standard_deduction": money(standard_deduction),
        "deductions_claimed": money(deductions_used),
        "taxable_income": money(taxable_income),
        "tax_before_rebate": money(tax_before_rebate),
        "rebate": money(rebate),
        "base_tax_after_rebate": money(tax_after_rebate),
        "cess_4_percent": money(cess),
        "total_tax_payable": money(total_tax),
        "calculation_note": deduction_note,
    }


def process_tax_request(
    client_timestamp,
    gross_salary,
    deductions,
    regime
):
    """Validate the client clock, then calculate tax."""

    received_at = utc_now()

    server_time = received_at.isoformat(
        timespec="milliseconds"
    )

    logging.info(
        "Request received | regime=%s | client_timestamp=%s",
        str(regime),
        str(client_timestamp)
    )

    try:

        client_time = datetime.fromisoformat(
            str(client_timestamp)
        )

        if (
            client_time.tzinfo is None
            or client_time.utcoffset() is None
        ):
            raise ValueError(
                "Timestamp must include a timezone or UTC offset."
            )

        client_time = client_time.astimezone(
            timezone.utc
        )

    except (TypeError, ValueError):

        return {
            "status": "ERROR",
            "message": (
                "Invalid timestamp. Send an ISO-8601 "
                "timestamp with timezone."
            ),
            "server_time": server_time,
        }

    drift = Decimal(
        str(
            (
                client_time - received_at
            ).total_seconds()
        )
    )

    if abs(drift) > TIME_TOLERANCE_SECONDS:

        reason = (
            "client clock is ahead"
            if drift > ZERO
            else "client clock is behind"
        )

        logging.warning(
            "Timestamp rejected | drift=%s",
            drift
        )

        return {
            "status": "TIME_INVALID",
            "message": (
                f"Clock difference exceeds "
                f"{TIME_TOLERANCE_SECONDS} seconds "
                f"({reason}). Synchronize and retry."
            ),
            "server_time": server_time,
            "drift_seconds": float(drift),
        }

    try:

        result = calculate_indian_tax(
            gross_salary,
            deductions,
            regime
        )

        logging.info(
            "Tax calculation completed successfully."
        )

        return {
            "status": "SUCCESS",
            "message": "Tax calculated successfully.",
            "server_time": server_time,
            "result": result,
        }

    except ValueError as exc:

        return {
            "status": "ERROR",
            "message": str(exc),
            "server_time": server_time,
        }

    except Exception:

        logging.exception(
            "Unexpected error while processing tax request."
        )

        return {
            "status": "ERROR",
            "message": "An unexpected server error occurred.",
            "server_time": server_time,
        }


def get_local_ip():
    """Best-effort LAN IP discovery."""

    sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    try:

        sock.connect(
            ("8.8.8.8", 80)
        )

        return sock.getsockname()[0]

    except OSError:

        return "127.0.0.1"

    finally:

        sock.close()


def main():

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    server = ThreadedXMLRPCServer(
        (HOST, PORT),
        requestHandler=RequestHandler,
        allow_none=True,
        logRequests=False,
        use_builtin_types=True,
    )

    server.register_introspection_functions()

    server.register_function(
        process_tax_request,
        "calculate_tax"
    )

    logging.info("=" * 65)

    logging.info(
        "%s",
        AUTHOR
    )

    logging.info(
        "INDIAN INCOME TAX XML-RPC SERVER | FY 2026-27"
    )

    logging.info(
        "Server address: %s:%s",
        get_local_ip(),
        PORT
    )

    logging.info(
        "RPC endpoint: http://<server-ip>:%s/RPC2",
        PORT
    )

    logging.info(
        "Clock tolerance: %s seconds",
        TIME_TOLERANCE_SECONDS
    )

    logging.info(
        "Waiting for client requests. Press Ctrl+C to stop."
    )

    logging.info("=" * 65)

    try:

        server.serve_forever()

    except KeyboardInterrupt:

        logging.info(
            "Shutdown signal received."
        )

    finally:

        server.shutdown()
        server.server_close()

        logging.info(
            "Server stopped safely."
        )


if __name__ == "__main__":
    main()