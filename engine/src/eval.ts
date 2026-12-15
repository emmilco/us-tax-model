// The evaluator: lazy, memoized evaluation over the line graph, returning a
// value and a derivation for every line. Money is integer cents throughout;
// the only rounding performed is multiply_rate's cent-level half-up (the
// register entry amb.2025.multiplication_subcent) and the explicit whole-
// dollar rounding the caller asks for when displaying results.

import type { CanonicalData, CiteFilled, Expr, FormDoc, Operand, TableDoc, TestExpr, Inputs, Line } from "./types.js";

/** Marks an unknown that traces back to a refusal gate awaiting its answer: it may become a refusal
 * rather than a value. A symbol key, so it is never serialized and never shown. */
export const GATE_PENDING: unique symbol = Symbol("gatePending");

export type Value =
  | { kind: "count"; value: number }
  | { kind: "refusal"; gate: string; form: string; remedy: string; cite: CiteFilled }
  | { kind: "money"; cents: number }
  | { kind: "rate"; num: number; den: number }
  | { kind: "bool"; value: boolean }
  | { kind: "enum"; value: string }
  | { kind: "unknown"; reason: string; input?: string; lowerBound?: number; [GATE_PENDING]?: true };

export interface Derivation {
  line: string; // canonical id (instance keyed when inside a def)
  op: string;
  value: Value;
  operands: { ref: string; value: Value }[];
  cite: CiteFilled | null;
  guardsNotTaken: { guard: string; value: Value }[];
  notes: string[];
  takenGuardIndex?: number;
  /** Set only when evaluating with `ahead`, on a line held behind a refusal gate that awaits its answer: the unknown
   * input the line's own expression reads first (an input line's own key, a collection sum's roster), which the line
   * needs as soon as the gate is answered no. */
  awaits?: string;
  /** A choose with an unknown guard: every way the line can still resolve, in alternative order (chooseUnresolved). */
  paths?: ChoosePath[];
}

/** One way an unresolved choose can still resolve: taking alternative `alternative` (`by: "then"`, its value), reaching
 * a refused guard (`by: "guard"`, that alternative's guard, whose refusal every later way shares), or taking no
 * alternative (`by: "none"`, alternative null). */
export interface ChoosePath { by: "then" | "guard" | "none"; alternative: number | null; value: Value }

export interface EvalResult {
  values: Map<string, Value>;
  derivations: Map<string, Derivation>;
}

interface Frame {
  doc: FormDoc;
  instKey: string | null;
  bind: Record<string, Operand> | null;
  caller: Frame | null;
}

interface Ctx {
  data: CanonicalData;
  byId: Map<string, FormDoc>;
  inputs: Inputs;
  memo: Map<string, Derivation>;
  /** Every key memoized, in order, so that an evaluation can be undone (forget). */
  memoLog: string[];
  inProgress: Set<string>;
  errors: string[];
  ahead: boolean;
}

/** `ahead`: the reach pass, which finds the inputs a return is certain to need before the evaluation proper reaches
 * them. Its values are not the return's (use an evaluation without it for those); `inputsAhead` runs it. It differs in
 * two places, both about a line's refusal gates, which are read in order, the first unanswered one leaving the line
 * unknown:
 *  - past an unanswered gate, the gates after it and the line's own expression are evaluated as well (unless a later
 *    gate already refuses), exactly as they will be once that gate is answered no. The lines read so are added to the
 *    derivations, and `Derivation.awaits` carries the unknown input the held line's own expression reads first;
 *  - an `all` or `any` test stops at its first unanswered operand. The evaluation proper goes on to the operands after
 *    it, which the answer may make moot; nothing is read ahead beneath those.
 * So every line read ahead is read by the return unless a gate ahead of it refuses or the test operand above it is
 * decided without it, which is the condition under which the line's first gate is read today. */
export interface EvalOptions { ahead?: boolean }

export function evaluate(
  data: CanonicalData,
  inputs: Inputs,
  targets: string[],
  options: EvalOptions = {},
): EvalResult {
  validateInputs(data, inputs);
  const ctx: Ctx = {
    data,
    byId: new Map([...data.forms, ...data.defs].map((d) => [d.id, d])),
    inputs,
    memo: new Map(),
    memoLog: [],
    inProgress: new Set(),
    errors: [],
    ahead: options.ahead === true,
  };
  const rootFrames = new Map<string, Frame>();
  for (const target of targets) {
    // An entry's line, such as person[taxpayer].f8889[hsa].line3, is evaluated in that entry's frame.
    const entry = /^(.*\[[^\]]*\])\.([^.\[\]]+)$/.exec(target);
    if (entry) {
      const instKey = entry[1]!;
      const docId = /([^.\[\]]+)\[[^\]]*\]$/.exec(instKey)![1]!;
      const doc = ctx.byId.get(docId);
      if (!doc?.collection) {
        ctx.errors.push(`target '${target}': unknown collection '${docId}'`);
        continue;
      }
      evalLine(ctx, { doc, instKey, bind: null, caller: null }, `${docId}.${entry[2]}`);
      continue;
    }
    const dot = target.indexOf(".");
    const fileId = target.slice(0, dot);
    const doc = ctx.byId.get(fileId);
    if (!doc) {
      ctx.errors.push(`target '${target}': unknown document '${fileId}'`);
      continue;
    }
    const frame = rootFrames.get(fileId) ?? { doc, instKey: null, bind: null, caller: null };
    rootFrames.set(fileId, frame);
    evalLine(ctx, frame, target);
  }
  const values = new Map<string, Value>();
  for (const [key, d] of ctx.memo) values.set(key, d.value);
  return { values, derivations: ctx.memo };
}

/** The unknown inputs the reach pass finds (EvalOptions): those an evaluation of the targets reads on the way to its
 * first unanswered points, and those held behind a refusal gate that awaits its answer. */
export function inputsAhead(data: CanonicalData, inputs: Inputs, targets: string[]): Set<string> {
  const needed = new Set<string>();
  for (const der of evaluate(data, inputs, targets, { ahead: true }).derivations.values()) {
    if (der.value.kind === "unknown" && der.value.input) needed.add(der.value.input);
    if (der.awaits) needed.add(der.awaits);
  }
  return needed;
}

/** Evaluate every line of the given documents (used by compare/fixtures). */
export function evaluateAll(data: CanonicalData, inputs: Inputs): EvalResult {
  return evaluate(data, inputs, allTargets(data, inputs));
}

// Every line of every top-level form, then every line of every confirmed collection
// entry whose parent entries are themselves confirmed.
/** The confirmed entry keys of a collection under one parent entry: the roster given, or, for an
 * implicit collection with no roster given, its one implicit entry; null when unconfirmed. */
