import {
  existsSync,
  readFileSync,
  writeFileSync,
  mkdirSync,
  rmSync,
  readdirSync,
  cpSync,
  renameSync,
  unlinkSync,
} from "fs"
import { join } from "path"
import { createHash } from "crypto"
import type {
  RunCheckpoint,
  QuestionCheckpoint,
  PhaseStatus,
  PhaseId,
  RunStatus,
  SamplingConfig,
} from "../types/checkpoint"
import type { ConcurrencyConfig } from "../types/concurrency"
import { PHASE_ORDER } from "../types/checkpoint"
import { logger } from "../utils/logger"

const RUNS_DIR = "./data/runs"

const DEDUPE_MIN_LEN = 64
const DEDUPE_MARKER = "__dedupedIds__"
const DEDUPE_BLOCK = "__dedupe"

function isPrimitiveArray(arr: unknown[]): arr is (string | number)[] {
  for (const v of arr) {
    if (typeof v !== "string" && typeof v !== "number") return false
  }
  return true
}

function primitiveArrayKey(arr: (string | number)[]): string {
  return createHash("sha1")
    .update(`${arr.length}\u0000${arr.join("\u0001")}`)
    .digest("hex")
}

function compactValue(
  value: unknown,
  tables: Record<string, unknown[]>,
  seen: WeakSet<object>
): unknown {
  if (value === null || typeof value !== "object") return value
  if (Array.isArray(value)) {
    if (value.length >= DEDUPE_MIN_LEN && isPrimitiveArray(value)) {
      const id = primitiveArrayKey(value)
      if (tables[id]) return { [DEDUPE_MARKER]: id }
      tables[id] = value
      return value
    }
    return value.map((item) => compactValue(item, tables, seen))
  }
  if (seen.has(value as object)) return value
  seen.add(value as object)
  const out: Record<string, unknown> = {}
  for (const [k, v] of Object.entries(value as Record<string, unknown>)) {
    out[k] = compactValue(v, tables, seen)
  }
  return out
}

function expandValue(value: unknown, tables: Record<string, unknown[]>): unknown {
  if (value === null || typeof value !== "object") return value
  if (Array.isArray(value)) {
    for (let i = 0; i < value.length; i++) value[i] = expandValue(value[i], tables)
    return value
  }
  const obj = value as Record<string, unknown>
  const keys = Object.keys(obj)
  if (keys.length === 1 && keys[0] === DEDUPE_MARKER && typeof obj[DEDUPE_MARKER] === "string") {
    const table = tables[obj[DEDUPE_MARKER] as string]
    if (table) return table
  }
  for (const k of keys) obj[k] = expandValue(obj[k], tables)
  return obj
}

export class CheckpointManager {
  private basePath: string
  private saveLock = new Map<
    string,
    {
      checkpoint: RunCheckpoint
      dirty: boolean
      busy: boolean
      error: unknown
      promise: Promise<void> | null
    }
  >()

  constructor(basePath: string = RUNS_DIR) {
    this.basePath = basePath
  }

  getRunPath(runId: string): string {
    return join(this.basePath, runId)
  }

  getCheckpointPath(runId: string): string {
    return join(this.getRunPath(runId), "checkpoint.json")
  }

  getResultsDir(runId: string): string {
    return join(this.getRunPath(runId), "results")
  }

  exists(runId: string): boolean {
    return existsSync(this.getCheckpointPath(runId))
  }

  load(runId: string): RunCheckpoint | null {
    const path = this.getCheckpointPath(runId)
    if (!existsSync(path)) return null

    try {
      const data = readFileSync(path, "utf8")
      const parsed = JSON.parse(data) as Record<string, unknown>
      const dedupe = parsed[DEDUPE_BLOCK] as { v?: number; tables?: Record<string, unknown[]> } | undefined
      if (dedupe && dedupe.v === 1 && dedupe.tables) {
        delete parsed[DEDUPE_BLOCK]
        expandValue(parsed, dedupe.tables)
      }
      return parsed as unknown as RunCheckpoint
    } catch (e) {
      logger.warn(`Failed to load checkpoint: ${e}`)
      return null
    }
  }

