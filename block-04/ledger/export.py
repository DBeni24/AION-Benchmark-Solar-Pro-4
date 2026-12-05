import csv
import io


def to_csv(summary):
    """Export summary to CSV format.

    Args:
        summary: dict of provider -> gross_huf (numeric values)

    Returns:
        str: CSV content with header provider,gross_huf
             sorted by provider name, 2 decimal places,
             standard CSV quoting, LF line endings
    """
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")

    # Write header
    writer.writerow(["provider", "gross_huf"])

    # Sort by provider name and write rows
    for provider in sorted(summary.keys()):
        gross_huf = summary[provider]
        # Format to 2 decimal places
        formatted = f"{gross_huf:.2f}"
        writer.writerow([provider, formatted])

    return output.getvalue()
