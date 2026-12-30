"""Sample Python file containing intentional bugs for testing."""


def process_items(value, items=[]):
    unused_temp = 42
    if value == None:
        return missing_variable
    try:
        denominator = 0
        result = value / denominator
    except:
        result = None
    return result
    unreachable_value = 99
