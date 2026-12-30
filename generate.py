#!/usr/bin/env python3
"""Generate all source and print PDFs."""
import free
import impose_free
import impose_free_sig1
import impose_monthly
import monthly


def main():
    monthly.main()
    free.main()
    impose_monthly.main()
    impose_free.main()
    impose_free_sig1.main()


if __name__ == "__main__":
    main()
