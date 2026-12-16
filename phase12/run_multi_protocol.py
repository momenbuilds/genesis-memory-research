"""Dry-run/printer for the precommitted multi-conversation protocol.

This script does not spend money.  It refuses to execute unless the caller
explicitly raises the budget cap; the full protocol is unaffordable under the
remaining guard (see MULTI_CONVERSATION_PROTOCOL.md).
"""
import json, sys
from pathlib import Path

P = json.load(open(Path(__file__).resolve().parent / "multi_conversation_protocol.json"))


def main():
    print("frozen protocol:", ", ".join(P["conversations"]))
    print("systems:", ", ".join(P["systems"]), "questions/conversation:", len(P["qa_indices"]))
    print("projected cost (two systems): $%.2f; guard at freeze: $%.4f"
          % (P["projected_cost_usd"]["two_systems"], P["guard_at_freeze_usd"]))
    for conv in P["conversations"]:
        print(f"  sample={conv} qa={P['qa_indices'][0]}..{P['qa_indices'][-1]} "
              f"runs=mb-p12-multi-{conv}-{{genesis7,genesis_c}}")
    if "--execute" in sys.argv:
        raise SystemExit("refusing: full protocol exceeds the remaining ledger guard")
    print("dry run only; no commands executed")


if __name__ == "__main__":
    main()
