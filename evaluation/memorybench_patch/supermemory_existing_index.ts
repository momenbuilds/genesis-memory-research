import type {
  Provider,
  ProviderConfig,
  IngestOptions,
  IngestResult,
  SearchOptions,
  IndexingProgressCallback,
} from "../../types/provider"
import type { UnifiedSession } from "../../types/unified"
import { SUPERMEMORY_PROMPTS } from "../supermemory/prompts"
import { logger } from "../../utils/logger"

/**
 * Read-only arm over the already-populated, self-hosted Supermemory store.
 *
 * Earlier store ingestion filled one namespace per conversation (`locomo0` =
 * conv-26, `locomo1` = conv-30, `locomo2` = conv-41). This provider never posts
 * a document: ingest returns the session ids only, indexing is a no-op, and
 * search calls the local `/ns/{namespace}/search` endpoint of that existing
 * store. Results are rendered by Supermemory's own formatter so the reader and
 * judge are identical to the published MemoryBench Supermemory provider.
 */
const NAMESPACE_BY_SAMPLE: Record<string, string> = {
  "conv-26": "locomo0",
  "conv-30": "locomo1",
  "conv-41": "locomo2",
  "conv-42": "locomo3",
  "conv-43": "locomo4",
  "conv-44": "locomo5",
  "conv-47": "locomo6",
  "conv-48": "locomo7",
  "conv-49": "locomo8",
  "conv-50": "locomo9",
}

function namespaceFor(containerTag: string): string {
  for (const [sample, namespace] of Object.entries(NAMESPACE_BY_SAMPLE)) {
    if (containerTag.startsWith(sample)) return namespace
  }
  throw new Error(
    `supermemory_existing: no existing namespace for container '${containerTag}' ` +
      `(known: ${Object.keys(NAMESPACE_BY_SAMPLE).join(", ")})`
  )
}

export class SupermemoryExistingProvider implements Provider {
  name = "supermemory_existing"
  prompts = { formatContext: SUPERMEMORY_PROMPTS.formatContext }
  private apiKey = ""
  private baseUrl = "http://localhost:6767"

  async initialize(config: ProviderConfig): Promise<void> {
    if (!config.apiKey) throw new Error("SUPERMEMORY_API_KEY is not set")
    this.apiKey = config.apiKey
    if (config.baseUrl) this.baseUrl = config.baseUrl.replace(/\/+$/, "")
  }

  async ingest(
    sessions: UnifiedSession[],
    options: IngestOptions
  ): Promise<IngestResult> {
    const namespace = namespaceFor(options.containerTag)
    logger.info(
      `supermemory_existing: reusing namespace ${namespace}; ${sessions.length} document(s) will not be re-ingested`
    )
    return { documentIds: sessions.map((session) => session.sessionId) }
  }

  async awaitIndexing(
    result: IngestResult,
    _containerTag: string,
    onProgress?: IndexingProgressCallback
  ): Promise<void> {
    onProgress?.({
      completedIds: result.documentIds,
      failedIds: [],
      total: result.documentIds.length,
    })
  }

  async search(query: string, options: SearchOptions): Promise<unknown[]> {
    const namespace = namespaceFor(options.containerTag)
    const response = await fetch(
      `${this.baseUrl}/ns/${namespace}/search`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${this.apiKey}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          query,
          limit: options.limit ?? 30,
          threshold: options.threshold,
        }),
      }
    )
    if (!response.ok) {
      const body = await response.text()
      throw new Error(
        `supermemory_existing search failed (${response.status}): ${body.slice(0, 300)}`
      )
    }
    const data = (await response.json()) as { results?: unknown[] }
    return data.results ?? []
  }

  async clear(_containerTag: string): Promise<void> {
    logger.warn("supermemory_existing: clear is a no-op; the existing store is read-only")
  }
}

export default SupermemoryExistingProvider
