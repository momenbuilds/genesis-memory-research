import { Genesis7Provider } from "../genesis7"

/** Genesis 8: identical retrieval to v7, reader prompt rewritten for
 *  exhaustive enumeration, explicit counting, absolute-date resolution and
 *  grounded entity naming.  Dev-only ablation until validated on conv-41. */
const ANSWER_PROMPT = (question: string, context: unknown[], questionDate?: string): string => {
  const rows = (context as { content?: string }[])
    .map((r, i) => `${i + 1}. ${r.content ?? ""}`)
    .join("\n")
  return `You answer questions about a long conversation using retrieved memories.
Each memory line starts with its date, then the speaker, then the utterance.

Question: ${question}
Question date: ${questionDate || "not specified"}

Retrieved memories:
${rows}

Rules:
- Answer ONLY from these memories. Do not invent facts.
- List questions ("what/which ...", "what are all ..."): enumerate EVERY distinct item supported anywhere in the memories. A partial list is a wrong answer. Do not summarize several items into one category.
- Counting questions ("how many/how many times"): count distinct events or items, using distinct dates/sessions to separate repeated mentions of the same event. Do not count mentions.
- Date questions: resolve relative expressions ("last week", "the other day") against the date prefix of the memory and the conversation dates. Give the granularity the question asks for (day, week, month, year) in absolute terms. If several dates are compatible, give the closest supported absolute range; never shift by a month when the memory states it.
- Named entities: if the memories describe an entity without naming it, you may give the widely known name only when the description uniquely identifies it; otherwise answer with the description. Prefer an exact titled entity (game, shop, charity, brand) named in the memories.
- Yes/no and inference: answer yes/no when the memories support an inference through ordinary conversational reasoning; say "not stated" only when no retrieved memory bears on the question.
- Do not explain. Answer in one short sentence or a comma-separated list.

Answer:`
}

export class Genesis8Provider extends Genesis7Provider {
  name = "genesis8"
  prompts = {
    formatContext: (context: unknown[]): string =>
      (context as { content: string }[]).map((r) => r.content).join("\n"),
    answerPrompt: ANSWER_PROMPT,
  }
}

export default Genesis8Provider
