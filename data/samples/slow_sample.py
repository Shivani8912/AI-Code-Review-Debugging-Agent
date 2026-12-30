"""Sample Python file containing optimization opportunities for testing."""


def build_report(items, flag_a, flag_b, flag_c, flag_d, flag_e):
    output = ""
    matches = []
    for i in range(len(items)):
        for j in range(len(items)):
            if items[i] in ["alpha", "beta", "gamma"]:
                matches.append(items[i] + items[j])
                output += items[i]
    return output, matches
