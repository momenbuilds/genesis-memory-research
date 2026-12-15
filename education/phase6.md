# What Phase 6 asks

Imagine you ask an assistant how much you gave to charity this year. One chat records a donation of $30. Another corrects it to $20. A third mentions a separate $10 gift. Finding the first chat is relevant. Adding every dollar amount gives the wrong answer. Getting $30 requires identifying which messages concern the same event, applying the correction and knowing that the list is complete.

## For an engineer

The previous filter answered a binary question about a reader's internal state. Genesis v4 solves a different problem. Given the ranked messages in ten chats, choose twenty. Each gets a score from its own rank, the chat rank and speaker. A consecutive pair or triple gets extra credit because a reply can explain what “that one” meant. A dynamic program tries both taking and skipping each message. It keeps the best result for each budget spent and the length of the selected run, capped at two. The [ablation](../phase6/v4.py) disables the bonuses. Holding the rest fixed lets us ask whether those extra relationships helped.

The risk is easy to see. A reply saying “thanks” can take the place of a separate donation. Context from another session earns no adjacency bonus. The score knows nothing about donations or arithmetic. The proof establishes that we maximize a particular score. Only the experiment tests usefulness.

## Why a certificate sometimes works

The separate [engine](../phase6/engine.py) starts with explicit event keys, revision numbers and quantities. Later revisions replace older ones. Duplicate reports agree. Conflicting latest values leave a dispute. Suppose the total is 3 plus a missing number from 0 to 4. It lies between 3 and 7. At least 3 is guaranteed. At least 8 is impossible. At least 5 cannot be determined. If another event might exist, a negative answer may become wrong. The program declines to certify an open inventory.

In [the proof](../mathematics/phase6.tex), x means a selected turn, w its score, B the turn budget, and c the two bonus coefficients. A product of zero-or-one choices equals one only when every member is present. L and H denote the smallest and largest possible totals. A threshold is the line the total must cross. Independence means that all allowed combinations are possible, with no hidden global constraint. It does not mean that eyewitnesses are statistically independent.

## What a result means

An accuracy comparison is paired because both readers face the same questions. A win on one question and a loss on another can cancel. The interval resamples pairs. Shared histories can make even that interval too narrow. Tokens here measure the reader's workload. They omit index construction, which is heavier for systems embedding every turn. An answer omitted because the model ran out of output tokens is an operational failure but does not tell us whether its arithmetic was wrong.