export function rosterOf(doc: FormDoc, rosterKey: string, inputs: Inputs): string[] | null {
  const roster = inputs[rosterKey];
  if (Array.isArray(roster)) return roster as string[];
  if (roster === undefined && doc.collection?.implicit) return [doc.collection.implicit];
  return null;
}

export function allTargets(data: CanonicalData, inputs: Inputs): string[] {
  const targets: string[] = [];
  for (const doc of [...data.forms, ...data.defs]) {
    if (doc.kind === "def" || doc.collection) continue;
    for (const line of doc.lines) targets.push(line.id);
  }
  const byId = new Map(data.forms.map((d) => [d.id, d]));
  const entries = (doc: FormDoc, parent: string | null): string[] => {
    const roster = rosterOf(doc, `$${doc.id}${parent ? "@" + parent : ""}`, inputs);
    return roster ? [...roster].sort().map((k) => `${parent ? parent + "." : ""}${doc.id}[${k}]`) : [];
  };
  const instances = (doc: FormDoc): string[] => {
    const parentId = doc.collection?.parent;
    if (!parentId) return entries(doc, null);
    const parentDoc = byId.get(parentId);
    return parentDoc ? instances(parentDoc).flatMap((p) => entries(doc, p)) : [];
  };
  for (const doc of data.forms) {
    if (!doc.collection) continue;
    for (const inst of instances(doc)) {
      for (const line of doc.lines) targets.push(`${inst}.${line.id.slice(doc.id.length + 1)}`);
    }
  }
  return targets;
}

function errValue(ctx: Ctx, frame: Frame, lineId: string, reason: string): Derivation {
  return {
    line: canonicalKey(frame, lineId),
    op: "error",
    value: { kind: "unknown", reason },
    operands: [],
    cite: null,
    guardsNotTaken: [],
    notes: [reason],
  };
}

function canonicalKey(frame: Frame, lineId: string): string {
  const prefix = `${frame.doc.id}.`;
  const local = lineId.startsWith(prefix) ? lineId.slice(prefix.length) : lineId;
  return `${frame.instKey ?? frame.doc.id}.${local}`;
}

/** The key of the enclosing entry of collection `docId` within instance key `instKey`
 * (segments `doc[key]` joined by dots), or null when `docId` does not enclose it. */
export function enclosingKey(instKey: string | null, docId: string): string | null {
  if (!instKey) return null;
  const segs = instKey.split(".");
  const at = segs.findIndex((seg) => seg.startsWith(`${docId}[`));
  return at < 0 ? null : segs.slice(0, at + 1).join(".");
}

/** Undo the evaluation since `mark` (a length of `ctx.memoLog`): every line memoized since then is forgotten, so the
 * memo and its log are again as they were at the mark. */
function forget(ctx: Ctx, mark: number): void {
  for (const key of ctx.memoLog.splice(mark)) ctx.memo.delete(key);
}

function evalLine(ctx: Ctx, frame: Frame, lineId: string): Derivation {
  const key = canonicalKey(frame, lineId);
  const memo = ctx.memo.get(key);
  if (memo) return memo;
  if (ctx.inProgress.has(key)) {
    const d = errValue(ctx, frame, lineId, `cycle at ${key}`);
    ctx.errors.push(d.notes[0]!);
    return d;
  }
  ctx.inProgress.add(key);

  const line = frame.doc.lines.find((l) => l.id === lineId);
  let result: Derivation;
  if (!line) {
    // Cross-document reference: resolve to the target document.
    const dot = lineId.indexOf(".");
    const target = dot > 0 ? ctx.byId.get(lineId.slice(0, dot)) : undefined;
    const targetLine = target?.lines.find((l) => l.id === lineId);
    if (target && targetLine) {
      // A line of an enclosing collection entry is read in that entry; any other document at top level.
      const enclosing = target.collection ? enclosingKey(frame.instKey, target.id) : null;
      result = evalLine(ctx, { doc: target, instKey: enclosing, bind: null, caller: null }, lineId);
      // The recursive call memoizes under the target line's key; caching under the caller's
      // key as well would create an alias such as person[taxpayer].f8606[form].person.x.
      ctx.inProgress.delete(key);
      return result;
    }
    result = errValue(ctx, frame, lineId, `reference '${lineId}' does not resolve`);
    ctx.errors.push(result.notes[0]!);
  } else if (frame.instKey && (frame.doc.parameters ?? []).includes(lineId) && frame.bind && frame.caller) {
    // A def parameter inside an instance: evaluate the bound operand in the caller.
    const op = frame.bind[lineId];
    const value = op === undefined ? { kind: "unknown", reason: `unbound parameter ${lineId}` } as Value : evalOperand(ctx, frame.caller, op);
    result = {
      line: key,
      op: "bound",
      value,
      operands: op !== undefined && typeof op === "string" ? [{ ref: op, value }] : [],
      cite: line.cite,
      guardsNotTaken: [],
      notes: [],
    };
  } else {
    const gateOps: { ref: string; value: Value }[] = [];
    const gateNotes: string[] = [];
    let blocked: Value | null = null;
    // With `ahead`, past the first unanswered gate: `settled` once a later gate refuses whatever that answer is.
    let settled = false;
    for (const refusal of line.refuses ?? []) {
      const mark = ctx.memoLog.length;
      const gate = evalLine(ctx, frame, refusal.when);
      if (refusal.when_known && gate.value.kind === "unknown") {
        // An unanswered consistency check does not create an interview dependency: the lines it read are forgotten.
        // Its expression must still determine the amount without assumed answers.
        forget(ctx, mark);
        gateNotes.push(`Check for ${refusal.form} awaits supplied figures; no answer was assumed.`);
        continue;
      }
      if (blocked) {
        if (gate.value.kind === "refusal" || (gate.value.kind === "bool" && gate.value.value)) { settled = true; break; }
        continue;
      }
      gateOps.push({ ref: gate.line, value: gate.value });
      if (gate.value.kind === "bool" && gate.value.value) {
        blocked = { kind: "refusal", gate: gate.line, form: refusal.form, remedy: refusal.remedy, cite: refusal.cite };
        break;
      }
      if (gate.value.kind !== "bool") {
        blocked = markPending(gate.value, true);
        if (!(ctx.ahead && gate.value.kind === "unknown")) break;
      }
    }
    if (blocked) {
      result = { line: key, op: "gate", value: blocked, operands: [], cite: line.cite, guardsNotTaken: [], notes: [] };
      if (ctx.ahead && blocked.kind === "unknown" && !settled) {
        if (line.expr.op === "input") { if (ctx.inputs[key] === undefined || ctx.inputs[key] === null) result.awaits = key; }
        else {
          const own = evalExpr(ctx, frame, lineId, line.expr as Expr, line.cite).value;
          if (own.kind === "unknown" && own.input) result.awaits = own.input;
        }
      }
    } else if (line.expr.op === "input") {
      const raw = ctx.inputs[key];
      const value: Value = raw === undefined || raw === null
        ? { kind: "unknown", reason: `no input supplied for ${key}`, input: key }
        : line.type === "Count" ? { kind: "count", value: raw as number }
        : typeof raw === "number" ? { kind: "money", cents: raw }
        : typeof raw === "boolean" ? { kind: "bool", value: raw }
        : { kind: "enum", value: raw as string };
      result = { line: key, op: "input", value, operands: [], cite: line.cite, guardsNotTaken: [], notes: [] };
    } else {
      result = evalExpr(ctx, frame, lineId, line.expr as Expr, line.cite);
    }
    result.operands.unshift(...gateOps);
    result.notes.push(...gateNotes);
  }
  if (line?.ambiguity) {
    const entry=ctx.data.register.entries.find(e=>e.id===line.ambiguity);
    if(entry) result.notes.push(`Interpretation ${entry.id}: ${entry.chosen} ${entry.reason} (${entry.cite.doc}, ${entry.cite.locator})`);
  }
  ctx.memo.set(key, result);
  ctx.memoLog.push(key);
  ctx.inProgress.delete(key);
  return result;
}