  save(checkpoint: RunCheckpoint): void {
    const runId = checkpoint.runId
    let state = this.saveLock.get(runId)
    if (!state) {
      state = { checkpoint, dirty: false, busy: false, error: null, promise: null }
      this.saveLock.set(runId, state)
    }
    // Coalesce: if a save is already in flight, only one follow-up write of the
    // latest checkpoint state is queued, instead of one full serialization per
    // save() call (concurrent questions called save() dozens of times each).
    state.checkpoint = checkpoint
    state.dirty = true
    if (state.busy) return

    state.busy = true
    const self = state
    self.promise = (async () => {
      try {
        while (self.dirty) {
          self.dirty = false
          const snapshot = self.checkpoint
          await this._performSave(snapshot)
        }
        self.busy = false
        if (this.saveLock.get(runId) === self) this.saveLock.delete(runId)
      } catch (e) {
        self.error = e
        self.busy = false
        if (this.saveLock.get(runId) === self) this.saveLock.delete(runId)
        throw e
      }
    })()
    // Never crash an unawaited save; flush() rethrows the stored error.
    self.promise.catch(() => {})
  }

  private async _performSave(checkpoint: RunCheckpoint): Promise<void> {
    const runPath = this.getRunPath(checkpoint.runId)
    const path = this.getCheckpointPath(checkpoint.runId)
    const tempPath = path + ".tmp"

    if (!existsSync(runPath)) {
      mkdirSync(runPath, { recursive: true })
    }

    checkpoint.updatedAt = new Date().toISOString()

    let lastError: any

    // Windows often locks files briefly (EPERM/EBUSY), so we retry a few times
    for (let attempt = 0; attempt < 5; attempt++) {
      try {
        const tables: Record<string, unknown[]> = {}
        const compacted = compactValue(checkpoint, tables, new WeakSet()) as Record<string, unknown>
        const payload =
          Object.keys(tables).length > 0
            ? { ...compacted, [DEDUPE_BLOCK]: { v: 1, tables } }
            : compacted
        writeFileSync(tempPath, JSON.stringify(payload))
        renameSync(tempPath, path)
        return // Success
      } catch (e: any) {
        lastError = e
        if (e.code !== "EPERM" && e.code !== "EBUSY") {
          break // Don't retry other errors
        }
        // Wait with exponential backoff: 50, 100, 200, 400, 800ms
        await new Promise((resolve) => setTimeout(resolve, 50 * Math.pow(2, attempt)))
      }
    }

    // If we get here, all retries failed or it was a non-retriable error
    try {
      unlinkSync(tempPath)
    } catch {}
    throw lastError
  }

  async flush(runId?: string): Promise<void> {
    for (;;) {
      const states = runId
        ? [this.saveLock.get(runId)].filter((s): s is NonNullable<typeof s> => !!s)
        : Array.from(this.saveLock.values())
      if (states.length === 0) return
      await Promise.all(states.map((s) => (s.promise ?? Promise.resolve()).catch(() => {})))
      for (const s of states) {
        if (s.error) throw s.error
      }
      if (runId ? !this.saveLock.has(runId) : this.saveLock.size === 0) return
    }
  }

  create(
    runId: string,
    provider: string,
    benchmark: string,
    judge: string,
    answeringModel: string,
    options?: {
      limit?: number
      sampling?: SamplingConfig
      targetQuestionIds?: string[]
      dataSourceRunId?: string
      status?: RunStatus
      concurrency?: ConcurrencyConfig
      providerConfig?: Record<string, unknown>
    }
  ): RunCheckpoint {
    const checkpoint: RunCheckpoint = {
      runId,
      dataSourceRunId: options?.dataSourceRunId || runId,
      status: options?.status || "initializing",
      provider,
      benchmark,
      judge,
      answeringModel,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      limit: options?.limit,
      sampling: options?.sampling,
      targetQuestionIds: options?.targetQuestionIds,
      concurrency: options?.concurrency,
      providerConfig: options?.providerConfig,
      questions: {},
    }

    const runPath = this.getRunPath(runId)
    const resultsDir = this.getResultsDir(runId)

    if (!existsSync(runPath)) {
      mkdirSync(runPath, { recursive: true })
    }
    if (!existsSync(resultsDir)) {
      mkdirSync(resultsDir, { recursive: true })
    }

    this.save(checkpoint)
    return checkpoint
  }

