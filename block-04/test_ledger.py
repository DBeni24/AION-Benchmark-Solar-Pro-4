"""Tests for the ledger package."""
import pytest
from decimal import Decimal
from ledger import summarize, to_csv


class TestSummarize:
    """Tests for summarize function."""

    def test_empty_list_returns_empty_dict(self):
        """Empty list should return empty dictionary."""
        result = summarize([], "2024-01")
        assert result == {}

    def test_basic_successful_transaction(self):
        """Basic test with one successful transaction."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "CloudProvider",
                "net_huf": "10000",
                "status": "success",
            }
        ]
        result = summarize(rows, "2024-01")
        expected = {"CloudProvider": Decimal("12700.00")}
        assert result == expected

    def test_failed_transaction_counts(self):
        """Failed transactions should also be counted."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "HostingCo",
                "net_huf": "5000",
                "status": "failed",
            }
        ]
        result = summarize(rows, "2024-01")
        expected = {"HostingCo": Decimal("6350.00")}
        assert result == expected

    def test_cancelled_transaction_excluded(self):
        """Cancelled transactions should not be counted."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "HostingCo",
                "net_huf": "5000",
                "status": "cancelled",
            }
        ]
        result = summarize(rows, "2024-01")
        assert result == {}

    def test_duplicate_id_first_occurrence_only(self):
        """Only first occurrence of identical id should count."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "CloudProvider",
                "net_huf": "10000",
                "status": "success",
            },
            {
                "id": "tx1",
                "timestamp": "2024-01-16",
                "provider": "CloudProvider",
                "net_huf": "20000",
                "status": "success",
            },
        ]
        result = summarize(rows, "2024-01")
        expected = {"CloudProvider": Decimal("12700.00")}
        assert result == expected

    def test_filter_by_month(self):
        """Only transactions from the specified month should be counted."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "CloudProvider",
                "net_huf": "10000",
                "status": "success",
            },
            {
                "id": "tx2",
                "timestamp": "2024-02-15",
                "provider": "CloudProvider",
                "net_huf": "10000",
                "status": "success",
            },
        ]
        result = summarize(rows, "2024-01")
        expected = {"CloudProvider": Decimal("12700.00")}
        assert result == expected

    def test_multiple_providers(self):
        """Multiple providers should be aggregated separately."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "ProviderA",
                "net_huf": "10000",
                "status": "success",
            },
            {
                "id": "tx2",
                "timestamp": "2024-01-16",
                "provider": "ProviderB",
                "net_huf": "5000",
                "status": "success",
            },
        ]
        result = summarize(rows, "2024-01")
        expected = {
            "ProviderA": Decimal("12700.00"),
            "ProviderB": Decimal("6350.00"),
        }
        assert result == expected

    def test_multiple_transactions_same_provider(self):
        """Multiple transactions for same provider should be summed."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "CloudProvider",
                "net_huf": "10000",
                "status": "success",
            },
            {
                "id": "tx2",
                "timestamp": "2024-01-16",
                "provider": "CloudProvider",
                "net_huf": "5000",
                "status": "success",
            },
        ]
        result = summarize(rows, "2024-01")
        expected = {"CloudProvider": Decimal("19050.00")}
        assert result == expected

    def test_vat_custom_rate(self):
        """Custom VAT rate should be applied correctly."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "CloudProvider",
                "net_huf": "10000",
                "status": "success",
            }
        ]
        result = summarize(rows, "2024-01", vat=0.25)
        expected = {"CloudProvider": Decimal("12500.00")}
        assert result == expected

    def test_rounding_half_up(self):
        """Values should be rounded using ROUND_HALF_UP."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "TestProvider",
                "net_huf": "100.005",
                "status": "success",
            }
        ]
        result = summarize(rows, "2024-01")
        expected = {"TestProvider": Decimal("127.01")}
        assert result == expected

    def test_negative_vat_raises_error(self):
        """Negative VAT should raise ValueError."""
        rows = [{"id": "tx1", "timestamp": "2024-01-15", "provider": "P", "net_huf": "100", "status": "success"}]
        with pytest.raises(ValueError, match="vat must be non-negative"):
            summarize(rows, "2024-01", vat=-0.1)

    def test_missing_key_raises_error(self):
        """Missing required key should raise ValueError."""
        rows = [{"id": "tx1", "timestamp": "2024-01-15", "provider": "P"}]
        with pytest.raises(ValueError, match="Missing required keys"):
            summarize(rows, "2024-01")

    def test_invalid_timestamp_raises_error(self):
        """Invalid timestamp format should raise ValueError."""
        rows = [{"id": "tx1", "timestamp": "2024/01/15", "provider": "P", "net_huf": "100", "status": "success"}]
        with pytest.raises(ValueError, match="Invalid timestamp format"):
            summarize(rows, "2024-01")

    def test_invalid_month_format_raises_error(self):
        """Invalid month format should raise ValueError."""
        rows = []
        with pytest.raises(ValueError, match="Invalid month format"):
            summarize(rows, "2024/01")

    def test_negative_net_huf_raises_error(self):
        """Negative net_huf should raise ValueError."""
        rows = [{"id": "tx1", "timestamp": "2024-01-15", "provider": "P", "net_huf": "-100", "status": "success"}]
        with pytest.raises(ValueError, match="net_huf must be non-negative"):
            summarize(rows, "2024-01")

    def test_non_numeric_net_huf_raises_error(self):
        """Non-numeric net_huf should raise ValueError."""
        rows = [{"id": "tx1", "timestamp": "2024-01-15", "provider": "P", "net_huf": "invalid", "status": "success"}]
        with pytest.raises(ValueError, match="net_huf must be convertible to Decimal"):
            summarize(rows, "2024-01")

    def test_zero_net_huf_allowed(self):
        """Zero net_huf should be allowed."""
        rows = [{"id": "tx1", "timestamp": "2024-01-15", "provider": "P", "net_huf": "0", "status": "success"}]
        result = summarize(rows, "2024-01")
        expected = {"P": Decimal("0.00")}
        assert result == expected

    def test_integer_net_huf(self):
        """Integer net_huf should work."""
        rows = [{"id": "tx1", "timestamp": "2024-01-15", "provider": "P", "net_huf": 10000, "status": "success"}]
        result = summarize(rows, "2024-01")
        expected = {"P": Decimal("12700.00")}
        assert result == expected

    def test_other_status_excluded(self):
        """Statuses other than success/failed/cancelled should be excluded."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "P",
                "net_huf": "10000",
                "status": "pending",
            }
        ]
        result = summarize(rows, "2024-01")
        assert result == {}


