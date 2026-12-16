import { Genesis8Provider } from "../genesis8"
import type { SearchOptions } from "../../types/provider"

/** Genesis 9: coverage retrieval (hybrid + session expansion + lexical sweep)
 *  with the Genesis-8 reader prompt.  Dev-only until conv-41 validates it. */
export class Genesis9Provider extends Genesis8Provider {
  name = "genesis9"

  async search(query: string, options: SearchOptions): Promise<unknown[]> {
    if (!this.openai) throw new Error("Provider not initialized")
    const embeddingModel = this.openai.embedding("text-embedding-3-small")
    const { embed } = await import("ai")
    const { embedding } = await embed({ model: embeddingModel, value: query })
    const limit = options.limit || 20
    return this.searchEngine.coverageSearch(options.containerTag, embedding as number[], query, limit)
  }
}

export default Genesis9Provider
