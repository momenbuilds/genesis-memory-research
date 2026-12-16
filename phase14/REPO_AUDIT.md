# Public repository audit (Phase 14)

Repository: https://github.com/momenbuilds/genesis-memory-research

## Findings and remediation

| issue | finding | action |
|---|---|---|
| Root README missing | confirmed by external inspection | added professional `README.md` |
| Root LICENSE missing | confirmed | added `LICENSE` with all-rights-reserved text; **no OSS license applied** |
| Citation metadata missing | none | added `CITATION.cff` with owner-confirmed name/email, no invented affiliation |
| Contribution/security policy missing | none | added `CONTRIBUTING.md`, `SECURITY.md` |
| No CI | none | added offline GitHub Actions workflow (unittest, compileall, SDK example) |
| SDK example missing | none | added `sdk/genesis_memory.py` and `examples/minimal_memory_sdk.py` |
| Paper not clearly a draft | PDF existed under `phase13/` | added `paper/` with explicit "not submitted" README |
| Research navigation | phase directories only | added `research/README.md` |
| Secrets in tree | no API keys, tokens or private keys found in current files | none required |
| Secrets in Git history | no private-key/API-key pattern found by `git grep` across all commits | none required; no revocation needed |
| Private project data | none identified; records are synthetic/public benchmark conversations | none required |
| Benchmark licensing | LoCoMo is CC BY-NC 4.0; LongMemEval and MemoryBench are MIT | added `THIRD_PARTY_NOTICES.md`; kept attribution and non-commercial terms |
| Raw benchmark excerpts in logs | LoCoMo turns/questions appear in run records | covered by CC BY-NC for non-commercial research; notice added |
| Third-party binary | Supermemory server binary is not committed | none required |

## License decision

The owner has not authorized an open-source license. `LICENSE` therefore grants
no rights beyond inspection. Applying MIT/Apache/CC-BY to the project code
requires explicit owner approval.

## Residual risk

- LoCoMo's CC BY-NC terms forbid commercial redistribution; downstream users
  must keep the attribution and non-commercial restriction.
- GitHub search cannot prove the absence of secrets in every historical blob;
  the scan covered common key and private-key patterns and found none.
- Run logs are large and contain benchmark text. If a stricter data policy is
  required, replace logs with hashes plus derived metrics.
