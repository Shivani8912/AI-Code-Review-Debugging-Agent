"""Clean sample Python module used for testing."""


def calculate_average(numbers):
    """Return the arithmetic mean of a non-empty sequence of numbers."""
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)


if __name__ == "__main__":
    values = [10, 20, 30]
    print(calculate_average(values))
