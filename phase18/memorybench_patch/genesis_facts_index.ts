import { embedMany } from "ai"
import { createHash } from "crypto"
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "fs"
import { join } from "path"
import { createOpenAI } from "@ai-sdk/openai"
import type { IngestOptions, IngestResult, SearchOptions } from "../../types/provider"
import type { UnifiedSession } from "../../types/unified"
import { logger } from "../../utils/logger"
import { Genesis7Provider } from "../genesis7"
import { HybridSearchEngine } from "../genesis7/search"
import type { Chunk, SearchResult } from "../genesis7/search"

/** Genesis "facts" arm (Phase-18 tournament arm C): a fact index built from
 *  the Phase-18 extraction artifact, searched first, with the parent turn-level
 *  hybrid index as lexical fallback. Facts never mix into the raw-turn container.
 *  Same embedding endpoint and cache as the parent provider. */

const EMBEDDING_MODEL = "text-embedding-3-small"
const EMBEDDING_BATCH_SIZE = 16
const EMBED_CACHE = process.env.GENESIS_EMBED_CACHE || join(process.cwd(), "..", ".genesis-cache", "embed-cache")
const FACTS_DIR = process.env.GENESIS_FACTS_DIR || join(process.cwd(), "..", "phase18", "data", "facts")
const DEFAULT_MIN_SCORE = 0.3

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

interface ArtifactFact {
  subject?: string
  predicate?: string
  object?: string
  speaker?: string
  time?: string
  negated?: boolean
  modality?: string
  confidence?: number
  supported?: boolean
  speaker_ok?: boolean
  sessionId?: string
  turnIndex?: number
  dia_id?: string
}

interface ArtifactTurn {
  turn_index: number
  dia_id?: string
  facts?: ArtifactFact[]
}

interface ArtifactSession {
  session_id: string
  session_index?: number
  date?: string
  date_formatted?: string
  turns?: ArtifactTurn[]
}

interface ArtifactConversation {
  sample_id: string
  sessions: Record<string, ArtifactSession>
}

interface Artifact {
  conversations: Record<string, ArtifactConversation>
}

const artifacts = new Map<string, ArtifactConversation | null>()

function loadConversation(sampleId: string): ArtifactConversation | null {
  const hit = artifacts.get(sampleId)
  if (hit !== undefined) return hit
  const path = join(FACTS_DIR, `${sampleId}.json`)
  let conv: ArtifactConversation | null = null
  if (existsSync(path)) {
    try {
      const artifact = JSON.parse(readFileSync(path, "utf8")) as Artifact
      conv = artifact.conversations?.[sampleId] ?? null
    } catch (err) {
      logger.warn(`genesis_facts: failed to read ${path}`, { error: String(err) })
      conv = null
    }
  }
  artifacts.set(sampleId, conv)
  return conv
}

function sampleIdOf(session: UnifiedSession): string | null {
  const m = /^(.*)-session_\d+$/.exec(session.sessionId)
  return m ? m[1] : null
}

function factChunk(containerTag: string, session: ArtifactSession, turn: ArtifactTurn, fact: ArtifactFact, idx: number): Chunk | null {
  const subject = (fact.subject ?? "").trim()
  const predicate = (fact.predicate ?? "").trim()
  const object = (fact.object ?? "").trim()
  if (!object) return null
  const date = session.date
  const dateLabel = session.date_formatted || date || "unknown date"
  const body = [subject, predicate, object].filter(Boolean).join(" ")
  const content = `[${dateLabel}] ${fact.negated ? "NOT: " : ""}${body}`.replace(/\s+/g, " ").trim()
  const sessionId = fact.sessionId || session.session_id
  const turnIndex = fact.turnIndex ?? turn.turn_index
  return {
    id: `${containerTag}-fact-${sessionId}-${turnIndex}-${idx}`,
    content,
    sessionId,
    chunkIndex: turnIndex,
    embedding: [],
    date,
    metadata: {
      kind: "fact",
      speaker: fact.speaker,
      time: fact.time,
      negated: fact.negated ?? false,
      modality: fact.modality,
      confidence: fact.confidence,
      sessionId,
      dia_id: fact.dia_id ?? turn.dia_id,
    },
  }
}

export class GenesisFactsProvider extends Genesis7Provider {
  name = "genesis_facts"
  private factEngine = new HybridSearchEngine()

  async ingest(sessions: UnifiedSession[], options: IngestOptions): Promise<IngestResult> {
    const raw = await super.ingest(sessions, options)
    const sampleIds = new Set<string>()
    for (const session of sessions) {
      const id = sampleIdOf(session)
      if (id) sampleIds.add(id)
    }
    if (sampleIds.size !== 1) {
      logger.warn("genesis_facts: expected exactly one sample id; fact index skipped", { sampleIds: [...sampleIds] })
      return raw
    }
    const [sampleId] = [...sampleIds]
    const conv = loadConversation(sampleId)
    if (!conv) {
      logger.warn(`genesis_facts: no fact artifact for ${sampleId}; raw turns only`)
      return raw
    }
    const chunks: Chunk[] = []
    const wanted = new Set(sessions.map((session) => session.sessionId))
    for (const session of Object.values(conv.sessions)) {
      if (!wanted.has(session.session_id)) continue
      const sessionTurns = session.turns ?? []
      for (const turn of sessionTurns) {
        ;(turn.facts ?? []).forEach((fact, idx) => {
          const chunk = factChunk(options.containerTag, session, turn, fact, idx)
          if (chunk) chunks.push(chunk)
        })
      }
    }
    if (!chunks.length) {
      logger.warn(`genesis_facts: artifact for ${sampleId} has no facts; raw turns only`)
      return raw
    }
    if (!this.openai) throw new Error("Provider not initialized")
    const embeddingModel = this.openai.embedding(EMBEDDING_MODEL)
    for (let i = 0; i < chunks.length; i += EMBEDDING_BATCH_SIZE) {
      const batch = chunks.slice(i, i + EMBEDDING_BATCH_SIZE)
      const vectors = await embedCached(embeddingModel, batch.map((c) => c.content))
      batch.forEach((c, j) => { c.embedding = vectors[j] })
    }
    this.factEngine.addChunks(this.factTag(options.containerTag), chunks)
    logger.info(`Genesis facts ingested ${chunks.length} fact chunks for ${sampleId}`)
    return { documentIds: [...raw.documentIds, ...chunks.map((c) => c.id)], taskIds: raw.taskIds }
  }

  async search(query: string, options: SearchOptions): Promise<unknown[]> {
    if (!this.openai) throw new Error("Provider not initialized")
    const embeddingModel = this.openai.embedding(EMBEDDING_MODEL)
    const [queryEmbedding] = await embedCached(embeddingModel, [query])
    const limit = options.limit || 20
    const facts = this.factEngine.search(this.factTag(options.containerTag), queryEmbedding, query, limit) as SearchResult[]
    const envGate = process.env.GENESIS_FACTS_MIN_SCORE
    const gate = options.threshold ?? (envGate !== undefined ? Number(envGate) : DEFAULT_MIN_SCORE)
    if (facts.length && facts[0].score >= gate) return facts
    return this.searchEngine.coverageSearch(options.containerTag, queryEmbedding, query, limit)
  }

  async clear(containerTag: string): Promise<void> {
    await super.clear(containerTag)
    this.factEngine.clear(this.factTag(containerTag))
  }

  private factTag(containerTag: string): string {
    return `${containerTag}::facts`
  }
}

export default GenesisFactsProvider
