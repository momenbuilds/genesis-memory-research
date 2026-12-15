import { embedMany, embed } from "ai"
import { createOpenAI } from "@ai-sdk/openai"
import type {
  Provider, ProviderConfig, IngestOptions, IngestResult, SearchOptions, IndexingProgressCallback,
} from "../../types/provider"
import type { UnifiedSession } from "../../types/unified"
import { HybridSearchEngine } from "./search"
import type { Chunk } from "./search"

/** Genesis v6 provider.
 *  New mechanism: coverage-aware evidence selection.
 *  - turn-level hybrid ranking (0.5/0.5 BM25+dense), same index as `genesis`;
 *  - primary turns chosen with a per-session cap (diversity: more sessions);
 *  - neighbouring turns around top picks added (dialogue context);
 *  - results returned in chronological order, rendered as compact
 *    "[date] speaker: text" lines (formatContext). */
const EMBEDDING_MODEL = "text-embedding-3-small"
const EMBEDDING_BATCH_SIZE = 100

type SearchResult = {
  content: string; score: number; vectorScore: number; bm25Score: number;
  sessionId: string; chunkIndex: number; date?: string; metadata?: Record<string, unknown>;
}

export class Genesis6Provider implements Provider {
  name = "genesis6"
  private openai: ReturnType<typeof createOpenAI> | null = null
  private searchEngine = new HybridSearchEngine()
  private bySession = new Map<string, Map<string, Map<number, Chunk>>>()
  prompts = {
    formatContext: (context: unknown[]): string =>
      (context as SearchResult[]).map((r) => r.content).join("\n"),
  }

  async initialize(config: ProviderConfig): Promise<void> {
    if (!config.apiKey) throw new Error("Genesis6 provider requires OPENAI_API_KEY (embeddings)")
    this.openai = createOpenAI({ apiKey: config.apiKey })
  }

  async ingest(sessions: UnifiedSession[], options: IngestOptions): Promise<IngestResult> {
    if (!this.openai) throw new Error("Provider not initialized")
    const chunks: Chunk[] = []
    const tag = options.containerTag
    if (!this.bySession.has(tag)) this.bySession.set(tag, new Map())
    const sess = this.bySession.get(tag)!
    for (const session of sessions) {
      const date = (session.metadata?.date as string) || undefined
      const speakerA = session.metadata?.speakerA as string | undefined
      const speakerB = session.metadata?.speakerB as string | undefined
      const m = new Map<number, Chunk>()
      session.messages.forEach((msg, idx) => {
        const speaker = msg.speaker || (msg.role === "user" ? (speakerA ?? "user") : (speakerB ?? "assistant"))
        const content = `[${date ?? "unknown date"}] ${speaker}: ${msg.content}`
        const chunk: Chunk = {
          id: `${tag}-${session.sessionId}-turn-${idx}`, content, sessionId: session.sessionId,
          chunkIndex: idx, embedding: [], date, metadata: session.metadata,
        }
        chunks.push(chunk); m.set(idx, chunk)
      })
      sess.set(session.sessionId, m)
    }
    const embeddingModel = this.openai.embedding(EMBEDDING_MODEL)
    for (let i = 0; i < chunks.length; i += EMBEDDING_BATCH_SIZE) {
      const batch = chunks.slice(i, i + EMBEDDING_BATCH_SIZE)
      const { embeddings } = await embedMany({ model: embeddingModel, values: batch.map((c) => c.content) })
      batch.forEach((c, j) => { c.embedding = embeddings[j] })
    }
    this.searchEngine.addChunks(tag, chunks)
    return { documentIds: chunks.map((c) => c.id) }
  }

  async awaitIndexing(result: IngestResult, _tag: string, onProgress?: IndexingProgressCallback): Promise<void> {
    onProgress?.({ completedIds: result.documentIds, failedIds: [], total: result.documentIds.length })
  }

  private asResult(c: Chunk): SearchResult {
    return { content: c.content, score: 0, vectorScore: 0, bm25Score: 0, sessionId: c.sessionId, chunkIndex: c.chunkIndex, date: c.date, metadata: c.metadata }
  }

  async search(query: string, options: SearchOptions): Promise<unknown[]> {
    if (!this.openai) throw new Error("Provider not initialized")
    const tag = options.containerTag
    const embeddingModel = this.openai.embedding(EMBEDDING_MODEL)
    const { embedding: queryEmbedding } = await embed({ model: embeddingModel, value: query })
    const K = options.limit || 30
    const all = this.searchEngine.search(tag, queryEmbedding, query, 400)
    const key = (r: SearchResult) => `${r.sessionId}#${r.chunkIndex}`
    const picked: SearchResult[] = []
    const seen = new Set<string>()
    const perSession = new Map<string, number>()
    // pass A: diverse primary picks (cap 2 per session), reserving 8 slots for neighbours
    const primaryBudget = Math.max(1, K - 8)
    const CAP = 2
    for (const r of all) {
      if (picked.length >= primaryBudget) break
      const c = perSession.get(r.sessionId) || 0
      if (c >= CAP) continue
      picked.push(r); seen.add(key(r)); perSession.set(r.sessionId, c + 1)
    }
    // pass B: neighbours (prev/next turn in the same session) of the top picks
    const sess = this.bySession.get(tag)
    for (const r of picked.slice(0, 6)) {
      const m = sess?.get(r.sessionId)
      for (const d of [-1, 1]) {
        if (picked.length >= K) break
        const nb = m?.get(r.chunkIndex + d)
        if (nb && !seen.has(key(this.asResult(nb)))) {
          const res = this.asResult(nb)
          picked.push(res); seen.add(key(res))
        }
      }
    }
    // pass C: fill remaining by rank
    for (const r of all) {
      if (picked.length >= K) break
      if (!seen.has(key(r))) { picked.push(r); seen.add(key(r)) }
    }
    // chronological order
    picked.sort((a, b) =>
      (a.date || "").localeCompare(b.date || "") ||
      a.sessionId.localeCompare(b.sessionId) ||
      a.chunkIndex - b.chunkIndex)
    return picked
  }

  async clear(containerTag: string): Promise<void> {
    this.searchEngine.clear(containerTag)
    this.bySession.delete(containerTag)
  }
}

export default Genesis6Provider
