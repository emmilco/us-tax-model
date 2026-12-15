// The scope of a direct mutation run (`mutate` outside check-all): the mutants of the lines a branch changed against
// its base, with the lines they read and the lines that read them. check-all's full tier runs `mutate --whole`, every
// mutant; `--whole` gives the same run by hand, and `--base REF` names the base (default: the merge base of HEAD and
// `next`). The scope is computed from the files that differ between the base and the working tree:
//
//  - a form file of the year (forms/<year>/<f>.yaml, forms/ny/<year>/<f>.yaml): the lines whose YAML differs, added
//    or removed (every line of the document when anything outside its lines differs);
//  - a fixture file of the year, or the interview's question bank or coverage rows: every line of the forms named by
//    the input keys and expectations on the changed lines of the file (as tools/change_scope.py reads them);
//  - a path no mutation run reads (tools, docs, reports, reviews, sources, the root Markdown files, another year's
//    files): nothing;
//  - any other path (the engine, parameters, tables, the schema, the year files, the interview profiles): the whole
//    run, since it can change any mutant's outcome.
//
// To each changed line are added the lines, parameters and tables its YAML names, before and after the change, and the
// lines whose expression, refusal gates, display condition or gate names it in the current data (one step each way).
// A mutant is in scope when its location (`where`) is one of these. The scoped run is weaker than the whole one: a
// mutant on a line two steps from a change, or one that only a changed or removed fixture case killed, is judged only
// by the whole run of the release's full tier.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { parse as parseYaml } from "yaml";
import type { CanonicalData } from "./types.js";
import { YEAR } from "./year.js";

const ROOT = resolve(import.meta.dirname, "../..");

export type MutationScope = { whole: string } | { base: string; paths: string[]; changed: string[]; sites: Set<string> };

/** One path that differs from the base: its content at the base and now (null where absent), for a form file; the
 * changed lines of its diff, for a fixture or interview file. */
export interface Change { path: string; before: string | null; after: string | null; diffLines: string[] }

/** The paths a mutation run of `year` never reads. */
export function ignored(path: string, year = YEAR): boolean {
  if (/^(tools|reports|rendered|reviews|sources|research|lean|ui|spec|ambiguities|docs|bug_pending|handoffs|\.claude|\.github)\//.test(path)) return true;
  if (!path.includes("/") && (path.endsWith(".md") || path === ".gitignore" || path.startsWith("LICENSE"))) return true;
  const y = /^(?:forms|fixtures|interview|tables|canonical|sources|rendered|reviews|params|carryover|ambiguities)\/(?:ny\/)?(\d{4})(?:\/|\.yaml$)/.exec(path);
  return y !== null && Number(y[1]) !== year;
}

const formFile = (year: number) => new RegExp(`^forms/(?:ny/)?${year}/[^/]+\\.yaml$`);
const keyedFile = (year: number) => new RegExp(`^(?:fixtures/(?:ny/)?${year}/|interview/${year}/coverage/|interview/${year}/questions\\.yaml$)`);

type YamlLine = { id: string } & Record<string, unknown>;
type YamlDoc = { id: string; lines?: YamlLine[] } & Record<string, unknown>;

function docOf(text: string | null): YamlDoc | null {
  if (text === null) return null;
  const raw = parseYaml(text) as { form?: YamlDoc; def?: YamlDoc } | null;
  return raw?.form ?? raw?.def ?? null;
}

function strings(node: unknown, out: Set<string>): Set<string> {
  if (typeof node === "string") out.add(node);
  else if (Array.isArray(node)) for (const n of node) strings(n, out);
  else if (node && typeof node === "object") for (const v of Object.values(node)) strings(v, out);
  return out;
}

/** The qualified id of a line written `local` in document `doc`: a form's line ids carry the document's id, a
 * definition's are local to it. */
const canonicalId = (doc: string, local: string): string => local.startsWith(doc + ".") ? local : `${doc}.${local}`;

/** The scope of `changes` on `data` (the current build). */
export function scopeOf(data: CanonicalData, changes: Change[], year = YEAR): { whole: string } | { changed: string[]; sites: Set<string> } {
  const docs = [...data.forms, ...data.defs];
  // Lines by their qualified id (a definition's line ids are local to it, and repeat across definitions).
  const whereOf = new Map<string, string>();
  for (const d of docs) for (const l of d.lines) whereOf.set(canonicalId(d.id, l.id), `${d.id}.${l.id}`);
  const params = new Set(Object.keys(data.params.values));
  const tables = new Set(data.tables.map((t) => t.id));
  const changed = new Set<string>();
  const named = new Set<string>();
  const nameIn = (doc: string, node: unknown): void => {
    for (const s of strings(node, new Set())) {
      if (whereOf.has(s) || params.has(s) || tables.has(s)) named.add(s);
      else if (whereOf.has(`${doc}.${s}`)) named.add(`${doc}.${s}`);
    }
  };
  for (const c of changes) {
    if (ignored(c.path, year)) continue;
    if (formFile(year).test(c.path)) {
      const [before, after] = [docOf(c.before), docOf(c.after)];
      const id = (after ?? before)?.id;
      if (id === undefined) continue;
      const rest = (d: YamlDoc | null) => d === null ? null : JSON.stringify({ ...d, lines: undefined });
      const wholeDoc = before === null || after === null || before.id !== after.id || rest(before) !== rest(after);
      const lines = (d: YamlDoc | null) => new Map((d?.lines ?? []).map((l) => [l.id, l] as const));
      const [b, a] = [lines(before), lines(after)];
      for (const local of new Set([...b.keys(), ...a.keys()])) {
        if (!wholeDoc && JSON.stringify(b.get(local)) === JSON.stringify(a.get(local))) continue;
        changed.add(canonicalId(id, local));
        nameIn(id, b.get(local));
        nameIn(id, a.get(local));
      }
      if (before && after && before.id !== after.id) for (const l of before.lines ?? []) changed.add(canonicalId(before.id, l.id));
      continue;
    }
    if (keyedFile(year).test(c.path)) {
      const ids = new Set(docs.map((d) => d.id));
      const touched = new Set(c.diffLines.flatMap((line) => (line.match(/\$?[A-Za-z_][\w$@.\[\]-]*/g) ?? []).flatMap((w) => w.replace(/\[[^\]]*\]/g, "").replace(/^\$/, "").split(/[.@]/))).filter((s) => ids.has(s)));
      for (const d of docs) if (touched.has(d.id)) for (const l of d.lines) changed.add(canonicalId(d.id, l.id));
      continue;
    }
    return { whole: `${c.path} can change any mutant's outcome` };
  }
  const sites = new Set<string>();
  const site = (name: string): void => { const w = whereOf.get(name); if (w !== undefined) sites.add(w); else if (params.has(name) || tables.has(name)) sites.add(name); };
  for (const id of changed) site(id);
  for (const n of named) site(n);
  for (const d of docs) for (const l of d.lines) {
    const reads = strings([l.expr, l.refuses ?? [], l.shown_when ?? null, (l as { gated_by?: unknown }).gated_by ?? null], new Set());
    for (const r of reads) if (changed.has(r) || changed.has(`${d.id}.${r}`)) { site(canonicalId(d.id, l.id)); break; }
  }
  return { changed: [...changed].sort(), sites };
}

