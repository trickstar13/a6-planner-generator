#!/usr/bin/env python3
"""Place one 16-page signature on two double-sided A4 sheets."""
from impose_free import SHEETS_PER_SIGNATURE, impose


def main():
    impose("free-sig1.pdf", SHEETS_PER_SIGNATURE)


if __name__ == "__main__":
    main()