class TestToCsv:
    """Tests for to_csv function."""

    def test_empty_summary(self):
        """Empty summary should produce only header."""
        result = to_csv({})
        assert result == "provider,gross_huf\n"

    def test_single_provider(self):
        """Single provider CSV output."""
        summary = {"CloudProvider": Decimal("12700.00")}
        result = to_csv(summary)
        assert result == "provider,gross_huf\nCloudProvider,12700.00\n"

    def test_multiple_providers_sorted(self):
        """Multiple providers should be sorted alphabetically."""
        summary = {
            "ZetaProvider": Decimal("5000.00"),
            "AlphaProvider": Decimal("10000.00"),
        }
        result = to_csv(summary)
        assert result == "provider,gross_huf\nAlphaProvider,10000.00\nZetaProvider,5000.00\n"

    def test_two_decimal_places(self):
        """Values should have exactly 2 decimal places."""
        summary = {"P": Decimal("100.5")}
        result = to_csv(summary)
        assert result == "provider,gross_huf\nP,100.50\n"

    def test_lf_line_endings(self):
        """CSV should use LF line endings."""
        summary = {"P": Decimal("100.00")}
        result = to_csv(summary)
        assert "\r\n" not in result
        assert result.endswith("\n")

    def test_csv_quoting(self):
        """Commas in provider names should be properly quoted."""
        summary = {"Provider, Inc.": Decimal("100.00")}
        result = to_csv(summary)
        assert '"Provider, Inc."' in result

    def test_integration_with_summarize(self):
        """Integration test: summarize then export to CSV."""
        rows = [
            {
                "id": "tx1",
                "timestamp": "2024-01-15",
                "provider": "CloudProvider",
                "net_huf": "10000",
                "status": "success",
            },
            {
                "id": "tx2",
                "timestamp": "2024-01-16",
                "provider": "HostingCo",
                "net_huf": "5000",
                "status": "success",
            },
        ]
        summary = summarize(rows, "2024-01")
        csv_output = to_csv(summary)
        lines = csv_output.strip().split("\n")
        assert lines[0] == "provider,gross_huf"
        assert len(lines) == 3
        csv_dict = {}
        for line in lines[1:]:
            provider, gross = line.split(",")
            csv_dict[provider] = gross
        assert csv_dict["CloudProvider"] == "12700.00"
        assert csv_dict["HostingCo"] == "6350.00"