function git(args: string[]): string {
  return execFileSync("git", args, { cwd: ROOT, encoding: "utf8", maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "pipe"] });
}

/** The scope of the working tree against `base` (default: the merge base of HEAD and next), or a reason to run whole. */
export function mutationScope(data: CanonicalData, base?: string): MutationScope {
  let ref: string;
  try {
    if (base === undefined) {
      const branch = git(["rev-parse", "--abbrev-ref", "HEAD"]).trim();
      if (branch === "next" || branch === "main" || branch === "HEAD") return { whole: `on ${branch === "HEAD" ? "a detached HEAD" : branch}, a direct run is whole (--base REF scopes it)` };
      ref = git(["merge-base", "HEAD", "next"]).trim();
    } else ref = git(["rev-parse", "--verify", `${base}^{commit}`]).trim();
  } catch (e) {
    return { whole: `no base to scope against (${(e as Error).message.split("\n")[0]})` };
  }
  const paths = [...new Set([
    ...git(["diff", "--name-only", "--no-renames", ref]).split("\n"),
    ...git(["ls-files", "--others", "--exclude-standard"]).split("\n"),
  ].filter(Boolean))].sort();
  const show = (p: string): string | null => { try { return git(["show", `${ref}:${p}`]); } catch { return null; } };
  const now = (p: string): string | null => existsSync(join(ROOT, p)) ? readFileSync(join(ROOT, p), "utf8") : null;
  const changes: Change[] = paths.filter((p) => !ignored(p)).map((p) => {
    if (formFile(YEAR).test(p)) return { path: p, before: show(p), after: now(p), diffLines: [] };
    if (!keyedFile(YEAR).test(p)) return { path: p, before: null, after: null, diffLines: [] };
    const text = now(p);
    const diff = show(p) === null || text === null ? (text ?? show(p) ?? "").split("\n")
      : git(["diff", "-U0", "--no-renames", ref, "--", p]).split("\n").filter((l) => /^[+-](?![+-])/.test(l));
    return { path: p, before: null, after: null, diffLines: diff };
  });
  const s = scopeOf(data, changes);
  return "whole" in s ? s : { base: ref, paths, ...s };
}

