# Symbols and terms

|Symbol or term|Meaning|
|---|---|
|i, t, j, h|Observation index, history length, rule index and summation index. In a set comparison i and j index two missing rows.|
|K, x, y|Number of rules, vector of votes and target bit. The observed label can be corrupted.|
|R, r|Match multiplier and reciprocal reset probability, normally 9 and 32.|
|e, D, I, 1|Evidence vector, corresponding diagonal matrix, identity matrix and vector of ones. Bold 1 with braces denotes an indicator.|
|T, superscript T|Transition and transpose. The code scales the transition by Kr.|
|p, a|Normalized predictive weights and chosen action. In a Brier score p is the predicted probability of one.|
|d, b, v|Current signed contrast, projected contrast and a generic vector. In the learning equations v is the slow distribution.|
|ℓ, u|Lower and upper vectors. In the leader update u is a score.|
|L, S, V, Δ|Rows fetched, selected evidence, binary utility and change after adding one item.|
|s, ρ, z, α, θ|Signed match or mixture fraction depending on equation, decay, instantaneous posterior, share fraction and slow update rate.|
|g, G, B, N|Cluster index, number of clusters, bootstrap draws and full replay count.|
|Cold, warm, checkpoint|No current state, current state and a reusable intermediate state.|
|Fidelity, accuracy|Agreement with a reference program and agreement with the task label.|
|XOR|One if an odd number of selected bits are one.|
|BM25, IDF|Lexical scoring using word frequency, document length and term rarity. IDF is inverse document frequency. [Exact choices](../benchmarks/public/PROTOCOL.md).|
|Brier, p95|Mean squared probabilistic error and 95th percentile.|
|O(K)|Work or space bounded by a constant times K as K grows, under the stated cost model.|
