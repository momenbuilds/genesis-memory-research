import { CheckpointManager } from "/Users/momen/Desktop/CODE/SaaS Development/research/memory/memorybench/src/orchestrator/checkpoint.ts"
import { mkdtempSync, readFileSync, writeFileSync, existsSync, mkdirSync } from "fs"
import { tmpdir } from "os"
import { join } from "path"

const base = mkdtempSync(join(tmpdir(), "ckpt-coal-"))
const mgr: any = new CheckpointManager(base)
let writes = 0
const orig = mgr._performSave.bind(mgr)
mgr._performSave = async (cp: any) => { writes++; await new Promise(r => setTimeout(r, 5)); return orig(cp) }
const ids = Array.from({ length: 3000 }, (_, i) => `doc-${i}-${"x".repeat(20)}`)
const qs: any = {}
for (let i = 0; i < 40; i++) qs[`q-${i}`] = { questionId: `q-${i}`, status: "pending", documentIds: ids }
const cp: any = { runId: "r", benchmark: "locomo", provider: "p", status: "running", phases: {}, questions: qs, totalQuestions: 40 }
for (let n = 0; n < 100; n++) {
  qs["q-0"].status = `s${n}`
  mgr.save(cp)
}
await mgr.flush("r")
const raw = readFileSync(join(base, "r", "checkpoint.json"), "utf8")
const disk = new CheckpointManager(base).load("r") as any
let ok = disk.questions["q-0"].status === "s99" && disk.questions["q-39"].documentIds.length === 3000
console.log("coalesced writes:", writes, "last state ok:", ok, "q0:", disk.questions["q-0"].status, "q39ids:", disk.questions["q-39"].documentIds.length, "marker:", raw.includes("__dedupedIds__"), "keys", Object.keys(disk).slice(0,12))
if (writes > 4 || !ok) throw new Error("coalesce failed")

// crash recovery: leftover .tmp must not affect load; concurrently save during flush
await mgr.flush()
qs["q-1"].status = "before-crash"
mgr.save(cp)
await mgr.flush()
writeFileSync(join(base, "r", "checkpoint.json.tmp"), "{ broken")
const back = new CheckpointManager(base).load("r") as any
console.log("crash load ok:", back.questions["q-1"].status === "before-crash")
if (back.questions["q-1"].status !== "before-crash") throw new Error("crash recovery failed")

// legacy pretty-printed checkpoint without dedupe loads unchanged
const oldBase = mkdtempSync(join(tmpdir(), "ckpt-old-"))
mkdirSync(join(oldBase, "old"), { recursive: true })
const old = { ...cp, runId: "old", questions: { q0: { questionId: "q0", documentIds: ids, status: "completed" } } }
writeFileSync(join(oldBase, "old", "checkpoint.json"), JSON.stringify(old, null, 2))
const oldLoad: any = new CheckpointManager(oldBase).load("old")
console.log("legacy pretty load ok:", oldLoad.questions.q0.documentIds.length === 3000 && oldLoad.questions.q0.documentIds[0] === ids[0])
if (oldLoad.questions.q0.documentIds.length !== 3000) throw new Error("legacy load failed")

// error propagation through flush, and subsequent saves still work
let failNext = true
const orig2 = mgr._performSave.bind(mgr)
mgr._performSave = async (c: any) => { if (failNext) { failNext = false; throw new Error("disk full") } return orig2(c) }
qs["q-2"].status = "boom"
mgr.save(cp)
let got = false
try { await mgr.flush("r") } catch (e) { got = String(e).includes("disk full") }
qs["q-2"].status = "recovered"
mgr.save(cp)
await mgr.flush("r")
const back2: any = new CheckpointManager(base).load("r")
console.log("error surfaced:", got, "recovered:", back2.questions["q-2"].status === "recovered")
if (!got || back2.questions["q-2"].status !== "recovered") throw new Error("error path failed")
console.log("ALL CHECKPOINT TESTS PASS")
