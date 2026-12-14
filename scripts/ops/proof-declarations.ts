// Read declaration sites, module references and proof markers from source text.
// Never expand macros, run a build or infer a theorem's dependencies from an import.
type Language = "lean" | "rocq";
type Token = { value: string; line: number };
type Declaration = { kind: string; name: string | null; line: number };
type Index = { declarations: Declaration[]; imports: Token[]; markers: Token[] };

const leanKinds = new Set(["theorem", "lemma", "example", "def", "abbrev", "opaque", "axiom", "structure",
  "inductive", "class", "instance"]);
const rocqKinds = new Set(["Theorem", "Lemma", "Fact", "Remark", "Corollary", "Proposition", "Property", "Example",
  "Definition", "Fixpoint", "CoFixpoint", "Inductive", "CoInductive", "Record", "Structure", "Class", "Instance",
  "Axiom", "Axioms", "Conjecture", "Parameter", "Parameters", "Hypothesis", "Hypotheses", "Variable", "Variables", "Context", "Goal"]);

// Lean quoted names can contain spaces and punctuation. Universe parameters like .{u} are not part of a name.
const component = /(?:«[^»\n]+»|[\p{L}_][\p{L}\p{N}\p{M}_'!?₀-₉]*)/u.source;
const namePattern = new RegExp(component + "(?:\\." + component + ")*", "uy");
const identifier = new RegExp("^" + component + "(?:\\." + component + ")*$", "u");

/** Keep line numbers through nested comments and multiline literals. A literal still separates adjacent tokens. */
function* tokens(language: Language, input: string): Generator<Token> {
  const text = input.replace(/\r\n?/g, "\n");
  const lean = language === "lean";
  const open = lean ? "/-" : "(*";
  const close = lean ? "-/" : "*)";
  const quote = /r(#*)"/y;
  let line = 1;
  let i = 0;

  // At entry, i is just after the opening delimiter. Rocq doubles a quote inside a string,
  // including a quoted example in a comment.
  function skipString(end: string, escaped: boolean) {
    const start = line;
    while (i < text.length) {
      if (!lean && text.startsWith('""', i)) { i += 2; continue; }
      if (text.startsWith(end, i)) { i += end.length; return; }
      if (escaped && text[i] === "\\") i++;
      if (text[i++] === "\n") line++;
    }
    throw new Error("Unclosed string at line " + start);
  }

  while (i < text.length) {
    const char = text[i]!;
    if (/\s/.test(char)) {
      if (char === "\n") line++;
      i++;
      continue;
    }
    if (lean && text.startsWith("--", i)) {
      const next = text.indexOf("\n", i);
      i = next < 0 ? text.length : next;
      continue;
    }
    const start = line;
    if (text.startsWith(open, i)) {
      let depth = 1;
      i += 2;
      while (i < text.length && depth) {
        if (!lean && text[i] === '"') { i++; skipString('"', false); }
        else if (text.startsWith(open, i)) { depth++; i += 2; }
        else if (text.startsWith(close, i)) { depth--; i += 2; }
        else if (text[i++] === "\n") line++;
      }
      if (depth) throw new Error("Unclosed comment at line " + start);
      continue;
    }
    quote.lastIndex = i;
    const raw = lean && char === "r" ? quote.exec(text) : null;
    if (raw || char === '"') {
      const triple = lean && !raw && text.startsWith('"""', i);
      const end = triple ? '"""' : '"' + (raw?.[1] ?? "");
      i += raw?.[0].length ?? end.length;
      skipString(end, lean && !raw);
      yield { value: '"', line: start };
      continue;
    }
    if (lean && char === "'") {
      const literal = /^'(?:\\[^\n]|[^\\'\n])'/u.exec(text.slice(i, i + 6));
      if (literal) {
        i += literal[0].length;
        yield { value: "'", line };
        continue;
      }
    }
    namePattern.lastIndex = i;
    const word = namePattern.exec(text)?.[0];
    const value = word ?? (text.startsWith(":=", i) ? ":=" : char);
    i += value.length;
    yield { value, line };
  }
}

const leanPrefixes = new Set(["private", "public", "protected", "noncomputable", "partial", "unsafe", "nonrec", "meta", "local", "scoped"]);
const rocqPrefixes = new Set(["Local", "Global", "Polymorphic", "Monomorphic", "Program", "Cumulative", "Private", "Time"]);
const binders = new Set(["Axiom", "Axioms", "Parameter", "Parameters", "Hypothesis", "Hypotheses", "Variable", "Variables", "Conjecture", "Context"]);

// A sentence may introduce several names with a common type, or several parenthesised groups.
// Ignore binders inside the types themselves.
function rocqBinders(args: Token[], add: (name: string, line: number) => void) {
  const grouped = args[0]?.value === "(" || args[0]?.value === "{";
  let depth = 0;
  let names = !grouped;
  for (const t of args) {
    if (t.value === "(" || t.value === "{") {
      if (!grouped) break;
      names = ++depth === 1;
    } else if (t.value === ")" || t.value === "}") {
      depth--;
      names = false;
    } else if (names) {
      if (identifier.test(t.value)) add(t.value, t.line);
      else names = false;
    }
  }
}

export function indexSource(language: Language, text: string): Index {
  const lean = language === "lean";
  const kinds = lean ? leanKinds : rocqKinds;
  const prefixes = lean ? leanPrefixes : rocqPrefixes;
  const markers = new Set(lean ? ["sorry", "admit", "axiom", "opaque", "unsafe", "implemented_by", "extern"]
    : ["Admitted", "Axiom", "Axioms", "Parameter", "Parameters", "Hypothesis", "Hypotheses", "Abort"]);
  const out: Index = { declarations: [], imports: [], markers: [] };
  const scopes: string[] = [];
  let command: Token[] = [];
  let attributeDepth = 0;

  function consume() {
    let i = 0;
    const first = command[i++];
    if (!first) return;
    const { value: kind, line } = first;
    const name = command[i]?.value;
    if (lean && kind === "namespace" && name) { scopes.push(name); return; }
    if (!lean && kind === "Module") {
      if (name === "Type" || name === "Import" || name === "Export") i++;
      if (!command.some(t => t.value === ":=")) scopes.push(command[i]?.value ?? "");
      return;
    }
    if (lean ? kind === "section" || kind === "mutual" : kind === "Section") { scopes.push(""); return; }
    if (kind === (lean ? "end" : "End")) { scopes.pop(); return; }

    if (lean && kind === "import") {
      for (const t of command.slice(i)) if (identifier.test(t.value) && t.value !== "all") out.imports.push(t);
      return;
    }
    if (!lean && (kind === "From" || kind === "Require")) {
      const prefix = kind === "From" && name ? name + "." : "";
      if (kind === "From") {
        if (command[i + 1]?.value !== "Require") return;
        i += 2;
      }
      if (command[i]?.value === "Import" || command[i]?.value === "Export") i++;
      for (const t of command.slice(i)) if (identifier.test(t.value)) out.imports.push({ value: prefix + t.value, line: t.line });
      return;
    }
    if (!kinds.has(kind)) return;
    const add = (local: string | undefined, location = line) => {
      let qualified = null;
      if (local && identifier.test(local)) {
        qualified = lean && local.startsWith("_root_.") ? local.slice(7) : [...scopes, local].filter(Boolean).join(".");
      }
      out.declarations.push({ kind, name: qualified, line: location });
    };
    if (!lean && binders.has(kind)) {
      rocqBinders(command.slice(i), add);
    } else if (lean && kind === "class" && name === "inductive") {
      add(command[i + 1]?.value);
    } else {
      add(kind === "example" || kind === "Goal" ? undefined : name);
    }
  }

  for (const token of tokens(language, text)) {
    if (markers.has(token.value)) out.markers.push(token);
    // Attributes can contain nested lists, modifiers and line breaks.
    if (attributeDepth) {
      if (token.value === "[") attributeDepth++;
      if (token.value === "]") attributeDepth--;
      continue;
    }
    if (token.value === "[" && command.length === 1 && command[0]!.value === (lean ? "@" : "#")) {
      command = [];
      attributeDepth = 1;
      continue;
    }
    if (lean && command.length && token.line !== command[command.length - 1]!.line) {
      const key = command[0]!.value;
      // A declaration name or namespace can start on the following line.
      if (command.length > 1 || !(kinds.has(key) || key === "namespace" || key === "import")) {
        consume();
        command = [];
      }
    }
    if (!command.length && prefixes.has(token.value)) continue;
    if (!lean && token.value === ".") {
      consume();
      command = [];
    } else {
      command.push(token);
    }
  }
  if (attributeDepth) throw new Error("Unclosed attribute");
  if (command.length) consume();
  return out;
}
