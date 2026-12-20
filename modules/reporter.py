# Formats read-only metadata scans and before/after comparison tables for the terminal.


def print_scan(file_path: str, metadata: dict) -> None:
    print(f"\n[SCAN] {file_path}")
    if not metadata:
        print("  No sensitive metadata found.")
        return
    for key, value in metadata.items():
        print(f"  {key:<18} {value}")


def print_comparison(file_path: str, before: dict, after: dict, output_path: str) -> None:
    print(f"\n[CLEAN] {file_path} -> {output_path}")
    keys = sorted(set(before) | set(after))
    if not keys:
        print("  No sensitive metadata found.")
        return

    print(f"  {'Field':<18} | {'Before':<30} | After")
    print(f"  {'-' * 18}-+-{'-' * 30}-+-{'-' * 20}")
    for key in keys:
        b = before.get(key, "-")
        a = after.get(key, "REMOVED")
        print(f"  {key:<18} | {b[:30]:<30} | {a}")
