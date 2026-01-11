import os, re
from pathlib import Path

PROJECT = Path("c:/Users/francisco.castaneda/almacen-pinfra")
STATIC = PROJECT / "static" / "css"

print("=" * 80)
print("DIAGNOSTICO RAPIDO - CSS FILES")
print("=" * 80)

files = [
    "master-colors.css",
    "pinfra-branding.css",
    "force-colors.css",
    "visibility-fix.css",
]

for fname in files:
    path = STATIC / fname
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        # Count colors
        p1 = len(re.findall(r"#1E3A5F", content, re.I))
        p2 = len(re.findall(r"#2E5A8C", content, re.I))
        p3 = len(re.findall(r"#3B7FBD", content, re.I))
        old1 = len(re.findall(r"#003366", content, re.I))
        old2 = len(re.findall(r"#0066CC", content, re.I))
        gray = len(re.findall(r"#2C3E50", content, re.I))

        pinfra_total = p1 + p2 + p3
        old_total = old1 + old2

        print(fname + ":")
        print(
            "  PINFRA colors: "
            + str(pinfra_total)
            + " (#1E3A5F:"
            + str(p1)
            + " #2E5A8C:"
            + str(p2)
            + " #3B7FBD:"
            + str(p3)
            + ")"
        )
        print(
            "  OLD colors: "
            + str(old_total)
            + " (#003366:"
            + str(old1)
            + " #0066CC:"
            + str(old2)
            + ")"
        )
        print("  Gray (#2C3E50): " + str(gray))
        status = "OK" if (old_total == 0 and gray == 0) else "PROBLEM"
        print("  Status: " + status)
        print()
    else:
        print(fname + ": MISSING")
        print()
