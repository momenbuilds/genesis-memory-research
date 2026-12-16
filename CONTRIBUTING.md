# Contributing

This is a research log. Issues and reproducibility reports are welcome.

- Do not tune on the frozen six LoCoMo conversations or on the sealed
  LongMemEval indices; see `phase14/EXPOSURE_LOG.md`.
- Every paid experiment must be precommitted and stay under the ledger guard.
- Never commit credentials, caches or raw private data.
- Run `python -m unittest discover -s tests -q` before a pull request.
- Keep negative results; do not delete failed runs.
