"""Unit tests for pricing.py module using unittest."""
import unittest
from decimal import Decimal
from pricing import quote


class TestQuoteFunction(unittest.TestCase):
    """Test cases for the quote function."""

    def test_basic_quote(self):
        """Test basic pricing with all token types."""
        result = quote(100, 50, 20)
        expected = Decimal('0.008412')
        self.assertEqual(result, expected)

    def test_zero_tokens(self):
        """Test with all zero tokens."""
        result = quote(0, 0, 0)
        self.assertEqual(result, Decimal('0'))

    def test_only_input_tokens(self):
        """Test with only input tokens."""
        result = quote(100, 0, 0)
        self.assertEqual(result, Decimal('0.003'))

    def test_only_output_tokens(self):
        """Test with only output tokens."""
        result = quote(0, 50, 0)
        self.assertEqual(result, Decimal('0.006'))

    def test_only_cached_tokens(self):
        """Test with only cached tokens."""
        result = quote(100, 0, 100)
        self.assertEqual(result, Decimal('0.00006'))

    def test_cached_less_than_input(self):
        """Test with cached tokens less than input."""
        result = quote(100, 0, 50)
        self.assertEqual(result, Decimal('0.00153'))

    def test_large_numbers(self):
        """Test with large token counts."""
        result = quote(1000000, 500000, 200000)
        expected = Decimal('84.12')
        self.assertEqual(result, expected)

    def test_default_cached_value(self):
        """Test that cached_tokens defaults to 0."""
        result = quote(100, 50)
        expected = Decimal('0.009')
        self.assertEqual(result, expected)

    def test_return_type_is_decimal(self):
        """Test that the return type is Decimal."""
        result = quote(100, 50, 20)
        self.assertIsInstance(result, Decimal)

    def test_no_rounding(self):
        """Test that no rounding is applied."""
        result = quote(1, 1, 0)
        self.assertEqual(result, Decimal('0.00015'))

    def test_cached_price_is_lower(self):
        """Cached tokens are cheaper than normal input."""
        result_cached = quote(100, 0, 100)
        result_normal = quote(100, 0, 0)
        self.assertLess(result_cached, result_normal)
        self.assertEqual(result_cached, Decimal('0.00006'))
        self.assertEqual(result_normal, Decimal('0.003'))

    def test_output_tokens_most_expensive(self):
        """Output tokens are most expensive per token."""
        result_input = quote(1, 0, 0)
        result_output = quote(0, 1, 0)
        self.assertGreater(result_output, result_input)
        self.assertEqual(result_input, Decimal('0.00003'))
        self.assertEqual(result_output, Decimal('0.00012'))


class TestInvalidInputs(unittest.TestCase):
    """Test cases for invalid inputs."""

    def test_negative_input_tokens(self):
        """Negative input tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(-1, 0, 0)

    def test_negative_output_tokens(self):
        """Negative output tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, -1, 0)

    def test_negative_cached_tokens(self):
        """Negative cached tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, 0, -1)

    def test_cached_exceeds_input(self):
        """Cached tokens exceeding input should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(10, 0, 11)

    def test_cached_equal_to_input_plus_one(self):
        """Cached tokens equal to input + 1 should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(10, 0, 11)

    def test_bool_input_tokens(self):
        """Boolean input tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(True, 0, 0)

    def test_bool_output_tokens(self):
        """Boolean output tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, True, 0)

    def test_bool_cached_tokens(self):
        """Boolean cached tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, 0, True)

    def test_float_input_tokens(self):
        """Float input tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(1.5, 0, 0)

    def test_float_output_tokens(self):
        """Float output tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, 1.5, 0)

    def test_float_cached_tokens(self):
        """Float cached tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, 0, 1.5)

    def test_string_input_tokens(self):
        """String input tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote("100", 0, 0)

    def test_string_output_tokens(self):
        """String output tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, "50", 0)

    def test_string_cached_tokens(self):
        """String cached tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, 0, "20")

    def test_none_input_tokens(self):
        """None input tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(None, 0, 0)

    def test_none_output_tokens(self):
        """None output tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, None, 0)

    def test_none_cached_tokens(self):
        """None cached tokens should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(0, 0, None)

    def test_multiple_invalid_values(self):
        """Test with multiple invalid values."""
        with self.assertRaises(ValueError):
            quote(-1, -1, -1)

    def test_bool_cached_with_valid_input(self):
        """Boolean cached with valid input should raise ValueError."""
        with self.assertRaises(ValueError):
            quote(100, 0, True)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases."""

    def test_single_token_each(self):
        """Test with single token of each type."""
        result = quote(1, 1, 1)
        expected = Decimal('0.0001206')
        self.assertEqual(result, expected)

    def test_cached_equals_input(self):
        """Test with cached exactly equal to input."""
        result = quote(100, 50, 100)
        expected = Decimal('0.00606')
        self.assertEqual(result, expected)

    def test_zero_input_with_cached_zero(self):
        """Test with zero input and zero cached."""
        result = quote(0, 50, 0)
        self.assertEqual(result, Decimal('0.006'))

    def test_zero_output(self):
        """Test with zero output tokens."""
        result = quote(100, 0, 20)
        self.assertEqual(result, Decimal('0.002412'))

    def test_large_cached_small_input(self):
        """Test cached close to input limit."""
        result = quote(10, 0, 9)
        self.assertEqual(result, Decimal('0.0000354'))

    def test_one_million_cached(self):
        """Test with 1 million cached tokens."""
        result = quote(1000000, 0, 1000000)
        self.assertEqual(result, Decimal('0.6'))

    def test_precise_decimal_calculation(self):
        """Test that calculation is precise."""
        result = quote(333, 666, 33)
        expected = Decimal('0.009') + Decimal('0.0000198') + Decimal('0.07992')
        self.assertEqual(result, expected)

    def test_zero_input_zero_output_nonzero_cached_raises(self):
        """Zero input with non-zero cached should raise."""
        with self.assertRaises(ValueError):
            quote(0, 0, 1)

    def test_zero_input_zero_cached_nonzero_output(self):
        """Zero input, zero cached, non-zero output should work."""
        result = quote(0, 100, 0)
        self.assertEqual(result, Decimal('0.012'))


if __name__ == '__main__':
    unittest.main()