  delete(runId: string): void {
    const runPath = this.getRunPath(runId)
    if (existsSync(runPath)) {
      rmSync(runPath, { recursive: true })
      logger.info(`Deleted run: ${runPath}`)
    }
  }

  updateStatus(checkpoint: RunCheckpoint, status: RunStatus): void {
    checkpoint.status = status
    this.save(checkpoint)
  }

  listRuns(): string[] {
    if (!existsSync(this.basePath)) return []
    return readdirSync(this.basePath, { withFileTypes: true })
      .filter((d) => d.isDirectory())
      .map((d) => d.name)
      .sort()
  }

  initQuestion(
    checkpoint: RunCheckpoint,
    questionId: string,
    containerTag: string,
    metadata: {
      question: string
      groundTruth: string
      questionType: string
      questionDate?: string
    }
  ): void {
    if (!checkpoint.questions[questionId]) {
      checkpoint.questions[questionId] = {
        questionId,
        containerTag,
        question: metadata.question,
        groundTruth: metadata.groundTruth,
        questionType: metadata.questionType,
        questionDate: metadata.questionDate,
        phases: {
          ingest: { status: "pending", completedSessions: [] },
          indexing: { status: "pending" },
          search: { status: "pending" },
          answer: { status: "pending" },
          evaluate: { status: "pending" },
        },
      }
    }
  }

  updateSessions(
    checkpoint: RunCheckpoint,
    questionId: string,
    sessions: Array<{ sessionId: string; date?: string; messageCount: number }>
  ): void {
    const q = checkpoint.questions[questionId]
    if (!q) return
    q.sessions = sessions
    this.save(checkpoint)
  }

  updatePhase<P extends keyof QuestionCheckpoint["phases"]>(
    checkpoint: RunCheckpoint,
    questionId: string,
    phase: P,
    updates: Partial<QuestionCheckpoint["phases"][P]>
  ): void {
    const q = checkpoint.questions[questionId]
    if (!q) return

    Object.assign(q.phases[phase], updates)
    this.save(checkpoint)
  }

  /**
   * Marks a question's phase as started. For a run under a protocol, a phase that was already started and did
   * not complete counts as a restart of the question.
   */
  beginPhase(
    checkpoint: RunCheckpoint,
    questionId: string,
    phase: "search" | "answer" | "evaluate",
    countRestart = false
  ): number {
    const q = checkpoint.questions[questionId]
    const interrupted = ["in_progress", "failed"].includes(q.phases[phase].status)
    if (countRestart && interrupted) q.restarts = (q.restarts ?? 0) + 1
    this.updatePhase(checkpoint, questionId, phase, {
      status: "in_progress",
      startedAt: new Date().toISOString(),
    })
    return q.restarts ?? 0
  }

  getPhaseStatus(
    checkpoint: RunCheckpoint,
    questionId: string,
    phase: keyof QuestionCheckpoint["phases"]
  ): PhaseStatus {
    return checkpoint.questions[questionId]?.phases[phase].status || "pending"
  }

  getSummary(checkpoint: RunCheckpoint): {
    total: number
    ingested: number
    indexed: number
    searched: number
    answered: number
    evaluated: number
    indexingEpisodes?: {
      total: number
      completed: number
      failed: number
    }
  } {
    const questions = Object.values(checkpoint.questions)

    let episodesTotal = 0
    let episodesCompleted = 0
    let episodesFailed = 0

    for (const q of questions) {
      const ingestResult = q.phases.ingest.ingestResult
      const total = (ingestResult?.documentIds?.length || 0) + (ingestResult?.taskIds?.length || 0)
      episodesTotal += total

      const indexing = q.phases.indexing
      episodesCompleted += indexing?.completedIds?.length || 0
      episodesFailed += indexing?.failedIds?.length || 0
    }

    return {
      total: questions.length,
      ingested: questions.filter((q) => q.phases.ingest.status === "completed").length,
      indexed: questions.filter((q) => q.phases.indexing?.status === "completed").length,
      searched: questions.filter((q) => q.phases.search.status === "completed").length,
      answered: questions.filter((q) => q.phases.answer.status === "completed").length,
      evaluated: questions.filter((q) => q.phases.evaluate.status === "completed").length,
      ...(episodesTotal > 0
        ? {
            indexingEpisodes: {
              total: episodesTotal,
              completed: episodesCompleted,
              failed: episodesFailed,
            },
          }
        : {}),
    }
  }

