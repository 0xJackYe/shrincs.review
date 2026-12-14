import { execFileSync } from "node:child_process";
import { mkdtempSync, mkdirSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { devNull, tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { indexSource } from "../ops/proof-declarations.ts";
import { inventory } from "../ops/proof-inventory.ts";

describe("Lean declaration sites", () => {
  it("tracks namespace scopes, explicit universes, qualified names and private declarations", () => {
    const index = indexSource("lean", [
      "public import Shapes.Common", "namespace Shapes", "noncomputable section", "namespace Finite",
      "@[simp] private theorem size.{u} : True := by trivial",
      "lemma «size with spaces» : True := by trivial", "end Finite", "end",
      "def count : Nat := 1", "theorem _root_.A.B : True := by trivial", "end Shapes",
      "structure Box where", "  size : Nat", "example : True := by trivial",
    ].join("\r\n"));
    expect(index.imports).toEqual([{ value: "Shapes.Common", line: 1 }]);
    expect(index.declarations).toEqual([
      { kind: "theorem", name: "Shapes.Finite.size", line: 5 },
      { kind: "lemma", name: "Shapes.Finite.«size with spaces»", line: 6 },
      { kind: "def", name: "Shapes.count", line: 9 },
      { kind: "theorem", name: "A.B", line: 10 },
      { kind: "structure", name: "Box", line: 12 },
      { kind: "example", name: null, line: 14 },
    ]);
  });

  it("keeps lexical markers separate from declarations and ignores comments, characters and strings", () => {
    const index = indexSource("lean", [
      "/- a /- sorry -/", "axiom ignored : True -/", "def q := '\"' -- unsafe",
      'def label := "escaped \\" sorry"', 'def raw := r#"sorry " still inside"#',
      "axiom assumed : True", "opaque value : Nat", "@[extern \"symbol\"] unsafe def f := 0",
      "@[implemented_by f] def g := 0", "theorem", "  actual : True := by sorry", "def sorryCount := 1",
    ].join("\n"));
    expect(index.markers.map(t => [t.value, t.line])).toEqual([
      ["axiom", 6], ["opaque", 7], ["extern", 8], ["unsafe", 8], ["implemented_by", 9], ["sorry", 11],
    ]);
    expect(index.declarations.map(d => d.name)).toEqual(["q", "label", "raw", "assumed", "value", "f", "g", "actual", "sorryCount"]);
    expect(index.declarations.find(d => d.name === "actual")?.line).toBe(10);
  });

  it("preserves scope across mutual blocks, attributes and anonymous instances", () => {
    const src = "namespace X\nmutual\n def a := 0\n def b := 1\nend\n@[simp,\n  inline] def c := b\ninstance : Foo := f\nend X";
    expect(indexSource("lean", src).declarations.map(d => d.name)).toEqual(["X.a", "X.b", "X.c", null]);
  });
});

describe("Rocq declaration sites", () => {
  it("records grouped binders at the name and ignores nested binders in the type", () => {
    const src = [
      "Context {T : Type}. Variables (x y : T) (f : T -> T).",
      "Hypotheses (left : forall (z : T), f z = z)",
      "  (right : f x = y). Axiom plain : forall (w : T), w = w.",
    ].join("\n");
    expect(indexSource("rocq", src).declarations.map(d => [d.name, d.line])).toEqual([
      ["T", 1], ["x", 1], ["y", 1], ["f", 1], ["left", 2], ["right", 3], ["plain", 3],
    ]);
  });

  it("separates sentences, module aliases, sections and qualified references", () => {
    const index = indexSource("rocq", [
      "From Base Require Import Items Tools.Count.", "Module Inventory. Module Alias := Tools.Count.",
      "Section Sizes. Variables x y : nat. Hypothesis small : x = y.",
      "#[local] Lemma", "  local_count : x = y. Proof. exact small. Qed.",
      "End Sizes. Definition one := Alias.one.", "End Inventory. Theorem outer : True. Admitted.",
    ].join("\n"));
    expect(index.imports.map(t => t.value)).toEqual(["Base.Items", "Base.Tools.Count"]);
    expect(index.declarations.map(d => [d.name, d.line])).toEqual([
      ["Inventory.x", 3], ["Inventory.y", 3], ["Inventory.small", 3], ["Inventory.local_count", 4],
      ["Inventory.one", 6], ["outer", 7],
    ]);
    expect(index.markers).toEqual([{ value: "Hypothesis", line: 3 }, { value: "Admitted", line: 7 }]);
  });

  it("skips nested comments, doubled quotes, and proof markers in prose", () => {
    const index = indexSource("rocq", [
      '(* (* Parameter p : nat. *) "*)" Axiom a : True. *)', 'Definition label := "A. ""Abort.""".',
      "Module Type Signatures. Parameters a b : nat. Axiom equal : a = b. End Signatures.",
      "Goal True. Abort. Remark ok : True. Proof. exact I. Qed.",
    ].join("\n"));
    expect(index.declarations.map(d => d.name)).toEqual(["label", "Signatures.a", "Signatures.b", "Signatures.equal", null, "ok"]);
    expect(index.markers.map(t => t.value)).toEqual(["Parameters", "Axiom", "Abort"]);
  });
});

it("fails on an unterminated comment or string instead of silently truncating the index", () => {
  expect(() => indexSource("lean", "\n/- a /- nested -/")).toThrow(/comment at line 2/);
  expect(() => indexSource("rocq", 'Definition label := "unfinished.')).toThrow(/string at line 1/);
  expect(() => indexSource("lean", "@[simp,\n  inline")).toThrow(/attribute/);
});

// Use a throwaway repository with original fixtures. Never invoke Lean or Rocq.
function fixture(test: (dir: string, commit: string) => void) {
  const dir = mkdtempSync(join(tmpdir(), "inventory-"));
  const git = (...args: string[]) => execFileSync("git", ["-c", "user.name=Example", "-c", "user.email=test@example.invalid", ...args], {
    cwd: dir, encoding: "utf8", env: { PATH: process.env.PATH, GIT_CONFIG_GLOBAL: devNull, GIT_CONFIG_NOSYSTEM: "1" },
  }).trim();
  try {
    git("init", "--quiet", "--template=");
    mkdirSync(join(dir, "proof"));
    writeFileSync(join(dir, "proof", "A B.lean"), "theorem α : True := by trivial\n");
    writeFileSync(join(dir, "proof", "C.v"), "Theorem alpha : True. Proof. exact I. Qed.");
    writeFileSync(join(dir, "proof", "readme.md"), "No proof text here.");
    symlinkSync("proof/C.v", join(dir, "alias.v"));
    git("add", ".");
    git("commit", "--quiet", "-m", "fixture");
    const oid = git("rev-parse", "HEAD");
    writeFileSync(join(dir, "proof", "A B.lean"), "def changed := 7");
    test(dir, oid);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

describe("pinned Git input", () => {
  it("uses committed blobs, supports a single file and emits only metadata", () => {
    fixture((repo, commit) => {
      const report = inventory(repo, commit, "proof/");
      expect(report.sources.map(f => f.path)).toEqual(["proof/A B.lean", "proof/C.v"]);
      expect(report.sources.map(f => f.declarations[0]?.name)).toEqual(["α", "alpha"]);
      expect(report.sources[0]?.blob).toMatch(/^[0-9a-f]{40}$/);
      expect(inventory(repo, commit, "proof/C.v").sources).toEqual(report.sources.slice(1));
      expect(JSON.stringify(report)).not.toMatch(/trivial|changed|exact I/);
    });
  });

  it("refuses ambiguous revisions, missing source paths and symlinks", () => {
    fixture((repo, commit) => {
      for (const rev of ["HEAD", commit.slice(0, 12), "--help"]) expect(() => inventory(repo, rev)).toThrow(/full lowercase/);
      expect(() => inventory(repo, commit, "../")).toThrow(/relative/);
      expect(() => inventory(repo, commit, "proof/*.v")).toThrow(/No .lean/);
      expect(() => inventory(repo, commit)).toThrow(/regular/);
    });
  });
});