function operandDisplay(op: Operand): string {
  if (typeof op === "string") return op;
  if ("param" in op) return `#${op.param}`;
  return JSON.stringify(op.const);
}

function evalOperand(ctx: Ctx, frame: Frame, op: Operand, operandsOut?: { ref: string; value: Value }[]): Value {
  if (typeof op === "string") {
    const d = evalLine(ctx, frame, op);
    operandsOut?.push({ ref: d.line, value: d.value });
    return d.value;
  }
  if ("param" in op) {
    const entry = ctx.data.params.values[op.param];
    if (!entry) {
      return { kind: "unknown", reason: `parameter ${op.param} missing` };
    }
    let value: Value;
    if (typeof entry.value === "number") {
      value = entry.type === "Count" ? { kind: "count", value: entry.value } : { kind: "money", cents: entry.value };
    } else if (typeof entry.value === "boolean") {
      value = { kind: "bool", value: entry.value };
    } else if (typeof entry.value === "string") {
      value = { kind: "enum", value: entry.value };
    } else if ("num" in entry.value) {
      value = { kind: "rate", num: entry.value.num, den: entry.value.den };
    } else {
      // Status-keyed: resolve by the return's filing status.
      const status = ctx.inputs["f1040.status"];
      if (typeof status !== "string") {
        value = { kind: "unknown", reason: "filing status not supplied for status-keyed parameter" };
      } else {
        const cents = (entry.value as Record<string, number>)[status];
        value = cents === undefined ? { kind: "unknown", reason: `no value for status '${status}'` } : { kind: "money", cents };
      }
    }
    operandsOut?.push({ ref: `#${op.param}`, value });
    return value;
  }
  const v = op.const;
  const value: Value =
    op.type === "Count" ? { kind: "count", value: v as number } : typeof v === "number" ? { kind: "money", cents: v } : typeof v === "boolean" ? { kind: "bool", value: v } : { kind: "enum", value: v };
  operandsOut?.push({ ref: operandDisplay(op), value });
  return value;
}

/** What an atom's evaluated operands leave it before it computes: the first refusal among them in
 * operand order, else the first unknown, else null (every operand is known). A refusal outranks an
 * unknown, so a refusal is not held back behind an operand whose value cannot change the outcome. */
export function incompleteOperand(vals: Value[]): Value | null {
  const unknown = vals.find((v) => v.kind === "unknown");
  return vals.find((v) => v.kind === "refusal") ?? (unknown ? markPending(unknown, anyPending(vals)) : null);
}

/** Whether any of the values is an unknown awaiting a refusal gate's answer. */
export function anyPending(vals: Value[]): boolean {
  return vals.some((v) => v.kind === "unknown" && v[GATE_PENDING] === true);
}

/** The value, marked as awaiting a refusal gate's answer when `pending` and it is an unknown. */
export function markPending(v: Value, pending: boolean): Value {
  return pending && v.kind === "unknown" && v[GATE_PENDING] !== true ? { ...v, [GATE_PENDING]: true } : v;
}

/** Half-up at the cent: floor((2*a*n + d) / (2*d)) computes round-half-up of a*n/d toward +infinity. */
/** Round cents to a multiple of `unit` by the named rule; floor division throughout, as the Lean atoms. */
export function roundToUnit(cents: number, unit: number, rule: string): number | null {
  const x = BigInt(cents); const u = BigInt(unit);
  const floorDiv = (a: bigint, b: bigint): bigint => { const q = a / b; return (a % b !== 0n && (a < 0n) !== (b < 0n)) ? q - 1n : q; };
  if (rule === "half_up") return safeNumber(floorDiv(2n * x + u, 2n * u) * u);
  if (rule === "up") return safeNumber(floorDiv(x + u - 1n, u) * u);
  if (rule === "down") return safeNumber(floorDiv(x, u) * u);
  return null;
}

export function multiplyRateHalfUp(cents: number, num: number, den: number): number {
  const n = 2n * BigInt(cents) * BigInt(num) + BigInt(den);
  const d = 2n * BigInt(den);
  return safeNumber(n / d - (n < 0n && n % d !== 0n ? 1n : 0n));
}

export function exactBracketCents(rows: { upper: number | null; base: number; rate: { num: number; den: number }; over: number }[], amount: number): { n: bigint; d: bigint } | null {
  for (const row of rows) {
    if (row.upper === null || amount <= row.upper) {
      const n = BigInt(row.base) * BigInt(row.rate.den) + BigInt(amount - row.over) * BigInt(row.rate.num);
      return { n, d: BigInt(row.rate.den) };
    }
  }
  return null;
}

