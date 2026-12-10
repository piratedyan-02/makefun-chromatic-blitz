import sys

expected = "3\n4".splitlines()
actual = [line.rstrip() for line in sys.stdin.read().splitlines() if line.strip() != ""]
assert actual == expected, f"Expected {expected!r}, got {actual!r}"
print("Sample passed.")
