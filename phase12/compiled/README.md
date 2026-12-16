# Compiled mathematics (Phase 12)

Tectonic 0.17 CPU was used (external binary, not archived):

```
tectonic --keep-logs --outdir phase12/compiled VERIFIED_PROOFS.tex
tectonic --keep-logs --outdir phase12/compiled MEMORY_FORMATION_MATHEMATICS.tex
tectonic --keep-logs --outdir phase12/compiled MATHEMATICAL_CONTRIBUTIONS.tex
tectonic --keep-logs --outdir phase12/compiled phase12/compiled/wrap_phase4_derivations.tex
tectonic --keep-logs --outdir phase12/compiled phase12/compiled/wrap_phase5_derivations.tex
tectonic --keep-logs --outdir phase12/compiled phase12/compiled/wrap_phase6_audit.tex
```

The phase4/5/6 sources are include-only fragments; `wrap_*.tex` provide a
minimal preamble.  The three main documents compile with no undefined
references or errors.  Remaining warnings are overfull boxes only.