function evalExpr(ctx: Ctx, frame: Frame, lineId: string, expr: Expr, cite: CiteFilled): Derivation {
  const d = (value: Value, op: string, operands: { ref: string; value: Value }[], guardsNotTaken: { guard: string; value: Value }[] = [], notes: string[] = []): Derivation => ({
    line: canonicalKey(frame, lineId),
    op,
    value,
    operands,
    cite,
    guardsNotTaken,
    notes,
  });
  const ops: { ref: string; value: Value }[] = [];

  switch (expr.op) {
    case "copy": {
      if (typeof expr.from === "string") {
        const v = evalOperand(ctx, frame, expr.from, ops);
        return d(v, "copy", ops);
      }
      const inst = expr.from;
      const def = ctx.byId.get(inst.def);
      if (!def) return d({ kind: "unknown", reason: `def ${inst.def} missing` }, "copy", ops);
      const key = `${frame.instKey ?? "root"}|inst:${inst.def}#${JSON.stringify(inst.bind)}`;
      const inner: Frame = { doc: def, instKey: key, bind: inst.bind, caller: frame };
      // Binding operands are evaluated in the caller frame for the record.
      for (const [name, op] of Object.entries(inst.bind)) {
        const v = evalOperand(ctx, frame, op);
        ops.push({ ref: `bind ${name} = ${operandDisplay(op)}`, value: v });
      }
      const innerDer = evalLine(ctx, inner, inst.line);
      return d(innerDer.value, "copy(instance)", ops, [], [`via ${inst.def} line ${inst.line}`]);
    }
    case "param": {
      const v = evalOperand(ctx, frame, { param: expr.ref }, ops);
      return d(v, "param", ops);
    }
    case "sum_over": {
      const entry = ctx.byId.get(expr.collection)!;
      const parent = entry.collection?.parent ? frame.instKey : null;
      const rosterKey = `$${entry.id}${parent ? "@" + parent : ""}`;
      const roster = rosterOf(entry, rosterKey, ctx.inputs);
      if (!roster) return d({ kind: "unknown", reason: "collection roster not confirmed", input: rosterKey }, "sum_over", ops);
      let total = 0n;
      let missing: Value | null = null;
      // An entry whose unknown traces back to a refusal gate awaiting its answer (through its `where`
      // test or its field) may become a refusal rather than a count: the known entries then bound nothing.
      let gatePending = false;
      const fieldType = entry.lines.find(l => l.id === expr.field)!.type;
      for (const key of [...roster].sort()) {
        const inner: Frame = { doc: entry, instKey: `${parent ? parent + "." : ""}${entry.id}[${key}]`, bind: null, caller: frame };
        if (expr.where) {
          const selected = evalTest(ctx, inner, expr.where, ops);
          if (selected.kind === "refusal") return d(selected, "sum_over", ops);
          if (selected.kind !== "bool") { missing ??= selected; gatePending ||= anyPending([selected]); continue; }
          if (!selected.value) continue;
        }
        const item = evalLine(ctx, inner, expr.field);
        ops.push({ ref: item.line, value: item.value });
        if (item.value.kind === "refusal") return d(item.value, "sum_over", ops);
        if (item.value.kind === "unknown") { missing ??= item.value; gatePending ||= anyPending([item.value]); continue; }
        if (item.value.kind === "money") total += BigInt(item.value.cents);
        else if (item.value.kind === "count") total += BigInt(item.value.value);
      }
      if (missing) missing = markPending(missing, gatePending);
      if (missing?.kind === "unknown" && fieldType === "Count" && !gatePending) missing = { ...missing, lowerBound: safeNumber(total) };
      return d(missing ?? (fieldType === "Count" ? { kind: "count", value: safeNumber(total) } : { kind: "money", cents: safeNumber(total) }), "sum_over", ops, [], [`confirmed roster ${rosterKey}: ${roster.join(", ")}`.trimEnd()]);
    }
    case "sum": {
      // All operands money, or all Counts (the checker allows nothing else).
      let total = 0n;
      let unknown: Value | null = null;
      let unknownPending = false;
      let wrong: Value | null = null;
      let kind: "money" | "count" | null = null;
      for (const ref of expr.of) {
        const v = evalOperand(ctx, frame, ref, ops);
        if (v.kind === "money" || v.kind === "count") {
          if (kind !== null && kind !== v.kind) wrong ??= { kind: "unknown", reason: "sum operands mix money and Counts" };
          kind ??= v.kind;
          total += BigInt(v.kind === "money" ? v.cents : v.value);
        }
        else if (v.kind === "refusal") return d(v, "sum", ops);
        else if (v.kind === "unknown") { unknown ??= v; unknownPending ||= anyPending([v]); }
        else wrong ??= { kind: "unknown", reason: `sum operand ${operandDisplay(ref)} is not money or a Count` };
      }
      return d((unknown && markPending(unknown, unknownPending)) ?? wrong ?? (kind === "count" ? { kind: "count", value: safeNumber(total) } : { kind: "money", cents: safeNumber(total) }), "sum", ops);
    }
    case "subtract":
    case "subtract_floor0": {
      const from = evalOperand(ctx, frame, expr.from, ops);
      const take = evalOperand(ctx, frame, expr.take, ops);
      const incomplete = incompleteOperand([from, take]);
      if (incomplete) return d(incomplete, expr.op, ops);
      if (from.kind !== "money" || take.kind !== "money") {
        return d({ kind: "unknown", reason: "operands are not money" }, expr.op, ops);
      }
      const diff = safeNumber(BigInt(from.cents) - BigInt(take.cents));
      const value = expr.op === "subtract_floor0" ? Math.max(0, diff) : diff;
      return d({ kind: "money", cents: value }, expr.op, ops);
    }
    case "smaller_of":
    case "larger_of": {
      const got: Value[] = [];
      for (const ref of expr.of) {
        const v = evalOperand(ctx, frame, ref, ops);
        got.push(v);
        if (v.kind === "refusal") break;
      }
      const incomplete = incompleteOperand(got);
      if (incomplete) return d(incomplete, expr.op, ops);
      const vals: number[] = [];
      for (const v of got) {
        if (v.kind !== "money") return d({ kind: "unknown", reason: "operands are not money" }, expr.op, ops);
        vals.push(v.cents);
      }
      const value = expr.op === "smaller_of" ? Math.min(...vals) : Math.max(...vals);
      return d({ kind: "money", cents: value }, expr.op, ops);
    }
    case "multiply_count": {
      const amount = evalOperand(ctx, frame, expr.amount, ops);
      const count = evalOperand(ctx, frame, expr.count, ops);
      const incomplete = incompleteOperand([amount, count]);
      if (incomplete) return d(incomplete, "multiply_count", ops);
      if (amount.kind !== "money" || count.kind !== "count") {
        return d({ kind: "unknown", reason: "multiply_count operands wrong" }, "multiply_count", ops);
      }
      return d({ kind: "money", cents: safeNumber(BigInt(amount.cents) * BigInt(count.value)) }, "multiply_count", ops);
    }
    case "prorate": {
      const amount = evalOperand(ctx, frame, expr.amount, ops);
      const part = evalOperand(ctx, frame, expr.part, ops);
      const whole = evalOperand(ctx, frame, expr.whole, ops);
      const incomplete = incompleteOperand([amount, part, whole]);
      if (incomplete) return d(incomplete, "prorate", ops);
      if (amount.kind !== "money" || part.kind !== "money" || whole.kind !== "money" || whole.cents <= 0) {
        return d({ kind: "unknown", reason: "prorate operands wrong" }, "prorate", ops);
      }
      const scale = 10 ** expr.places;
      const ratio = Math.max(0, Math.min(scale, multiplyRateHalfUp(part.cents, scale, whole.cents)));
      const cents = multiplyRateHalfUp(amount.cents, ratio, scale);
      return d({ kind: "money", cents }, "prorate", ops, [], [`ratio ${ratio}/${scale}, half-up to ${expr.places} places and not more than 1; product half-up to the cent`]);
    }
    case "multiply_rate": {
      const amount = evalOperand(ctx, frame, expr.amount, ops);
      const rate = evalOperand(ctx, frame, expr.rate, ops);
      const incomplete = incompleteOperand([amount, rate]);
      if (incomplete) return d(incomplete, "multiply_rate", ops);
      if (amount.kind !== "money" || rate.kind !== "rate") {
        return d({ kind: "unknown", reason: "multiply_rate operands wrong" }, "multiply_rate", ops);
      }
      if (expr.unit !== undefined) {
        // One rounding of the exact product, half-up to a multiple of `unit` cents.
        if (!(Number.isInteger(expr.unit) && expr.unit > 0)) return d({ kind: "unknown", reason: "multiply_rate unit is not a positive integer" }, "multiply_rate", ops);
        const cents = safeNumber(BigInt(multiplyRateHalfUp(amount.cents, rate.num, safeNumber(BigInt(rate.den) * BigInt(expr.unit)))) * BigInt(expr.unit));
        return d({ kind: "money", cents }, "multiply_rate", ops, [], [`exact product rounded once, half-up to a multiple of ${expr.unit} cents`]);
      }
      const cents = multiplyRateHalfUp(amount.cents, rate.num, rate.den);
      return d({ kind: "money", cents }, "multiply_rate", ops, [], ["half-up to the cent per the ambiguity register"]);
    }
    case "percent_floor": {
      const part = evalOperand(ctx, frame, expr.part, ops);
      const whole = evalOperand(ctx, frame, expr.whole, ops);
      const incomplete = incompleteOperand([part, whole]);
      if (incomplete) return d(incomplete, "percent_floor", ops);
      if (part.kind !== "money" || whole.kind !== "money" || whole.cents <= 0) {
        return d({ kind: "unknown", reason: "percent_floor operands wrong" }, "percent_floor", ops);
      }
      const p = BigInt(part.cents), w = BigInt(whole.cents), cap = BigInt(expr.cap);
      if (100n * p > cap * w) return d({ kind: "count", value: expr.cap + 1 }, "percent_floor", ops, [], [`part more than ${expr.cap}% of the whole: ${expr.cap + 1}`]);
      const pct = p <= 0n ? 0n : (100n * p) / w;
      return d({ kind: "count", value: safeNumber(pct) }, "percent_floor", ops, [], ["100 times part divided by whole, decimals dropped"]);
    }
    case "round": {
      const v = evalOperand(ctx, frame, expr.of, ops);
      if ((v.kind === "unknown" || v.kind === "refusal")) return d(v, "round", ops);
      if (v.kind !== "money") return d({ kind: "unknown", reason: "round operand is not money" }, "round", ops);
      if (!(Number.isInteger(expr.unit) && expr.unit > 0)) return d({ kind: "unknown", reason: "round unit is not a positive integer" }, "round", ops);
      const cents = roundToUnit(v.cents, expr.unit, expr.rule);
      if (cents === null) return d({ kind: "unknown", reason: `round rule ${expr.rule} unknown` }, "round", ops);
      return d({ kind: "money", cents }, "round", ops, [], [`${expr.rule} to a multiple of ${expr.unit} cents`]);
    }
    case "keyed_lookup": {
      const table = ctx.data.tables.find((t) => t.id === expr.table);
      if (!table || table.kind !== "keyed") return d({ kind: "unknown", reason: `table ${expr.table} missing` }, "keyed_lookup", ops);
      const got: Value[] = [];
      for (const ref of expr.keys) {
        const v = evalOperand(ctx, frame, ref, ops);
        got.push(v);
        if (v.kind === "refusal") break;
      }
      const incomplete = incompleteOperand(got);
      if (incomplete) return d(incomplete, "keyed_lookup", ops);
      const keyVals: (string | number)[] = [];
      for (const v of got) {
        if (v.kind === "enum") keyVals.push(v.value);
        else if (v.kind === "count") keyVals.push(v.value);
        else return d({ kind: "unknown", reason: "keyed_lookup key is not an enum or count" }, "keyed_lookup", ops);
      }
      const row = (table.rows ?? []).find((r) => r.keys.length === keyVals.length && r.keys.every((k, i) => k === keyVals[i]));
      if (!row) return d({ kind: "unknown", reason: `no row of ${expr.table} for ${JSON.stringify(keyVals)}` }, "keyed_lookup", ops);
      const cell = table.cell ?? "";
      const note = [`row ${JSON.stringify(keyVals)} of ${expr.table}`];
      if (cell === "Rate") {
        const r = row.value as { num: number; den: number };
        return d({ kind: "rate", num: r.num, den: r.den }, "keyed_lookup", ops, [], note);
      }
      if (cell === "Count") return d({ kind: "count", value: row.value as number }, "keyed_lookup", ops, [], note);
      if (cell === "Dollars" || cell === "NonNegDollars") return d({ kind: "money", cents: row.value as number }, "keyed_lookup", ops, [], note);
      return d({ kind: "enum", value: row.value as string }, "keyed_lookup", ops, [], note);
    }
    case "rate_lookup": {
      const table = ctx.data.tables.find((t) => t.id === expr.table);
      if (!table || table.kind !== "rate_bands") return d({ kind: "unknown", reason: `table ${expr.table} missing` }, "rate_lookup", ops);
      const key = evalOperand(ctx, frame, expr.key, ops);
      if (key.kind === "refusal") return d(key, "rate_lookup", ops);
      const byStatus = table.columns !== undefined && table.columns.length > 0;
      const status: Value | null = !byStatus ? null
        : expr.status === undefined ? { kind: "unknown", reason: "rate_lookup status missing" }
        : evalOperand(ctx, frame, expr.status, ops);
      const incomplete = incompleteOperand(status ? [key, status] : [key]);
      if (incomplete) return d(incomplete, "rate_lookup", ops);
      if (key.kind !== "money") return d({ kind: "unknown", reason: "rate_lookup key is not money" }, "rate_lookup", ops);
      let col = 0;
      const note: string[] = [];
      if (status && table.columns) {
        if (status.kind !== "enum") return d({ kind: "unknown", reason: "rate_lookup status is not an enum" }, "rate_lookup", ops);
        col = table.columns.findIndex((c) => c.statuses.includes(status.value));
        if (col < 0) return d({ kind: "unknown", reason: `no column for ${status.value}` }, "rate_lookup", ops);
        note.push(`column ${table.columns[col]!.key}`);
      }
      const bands = table.rate_bands ?? [];
      const bi = bands.findIndex((b) => b.not_over === null || key.cents <= b.not_over);
      if (bi < 0) return d({ kind: "unknown", reason: `no band for ${key.cents} cents` }, "rate_lookup", ops);
      const band = bands[bi]!;
      const r = band.rates[col];
      if (!r) return d({ kind: "unknown", reason: `band ${bi} has no rate for column ${col}` }, "rate_lookup", ops);
      note.unshift(`band over ${band.over ?? "-"} but not over ${band.not_over ?? "-"}`);
      return d({ kind: "rate", num: r.num, den: r.den }, "rate_lookup", ops, [], note);
    }
    case "table_lookup": {
      const key = evalOperand(ctx, frame, expr.key, ops);
      const status = evalOperand(ctx, frame, expr.status, ops);
      const table = ctx.data.tables.find((t) => t.id === expr.table);
      if (!table || table.kind !== "tax_table") return d({ kind: "unknown", reason: `table ${expr.table} missing` }, "table_lookup", ops);
      const incomplete = incompleteOperand([key, status]);
      if (incomplete) return d(incomplete, "table_lookup", ops);
      if (key.kind !== "money" || status.kind !== "enum") {
        return d({ kind: "unknown", reason: "lookup key or status missing" }, "table_lookup", ops);
      }
      const col = table.columns!.findIndex((c) => c.statuses.includes(status.value));
      if (col < 0) return d({ kind: "unknown", reason: `no column for ${status.value}` }, "table_lookup", ops);
      const band = findBand(table, key.cents);
      if (!band) return d({ kind: "unknown", reason: `no band for ${key.cents} cents` }, "table_lookup", ops);
      return d({ kind: "money", cents: band.tax[col]! }, "table_lookup", ops, [], [`band ${band.at_least}-${band.less_than}`, `column ${table.columns![col]!.key}`]);
    }
    case "choose": {
      const guardsNotTaken: { guard: string; value: Value }[] = [];
      const thenValue = (alt: (typeof expr.alternatives)[number]): Value =>
        typeof alt.then === "string"
          ? evalOperand(ctx, frame, alt.then, ops)
          : (() => {
              const def = ctx.byId.get(alt.then.def);
              if (!def) return { kind: "unknown", reason: `def ${alt.then.def} missing` } as Value;
              const key = `${frame.instKey ?? "root"}|inst:${alt.then.def}#${JSON.stringify(alt.then.bind)}`;
              const inner: Frame = { doc: def, instKey: key, bind: alt.then.bind, caller: frame };
              for (const [name, op] of Object.entries(alt.then.bind)) {
                const v = evalOperand(ctx, frame, op);
                ops.push({ ref: `bind ${name} = ${operandDisplay(op)}`, value: v });
              }
              return evalLine(ctx, inner, alt.then.line).value;
            })();
      for (let gi = 0; gi < expr.alternatives.length; gi++) {
        const alt = expr.alternatives[gi]!;
        const g = evalTest(ctx, frame, alt.guard, ops);
        const gText = JSON.stringify(alt.guard);
        if (g.kind === "refusal") return d(g, "choose", ops, guardsNotTaken, [`guard incomplete`]);
        if (g.kind === "unknown") return chooseUnresolved(ctx, frame, expr.alternatives, gi, g, thenValue, ops, guardsNotTaken, d);
        if (g.kind !== "bool") return d({ kind: "unknown", reason: "guard not bool" }, "choose", ops);
        if (g.value) {
          const der = d(thenValue(alt), "choose", ops, guardsNotTaken, [`taken: ${gText}`]);
          der.takenGuardIndex = gi;
          return der;
        }
        guardsNotTaken.push({ guard: gText, value: g });
      }
      return d({ kind: "unknown", reason: "no guard matched" }, "choose", ops, guardsNotTaken);
    }
    case "test": {
      const v = evalTest(ctx, frame, expr as TestExpr, ops);
      return d(v, "test", ops);
    }
    default:
      return d({ kind: "unknown", reason: `atom ${expr.op} not implemented` }, expr.op, ops);
  }
}

