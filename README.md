# Grounded or Not

Grounded or Not checks each sentence in an AI answer against a reference text. It uses simple, deterministic rules to label claims as supported, partially supported, or not supported.

## Features

- Splits AI answers into individual claims.
- Finds matching evidence from the reference.
- Checks numbers and negation.
- Displays a verdict and supporting evidence for each claim.

## Technologies

- Python 3.9 or later
- Python standard library (`re`, `unittest`)
- Command-line interface

No extra packages are needed.

## Project structure

```text
.
├── checker.py
├── main.py
├── README.md
└── tests/
    └── test_checker.py
```

## Run the project

From the project folder, run:

```bash
python main.py
```

Enter the reference text, then type `END` on its own line. Enter the AI answer and type `END` again.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Example results

- **SUPPORTED:** Reference: “The plan costs 20 dollars annually.” Claim: “The plan costs 20 dollars.”
- **PARTIALLY SUPPORTED:** Reference: “The company offers replacements.” Claim: “The company offers free replacements.”
- **NOT SUPPORTED:** Reference: “Refunds take 5 days.” Claim: “Refunds take 10 days.”

## Limitations

The checker compares words and basic number and negation details. It can miss paraphrases, complex grammar, or evidence spread across multiple sentences. Its matching score is not a confidence rating.

## If I had more time

I would combine evidence from multiple reference sentences, then add tests for those cases.
