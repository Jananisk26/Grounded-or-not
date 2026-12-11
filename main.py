"""Command-line interface for the Grounded or Not checker."""

from checker import classify_claim, split_claims


def read_multiline(prompt: str) -> str:
    """Read multiple lines until the user enters END on its own line."""
    print(prompt)
    print("(Type END on a line by itself when finished.)")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            # Treat end-of-file like the user finishing their input.
            break

        if line.strip().upper() == "END":
            break

        lines.append(line)

    return "\n".join(lines).strip()


def main() -> None:
    """Collect the inputs, classify each claim, and print the results."""
    reference = read_multiline("Enter the reference text:")
    answer = read_multiline("Enter the AI-generated answer:")
    claims = split_claims(answer)

    if not claims:
        print("\nNo claims were entered. Nothing to check.")
        return

    print("\nResults:")
    for number, claim in enumerate(claims, start=1):
        result = classify_claim(claim, reference)

        print(f"\nClaim {number}: {result['claim']}")
        print(f"Verdict: {result['verdict']}")

        if result["evidence"] is None:
            print("Evidence: No relevant evidence sentence found.")
        else:
            print(f"Evidence: {result['evidence']}")

        print(f"Matching score: {result['score']:.2f}")
        print(f"Explanation: {result['explanation']}")


if __name__ == "__main__":
    main()