/** A choose whose guard `first` is the first unknown one, `unknown`. The guards after it are evaluated as well, and
 * an alternative is still possible unless its guard is false or an earlier guard is true: alternative `first`, each
 * later one whose guard is unknown, and the first later one whose guard is true, which ends the list. A refused guard
 * after `first` refuses the alternatives from it on, and taking none, and also ends the list. Taking no alternative is
 * possible when no guard is true or refused and the guards are not exhaustive (guardsCover). The `then` of every
 * possible alternative is evaluated.
 *
 * The line is a refusal when every possible way is a refusal: then it is the first way's refusal, in alternative
 * order. Otherwise it is `unknown`, unchanged (its gate-pending mark included), and the lines
 * evaluated past `first` are forgotten (the memo is restored), so they are evaluated only where they are reached and
 * an unknown line creates the same interview dependencies as the guard alone. A guard that is neither a Bool nor
 * incomplete leaves the line unknown. The derivation records every way in `paths`; its operands are those of every
 * guard and `then` evaluated, and guardsNotTaken stays the false guards before `first`. */
function chooseUnresolved(
  ctx: Ctx, frame: Frame, alts: Extract<Expr, { op: "choose" }>["alternatives"], first: number, unknown: Value,
  thenValue: (alt: Extract<Expr, { op: "choose" }>["alternatives"][number]) => Value,
  ops: { ref: string; value: Value }[], guardsNotTaken: { guard: string; value: Value }[],
  d: (value: Value, op: string, operands: { ref: string; value: Value }[], guardsNotTaken?: { guard: string; value: Value }[], notes?: string[]) => Derivation,
): Derivation {
  const mark = ctx.memoLog.length;
  const paths: ChoosePath[] = [{ by: "then", alternative: first, value: thenValue(alts[first]!) }];
  let closed = false;
  let undetermined = false;
  for (let gi = first + 1; gi < alts.length && !closed; gi++) {
    const alt = alts[gi]!;
    const g = evalTest(ctx, frame, alt.guard, ops);
    if (g.kind === "refusal") { paths.push({ by: "guard", alternative: gi, value: g }); closed = true; }
    else if (g.kind === "unknown") paths.push({ by: "then", alternative: gi, value: thenValue(alt) });
    else if (g.kind !== "bool") { undetermined = true; closed = true; }
    else if (g.value) { paths.push({ by: "then", alternative: gi, value: thenValue(alt) }); closed = true; }
  }
  if (!closed && !guardsCover(ctx, frame, alts)) paths.push({ by: "none", alternative: null, value: { kind: "unknown", reason: "no guard matched" } });
  const where = (p: ChoosePath): string => p.by === "none" ? "none" : `${p.by === "guard" ? "guard " : ""}#${p.alternative}`;
  const notes = [`guard incomplete`, `possible: ${paths.map((p) => `${where(p)} ${p.value.kind}`).join(", ")}`];
  if (!undetermined && paths.every((p) => p.value.kind === "refusal")) {
    const der = d(paths[0]!.value, "choose", ops, guardsNotTaken, [...notes, "every possible alternative refuses"]);
    der.paths = paths;
    return der;
  }
  forget(ctx, mark);
  const der = d(unknown, "choose", ops, guardsNotTaken, notes);
  der.paths = paths;
  return der;
}

