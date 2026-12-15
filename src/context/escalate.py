"""Certified adaptive context: a two-tier reader for the fixed-share filter.

The outer layer is a *model-independent* memory policy over an exact numerical
reader. It progressively reads a stored log newest-first and stops the instant
additional admissible evidence cannot reverse the decision (the exact backward
certificate, Proposition 1). It returns the decision, the number of rows read,
and an escalation flag for the knife-edge case where no suffix certified.

Distinction preserved here and throughout:
  * decision stability (this certificate) -- guaranteed under the explicit
    filter assumptions, independent of any language model;
  * factual correctness -- not guaranteed by the certificate (Phase 1 negative
    calibration result); independent correctness estimation is a separate layer.
"""
from src.context.certificate import decide
from src.memory.filter import predict, update, emit


def certified_read(log, votes, reset=32):
    """Progressive backward read. Returns (decision, rows_read, escalated).

    `escalated` is True when the full log was scanned without a certificate,
    i.e. the decision is knife-edge and a stronger reader or verification may
    be warranted. The decision is always identical to full forward replay.
    """
    decision, rows_read = decide(log, votes, reset)
    escalated = (rows_read == len(log))
    return decision, rows_read, escalated


class CertifiedContext:
    """External memory layer: warm posterior + certificate + escalation."""

    def __init__(self, k, reset=32):
        self.k = k
        self.reset = reset
        self.p = [1] * k          # warm forward state
        self.log = []             # raw likelihood rows

    def observe(self, votes, observed):
        row = emit(votes, observed)
        self.log.append(row)
        self.p = update(self.p, row, self.reset)

    def answer(self, votes):
        """Return (decision, posterior, rows_read, escalated)."""
        pr = predict(self.p, votes)[1]
        decision, rows_read, escalated = certified_read(self.log, votes, self.reset)
        return decision, pr, rows_read, escalated
