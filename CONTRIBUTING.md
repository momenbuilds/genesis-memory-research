# Contributing

This is a research log. Issues and reproducibility reports are welcome.

- Do not tune on the final evaluation questions or the sealed LongMemEval
  partition.
- Every paid experiment must be precommitted and stay under the ledger guard.
- Never commit credentials, caches or raw private data.
- Run `python -m unittest discover -s tests -q` before a pull request.
- Keep negative results; do not delete failed runs.