/** Whether a choose's guards select an alternative whatever their operand's value: every guard (under any `not`)
 * compares one and the same reference for equality with a constant, and the constants cover the reference's declared
 * type, true and false for a Bool line and every value for an enum line. Other guard forms, interval tilings among
 * them, are not established as exhaustive here. */
export function guardsCover(ctx: { byId: Map<string, FormDoc>; data: CanonicalData }, frame: { doc: FormDoc }, alts: { guard: TestExpr }[]): boolean {
  let ref: string | null = null;
  const seen = new Set<string | boolean>();
  for (const alt of alts) {
    let g: TestExpr = alt.guard;
    let negated = false;
    while ("not" in g) { g = g.not; negated = !negated; }
    const eq = "eq" in g ? g.eq : undefined;
    if (!eq) return false;
    const [a, b] = eq;
    const r = typeof a === "string" ? a : typeof b === "string" ? b : null;
    const c = typeof a === "string" ? b : a;
    if (r === null || typeof c !== "object" || !("const" in c)) return false;
    if (ref !== null && r !== ref) return false;
    ref = r;
    if (typeof c.const === "boolean") seen.add(negated ? !c.const : c.const);
    else if (negated || typeof c.const !== "string") return false;
    else seen.add(c.const);
  }
  if (ref === null) return false;
  const own = frame.doc.lines.find((l) => l.id === ref);
  const dot = ref.indexOf(".");
  const type = own?.type ?? (dot > 0 ? ctx.byId.get(ref.slice(0, dot))?.lines.find((l) => l.id === ref)?.type : undefined);
  if (type === "Bool") return seen.has(true) && seen.has(false);
  const values = type?.startsWith("Enum(") ? ctx.data.params.enums[type.slice(5, -1)]?.values : undefined;
  return values !== undefined && values.length > 0 && values.every((v) => seen.has(v));
}