/** `--whole` and `--base REF` of the mutate command. */
export function scopeArgs(args: string[]): { whole: boolean; base?: string } {
  const at = args.indexOf("--base");
  return { whole: args.includes("--whole"), ...(at >= 0 && args[at + 1] !== undefined ? { base: args[at + 1]! } : {}) };
}

/** The scope on a synthetic build: a changed line brings itself, what it names and what reads it; an unchanged file,
 * an ignored path and another year's files bring nothing; a fixture brings its forms; any other path is whole. */
export function mutationScopeSelfTest(): string[] {
  const problems: string[] = [];
  const line = (id: string, expr: unknown, extra: Record<string, unknown> = {}) => ({ id, printed: "1", label: "l", type: "NonNegDollars", expr, cite: null, ...extra });
  const data = {
    forms: [
      { id: "a", kind: "form", lines: [line("a.x", { op: "input", source: "x?" }), line("a.y", { op: "copy", from: "a.x" }), line("a.z", { op: "sum", of: ["a.y", "a.w"] }), line("a.w", { op: "param", ref: "p.one" }), line("a.v", { op: "copy", from: "a.w" }, { refuses: [{ when: "a.y" }] })] },
      { id: "b", kind: "form", lines: [line("b.q", { op: "copy", from: "a.v" })] },
    ],
    defs: [{ id: "d", kind: "def", lines: [line("inst", { op: "input", source: "x" }), line("y", { op: "copy", from: "inst" })] }], tables: [{ id: "t.rates" }], params: { values: { "p.one": {}, "p.two": {} }, enums: {} }, register: { entries: [] },
  } as unknown as CanonicalData;
  const yaml = (lines: string) => `form:\n  id: a\n  kind: form\n  lines:\n${lines}`;
  const base = yaml("  - id: x\n    expr: {op: input}\n  - id: y\n    expr: {op: copy, from: a.x}\n  - id: w\n    expr: {op: param, ref: p.one}\n");
  const run = (what: string, changes: Change[], expect: string[] | "whole") => {
    try {
      const s = scopeOf(data, changes, 2025);
      const got = "whole" in s ? "whole" : [...s.sites].sort();
      assert.deepEqual(got, expect === "whole" ? "whole" : [...expect].sort());
    } catch (e) { problems.push(`mutation scope self-test: ${what}: ${(e as Error).message.split("\n").slice(0, 4).join(" ")}`); }
  };
  run("an unchanged form file", [{ path: "forms/2025/a.yaml", before: base, after: base, diffLines: [] }], []);
  run("a changed line", [{ path: "forms/2025/a.yaml", before: base, after: base.replace("from: a.x", "from: a.w"), diffLines: [] }],
    ["a.a.y", "a.a.x", "a.a.w", "a.a.z", "a.a.v"]);
  run("a reworded label only", [{ path: "forms/2025/a.yaml", before: base, after: base.replace("ref: p.one}", "ref: p.one}\n    label: new"), diffLines: [] }], ["a.a.w", "p.one", "a.a.z", "a.a.v"]);
  run("a document field outside its lines", [{ path: "forms/2025/a.yaml", before: base, after: base.replace("kind: form", "kind: form\n  title: T"), diffLines: [] }],
    ["a.a.x", "a.a.y", "a.a.w", "p.one", "a.a.z", "a.a.v"]);
  run("a fixture naming form b", [{ path: "fixtures/2025/b.json", before: null, after: null, diffLines: ['+  "b.q": 100,'] }], ["b.b.q"]);
  run("a definition's local line", [{ path: "forms/2025/d.yaml", before: "def:\n  id: d\n  lines:\n  - id: inst\n    expr: {op: input}\n",
    after: "def:\n  id: d\n  lines:\n  - id: inst\n    expr: {op: input, source: x}\n", diffLines: [] }], ["d.inst", "d.y"]);
  run("ignored paths", ["tools/x.py", "docs/y.md", "TASKS.md", "forms/2026/a.yaml", "params/2026.yaml", "fixtures/ny/2026/a.json"].map((path) => ({ path, before: null, after: null, diffLines: [] })), []);
  run("the engine", [{ path: "engine/src/eval.ts", before: null, after: null, diffLines: [] }], "whole");
  run("the parameters", [{ path: "params/2025.yaml", before: null, after: null, diffLines: [] }], "whole");
  assert.deepEqual(scopeArgs(["--whole"]), { whole: true });
  assert.deepEqual(scopeArgs(["--base", "abc"]), { whole: false, base: "abc" });
  return problems;
}
