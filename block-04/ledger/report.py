from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime


def summarize(rows, month, vat=0.27):
    """Summarize gross costs per provider for a given month.

    Args:
        rows: list of dicts with keys: id, timestamp, provider, net_huf, status
        month: YYYY-MM string to filter by
        vat: VAT rate (default 0.27), must be non-negative

    Returns:
        dict: provider -> gross_huf (Decimal rounded to 2 places with ROUND_HALF_UP)

    Raises:
        ValueError: on invalid data, dates, missing keys, negative amounts, or negative vat
    """
    if vat < 0:
        raise ValueError("vat must be non-negative")

    vat_decimal = Decimal(str(vat))
    target_month = month.strip()

    # Validate month format strictly (YYYY-MM)
    if not target_month or len(target_month) != 7 or target_month[4] != "-":
        raise ValueError(f"Invalid month format: {month}")
    try:
        datetime.strptime(target_month, "%Y-%m")
    except ValueError:
        raise ValueError(f"Invalid month format: {month}")

    if not rows:
        return {}

    seen_ids = set()
    provider_totals = {}

    for row in rows:
        # Check required keys exist
        required_keys = {"id", "timestamp", "provider", "net_huf", "status"}
        if not required_keys.issubset(row.keys()):
            missing = required_keys - set(row.keys())
            raise ValueError(f"Missing required keys: {missing}")

        row_id = row["id"]
        timestamp_str = row["timestamp"]
        provider = row["provider"]
        net_huf = row["net_huf"]
        status = row["status"]

        # Skip cancelled status
        if status == "cancelled":
            continue

        # Only count success/failed
        if status not in ("success", "failed"):
            continue

        # First occurrence of identical id counts
        if row_id in seen_ids:
            continue
        seen_ids.add(row_id)

        # Validate timestamp format (YYYY-MM-DD)
        try:
            timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d")
        except (ValueError, TypeError):
            raise ValueError(f"Invalid timestamp format: {timestamp_str}")

        # Filter by month
        row_month = timestamp.strftime("%Y-%m")
        if row_month != target_month:
            continue

        # Validate and convert net_huf
        try:
            net_decimal = Decimal(str(net_huf))
        except Exception:
            raise ValueError(f"net_huf must be convertible to Decimal: {net_huf}")

        if net_decimal < 0:
            raise ValueError(f"net_huf must be non-negative: {net_huf}")

        # Calculate gross with VAT
        gross = net_decimal * (Decimal("1") + vat_decimal)
        gross_rounded = gross.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        # Accumulate by provider
        if provider in provider_totals:
            provider_totals[provider] += gross_rounded
        else:
            provider_totals[provider] = gross_rounded

    # Round final totals to 2 decimal places
    result = {}
    for provider, total in provider_totals.items():
        result[provider] = total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return result