function findBand(table: TableDoc, cents: number): { at_least: number; less_than: number; tax: number[] } | null {
  const bands = table.bands!;
  let lo = 0;
  let hi = bands.length - 1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    const b = bands[mid]!;
    if (cents < b.at_least) hi = mid - 1;
    else if (cents >= b.less_than) lo = mid + 1;
    else return b;
  }
  return null;
}

function evalTest(ctx: Ctx, frame: Frame, test: TestExpr, ops?: { ref: string; value: Value }[]): Value {
  if ("all" in test || "any" in test) {
    const isAll = "all" in test;
    const tests = "all" in test ? test.all : test.any;
    let pending: Value | null = null;
    let gatePending = false;
    for (const t of tests) {
      const v = evalTest(ctx, frame, t, ops);
      if (v.kind === "refusal") return v;
      if (v.kind !== "bool") { pending ??= v; gatePending ||= anyPending([v]); if (ctx.ahead) break; continue; }
      if (v.value !== isAll) return {kind:"bool", value: !isAll};
    }
    return pending ? markPending(pending, gatePending) : {kind:"bool", value:isAll};
  }
  if ("not" in test) {
    const v = evalTest(ctx, frame, test.not, ops);
    if (v.kind !== "bool") return v;
    return { kind: "bool", value: !v.value };
  }
  const key = (["eq", "ne", "lt", "le", "gt", "ge"] as const).find((k) => (test as Record<string, unknown>)[k] !== undefined)!;
  const [a, b] = (test as unknown as Record<string, [Operand, Operand]>)[key]!;
  const av = evalOperand(ctx, frame, a, ops);
  const bv = evalOperand(ctx, frame, b, ops);
  if (av.kind === "unknown" && av.lowerBound !== undefined && av[GATE_PENDING] !== true && bv.kind === "count") {
    const certain = (key === "gt" || key === "le") ? av.lowerBound > bv.value : (key === "ge" || key === "lt") ? av.lowerBound >= bv.value : av.lowerBound > bv.value;
    if (certain) return {kind:"bool",value:key === "gt" || key === "ge" || key === "ne"};
  }
  const incomplete = incompleteOperand([av, bv]);
  if (incomplete) return incomplete;
  let result: boolean;
  if ((av.kind === "money" && bv.kind === "money") || (av.kind === "count" && bv.kind === "count")) {
    const x = av.kind === "money" ? av.cents : av.value;
    const y = bv.kind === "money" ? bv.cents : bv.value;
    result = key === "eq" ? x === y : key === "ne" ? x !== y : key === "lt" ? x < y : key === "le" ? x <= y : key === "gt" ? x > y : x >= y;
  } else if (av.kind === "enum" && bv.kind === "enum") {
    result = key === "eq" ? av.value === bv.value : key === "ne" ? av.value !== bv.value : false;
  } else if (av.kind === "bool" && bv.kind === "bool") {
    result = key === "eq" ? av.value === bv.value : key === "ne" ? av.value !== bv.value : false;
  } else {
    return { kind: "unknown", reason: "comparison operand types" };
  }
  return { kind: "bool", value: result };
}