  /**
   * Copy a checkpoint from sourceRunId to newRunId, resetting phases from fromPhase onwards.
   * This allows creating a new run that reuses ingest/indexing data from an existing run.
   */
  copyCheckpoint(
    sourceRunId: string,
    newRunId: string,
    fromPhase: PhaseId,
    overrides?: { judge?: string; answeringModel?: string }
  ): RunCheckpoint {
    const source = this.load(sourceRunId)
    if (!source) {
      throw new Error(`Source checkpoint not found: ${sourceRunId}`)
    }
    if (existsSync(join(this.getRunPath(sourceRunId), "manifest.json"))) {
      // Its plan, ledger and traces stay with the run; a new run reuses them by naming it in its settings
      throw new Error(
        `${sourceRunId} runs under a benchmark's protocol: start the new run from settings that name it in [run] ingest_from or answers_from`
      )
    }

    // Get the index of the phase to start from
    const fromIndex = PHASE_ORDER.indexOf(fromPhase)
    const phasesToReset = PHASE_ORDER.slice(fromIndex)

    // Map phase IDs to question phase keys (excluding "report" which isn't a question phase)
    const questionPhaseKeys: (keyof QuestionCheckpoint["phases"])[] = [
      "ingest",
      "indexing",
      "search",
      "answer",
      "evaluate",
    ]

    // Deep copy questions and reset phases from fromPhase onwards
    const newQuestions: Record<string, QuestionCheckpoint> = {}
    for (const [qId, q] of Object.entries(source.questions)) {
      const newQ: QuestionCheckpoint = JSON.parse(JSON.stringify(q))

      // Reset phases that are at or after fromPhase
      for (const phaseKey of questionPhaseKeys) {
        if (phasesToReset.includes(phaseKey as PhaseId)) {
          if (phaseKey === "ingest") {
            newQ.phases.ingest = { status: "pending", completedSessions: [] }
          } else if (phaseKey === "indexing") {
            newQ.phases.indexing = { status: "pending" }
          } else if (phaseKey === "search") {
            newQ.phases.search = { status: "pending" }
          } else if (phaseKey === "answer") {
            newQ.phases.answer = { status: "pending" }
          } else if (phaseKey === "evaluate") {
            newQ.phases.evaluate = { status: "pending" }
          }
        }
      }

      newQuestions[qId] = newQ
    }

    // Create new checkpoint - use source's dataSourceRunId (or sourceRunId if source is also a copy)
    const newCheckpoint: RunCheckpoint = {
      runId: newRunId,
      dataSourceRunId: source.dataSourceRunId || sourceRunId, // Keep original data source
      status: "running",
      provider: source.provider,
      benchmark: source.benchmark,
      judge: overrides?.judge || source.judge,
      answeringModel: overrides?.answeringModel || source.answeringModel,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      limit: source.limit,
      sampling: source.sampling,
      targetQuestionIds: source.targetQuestionIds,
      concurrency: source.concurrency,
      questions: newQuestions,
    }

    // Create directories
    const newRunPath = this.getRunPath(newRunId)
    const newResultsDir = this.getResultsDir(newRunId)
    if (!existsSync(newRunPath)) {
      mkdirSync(newRunPath, { recursive: true })
    }
    if (!existsSync(newResultsDir)) {
      mkdirSync(newResultsDir, { recursive: true })
    }

    // Copy results directory if we're keeping search results (fromPhase is after search)
    const sourceResultsDir = this.getResultsDir(sourceRunId)
    if (existsSync(sourceResultsDir) && fromIndex > PHASE_ORDER.indexOf("search")) {
      // Copy search results files
      try {
        cpSync(sourceResultsDir, newResultsDir, { recursive: true })
        logger.info(`Copied results from ${sourceRunId} to ${newRunId}`)
      } catch (e) {
        logger.warn(`Failed to copy results: ${e}`)
      }
    }

    this.save(newCheckpoint)
    logger.info(
      `Created new checkpoint ${newRunId} from ${sourceRunId}, starting from ${fromPhase}`
    )

    return newCheckpoint
  }
}

export const checkpointManager = new CheckpointManager()
