import { embedMany, embed } from "ai"
import { createHash } from "crypto"
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "fs"
import { join } from "path"
import { createOpenAI } from "@ai-sdk/openai"
import type {
  Provider, ProviderConfig, IngestOptions, IngestResult, SearchOptions, IndexingProgressCallback,
} from "../../types/provider"
import type { UnifiedSession } from "../../types/unified"
import { logger } from "../../utils/logger"
import { HybridSearchEngine } from "./search"
import type { Chunk } from "./search"

/** Genesis provider: turn-level documents with dates, equal-weight hybrid
 *  (BM25 + dense, min-max), top-k retrieval. This is the Phase-7 "turn"
 *  arm (turn-level hybrid top-20) exposed through the MemoryBench Provider API.
 *  Embeddings use the OpenAI-compatible endpoint (Experiential Labs via
 *  OPENAI_BASE_URL). No memory-extraction LLM calls. */
const EMBEDDING_MODEL = "text-embedding-3-small"
const EMBEDDING_BATCH_SIZE = 16
const EMBED_CACHE = process.env.GENESIS_EMBED_CACHE || join(process.cwd(), "..", ".genesis-cache", "embed-cache")

function cachePath(text: string): string {
  const h = createHash("sha256").update(EMBEDDING_MODEL).update("\0").update(text).digest("hex")
  return join(EMBED_CACHE, h + ".json")
}

function cachedVector(text: string): number[] | null {
  const p = cachePath(text)
  if (!existsSync(p)) return null
  try {
    return JSON.parse(readFileSync(p, "utf8")) as number[]
  } catch {
    return null
  }
}

function saveVector(text: string, vector: number[]): void {
  mkdirSync(EMBED_CACHE, { recursive: true })
  writeFileSync(cachePath(text), JSON.stringify(vector))
}

async function embedCached(model: ReturnType<ReturnType<typeof createOpenAI>["embedding"]>, texts: string[]): Promise<number[][]> {
  const out: (number[] | null)[] = texts.map(cachedVector)
  const missing = texts.map((t, i) => (out[i] === null ? i : -1)).filter((i) => i >= 0)
  if (missing.length) {
    const values = missing.map((i) => texts[i])
    const { embeddings } = await embedMany({ model, values })
    missing.forEach((idx, j) => {
      const vector = embeddings[j] as number[]
      out[idx] = vector
      saveVector(texts[idx], vector)
    })
  }
  return out as number[][]
}

export class Genesis7Provider implements Provider {
  name = "genesis7"
  prompts = { formatContext: (context: unknown[]): string => (context as {content:string}[]).map((r) => r.content).join("\n") }
  private openai: ReturnType<typeof createOpenAI> | null = null
  private searchEngine = new HybridSearchEngine()

  async initialize(config: ProviderConfig): Promise<void> {
    if (!config.apiKey) throw new Error("Genesis provider requires OPENAI_API_KEY (embeddings)")
    this.openai = createOpenAI({ apiKey: config.apiKey })
  }

  async ingest(sessions: UnifiedSession[], options: IngestOptions): Promise<IngestResult> {
    if (!this.openai) throw new Error("Provider not initialized")
    const chunks: Chunk[] = []
    for (const session of sessions) {
      const date = (session.metadata?.date as string) || undefined
      const speakerA = session.metadata?.speakerA as string | undefined
      const speakerB = session.metadata?.speakerB as string | undefined
      session.messages.forEach((msg, m) => {
        const speaker = msg.speaker || (msg.role === "user" ? (speakerA ?? "user") : (speakerB ?? "assistant"))
        const content = `[${date ?? "unknown date"}] ${speaker}: ${msg.content}`
        chunks.push({
          id: `${options.containerTag}-${session.sessionId}-turn-${m}`,
          content, sessionId: session.sessionId, chunkIndex: m, embedding: [], date,
          metadata: session.metadata,
        })
      })
    }
    const embeddingModel = this.openai.embedding(EMBEDDING_MODEL)
    for (let i = 0; i < chunks.length; i += EMBEDDING_BATCH_SIZE) {
      const batch = chunks.slice(i, i + EMBEDDING_BATCH_SIZE)
      const vectors = await embedCached(embeddingModel, batch.map((c) => c.content))
      batch.forEach((c, j) => { c.embedding = vectors[j] })
    }
    this.searchEngine.addChunks(options.containerTag, chunks)
    logger.info(`Genesis ingested ${sessions.length} session(s) as ${chunks.length} turn chunks`)
    return { documentIds: chunks.map((c) => c.id) }
  }

  async awaitIndexing(result: IngestResult, _containerTag: string, onProgress?: IndexingProgressCallback): Promise<void> {
    onProgress?.({ completedIds: result.documentIds, failedIds: [], total: result.documentIds.length })
  }

  async search(query: string, options: SearchOptions): Promise<unknown[]> {
    if (!this.openai) throw new Error("Provider not initialized")
    const embeddingModel = this.openai.embedding(EMBEDDING_MODEL)
    const [queryEmbedding] = await embedCached(embeddingModel, [query])
    const limit = options.limit || 20
    return this.searchEngine.search(options.containerTag, queryEmbedding, query, limit)
  }

  async clear(containerTag: string): Promise<void> {
    this.searchEngine.clear(containerTag)
  }
}

export default Genesis7Provider