export function safeNumber(n: bigint): number {
  const v = Number(n);
  if (!Number.isSafeInteger(v)) throw new Error("integer exceeds exact JSON number range");
  return v;
}

/** What validateInputs needs of the data's documents, independent of the inputs. */
interface InputTable {
  /** Each form's input lines, keyed by the part of the input key after the document's prefix (".local"), in line
   * order (a repeated id keeps its last line, as the key table always did). */
  inputs: Map<FormDoc, Map<string, Line>>;
  /** The forms whose collection's parent each form is, in data order. */
  children: Map<FormDoc, FormDoc[]>;
  /** The input keys of the forms outside any collection (each its own prefix). */
  fixed: Map<string, Line>;
  /** The collections visited outside any entry, in visiting order: those under a form outside any collection, with
   * that form's id as the parent prefix, and the top-level collections (parent null). */
  roots: [FormDoc, string | null][];
  /** Whether a key splits one way only into an entry's prefix and a line's part: no fixed key and no line's part holds
   * a bracket, so a key under an entry is its prefix up to its last "]" and the rest. Otherwise validateInputs gathers
   * every key in one table, in visiting order. */
  split: boolean;
}

/** One table per data object, built at its first validation. The data is not edited after it is first evaluated (a
 * mutant or a planted edit is applied to a fresh copy); an input line's type is read from the line itself on every
 * call, so an edit of a type is seen. */
const inputTables = new WeakMap<CanonicalData, InputTable>();

function inputTable(data: CanonicalData): InputTable {
  let table = inputTables.get(data);
  if (table) return table;
  const inputs = new Map<FormDoc, Map<string, Line>>();
  const children = new Map<FormDoc, FormDoc[]>();
  const byParent = new Map<string, FormDoc[]>();
  for (const d of data.forms) {
    const parent = d.collection?.parent;
    if (parent) byParent.set(parent, [...(byParent.get(parent) ?? []), d]);
  }
  for (const doc of data.forms) {
    inputs.set(doc, new Map(doc.lines.filter((l) => l.expr.op === "input").map((l) => ["." + l.id.slice(doc.id.length + 1), l] as const)));
    children.set(doc, byParent.get(doc.id) ?? []);
  }
  const fixed = new Map<string, Line>();
  const roots: [FormDoc, string | null][] = [];
  for (const doc of data.forms) {
    if (!doc.collection) {
      for (const [suffix, line] of inputs.get(doc)!) fixed.set(doc.id + suffix, line);
      for (const child of children.get(doc)!) roots.push([child, doc.id]);
    } else if (!doc.collection.parent) roots.push([doc, null]);
  }
  const bracket = (k: string) => k.includes("[") || k.includes("]");
  const split = ![...fixed.keys()].some(bracket) && ![...inputs.values()].some((m) => [...m.keys()].some(bracket));
  table = { inputs, children, fixed, roots, split };
  inputTables.set(data, table);
  return table;
}

/** Validate all supplied inputs, including values on currently unselected branches. */
export function validateInputs(data: CanonicalData, inputs: Inputs): void {
  const table = inputTable(data);
  // The listed entries, each by its key prefix ("person[a].f8889[hsa]"); or, where keys do not split one way, every
  // legal key, set in visiting order (the later wins).
  const entries = new Map<string, FormDoc[]>();
  const legal = new Map<string, Line>();
  const rosters = new Set<string>();
  const visit = (doc: FormDoc, prefix: string): void => {
    if (table.split) entries.set(prefix, [...(entries.get(prefix) ?? []), doc]);
    else for (const [suffix, line] of table.inputs.get(doc)!) legal.set(prefix + suffix, line);
    for (const child of table.children.get(doc)!) visitCollection(child, prefix);
  };
  const visitCollection = (doc: FormDoc, parent: string | null): void => {
    const rk = `$${doc.id}${parent ? "@" + parent : ""}`;
    rosters.add(rk);
    const raw = inputs[rk];
    if (raw === undefined || raw === null) return;
    if (!Array.isArray(raw) || raw.some(k => typeof k !== "string" || !/^[a-zA-Z0-9_-]+$/.test(k)) || new Set(raw).size !== raw.length) throw new Error(`${rk}: expected distinct stable entry keys`);
    // An implicit collection has exactly its one implicit entry under each parent entry; the interview never asks its
    // roster, so a roster listing anything else describes no return.
    const implicit = doc.collection?.implicit;
    if (implicit && (raw.length !== 1 || raw[0] !== implicit)) throw new Error(`${rk}: an implicit collection has the one entry ${JSON.stringify([implicit])}; got ${JSON.stringify(raw)}`);
    for (const k of raw) visit(doc, `${parent ? parent + "." : ""}${doc.id}[${k}]`);
  };
  if (table.split) {
    for (const [doc, parent] of table.roots) visitCollection(doc, parent);
  } else {
    for (const doc of data.forms) {
      if (!doc.collection) visit(doc, doc.id);
      else if (!doc.collection.parent) visitCollection(doc, null);
    }
  }
  const lineOf = (key: string): Line | undefined => {
    if (!table.split) return legal.get(key);
    const end = key.lastIndexOf("]");
    if (end < 0) return table.fixed.get(key);
    // Two entries with one prefix (possible only with dots in document ids): the later document's line wins.
    let line: Line | undefined;
    for (const doc of entries.get(key.slice(0, end + 1)) ?? []) line = table.inputs.get(doc)!.get(key.slice(end + 1)) ?? line;
    return line;
  };
  for (const [key, raw] of Object.entries(inputs)) {
    if (rosters.has(key)) continue;
    const line = lineOf(key);
    if (!line) throw new Error(`${key}: input is not declared or belongs to an unlisted collection entry`);
    if (raw === null) continue;
    if (line.type === "Bool" ? typeof raw !== "boolean" : line.type.startsWith("Enum(") ? !data.params.enums[line.type.slice(5, -1)]!.values.includes(raw as string) : typeof raw !== "number" || !Number.isSafeInteger(raw) || (line.type !== "Dollars" && raw < 0)) throw new Error(`${key}: invalid ${line.type} input`);
  }
  // A return has one filer: at most one listed person entry is the taxpayer's. Lines that pick
  // "the taxpayer's entry" out of the person collection (Schedule 1-A's senior deduction) rely on it.
  const people = Array.isArray(inputs["$person"]) ? inputs["$person"] as string[] : [];
  const taxpayers = people.filter((k) => inputs[`person[${k}].role`] === "taxpayer");
  if (taxpayers.length > 1) throw new Error(`$person: ${taxpayers.length} entries have role taxpayer (${taxpayers.join(", ")}); a return has at most one`);
}
