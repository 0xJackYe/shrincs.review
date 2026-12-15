import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Prod
import Mathlib.Data.Fintype.Sum
import Mathlib.Data.Fintype.Pi
import Mathlib.Data.Finset.Card
import Mathlib.Data.Nat.Choose.Basic
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Tactic

/-!
# Continuations of an Exclusive Tweak Transcript (`SM-TCR-EXCL`, Definition 4.7)

Formalizes the exclusive-tweak challenge oracle of Definition 4.7 (SHRINCS Security Analysis,
p. 36 and Appendix E pp. 114-115) over a finite disjoint sum `T = T₁ ⊔ T₂ ⊔ T₃` with a pairing
bijection `ω : T₂ ≃ T₃`, length cap `p`, and finite message alphabet `M`:

1. Models the literal list-of-pairs oracle (with all three membership guards and the cap `p`)
   separately from the used-class set oracle.
2. Proves that all three guards together are equivalent (both directions) to reserving a tweak
   class, and that on every input stream (including rejected attempts) both oracles emit the
   exact same decision trace and accept the exact same subsequence.
3. Proves the prefix invariant (exact characterization of reachable prefixes: length `≤ p` and
   duplicate-free class projection), relates tweak classes to the allowed output tweak sets
   `Ω(T_j)` in steps 6–8, and proves pairwise disjointness of `Ω(T_i)` and `Ω(T_j)` for distinct
   accepted positions (and necessity of each of the three guards).
4. Counts the exact number of ordered length-`k` accepted continuations (with no rejected attempts
   between them, allowing repeated messages on distinct classes) after an arbitrary valid prefix
   of length `l` leaving `a` singletons and `d` pairs untouched:
   `h^k * k! * ∑ j ∈ range (k + 1), C(d, j) * 2^j * C(a, k - j)` when `l + k ≤ p`, and `0` above
   the cap, together with all boundary cases and specializations.
-/

open Finset
open scoped BigOperators

namespace ExclusiveTweakCount

/-! ## Section 1: Tweak Space, Pairing Bijection, Classes, and Steps 6–8 -/

/-- Disjoint tweak space `T = T₁ ⊔ T₂ ⊔ T₃`: singletons `α` and two paired copies `β`, `γ`
connected by a bijection `ω : β ≃ γ`. Setting `γ = β` specializes directly to two copies of a
single finite index type connected by a bijection. -/
inductive Tweak (α β γ : Type*) where
  | single : α → Tweak α β γ
  | left   : β → Tweak α β γ
  | right  : γ → Tweak α β γ
  deriving DecidableEq, Repr

/-- Equivalence between `Tweak α β γ` and the explicit disjoint sum `α ⊕ (β ⊕ γ)`. -/
def tweakEquivSum {α β γ : Type*} : Tweak α β γ ≃ α ⊕ (β ⊕ γ) where
  toFun
    | .single a => Sum.inl a
    | .left b   => Sum.inr (Sum.inl b)
    | .right c  => Sum.inr (Sum.inr c)
  invFun
    | Sum.inl a           => .single a
    | Sum.inr (Sum.inl b) => .left b
    | Sum.inr (Sum.inr c) => .right c
  left_inv t := by cases t <;> rfl
  right_inv s := by rcases s with a | b | c <;> rfl

instance instFintypeTweak {α β γ : Type*} [Fintype α] [Fintype β] [Fintype γ] :
    Fintype (Tweak α β γ) :=
  Fintype.ofEquiv (α ⊕ (β ⊕ γ)) tweakEquivSum.symm

theorem card_tweak {α β γ : Type*} [Fintype α] [Fintype β] [Fintype γ] (ω : β ≃ γ) :
    Fintype.card (Tweak α β γ) = Fintype.card α + 2 * Fintype.card β := by
  rw [Fintype.card_congr tweakEquivSum, Fintype.card_sum, Fintype.card_sum,
    ← Fintype.card_congr ω]
  omega

/-- The quotient space of exclusive tweak classes: each singleton in `T₁` is its own class, and
each matched pair `{b, ω(b)}` forms a single pair class indexed by `β`. -/
inductive TweakClass (α β : Type*) where
  | single : α → TweakClass α β
  | pair   : β → TweakClass α β
  deriving DecidableEq, Repr

/-- Equivalence between `TweakClass α β` and `α ⊕ β`. -/
def tweakClassEquivSum {α β : Type*} : TweakClass α β ≃ α ⊕ β where
  toFun
    | .single a => Sum.inl a
    | .pair b   => Sum.inr b
  invFun
    | Sum.inl a => .single a
    | Sum.inr b => .pair b
  left_inv c := by cases c <;> rfl
  right_inv s := by cases s <;> rfl

instance instFintypeTweakClass {α β : Type*} [Fintype α] [Fintype β] :
    Fintype (TweakClass α β) :=
  Fintype.ofEquiv (α ⊕ β) tweakClassEquivSum.symm

theorem card_tweakClass {α β : Type*} [Fintype α] [Fintype β] :
    Fintype.card (TweakClass α β) = Fintype.card α + Fintype.card β := by
  rw [Fintype.card_congr tweakClassEquivSum, Fintype.card_sum]

/-- Projection from a tweak in `T₁ ⊔ T₂ ⊔ T₃` to its exclusive class under `ω : β ≃ γ`. -/
def tweakClass {α β γ : Type*} (ω : β ≃ γ) : Tweak α β γ → TweakClass α β
  | .single a => .single a
  | .left b   => .pair b
  | .right c  => .pair (ω.symm c)

@[simp] theorem tweakClass_single {α β γ : Type*} (ω : β ≃ γ) (a : α) :
    tweakClass ω (Tweak.single a : Tweak α β γ) = TweakClass.single a := rfl

@[simp] theorem tweakClass_left {α β γ : Type*} (ω : β ≃ γ) (b : β) :
    tweakClass ω (Tweak.left b : Tweak α β γ) = (TweakClass.pair b : TweakClass α β) := rfl

@[simp] theorem tweakClass_right {α β γ : Type*} (ω : β ≃ γ) (c : γ) :
    tweakClass ω (Tweak.right c : Tweak α β γ) = (TweakClass.pair (ω.symm c) : TweakClass α β) := rfl

@[simp] theorem tweakClass_right_apply {α β γ : Type*} (ω : β ≃ γ) (b : β) :
    tweakClass ω (Tweak.right (ω b) : Tweak α β γ) = (TweakClass.pair b : TweakClass α β) := by
  simp [tweakClass]

/-- Literal step 6–8 condition of Definition 4.7: given challenge tweak `T_j`, `T*` is an allowed
collision tweak iff it passes steps 6, 7, and 8. -/
def outputTweakAllowed {α β γ : Type*} (ω : β ≃ γ) : Tweak α β γ → Tweak α β γ → Prop
  | .single a, t' => t' = .single a
  | .left b,   t' => t' = .left b ∨ t' = .right (ω b)
  | .right c,  t' => t' = .right c ∨ t' = .left (ω.symm c)

/-- The finite set `Ω(T)` of allowed output tweaks for challenge tweak `T` (Appendix E, p. 116). -/
def allowedTweaks {α β γ : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) : Tweak α β γ → Finset (Tweak α β γ)
  | .single a => {.single a}
  | .left b   => {.left b, .right (ω b)}
  | .right c  => {.right c, .left (ω.symm c)}

theorem outputTweakAllowed_iff_tweakClass_eq {α β γ : Type*} (ω : β ≃ γ)
    (t t' : Tweak α β γ) :
    outputTweakAllowed ω t t' ↔ tweakClass ω t' = tweakClass ω t := by
  cases t <;> cases t' <;> simp [outputTweakAllowed, tweakClass]
  · constructor
    · rintro rfl; simp
    · intro h; exact ω.symm_apply_eq.mp h

theorem mem_allowedTweaks_iff {α β γ : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (t t' : Tweak α β γ) :
    t' ∈ allowedTweaks ω t ↔ outputTweakAllowed ω t t' := by
  cases t <;> simp [allowedTweaks, outputTweakAllowed]

theorem mem_allowedTweaks_iff_tweakClass_eq {α β γ : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (t t' : Tweak α β γ) :
    t' ∈ allowedTweaks ω t ↔ tweakClass ω t' = tweakClass ω t := by
  rw [mem_allowedTweaks_iff, outputTweakAllowed_iff_tweakClass_eq]

theorem allowedTweaks_eq_filter {α β γ : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ]
    (ω : β ≃ γ) (t : Tweak α β γ) :
    allowedTweaks ω t = Finset.univ.filter (fun t' => tweakClass ω t' = tweakClass ω t) := by
  ext t'
  simp [mem_allowedTweaks_iff_tweakClass_eq]

theorem self_mem_allowedTweaks {α β γ : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (t : Tweak α β γ) :
    t ∈ allowedTweaks ω t := by
  rw [mem_allowedTweaks_iff_tweakClass_eq]

theorem allowedTweaks_disjoint_iff {α β γ : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (t₁ t₂ : Tweak α β γ) :
    Disjoint (allowedTweaks ω t₁) (allowedTweaks ω t₂) ↔
      tweakClass ω t₁ ≠ tweakClass ω t₂ := by
  constructor
  · intro hdisj heq
    have h1 : t₁ ∈ allowedTweaks ω t₁ := self_mem_allowedTweaks ω t₁
    have h2 : t₁ ∈ allowedTweaks ω t₂ := (mem_allowedTweaks_iff_tweakClass_eq ω t₂ t₁).mpr heq
    exact Finset.disjoint_left.mp hdisj h1 h2
  · intro hne
    rw [Finset.disjoint_left]
    intro t' h1 h2
    rw [mem_allowedTweaks_iff_tweakClass_eq] at h1 h2
    exact hne (h1.symm.trans h2)

theorem card_allowedTweaks_single {α β γ : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (a : α) :
    (allowedTweaks ω (Tweak.single a : Tweak α β γ)).card = 1 := by
  simp [allowedTweaks]

theorem card_allowedTweaks_left {α β γ : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (b : β) :
    (allowedTweaks ω (Tweak.left b : Tweak α β γ)).card = 2 := by
  simp [allowedTweaks]

theorem card_allowedTweaks_right {α β γ : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (c : γ) :
    (allowedTweaks ω (Tweak.right c : Tweak α β γ)).card = 2 := by
  simp [allowedTweaks]

/-! ## Section 2: Literal List Oracle vs. Class-Set Oracle -/

/-- Guard 1 of Definition 4.7 step 3: covers EVERY tweak `T ∈ T` (`T₁ ∪ T₂ ∪ T₃`); rejects if
there exists `m' ∈ M` with `(T, m') ∈ Q`. -/
def guardSame {α β γ M : Type*} (Q : List (Tweak α β γ × M)) (t : Tweak α β γ) : Prop :=
  ¬ ∃ m' : M, (t, m') ∈ Q

/-- Guard 2 of Definition 4.7 step 3: if `T ∈ T₂`, rejects if there exists `m' ∈ M` with
`(ω(T), m') ∈ Q`. -/
def guardPartnerLeft {α β γ M : Type*} (ω : β ≃ γ)
    (Q : List (Tweak α β γ × M)) : Tweak α β γ → Prop
  | .left b => ¬ ∃ m' : M, (Tweak.right (ω b), m') ∈ Q
  | _       => True

/-- Guard 3 of Definition 4.7 step 3: if `T ∈ T₃`, rejects if there exists `m' ∈ M` with
`(ω⁻¹(T), m') ∈ Q`. -/
def guardPartnerRight {α β γ M : Type*} (ω : β ≃ γ)
    (Q : List (Tweak α β γ × M)) : Tweak α β γ → Prop
  | .right c => ¬ ∃ m' : M, (Tweak.left (ω.symm c), m') ∈ Q
  | _        => True

theorem guardSame_iff_forall {α β γ M : Type*} (Q : List (Tweak α β γ × M)) (t : Tweak α β γ) :
    guardSame Q t ↔ ∀ e ∈ Q, e.1 ≠ t := by
  constructor
  · intro h e he ht
    rcases e with ⟨t', m'⟩
    simp only at ht
    subst ht
    exact h ⟨m', he⟩
  · rintro h ⟨m', hm'⟩
    exact h (t, m') hm' rfl

theorem guardPartnerLeft_left_iff_forall {α β γ M : Type*} (ω : β ≃ γ)
    (Q : List (Tweak α β γ × M)) (b : β) :
    guardPartnerLeft ω Q (.left b) ↔ ∀ e ∈ Q, e.1 ≠ Tweak.right (ω b) := by
  simp only [guardPartnerLeft]
  constructor
  · intro h e he ht
    rcases e with ⟨t', m'⟩
    simp only at ht
    subst ht
    exact h ⟨m', he⟩
  · rintro h ⟨m', hm'⟩
    exact h (Tweak.right (ω b), m') hm' rfl

theorem guardPartnerRight_right_iff_forall {α β γ M : Type*} (ω : β ≃ γ)
    (Q : List (Tweak α β γ × M)) (c : γ) :
    guardPartnerRight ω Q (.right c) ↔ ∀ e ∈ Q, e.1 ≠ Tweak.left (ω.symm c) := by
  simp only [guardPartnerRight]
  constructor
  · intro h e he ht
    rcases e with ⟨t', m'⟩
    simp only at ht
    subst ht
    exact h ⟨m', he⟩
  · rintro h ⟨m', hm'⟩
    exact h (Tweak.left (ω.symm c), m') hm' rfl

instance instDecidableGuardSame {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (Q : List (Tweak α β γ × M)) (t : Tweak α β γ) :
    Decidable (guardSame Q t) :=
  decidable_of_iff (∀ e ∈ Q, e.1 ≠ t) (guardSame_iff_forall Q t).symm

instance instDecidableGuardPartnerLeft {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) :
    ∀ t : Tweak α β γ, Decidable (guardPartnerLeft ω Q t)
  | .single _ => isTrue trivial
  | .right _  => isTrue trivial
  | .left b   =>
    decidable_of_iff (∀ e ∈ Q, e.1 ≠ Tweak.right (ω b))
      (guardPartnerLeft_left_iff_forall ω Q b).symm

instance instDecidableGuardPartnerRight {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) :
    ∀ t : Tweak α β γ, Decidable (guardPartnerRight ω Q t)
  | .single _ => isTrue trivial
  | .left _   => isTrue trivial
  | .right c  =>
    decidable_of_iff (∀ e ∈ Q, e.1 ≠ Tweak.left (ω.symm c))
      (guardPartnerRight_right_iff_forall ω Q c).symm

/-- Complete literal admission predicate of Definition 4.7 step 3 on list `Q` with cap `p`. -/
def listAdmits {α β γ M : Type*} (ω : β ≃ γ) (p : ℕ)
    (Q : List (Tweak α β γ × M)) (t : Tweak α β γ) : Prop :=
  Q.length < p ∧ guardSame Q t ∧ guardPartnerLeft ω Q t ∧ guardPartnerRight ω Q t

instance instDecidableListAdmits {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (t : Tweak α β γ) :
    Decidable (listAdmits ω p Q t) :=
  inferInstanceAs (Decidable (Q.length < p ∧ guardSame Q t ∧ guardPartnerLeft ω Q t ∧ guardPartnerRight ω Q t))

/-- Projection of a literal transcript `Q` onto its list of tweak classes. -/
def classList {α β γ M : Type*} (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) :
    List (TweakClass α β) :=
  Q.map (fun e => tweakClass ω e.1)

/-- Set of tweak classes used anywhere in the literal transcript `Q`. -/
def usedClasses {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) : Finset (TweakClass α β) :=
  (classList ω Q).toFinset

@[simp] theorem classList_nil {α β γ M : Type*} (ω : β ≃ γ) :
    classList ω ([] : List (Tweak α β γ × M)) = [] := rfl

@[simp] theorem classList_append {α β γ M : Type*} (ω : β ≃ γ)
    (Q₁ Q₂ : List (Tweak α β γ × M)) :
    classList ω (Q₁ ++ Q₂) = classList ω Q₁ ++ classList ω Q₂ :=
  List.map_append

@[simp] theorem usedClasses_nil {α β γ M : Type*} [DecidableEq α] [DecidableEq β] (ω : β ≃ γ) :
    usedClasses ω ([] : List (Tweak α β γ × M)) = ∅ := rfl

theorem mem_usedClasses_iff {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (c : TweakClass α β) :
    c ∈ usedClasses ω Q ↔ ∃ e ∈ Q, tweakClass ω e.1 = c := by
  simp [usedClasses, classList]

theorem usedClasses_append_singleton {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (q : Tweak α β γ × M) :
    usedClasses ω (Q ++ [q]) = insert (tweakClass ω q.1) (usedClasses ω Q) := by
  ext c
  simp [mem_usedClasses_iff, or_comm, eq_comm]

/-- Direction 1: if all three literal guards hold for `t` against `Q`, then `tweakClass ω t` is
not in `usedClasses ω Q`. -/
theorem threeGuards_imp_not_mem_usedClasses {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (t : Tweak α β γ)
    (h1 : guardSame Q t) (h2 : guardPartnerLeft ω Q t) (h3 : guardPartnerRight ω Q t) :
    tweakClass ω t ∉ usedClasses ω Q := by
  rw [mem_usedClasses_iff]
  rintro ⟨⟨t', m'⟩, hmem, hcls⟩
  cases t with
  | single a =>
    cases t' with
    | single a' =>
      simp [tweakClass] at hcls
      subst hcls
      exact h1 ⟨m', hmem⟩
    | left _ => simp [tweakClass] at hcls
    | right _ => simp [tweakClass] at hcls
  | left b =>
    cases t' with
    | single _ => simp [tweakClass] at hcls
    | left b' =>
      simp [tweakClass] at hcls
      subst hcls
      exact h1 ⟨m', hmem⟩
    | right c' =>
      simp [tweakClass] at hcls
      have hc' : c' = ω b := ω.symm_apply_eq.mp hcls
      subst hc'
      exact h2 ⟨m', hmem⟩
  | right c =>
    cases t' with
    | single _ => simp [tweakClass] at hcls
    | left b' =>
      simp [tweakClass] at hcls
      subst hcls
      exact h3 ⟨m', hmem⟩
    | right c' =>
      simp [tweakClass] at hcls
      subst hcls
      exact h1 ⟨m', hmem⟩

/-- Direction 2: if `tweakClass ω t` is not in `usedClasses ω Q`, then all three literal guards
hold for `t` against `Q`. -/
theorem not_mem_usedClasses_imp_threeGuards {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (t : Tweak α β γ)
    (h : tweakClass ω t ∉ usedClasses ω Q) :
    guardSame Q t ∧ guardPartnerLeft ω Q t ∧ guardPartnerRight ω Q t := by
  rw [mem_usedClasses_iff] at h
  refine ⟨?_, ?_, ?_⟩
  · rintro ⟨m', hm'⟩
    exact h ⟨(t, m'), hm', rfl⟩
  · cases t with
    | single _ => trivial
    | right _  => trivial
    | left b   =>
      rintro ⟨m', hm'⟩
      exact h ⟨(Tweak.right (ω b), m'), hm', by simp [tweakClass]⟩
  · cases t with
    | single _ => trivial
    | left _   => trivial
    | right c  =>
      rintro ⟨m', hm'⟩
      exact h ⟨(Tweak.left (ω.symm c), m'), hm', by simp [tweakClass]⟩

/-- Equivalence between the three literal membership guards of Definition 4.7 and class freshness
in `usedClasses ω Q` (holds for any list `Q`). -/
theorem threeGuards_iff_not_mem_usedClasses {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (t : Tweak α β γ) :
    (guardSame Q t ∧ guardPartnerLeft ω Q t ∧ guardPartnerRight ω Q t) ↔
      tweakClass ω t ∉ usedClasses ω Q :=
  ⟨fun ⟨h1, h2, h3⟩ => threeGuards_imp_not_mem_usedClasses ω Q t h1 h2 h3,
   not_mem_usedClasses_imp_threeGuards ω Q t⟩

/-- Separate class-set oracle admission predicate: tracks ONLY the finite set `U` of reserved
classes and compares `U.card < p`. -/
def classAdmits {α β γ : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (p : ℕ) (U : Finset (TweakClass α β)) (t : Tweak α β γ) : Prop :=
  U.card < p ∧ tweakClass ω t ∉ U

instance instDecidableClassAdmits {α β γ : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (p : ℕ) (U : Finset (TweakClass α β)) (t : Tweak α β γ) :
    Decidable (classAdmits ω p U t) :=
  inferInstanceAs (Decidable (U.card < p ∧ tweakClass ω t ∉ U))

/-- Prefix invariant: length does not exceed `p` and the projected class list has no duplicates. -/
def ValidPrefix {α β γ M : Type*} (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) : Prop :=
  Q.length ≤ p ∧ (classList ω Q).Nodup

theorem card_usedClasses_eq_length {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) {Q : List (Tweak α β γ × M)} (hnodup : (classList ω Q).Nodup) :
    (usedClasses ω Q).card = Q.length := by
  rw [usedClasses, List.toFinset_card_of_nodup hnodup, classList, List.length_map]

/-- Under the prefix invariant, the literal list oracle's admission check (cap `p` + three guards)
is equivalent to the class-set oracle's admission check (`U.card < p` + class freshness). -/
theorem listAdmits_iff_classAdmits {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (p : ℕ) {Q : List (Tweak α β γ × M)} (hQ : ValidPrefix ω p Q)
    (t : Tweak α β γ) :
    listAdmits ω p Q t ↔ classAdmits ω p (usedClasses ω Q) t := by
  unfold listAdmits classAdmits
  rw [card_usedClasses_eq_length ω hQ.2, threeGuards_iff_not_mem_usedClasses]

/-! ### Executable List Oracle and Class Oracle on Arbitrary Streams (Including Rejections) -/

/-- Single step of the literal list oracle on query `q = (t, m)`. -/
def listStep {α β γ M : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (q : Tweak α β γ × M) :
    List (Tweak α β γ × M) × Bool :=
  if listAdmits ω p Q q.1 then (Q ++ [q], true) else (Q, false)

/-- Run the literal list oracle on a stream `s` (which may contain rejected attempts) starting from
prefix `Q`; returns the updated accepted list and the per-query accept/reject trace. -/
def listRunFrom {α β γ M : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) :
    List (Tweak α β γ × M) → List (Tweak α β γ × M) → List (Tweak α β γ × M) × List Bool
  | Q, []      => (Q, [])
  | Q, q :: qs =>
    let (Q', b) := listStep ω p Q q
    let (Q'', bs) := listRunFrom ω p Q' qs
    (Q'', b :: bs)

/-- Literal list oracle run from the empty list `[]`. -/
def listRun {α β γ M : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (s : List (Tweak α β γ × M)) : List (Tweak α β γ × M) × List Bool :=
  listRunFrom ω p [] s

/-- Single step of the separate class-set oracle on query `q = (t, m)`. -/
def classStep {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (p : ℕ) (U : Finset (TweakClass α β)) (q : Tweak α β γ × M) :
    Finset (TweakClass α β) × Bool :=
  if classAdmits ω p U q.1 then (insert (tweakClass ω q.1) U, true) else (U, false)

/-- Run the class-set oracle on a stream `s` starting from reserved-class set `U`; returns the final
reserved-class set, the accepted subsequence of `s`, and the per-query decision trace. -/
def classRunFrom {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (p : ℕ) :
    Finset (TweakClass α β) → List (Tweak α β γ × M) →
      Finset (TweakClass α β) × List (Tweak α β γ × M) × List Bool
  | U, []      => (U, [], [])
  | U, q :: qs =>
    let (U', b) := classStep ω p U q
    let (U'', acc, bs) := classRunFrom ω p U' qs
    (U'', if b then q :: acc else acc, b :: bs)

/-- Class-set oracle run from the empty set `∅`. -/
def classRun {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (p : ℕ) (s : List (Tweak α β γ × M)) :
    Finset (TweakClass α β) × List (Tweak α β γ × M) × List Bool :=
  classRunFrom ω p ∅ s

theorem validPrefix_nil {α β γ M : Type*} (ω : β ≃ γ) (p : ℕ) :
    ValidPrefix ω p ([] : List (Tweak α β γ × M)) :=
  ⟨Nat.zero_le p, List.nodup_nil⟩

theorem validPrefix_append_singleton {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (p : ℕ) {Q : List (Tweak α β γ × M)} {q : Tweak α β γ × M}
    (hQ : ValidPrefix ω p Q) (hadmit : listAdmits ω p Q q.1) :
    ValidPrefix ω p (Q ++ [q]) := by
  refine ⟨?_, ?_⟩
  · simpa using Nat.succ_le_of_lt hadmit.1
  · rw [classList_append]
    have hnotmem : tweakClass ω q.1 ∉ classList ω Q := by
      have h := (threeGuards_iff_not_mem_usedClasses ω Q q.1).mp hadmit.2
      simpa [usedClasses] using h
    exact List.nodup_append.mpr ⟨hQ.2, List.nodup_singleton _, fun x hx y hy hxy => by
      simp only [classList, List.map_cons, List.map_nil, List.mem_singleton] at hy
      subst hy
      subst hxy
      exact hnotmem hx⟩

theorem validPrefix_listStep {α β γ M : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) {Q : List (Tweak α β γ × M)} (hQ : ValidPrefix ω p Q)
    (q : Tweak α β γ × M) :
    ValidPrefix ω p (listStep ω p Q q).1 := by
  unfold listStep
  split_ifs with h
  · exact validPrefix_append_singleton ω p hQ h
  · exact hQ

theorem validPrefix_listRunFrom {α β γ M : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (Q s : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q) :
    ValidPrefix ω p (listRunFrom ω p Q s).1 := by
  induction s generalizing Q with
  | nil => exact hQ
  | cons q qs ih =>
    simp only [listRunFrom]
    exact ih _ (validPrefix_listStep ω p hQ q)

/-- Prefix invariant: for any stream `s` (including rejected attempts), the accepted prefix
produced by the literal list oracle has length `≤ p` and a duplicate-free class projection. -/
theorem validPrefix_listRun {α β γ M : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (s : List (Tweak α β γ × M)) :
    ValidPrefix ω p (listRun ω p s).1 :=
  validPrefix_listRunFrom ω p [] s (validPrefix_nil ω p)

/-- Coupled simulation theorem: from any valid prefix `Q` and any stream `s` (with arbitrary
rejected attempts), the literal list oracle and the class-set oracle stay synchronized in final
used-class set, accepted subsequence, and per-query decision trace. -/
theorem listRunFrom_equiv_classRunFrom {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (Q s : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q) :
    (classRunFrom ω p (usedClasses ω Q) s).1 = usedClasses ω (listRunFrom ω p Q s).1 ∧
    Q ++ (classRunFrom ω p (usedClasses ω Q) s).2.1 = (listRunFrom ω p Q s).1 ∧
    (classRunFrom ω p (usedClasses ω Q) s).2.2 = (listRunFrom ω p Q s).2 := by
  induction s generalizing Q with
  | nil =>
    simp [listRunFrom, classRunFrom]
  | cons q qs ih =>
    have hiff := listAdmits_iff_classAdmits ω p hQ q.1
    by_cases hadmit : listAdmits ω p Q q.1
    · have hc : classAdmits ω p (usedClasses ω Q) q.1 := hiff.mp hadmit
      have hQ' : ValidPrefix ω p (Q ++ [q]) := validPrefix_append_singleton ω p hQ hadmit
      have hih := ih (Q ++ [q]) hQ'
      rw [usedClasses_append_singleton] at hih
      obtain ⟨hU, hacc, hdec⟩ := hih
      refine ⟨?_, ?_, ?_⟩
      · simpa [listRunFrom, classRunFrom, listStep, classStep, hadmit, hc] using hU
      · simpa [listRunFrom, classRunFrom, listStep, classStep, hadmit, hc, List.append_assoc]
          using hacc
      · simpa [listRunFrom, classRunFrom, listStep, classStep, hadmit, hc] using hdec
    · have hc : ¬ classAdmits ω p (usedClasses ω Q) q.1 := fun h => hadmit (hiff.mpr h)
      obtain ⟨hU, hacc, hdec⟩ := ih Q hQ
      refine ⟨?_, ?_, ?_⟩
      · simpa [listRunFrom, classRunFrom, listStep, classStep, hadmit, hc] using hU
      · simpa [listRunFrom, classRunFrom, listStep, classStep, hadmit, hc] using hacc
      · simpa [listRunFrom, classRunFrom, listStep, classStep, hadmit, hc] using hdec

/-- Main stream equivalence theorem: for any stream `s` (including rejected attempts), the literal
list oracle and the class-set oracle accept the exact same subsequence, produce the exact same
accept/reject decisions, and leave the exact same set of used classes. -/
theorem listRun_equiv_classRun {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (s : List (Tweak α β γ × M)) :
    (classRun ω p s).1 = usedClasses ω (listRun ω p s).1 ∧
    (classRun ω p s).2.1 = (listRun ω p s).1 ∧
    (classRun ω p s).2.2 = (listRun ω p s).2 := by
  simpa [listRun, classRun, usedClasses_nil] using
    listRunFrom_equiv_classRunFrom ω p [] s (validPrefix_nil ω p)

/-- The accepted output of the class-set oracle is a subsequence (`List.Sublist`) of `s`. -/
theorem classRunFrom_sublist {α β γ M : Type*} [DecidableEq α] [DecidableEq β]
    (ω : β ≃ γ) (p : ℕ) (U : Finset (TweakClass α β)) (s : List (Tweak α β γ × M)) :
    List.Sublist (classRunFrom ω p U s).2.1 s := by
  induction s generalizing U with
  | nil => simp [classRunFrom]
  | cons q qs ih =>
    by_cases h : classAdmits ω p U q.1
    · simp only [classRunFrom, classStep, h, ↓reduceIte]
      exact List.Sublist.cons_cons q (ih _)
    · simp only [classRunFrom, classStep, h, ↓reduceIte]
      exact List.Sublist.cons q (ih _)

/-- The accepted output of the literal list oracle is a subsequence (`List.Sublist`) of `s`. -/
theorem listRun_sublist {α β γ M : Type*} [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (s : List (Tweak α β γ × M)) :
    List.Sublist (listRun ω p s).1 s := by
  rw [← (listRun_equiv_classRun ω p s).2.1]
  exact classRunFrom_sublist ω p ∅ s

/-- Exact converse (replay): if `Q ++ E` satisfies `ValidPrefix ω p`, then feeding `E` to the list
oracle starting from `Q` accepts every entry without rejection and yields `Q ++ E`. -/
theorem listRunFrom_of_validPrefix_append {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (Q E : List (Tweak α β γ × M))
    (hQE : ValidPrefix ω p (Q ++ E)) :
    listRunFrom ω p Q E = (Q ++ E, List.replicate E.length true) := by
  induction E generalizing Q with
  | nil =>
    simp [listRunFrom]
  | cons q qs ih =>
    have hlen : Q.length < p := by
      have h1 := hQE.1
      simp only [List.length_append, List.length_cons] at h1
      omega
    have hnodup : (classList ω Q ++ tweakClass ω q.1 :: classList ω qs).Nodup := by
      simpa [classList_append, classList] using hQE.2
    have hnotmem : tweakClass ω q.1 ∉ usedClasses ω Q := by
      rw [List.nodup_append] at hnodup
      intro hm
      have hm' : tweakClass ω q.1 ∈ classList ω Q := by simpa [usedClasses] using hm
      exact hnodup.2.2 _ hm' _ (List.mem_cons_self ..) rfl
    have hadmit : listAdmits ω p Q q.1 :=
      ⟨hlen, (threeGuards_iff_not_mem_usedClasses ω Q q.1).mpr hnotmem⟩
    have hQE' : ValidPrefix ω p ((Q ++ [q]) ++ qs) := by
      simpa [List.append_assoc] using hQE
    have hih := ih (Q ++ [q]) hQE'
    simp [listRunFrom, listStep, hadmit, hih, List.append_assoc, List.replicate_succ]

/-- Exact characterization (both directions): a literal list `Q` is reachable as the accepted
transcript of some stream `s` iff `ValidPrefix ω p Q` (`Q.length ≤ p` and duplicate-free classes). -/
theorem reachable_iff_validPrefix {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) :
    (∃ s, (listRun ω p s).1 = Q) ↔ ValidPrefix ω p Q := by
  constructor
  · rintro ⟨s, rfl⟩
    exact validPrefix_listRun ω p s
  · intro hQ
    refine ⟨Q, ?_⟩
    have h := listRunFrom_of_validPrefix_append ω p [] Q (by simpa using hQ)
    simpa [listRun] using congrArg Prod.fst h

/-! ### Disjointness of Classes and Allowed Output Tweaks (Steps 6–8) -/

/-- Distinct positions of any valid accepted prefix occupy distinct tweak classes. -/
theorem validPrefix_class_ne {α β γ M : Type*} (ω : β ≃ γ) (p : ℕ)
    {Q : List (Tweak α β γ × M)} (hQ : ValidPrefix ω p Q)
    {i j : Fin Q.length} (hij : i ≠ j) :
    tweakClass ω (Q[i].1) ≠ tweakClass ω (Q[j].1) := by
  have hnodup := List.nodup_iff_injective_getElem.mp hQ.2
  intro heq
  apply hij
  have hi : i.1 < (classList ω Q).length := by simp [classList]
  have hj : j.1 < (classList ω Q).length := by simp [classList]
  have hget : (classList ω Q)[i.1]'hi = (classList ω Q)[j.1]'hj := by
    simpa [classList] using heq
  have hfin : (⟨i.1, hi⟩ : Fin (classList ω Q).length) = ⟨j.1, hj⟩ := hnodup hget
  exact Fin.ext (Fin.mk.inj hfin)

/-- Distinct accepted positions in any valid prefix have pairwise disjoint allowed output tweak
sets `Ω(T_i)` and `Ω(T_j)` (steps 6–8 of Definition 4.7). -/
theorem validPrefix_allowedTweaks_disjoint {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) {Q : List (Tweak α β γ × M)} (hQ : ValidPrefix ω p Q)
    {i j : Fin Q.length} (hij : i ≠ j) :
    Disjoint (allowedTweaks ω (Q[i].1)) (allowedTweaks ω (Q[j].1)) :=
  (allowedTweaks_disjoint_iff ω _ _).mpr (validPrefix_class_ne ω p hQ hij)

/-- Every candidate output tweak `T*` passes steps 6–8 for at most one accepted position `i`. -/
theorem validPrefix_outputTweak_unique {α β γ M : Type*}
    (ω : β ≃ γ) (p : ℕ) {Q : List (Tweak α β γ × M)} (hQ : ValidPrefix ω p Q)
    (tStar : Tweak α β γ) {i j : Fin Q.length}
    (hi : outputTweakAllowed ω (Q[i].1) tStar)
    (hj : outputTweakAllowed ω (Q[j].1) tStar) :
    i = j := by
  by_contra hij
  rw [outputTweakAllowed_iff_tweakClass_eq] at hi hj
  exact validPrefix_class_ne ω p hQ hij (hi.symm.trans hj)

/-- Corollaries directly for any stream run `listRun ω p s`. -/
theorem listRun_allowedTweaks_disjoint {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (s : List (Tweak α β γ × M))
    {i j : Fin (listRun ω p s).1.length} (hij : i ≠ j) :
    Disjoint (allowedTweaks ω ((listRun ω p s).1[i].1))
      (allowedTweaks ω ((listRun ω p s).1[j].1)) :=
  validPrefix_allowedTweaks_disjoint ω p (validPrefix_listRun ω p s) hij

/-! ## Section 3: Exact Count of Ordered Accepted Continuations -/

/-- Step-by-step predicate: `E` is an ordered extension of `Q` in which EVERY entry is accepted by
the literal list oracle, with no rejected attempts between them. -/
inductive IsAcceptedExtension {α β γ M : Type*} (ω : β ≃ γ) (p : ℕ) :
    List (Tweak α β γ × M) → List (Tweak α β γ × M) → Prop
  | nil (Q : List (Tweak α β γ × M)) : IsAcceptedExtension ω p Q []
  | cons {Q : List (Tweak α β γ × M)} {q : Tweak α β γ × M} {E : List (Tweak α β γ × M)}
      (hadmit : listAdmits ω p Q q.1)
      (hrest : IsAcceptedExtension ω p (Q ++ [q]) E) :
      IsAcceptedExtension ω p Q (q :: E)

instance instDecidableIsAcceptedExtension {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) :
    ∀ (Q E : List (Tweak α β γ × M)), Decidable (IsAcceptedExtension ω p Q E)
  | Q, [] => isTrue (IsAcceptedExtension.nil Q)
  | Q, q :: E =>
    if h1 : listAdmits ω p Q q.1 then
      match instDecidableIsAcceptedExtension ω p (Q ++ [q]) E with
      | isTrue h2  => isTrue (IsAcceptedExtension.cons h1 h2)
      | isFalse h2 => isFalse (fun h => by cases h with | cons _ hr => exact h2 hr)
    else
      isFalse (fun h => by cases h with | cons ha _ => exact h1 ha)

/-- `IsAcceptedExtension ω p Q E` holds iff running the list oracle on `E` from `Q` produces an
all-`true` decision trace (zero rejections). -/
theorem isAcceptedExtension_iff_decisions {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (Q E : List (Tweak α β γ × M)) :
    IsAcceptedExtension ω p Q E ↔
      (listRunFrom ω p Q E).2 = List.replicate E.length true := by
  induction E generalizing Q with
  | nil =>
    simp [listRunFrom]
    exact IsAcceptedExtension.nil Q
  | cons q qs ih =>
    constructor
    · intro h
      cases h with
      | cons hadmit hrest =>
        simp [listRunFrom, listStep, hadmit, (ih (Q ++ [q])).mp hrest, List.replicate_succ]
    · intro h
      by_cases hadmit : listAdmits ω p Q q.1
      · simp [listRunFrom, listStep, hadmit, List.replicate_succ] at h
        exact IsAcceptedExtension.cons hadmit ((ih (Q ++ [q])).mpr h)
      · simp [listRunFrom, listStep, hadmit, List.replicate_succ] at h

/-- If `IsAcceptedExtension ω p Q E`, running the list oracle on `E` from `Q` yields `Q ++ E`. -/
theorem listRunFrom_eq_append_of_isAcceptedExtension {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) {Q E : List (Tweak α β γ × M)}
    (h : IsAcceptedExtension ω p Q E) :
    (listRunFrom ω p Q E).1 = Q ++ E := by
  induction h with
  | nil Q => simp [listRunFrom]
  | cons hadmit _ ih =>
    simp [listRunFrom, listStep, hadmit, ih, List.append_assoc]

/-- Under `ValidPrefix ω p Q`, `E` is an accepted extension without rejections iff `Q ++ E` is a
valid prefix. -/
theorem isAcceptedExtension_iff_validPrefix {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) {Q : List (Tweak α β γ × M)} (hQ : ValidPrefix ω p Q)
    (E : List (Tweak α β γ × M)) :
    IsAcceptedExtension ω p Q E ↔ ValidPrefix ω p (Q ++ E) := by
  constructor
  · intro h
    rw [← listRunFrom_eq_append_of_isAcceptedExtension ω p h]
    exact validPrefix_listRunFrom ω p Q E hQ
  · intro hQE
    rw [isAcceptedExtension_iff_decisions]
    exact congrArg Prod.snd (listRunFrom_of_validPrefix_append ω p Q E hQE)

/-- The finite set of all ordered length-`k` accepted continuations of prefix `Q`, represented as
`k`-tuples `Fin k → Tweak α β γ × M`. -/
def continuations {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (k : ℕ) :
    Finset (Fin k → Tweak α β γ × M) :=
  Finset.univ.filter (fun E => IsAcceptedExtension ω p Q (List.ofFn E))

/-- The subtype of literal length-`k` accepted extension lists `E : List (Tweak α β γ × M)`. -/
def ContinuationList {α β γ M : Type*} (ω : β ≃ γ) (p : ℕ)
    (Q : List (Tweak α β γ × M)) (k : ℕ) : Type _ :=
  { E : List (Tweak α β γ × M) // E.length = k ∧ IsAcceptedExtension ω p Q E }

/-- Equivalence between `continuations ω p Q k` (as a `Finset`) and literal lists in
`ContinuationList ω p Q k`. -/
def continuationsEquivList {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (k : ℕ) :
    { E // E ∈ continuations ω p Q k } ≃ ContinuationList ω p Q k where
  toFun E := ⟨List.ofFn E.1, List.length_ofFn, (Finset.mem_filter.mp E.2).2⟩
  invFun L :=
    ⟨fun i => L.1[i.1]'(L.2.1.symm ▸ i.2), by
      refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
      have hofFn : List.ofFn (fun i : Fin k => L.1[i.1]'(L.2.1.symm ▸ i.2)) = L.1 := by
        apply List.ext_getElem
        · simp [L.2.1]
        · intro i h1 h2
          simp
      rw [hofFn]
      exact L.2.2⟩
  left_inv E := Subtype.ext (funext fun i => by simp)
  right_inv L := by
    apply Subtype.ext
    apply List.ext_getElem
    · simp [L.2.1]
    · intro i h1 h2
      simp

instance instFintypeContinuationList {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (k : ℕ) :
    Fintype (ContinuationList ω p Q k) :=
  Fintype.ofEquiv { E // E ∈ continuations ω p Q k } (continuationsEquivList ω p Q k)

theorem card_continuationList_eq_card_continuations {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (k : ℕ) :
    Fintype.card (ContinuationList ω p Q k) = (continuations ω p Q k).card := by
  rw [Fintype.card_congr (continuationsEquivList ω p Q k).symm, Fintype.card_coe]

/-- Untouched singleton labels in `T₁` after prefix `Q`. -/
def untouchedSingletons {α β γ M : Type*} [DecidableEq α] [DecidableEq β] [Fintype α]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) : Finset α :=
  Finset.univ.filter (fun a => TweakClass.single a ∉ usedClasses ω Q)

/-- Untouched pair classes (indexed by `β`) after prefix `Q`. -/
def untouchedPairs {α β γ M : Type*} [DecidableEq α] [DecidableEq β] [Fintype β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) : Finset β :=
  Finset.univ.filter (fun b => TweakClass.pair b ∉ usedClasses ω Q)

/-! ### Closed Combinatorial Formula and Algebraic Recurrence -/

/-- Closed-form tweak-only continuation count for `a` untouched singletons, `d` untouched pairs,
and `k` steps: `k! * ∑_{j=0}^k C(d, j) * 2^j * C(a, k - j)`. -/
def tweakExtCount (a d k : ℕ) : ℕ :=
  k.factorial * ∑ j ∈ Finset.range (k + 1), d.choose j * 2 ^ j * a.choose (k - j)

/-- Full continuation count with message alphabet size `h`:
`h^k * k! * ∑_{j=0}^k C(d, j) * 2^j * C(a, k - j)`. -/
def continuationFormula (h a d k : ℕ) : ℕ :=
  h ^ k * tweakExtCount a d k

/-- Self-contained absorption identity `(n + 1) * C(n, m) = (m + 1) * C(n + 1, m + 1)`. -/
private lemma succ_mul_choose_eq (n m : ℕ) :
    (n + 1) * n.choose m = (m + 1) * (n + 1).choose (m + 1) := by
  induction n generalizing m with
  | zero =>
    cases m with
    | zero => simp
    | succ m =>
      rw [Nat.choose_eq_zero_of_lt (by omega : 0 < m + 1),
        Nat.choose_eq_zero_of_lt (by omega : 1 < m + 2)]
      simp
  | succ n ih =>
    cases m with
    | zero => simp
    | succ m =>
      have hch1 : (n + 1).choose (m + 1) = n.choose m + n.choose (m + 1) :=
        Nat.choose_succ_succ n m
      have hch2 : (n + 2).choose (m + 2) = (n + 1).choose (m + 1) + (n + 1).choose (m + 2) :=
        Nat.choose_succ_succ (n + 1) (m + 1)
      have h1 := ih m
      have h2 := ih (m + 1)
      calc
        (n + 1 + 1) * (n + 1).choose (m + 1)
            = (n + 1) * (n.choose m + n.choose (m + 1)) + (n + 1).choose (m + 1) := by
              rw [add_mul, one_mul, hch1]
        _ = (n + 1) * n.choose m + (n + 1) * n.choose (m + 1) + (n + 1).choose (m + 1) := by ring
        _ = (m + 1) * (n + 1).choose (m + 1) + (m + 2) * (n + 1).choose (m + 2) +
              (n + 1).choose (m + 1) := by rw [h1, h2]
        _ = (m + 1 + 1) * ((n + 1).choose (m + 1) + (n + 1).choose (m + 2)) := by ring
        _ = (m + 1 + 1) * (n + 1 + 1).choose (m + 1 + 1) := by rw [← hch2]

/-- Absorption identity valid for all `n m : ℕ` (including `n = 0`):
`n * C(n - 1, m) = (m + 1) * C(n, m + 1)`. -/
lemma mul_choose_pred (n m : ℕ) : n * (n - 1).choose m = (m + 1) * n.choose (m + 1) := by
  cases n with
  | zero => simp
  | succ n =>
    rw [Nat.add_sub_cancel]
    exact succ_mul_choose_eq n m

@[simp] theorem tweakExtCount_zero (a d : ℕ) : tweakExtCount a d 0 = 1 := by
  simp [tweakExtCount]

@[simp] theorem continuationFormula_zero (h a d : ℕ) : continuationFormula h a d 0 = 1 := by
  simp [continuationFormula]

/-- Key algebraic recurrence for `tweakExtCount`:
choosing one of `a` singleton labels or one of `2d` paired labels first. -/
theorem tweakExtCount_succ (a d k : ℕ) :
    tweakExtCount a d (k + 1) =
      a * tweakExtCount (a - 1) d k + 2 * d * tweakExtCount a (d - 1) k := by
  unfold tweakExtCount
  have hS1 :
      a * ∑ j ∈ Finset.range (k + 1), d.choose j * 2 ^ j * (a - 1).choose (k - j) =
        ∑ j ∈ Finset.range (k + 2),
          (k + 1 - j) * (d.choose j * 2 ^ j * a.choose (k + 1 - j)) := by
    symm
    rw [Finset.sum_range_succ, Nat.sub_self, zero_mul, add_zero, Finset.mul_sum]
    refine Finset.sum_congr rfl fun j hj => ?_
    have hjk : j ≤ k := Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)
    have hsub : k + 1 - j = (k - j) + 1 := by omega
    rw [hsub]
    calc
      (k - j + 1) * (d.choose j * 2 ^ j * a.choose (k - j + 1))
          = d.choose j * 2 ^ j * ((k - j + 1) * a.choose (k - j + 1)) := by ring
      _ = d.choose j * 2 ^ j * (a * (a - 1).choose (k - j)) := by
          rw [← mul_choose_pred]
      _ = a * (d.choose j * 2 ^ j * (a - 1).choose (k - j)) := by ring
  have hS2 :
      2 * d * ∑ j ∈ Finset.range (k + 1), (d - 1).choose j * 2 ^ j * a.choose (k - j) =
        ∑ j ∈ Finset.range (k + 2),
          j * (d.choose j * 2 ^ j * a.choose (k + 1 - j)) := by
    symm
    rw [Finset.sum_range_succ', zero_mul, add_zero, Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => ?_
    have hsub : k + 1 - (j + 1) = k - j := by omega
    rw [hsub, pow_succ]
    calc
      (j + 1) * (d.choose (j + 1) * (2 ^ j * 2) * a.choose (k - j))
          = ((j + 1) * d.choose (j + 1)) * (2 ^ j * 2) * a.choose (k - j) := by ring
      _ = (d * (d - 1).choose j) * (2 ^ j * 2) * a.choose (k - j) := by
          rw [← mul_choose_pred]
      _ = 2 * d * ((d - 1).choose j * 2 ^ j * a.choose (k - j)) := by ring
  have hsum :
      (k + 1) * ∑ j ∈ Finset.range (k + 2), d.choose j * 2 ^ j * a.choose (k + 1 - j) =
        a * (∑ j ∈ Finset.range (k + 1), d.choose j * 2 ^ j * (a - 1).choose (k - j)) +
        2 * d * (∑ j ∈ Finset.range (k + 1), (d - 1).choose j * 2 ^ j * a.choose (k - j)) := by
    rw [hS1, hS2, ← Finset.sum_add_distrib, Finset.mul_sum]
    refine Finset.sum_congr rfl fun j hj => ?_
    have hjle : j ≤ k + 1 := Nat.lt_succ_iff.mp (Finset.mem_range.mp hj)
    have hadd : (k + 1 - j) + j = k + 1 := by omega
    calc
      (k + 1) * (d.choose j * 2 ^ j * a.choose (k + 1 - j))
          = ((k + 1 - j) + j) * (d.choose j * 2 ^ j * a.choose (k + 1 - j)) := by rw [hadd]
      _ = (k + 1 - j) * (d.choose j * 2 ^ j * a.choose (k + 1 - j)) +
            j * (d.choose j * 2 ^ j * a.choose (k + 1 - j)) := by ring
  calc
    (k + 1).factorial * ∑ j ∈ Finset.range (k + 2), d.choose j * 2 ^ j * a.choose (k + 1 - j)
        = k.factorial * ((k + 1) *
            ∑ j ∈ Finset.range (k + 2), d.choose j * 2 ^ j * a.choose (k + 1 - j)) := by
          rw [Nat.factorial_succ]; ring
    _ = k.factorial * (a * (∑ j ∈ Finset.range (k + 1),
            d.choose j * 2 ^ j * (a - 1).choose (k - j)) +
          2 * d * (∑ j ∈ Finset.range (k + 1),
            (d - 1).choose j * 2 ^ j * a.choose (k - j))) := by rw [hsum]
    _ = a * (k.factorial * ∑ j ∈ Finset.range (k + 1),
            d.choose j * 2 ^ j * (a - 1).choose (k - j)) +
        2 * d * (k.factorial * ∑ j ∈ Finset.range (k + 1),
            (d - 1).choose j * 2 ^ j * a.choose (k - j)) := by ring

/-- Recurrence for the full continuation count including message alphabet size `h`. -/
theorem continuationFormula_succ (h a d k : ℕ) :
    continuationFormula h a d (k + 1) =
      h * a * continuationFormula h (a - 1) d k +
      h * (2 * d) * continuationFormula h a (d - 1) k := by
  unfold continuationFormula
  rw [pow_succ, tweakExtCount_succ]
  ring

/-! ### Decomposition of Continuations by First Accepted Entry -/

private lemma untouchedSingletons_append_single {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [Fintype α]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (x : α) (m : M) :
    untouchedSingletons ω (Q ++ [(.single x, m)]) = (untouchedSingletons ω Q).erase x := by
  ext a
  simp [untouchedSingletons, usedClasses_append_singleton]

private lemma untouchedPairs_append_single {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [Fintype β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (x : α) (m : M) :
    untouchedPairs ω (Q ++ [(.single x, m)]) = untouchedPairs ω Q := by
  ext b
  simp [untouchedPairs, usedClasses_append_singleton]

private lemma untouchedSingletons_append_left {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [Fintype α]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (b : β) (m : M) :
    untouchedSingletons ω (Q ++ [(.left b, m)]) = untouchedSingletons ω Q := by
  ext a
  simp [untouchedSingletons, usedClasses_append_singleton]

private lemma untouchedPairs_append_left {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [Fintype β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (b : β) (m : M) :
    untouchedPairs ω (Q ++ [(.left b, m)]) = (untouchedPairs ω Q).erase b := by
  ext b'
  simp [untouchedPairs, usedClasses_append_singleton]

private lemma untouchedSingletons_append_right {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [Fintype α]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (b : β) (m : M) :
    untouchedSingletons ω (Q ++ [(.right (ω b), m)]) = untouchedSingletons ω Q := by
  ext a
  simp [untouchedSingletons, usedClasses_append_singleton]

private lemma untouchedPairs_append_right {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [Fintype β]
    (ω : β ≃ γ) (Q : List (Tweak α β γ × M)) (b : β) (m : M) :
    untouchedPairs ω (Q ++ [(.right (ω b), m)]) = (untouchedPairs ω Q).erase b := by
  ext b'
  simp [untouchedPairs, usedClasses_append_singleton]

/-- Counting lemma for the `k + 1` step: fiber decomposition by the first accepted entry `(t, m)`. -/
private lemma card_continuations_succ_eq_sum {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (k : ℕ) :
    (continuations ω p Q (k + 1)).card =
      ∑ q ∈ (Finset.univ.filter (fun t : Tweak α β γ => listAdmits ω p Q t)) ×ˢ
          (Finset.univ : Finset M),
        (continuations ω p (Q ++ [q]) k).card := by
  let S : Finset (Σ _ : Tweak α β γ × M, Fin k → Tweak α β γ × M) :=
    ((Finset.univ.filter (fun t : Tweak α β γ => listAdmits ω p Q t)) ×ˢ
      (Finset.univ : Finset M)).sigma (fun q => continuations ω p (Q ++ [q]) k)
  have hcardS : S.card =
      ∑ q ∈ (Finset.univ.filter (fun t : Tweak α β γ => listAdmits ω p Q t)) ×ˢ
          (Finset.univ : Finset M),
        (continuations ω p (Q ++ [q]) k).card := Finset.card_sigma _ _
  rw [← hcardS]
  refine Finset.card_bij
    (fun E _ => (⟨E 0, fun i => E i.succ⟩ : Σ _ : Tweak α β γ × M, Fin k → Tweak α β γ × M))
    ?_ ?_ ?_
  · intro E hE
    have hacc : IsAcceptedExtension ω p Q (List.ofFn E) := (Finset.mem_filter.mp hE).2
    rw [List.ofFn_succ] at hacc
    cases hacc with
    | cons hadmit hrest =>
      refine Finset.mem_sigma.mpr ⟨?_, ?_⟩
      · exact Finset.mem_product.mpr ⟨Finset.mem_filter.mpr ⟨Finset.mem_univ _, hadmit⟩,
          Finset.mem_univ _⟩
      · exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, hrest⟩
  · intro E₁ _ E₂ _ heq
    have h0 : E₁ 0 = E₂ 0 := congrArg Sigma.fst heq
    have htail : (fun i : Fin k => E₁ i.succ) = (fun i : Fin k => E₂ i.succ) := by
      have := Sigma.mk.inj_iff.mp heq
      exact eq_of_heq this.2
    funext i
    refine Fin.cases ?_ ?_ i
    · exact h0
    · intro j
      exact congrFun htail j
  · intro x hmem
    rcases x with ⟨q, E'⟩
    rw [Finset.mem_sigma] at hmem
    obtain ⟨hq, hE'⟩ := hmem
    have hadmit : listAdmits ω p Q q.1 := (Finset.mem_filter.mp (Finset.mem_product.mp hq).1).2
    have hrest : IsAcceptedExtension ω p (Q ++ [q]) (List.ofFn E') := (Finset.mem_filter.mp hE').2
    refine ⟨Fin.cons q E', ?_, ?_⟩
    · refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
      rw [List.ofFn_succ]
      simpa using IsAcceptedExtension.cons hadmit hrest
    · simp

/-- Exact count of ordered length-`k` accepted continuations when `Q.length + k ≤ p`. -/
theorem card_continuations_le_cap {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (k : ℕ) :
    ∀ (Q : List (Tweak α β γ × M)), ValidPrefix ω p Q → Q.length + k ≤ p →
      (continuations ω p Q k).card =
        continuationFormula (Fintype.card M)
          (untouchedSingletons ω Q).card (untouchedPairs ω Q).card k := by
  induction k with
  | zero =>
    intro Q _ _
    have hsub : continuations ω p Q 0 = Finset.univ := by
      ext E
      simp [continuations, IsAcceptedExtension.nil]
    rw [hsub, Finset.card_univ, Fintype.card_unique, continuationFormula_zero]
  | succ k ih =>
    intro Q hQ hle
    rw [card_continuations_succ_eq_sum]
    have hQlt : Q.length < p := by omega
    let avail : Finset (Tweak α β γ) :=
      Finset.univ.filter (fun t : Tweak α β γ => listAdmits ω p Q t)
    let S₁ : Finset (Tweak α β γ) := (untouchedSingletons ω Q).image Tweak.single
    let S₂ : Finset (Tweak α β γ) := (untouchedPairs ω Q).image Tweak.left
    let S₃ : Finset (Tweak α β γ) := (untouchedPairs ω Q).image (fun b => Tweak.right (ω b))
    have havail : avail = S₁ ∪ (S₂ ∪ S₃) := by
      ext t
      simp only [avail, S₁, S₂, S₃, Finset.mem_filter, Finset.mem_univ, true_and,
        Finset.mem_union, Finset.mem_image, untouchedSingletons, untouchedPairs]
      rw [listAdmits_iff_classAdmits ω p hQ t]
      unfold classAdmits
      rw [card_usedClasses_eq_length ω hQ.2]
      simp only [hQlt, true_and]
      cases t with
      | single a =>
        simp [tweakClass]
      | left b =>
        simp [tweakClass]
      | right c =>
        simp only [tweakClass, reduceCtorEq, and_false, exists_false, false_or]
        constructor
        · intro hc
          exact ⟨ω.symm c, hc, by simp⟩
        · rintro ⟨b, hb, hbc⟩
          have hbc' : ω b = c := Tweak.right.inj hbc
          have hbe : ω.symm c = b := by
            rw [← hbc']
            exact ω.symm_apply_apply b
          rwa [hbe]
    have hd12 : Disjoint S₁ S₂ := by
      rw [Finset.disjoint_left]
      intro t ht1 ht2
      rcases Finset.mem_image.mp ht1 with ⟨_, _, rfl⟩
      rcases Finset.mem_image.mp ht2 with ⟨_, _, h⟩
      cases h
    have hd13 : Disjoint S₁ S₃ := by
      rw [Finset.disjoint_left]
      intro t ht1 ht3
      rcases Finset.mem_image.mp ht1 with ⟨_, _, rfl⟩
      rcases Finset.mem_image.mp ht3 with ⟨_, _, h⟩
      cases h
    have hd23 : Disjoint S₂ S₃ := by
      rw [Finset.disjoint_left]
      intro t ht2 ht3
      rcases Finset.mem_image.mp ht2 with ⟨_, _, rfl⟩
      rcases Finset.mem_image.mp ht3 with ⟨_, _, h⟩
      cases h
    have hd1_23 : Disjoint S₁ (S₂ ∪ S₃) := Finset.disjoint_union_right.mpr ⟨hd12, hd13⟩
    rw [Finset.sum_product]
    change ∑ t ∈ avail, ∑ m : M, (continuations ω p (Q ++ [(t, m)]) k).card = _
    rw [havail, Finset.sum_union hd1_23, Finset.sum_union hd23]
    -- Sum over S₁ (singletons)
    have hsum1 :
        ∑ t ∈ S₁, ∑ m : M, (continuations ω p (Q ++ [(t, m)]) k).card =
          Fintype.card M * (untouchedSingletons ω Q).card *
            continuationFormula (Fintype.card M)
              ((untouchedSingletons ω Q).card - 1) (untouchedPairs ω Q).card k := by
      rw [Finset.sum_image (fun x _ y _ h => Tweak.single.inj h)]
      have hterm : ∀ x ∈ untouchedSingletons ω Q,
          ∑ m : M, (continuations ω p (Q ++ [(.single x, m)]) k).card =
            Fintype.card M * continuationFormula (Fintype.card M)
              ((untouchedSingletons ω Q).card - 1) (untouchedPairs ω Q).card k := by
        intro x hx
        have hnotmem : TweakClass.single x ∉ usedClasses ω Q := (Finset.mem_filter.mp hx).2
        have hadmit : listAdmits ω p Q (.single x) :=
          (listAdmits_iff_classAdmits ω p hQ _).mpr
            ⟨by rw [card_usedClasses_eq_length ω hQ.2]; exact hQlt, hnotmem⟩
        have hcongr : ∀ m : M, (continuations ω p (Q ++ [(.single x, m)]) k).card =
            continuationFormula (Fintype.card M)
              ((untouchedSingletons ω Q).card - 1) (untouchedPairs ω Q).card k := by
          intro m
          have hQ' := validPrefix_append_singleton ω p hQ (q := (Tweak.single x, m)) hadmit
          have hle' : (Q ++ [(Tweak.single x, m)]).length + k ≤ p := by simp; omega
          rw [ih _ hQ' hle', untouchedSingletons_append_single, untouchedPairs_append_single,
            Finset.card_erase_of_mem hx]
        simp [hcongr]
      rw [Finset.sum_congr rfl hterm, Finset.sum_const, smul_eq_mul]
      ring
    -- Sum over S₂ (left paired tweaks)
    have hsum2 :
        ∑ t ∈ S₂, ∑ m : M, (continuations ω p (Q ++ [(t, m)]) k).card =
          Fintype.card M * (untouchedPairs ω Q).card *
            continuationFormula (Fintype.card M)
              (untouchedSingletons ω Q).card ((untouchedPairs ω Q).card - 1) k := by
      rw [Finset.sum_image (fun x _ y _ h => Tweak.left.inj h)]
      have hterm : ∀ b ∈ untouchedPairs ω Q,
          ∑ m : M, (continuations ω p (Q ++ [(.left b, m)]) k).card =
            Fintype.card M * continuationFormula (Fintype.card M)
              (untouchedSingletons ω Q).card ((untouchedPairs ω Q).card - 1) k := by
        intro b hb
        have hnotmem : TweakClass.pair b ∉ usedClasses ω Q := (Finset.mem_filter.mp hb).2
        have hadmit : listAdmits ω p Q (.left b) :=
          (listAdmits_iff_classAdmits ω p hQ _).mpr
            ⟨by rw [card_usedClasses_eq_length ω hQ.2]; exact hQlt, hnotmem⟩
        have hcongr : ∀ m : M, (continuations ω p (Q ++ [(.left b, m)]) k).card =
            continuationFormula (Fintype.card M)
              (untouchedSingletons ω Q).card ((untouchedPairs ω Q).card - 1) k := by
          intro m
          have hQ' := validPrefix_append_singleton ω p hQ (q := (Tweak.left b, m)) hadmit
          have hle' : (Q ++ [(Tweak.left b, m)]).length + k ≤ p := by simp; omega
          rw [ih _ hQ' hle', untouchedSingletons_append_left, untouchedPairs_append_left,
            Finset.card_erase_of_mem hb]
        simp [hcongr]
      rw [Finset.sum_congr rfl hterm, Finset.sum_const, smul_eq_mul]
      ring
    -- Sum over S₃ (right paired tweaks)
    have hsum3 :
        ∑ t ∈ S₃, ∑ m : M, (continuations ω p (Q ++ [(t, m)]) k).card =
          Fintype.card M * (untouchedPairs ω Q).card *
            continuationFormula (Fintype.card M)
              (untouchedSingletons ω Q).card ((untouchedPairs ω Q).card - 1) k := by
      rw [Finset.sum_image (fun x _ y _ h => ω.injective (Tweak.right.inj h))]
      have hterm : ∀ b ∈ untouchedPairs ω Q,
          ∑ m : M, (continuations ω p (Q ++ [(.right (ω b), m)]) k).card =
            Fintype.card M * continuationFormula (Fintype.card M)
              (untouchedSingletons ω Q).card ((untouchedPairs ω Q).card - 1) k := by
        intro b hb
        have hnotmem : TweakClass.pair b ∉ usedClasses ω Q := (Finset.mem_filter.mp hb).2
        have hadmit : listAdmits ω p Q (.right (ω b)) :=
          (listAdmits_iff_classAdmits ω p hQ _).mpr
            ⟨by rw [card_usedClasses_eq_length ω hQ.2]; exact hQlt,
              by simpa [tweakClass] using hnotmem⟩
        have hcongr : ∀ m : M, (continuations ω p (Q ++ [(.right (ω b), m)]) k).card =
            continuationFormula (Fintype.card M)
              (untouchedSingletons ω Q).card ((untouchedPairs ω Q).card - 1) k := by
          intro m
          have hQ' := validPrefix_append_singleton ω p hQ (q := (Tweak.right (ω b), m)) hadmit
          have hle' : (Q ++ [(Tweak.right (ω b), m)]).length + k ≤ p := by simp; omega
          rw [ih _ hQ' hle', untouchedSingletons_append_right, untouchedPairs_append_right,
            Finset.card_erase_of_mem hb]
        simp [hcongr]
      rw [Finset.sum_congr rfl hterm, Finset.sum_const, smul_eq_mul]
      ring
    rw [hsum1, hsum2, hsum3, continuationFormula_succ]
    ring

/-- Above the length cap (`Q.length + k > p`), there are zero accepted length-`k` continuations. -/
theorem card_continuations_above_cap {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q)
    (k : ℕ) (hgt : p < Q.length + k) :
    (continuations ω p Q k).card = 0 := by
  rw [Finset.card_eq_zero, Finset.eq_empty_iff_forall_notMem]
  intro E hE
  have hacc : IsAcceptedExtension ω p Q (List.ofFn E) := (Finset.mem_filter.mp hE).2
  have hvalid : ValidPrefix ω p (Q ++ List.ofFn E) :=
    (isAcceptedExtension_iff_validPrefix ω p hQ _).mp hacc
  have hlen := hvalid.1
  simp only [List.length_append, List.length_ofFn] at hlen
  omega

/-- Main closed-form counting theorem for arbitrary valid prefixes `Q` and extension lengths `k`:
`h^k * k! * ∑_{j=0}^k C(d, j) * 2^j * C(a, k - j)` when `l + k ≤ p`, and `0` above the cap. -/
theorem card_continuations {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q) (k : ℕ) :
    (continuations ω p Q k).card =
      if Q.length + k ≤ p then
        (Fintype.card M) ^ k *
          (k.factorial *
            ∑ j ∈ Finset.range (k + 1),
              (untouchedPairs ω Q).card.choose j * 2 ^ j *
                (untouchedSingletons ω Q).card.choose (k - j))
      else 0 := by
  split_ifs with hle
  · exact card_continuations_le_cap ω p k Q hQ hle
  · exact card_continuations_above_cap ω p Q hQ k (Nat.lt_of_not_ge hle)

/-- Identical closed-form count stated directly on the subtype `ContinuationList ω p Q k` of
literal length-`k` extension lists `E : List (Tweak α β γ × M)`. -/
theorem card_continuationList {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q) (k : ℕ) :
    Fintype.card (ContinuationList ω p Q k) =
      if Q.length + k ≤ p then
        continuationFormula (Fintype.card M)
          (untouchedSingletons ω Q).card (untouchedPairs ω Q).card k
      else 0 := by
  rw [card_continuationList_eq_card_continuations]
  exact card_continuations ω p Q hQ k

/-! ## Section 4: Boundary Cases, Specializations, and Repeated Messages -/

/-- Boundary case `k = 0`: every valid prefix has exactly 1 empty continuation (even when the
message alphabet is empty or all classes are exhausted). -/
theorem card_continuations_zero {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q) :
    (continuations ω p Q 0).card = 1 := by
  rw [card_continuations ω p Q hQ 0]
  simp [hQ.1]

/-- Boundary case: empty message alphabet (`IsEmpty M`) gives 0 continuations for every `k > 0`. -/
theorem card_continuations_empty_msg {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M] [IsEmpty M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q)
    {k : ℕ} (hk : 0 < k) :
    (continuations ω p Q k).card = 0 := by
  rw [card_continuations ω p Q hQ k]
  split_ifs
  · rw [Fintype.card_eq_zero, zero_pow (Nat.ne_of_gt hk), zero_mul]
  · rfl

/-- Boundary case: exhausted classes (`a + d < k`) give 0 continuations. -/
theorem tweakExtCount_eq_zero_of_lt {a d k : ℕ} (h : a + d < k) :
    tweakExtCount a d k = 0 := by
  unfold tweakExtCount
  suffices hsum : ∑ j ∈ Finset.range (k + 1), d.choose j * 2 ^ j * a.choose (k - j) = 0 by
    rw [hsum, mul_zero]
  refine Finset.sum_eq_zero fun j _ => ?_
  by_cases hjd : d < j
  · simp [Nat.choose_eq_zero_of_lt hjd]
  · have ha : a < k - j := by omega
    simp [Nat.choose_eq_zero_of_lt ha]

theorem card_continuations_exhausted {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q)
    {k : ℕ} (h : (untouchedSingletons ω Q).card + (untouchedPairs ω Q).card < k) :
    (continuations ω p Q k).card = 0 := by
  rw [card_continuations ω p Q hQ k]
  split_ifs
  · change (Fintype.card M) ^ k * tweakExtCount _ _ k = 0
    rw [tweakExtCount_eq_zero_of_lt h, mul_zero]
  · rfl

/-- Specialization to an unpaired alphabet (`d = 0`): `h^k * a^{\underline{k}} = h^k * k! * C(a, k)`. -/
theorem tweakExtCount_unpaired (a k : ℕ) :
    tweakExtCount a 0 k = a.descFactorial k := by
  unfold tweakExtCount
  rw [Finset.sum_range_succ']
  have hrest : ∑ x ∈ Finset.range k, (0 : ℕ).choose (x + 1) * 2 ^ (x + 1) * a.choose (k - (x + 1)) = 0 := by
    refine Finset.sum_eq_zero fun x _ => ?_
    simp [Nat.choose_zero_succ]
  rw [hrest, zero_add, Nat.choose_zero_right, pow_zero, Nat.sub_zero, one_mul, one_mul,
    Nat.descFactorial_eq_factorial_mul_choose]

theorem card_continuations_zero_pairs {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q)
    (hd : (untouchedPairs ω Q).card = 0) {k : ℕ} (hle : Q.length + k ≤ p) :
    (continuations ω p Q k).card =
      (Fintype.card M) ^ k * (untouchedSingletons ω Q).card.descFactorial k := by
  rw [card_continuations_le_cap ω p k Q hQ hle, continuationFormula, hd, tweakExtCount_unpaired]

theorem card_continuations_unpaired {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M] [IsEmpty β]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q)
    {k : ℕ} (hle : Q.length + k ≤ p) :
    (continuations ω p Q k).card =
      (Fintype.card M) ^ k * (untouchedSingletons ω Q).card.descFactorial k :=
  card_continuations_zero_pairs ω p Q hQ (by simp [untouchedPairs]) hle

/-- Specialization to a pairs-only alphabet (`a = 0`): `(2h)^k * d^{\underline{k}} = h^k * k! * 2^k * C(d, k)`. -/
theorem tweakExtCount_pairs_only (d k : ℕ) :
    tweakExtCount 0 d k = 2 ^ k * d.descFactorial k := by
  unfold tweakExtCount
  rw [Finset.sum_range_succ]
  have hrest : ∑ x ∈ Finset.range k, d.choose x * 2 ^ x * (0 : ℕ).choose (k - x) = 0 := by
    refine Finset.sum_eq_zero fun x hx => ?_
    have hlt : 0 < k - x := by
      have := Finset.mem_range.mp hx
      omega
    simp [Nat.choose_eq_zero_of_lt hlt]
  rw [hrest, zero_add, Nat.sub_self, Nat.choose_zero_right, mul_one,
    Nat.descFactorial_eq_factorial_mul_choose]
  ring

theorem card_continuations_zero_singletons {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q)
    (ha : (untouchedSingletons ω Q).card = 0) {k : ℕ} (hle : Q.length + k ≤ p) :
    (continuations ω p Q k).card =
      (2 * Fintype.card M) ^ k * (untouchedPairs ω Q).card.descFactorial k := by
  rw [card_continuations_le_cap ω p k Q hQ hle, continuationFormula, ha, tweakExtCount_pairs_only,
    mul_pow]
  ring

theorem card_continuations_pairs_only {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    [Fintype α] [Fintype β] [Fintype γ] [Fintype M] [IsEmpty α]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q)
    {k : ℕ} (hle : Q.length + k ≤ p) :
    (continuations ω p Q k).card =
      (2 * Fintype.card M) ^ k * (untouchedPairs ω Q).card.descFactorial k :=
  card_continuations_zero_singletons ω p Q hQ (by simp [untouchedSingletons]) hle

/-- Repeated messages are legal on distinct untouched classes: any two tweaks in distinct classes
carrying the SAME message `m` are accepted sequentially (when `Q.length + 2 ≤ p`). -/
theorem repeated_message_legal_on_distinct_classes {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M)) (hQ : ValidPrefix ω p Q)
    (t₁ t₂ : Tweak α β γ) (m : M)
    (h1 : tweakClass ω t₁ ∉ usedClasses ω Q)
    (h2 : tweakClass ω t₂ ∉ usedClasses ω Q)
    (hne : tweakClass ω t₁ ≠ tweakClass ω t₂)
    (hcap : Q.length + 2 ≤ p) :
    IsAcceptedExtension ω p Q [(t₁, m), (t₂, m)] := by
  rw [isAcceptedExtension_iff_validPrefix ω p hQ]
  refine ⟨by simp; omega, ?_⟩
  rw [classList_append, List.nodup_append]
  refine ⟨hQ.2, ?_, ?_⟩
  · simp [classList, hne]
  · intro c hc c' hc' hcc'
    subst hcc'
    simp only [classList, List.map_cons, List.map_nil, List.mem_cons, List.not_mem_nil,
      or_false] at hc'
    have hmem : c ∈ usedClasses ω Q := by simpa [usedClasses] using hc
    rcases hc' with rfl | rfl
    · exact h1 hmem
    · exact h2 hmem

/-- Conversely, two queries in the same class (whether with the same message or different messages)
are never both accepted. -/
theorem same_class_rejected_regardless_of_message {α β γ M : Type*}
    [DecidableEq α] [DecidableEq β] [DecidableEq γ]
    (ω : β ≃ γ) (p : ℕ) (Q : List (Tweak α β γ × M))
    (t₁ t₂ : Tweak α β γ) (m₁ m₂ : M)
    (hcls : tweakClass ω t₁ = tweakClass ω t₂) :
    ¬ IsAcceptedExtension ω p Q [(t₁, m₁), (t₂, m₂)] := by
  intro h
  cases h with
  | cons _ h2 =>
    cases h2 with
    | cons hadmit2 _ =>
      have hnotmem := (threeGuards_iff_not_mem_usedClasses ω (Q ++ [(t₁, m₁)]) t₂).mp hadmit2.2
      rw [usedClasses_append_singleton, ← hcls] at hnotmem
      exact hnotmem (Finset.mem_insert_self _ _)

/-! ## Section 5: Necessity of Each of the Three Guards -/

/-- Without `guardSame` (even on paired tweaks), `(left 0, 0)` followed by `(left 0, 1)` passes
both partner guards and the length cap, yet produces overlapping `Ω` sets. -/
theorem guardSame_necessary :
    let ω : Fin 1 ≃ Fin 1 := Equiv.refl _
    let t : Tweak (Fin 0) (Fin 1) (Fin 1) := .left 0
    let Q : List (Tweak (Fin 0) (Fin 1) (Fin 1) × Fin 2) := [(t, 0)]
    Q.length < 2 ∧ guardPartnerLeft ω Q t ∧ guardPartnerRight ω Q t ∧
      ¬ Disjoint (allowedTweaks ω t) (allowedTweaks ω t) := by
  decide

/-- Without `guardPartnerLeft`, `(right 0, 0)` followed by `(left 0, 1)` passes `guardSame` and
`guardPartnerRight`, yet `Ω(right 0) = Ω(left 0)` overlap. -/
theorem guardPartnerLeft_necessary :
    let ω : Fin 1 ≃ Fin 1 := Equiv.refl _
    let tl : Tweak (Fin 0) (Fin 1) (Fin 1) := .left 0
    let tr : Tweak (Fin 0) (Fin 1) (Fin 1) := .right 0
    let Q : List (Tweak (Fin 0) (Fin 1) (Fin 1) × Fin 2) := [(tr, 0)]
    Q.length < 2 ∧ guardSame Q tl ∧ guardPartnerRight ω Q tl ∧
      ¬ Disjoint (allowedTweaks ω tr) (allowedTweaks ω tl) := by
  decide

/-- Without `guardPartnerRight`, `(left 0, 0)` followed by `(right 0, 1)` passes `guardSame` and
`guardPartnerLeft`, yet `Ω(left 0) = Ω(right 0)` overlap. -/
theorem guardPartnerRight_necessary :
    let ω : Fin 1 ≃ Fin 1 := Equiv.refl _
    let tl : Tweak (Fin 0) (Fin 1) (Fin 1) := .left 0
    let tr : Tweak (Fin 0) (Fin 1) (Fin 1) := .right 0
    let Q : List (Tweak (Fin 0) (Fin 1) (Fin 1) × Fin 2) := [(tl, 0)]
    Q.length < 2 ∧ guardSame Q tr ∧ guardPartnerLeft ω Q tr ∧
      ¬ Disjoint (allowedTweaks ω tl) (allowedTweaks ω tr) := by
  decide

/-! ## Section 6: Concrete Boundary & Regression Tests (Kernel-Checked) -/

/-- Exact match with GRV-017682's exhaustive counts on `a = 2` singletons, `d = 3` pairs (`h = 1`):
`959` total admitted sequences for `p = 4` and `1919` for `p = 5`. -/
theorem test_grv017682_counts :
    (∑ k ∈ Finset.range 5, continuationFormula 1 2 3 k) = 959 ∧
    (∑ k ∈ Finset.range 6, continuationFormula 1 2 3 k) = 1919 := by
  decide

/-- Concrete test on a non-empty valid prefix with rejected attempts in its generating stream:
`T₁ = Fin 2`, `T₂ = T₃ = Fin 2`, `ω = id`, `M = Fin 2`, `p = 4`. Stream attempts 5 queries, accepts
2 (one singleton, one right-paired), leaving `a = 1`, `d = 1`, `l = 2`; for `k = 0, 1, 2, 3` the
continuation counts are `1, 6, 16, 0` (the last is above cap `p = 4`). -/
theorem test_nonempty_prefix_with_rejections :
    let ω : Fin 2 ≃ Fin 2 := Equiv.refl _
    let s : List (Tweak (Fin 2) (Fin 2) (Fin 2) × Fin 2) :=
      [(.single 0, 0), (.single 0, 1), (.right 1, 0), (.left 1, 0), (.right 1, 1)]
    let Q := (listRun ω 4 s).1
    (listRun ω 4 s).2 = [true, false, true, false, false] ∧
    (classRun ω 4 s).2.1 = Q ∧
    Q = [(.single 0, 0), (.right 1, 0)] ∧
    (continuations ω 4 Q 0).card = 1 ∧
    (continuations ω 4 Q 1).card = 6 ∧
    (continuations ω 4 Q 2).card = 16 ∧
    (continuations ω 4 Q 3).card = 0 := by
  intro ω s Q
  have hQeq : Q = [(.single 0, 0), (.right 1, 0)] := by decide
  have hdec : (listRun ω 4 s).2 = [true, false, true, false, false] := by decide
  have heq : (classRun ω 4 s).2.1 = Q := (listRun_equiv_classRun ω 4 s).2.1
  have hvalid : ValidPrefix ω 4 Q := validPrefix_listRun ω 4 s
  have ha : (untouchedSingletons ω Q).card = 1 := by
    rw [hQeq]; decide
  have hd : (untouchedPairs ω Q).card = 1 := by
    rw [hQeq]; decide
  have hlen : Q.length = 2 := by rw [hQeq]; rfl
  refine ⟨hdec, heq, hQeq, ?_, ?_, ?_, ?_⟩
  · rw [card_continuations ω 4 Q hvalid 0, hlen, ha, hd]; decide
  · rw [card_continuations ω 4 Q hvalid 1, hlen, ha, hd]; decide
  · rw [card_continuations ω 4 Q hvalid 2, hlen, ha, hd]; decide
  · rw [card_continuations ω 4 Q hvalid 3, hlen]; decide

/-- Concrete test with a non-identity bijection `ω = Equiv.swap 0 1` on `Fin 2`: accepting
`(left 0, 0)` blocks its partner `(right 1, 0)` while still accepting `(right 0, 0)` (with the
same repeated message `0`!), since `ω⁻¹(0) = 1 ≠ 0`. -/
theorem test_nontrivial_bijection :
    let ω : Fin 2 ≃ Fin 2 := Equiv.swap 0 1
    let s : List (Tweak (Fin 1) (Fin 2) (Fin 2) × Fin 2) :=
      [(.left 0, 0), (.right 1, 0), (.right 0, 0), (.left 1, 1)]
    (listRun ω 3 s).2 = [true, false, true, false] ∧
    (classRun ω 3 s).2.1 = (listRun ω 3 s).1 ∧
    (continuations ω 3 (listRun ω 3 s).1 1).card = 2 := by
  intro ω s
  have hdec : (listRun ω 3 s).2 = [true, false, true, false] := by decide
  have heq : (classRun ω 3 s).2.1 = (listRun ω 3 s).1 := (listRun_equiv_classRun ω 3 s).2.1
  have hQeq : (listRun ω 3 s).1 = [(.left 0, 0), (.right 0, 0)] := by decide
  have hvalid : ValidPrefix ω 3 (listRun ω 3 s).1 := validPrefix_listRun ω 3 s
  have ha : (untouchedSingletons ω (listRun ω 3 s).1).card = 1 := by rw [hQeq]; decide
  have hd : (untouchedPairs ω (listRun ω 3 s).1).card = 0 := by rw [hQeq]; decide
  have hlen : (listRun ω 3 s).1.length = 2 := by rw [hQeq]; rfl
  refine ⟨hdec, heq, ?_⟩
  rw [card_continuations_zero_pairs ω 3 _ hvalid hd (by omega), ha]
  decide

/-- Concrete boundary tests: empty message alphabet (`k = 0` vs `k = 1`), exhausted classes,
unpaired alphabet (`a = 4, d = 0, h = 3, k = 2 ↦ 108`), and pairs-only alphabet
(`a = 0, d = 3, h = 2, k = 2 ↦ 96`). -/
theorem test_boundaries_and_specializations :
    (continuations (Equiv.refl (Fin 0)) 0
      ([] : List (Tweak (Fin 0) (Fin 0) (Fin 0) × Fin 0)) 0).card = 1 ∧
    (continuations (Equiv.refl (Fin 1)) 3
      ([] : List (Tweak (Fin 1) (Fin 1) (Fin 1) × Fin 0)) 1).card = 0 ∧
    (continuations (Equiv.refl (Fin 1)) 5
      ([(.single 0, (0 : Fin 2)), (.left 0, 0)] :
        List (Tweak (Fin 1) (Fin 1) (Fin 1) × Fin 2)) 1).card = 0 ∧
    continuationFormula 3 4 0 2 = 108 ∧
    continuationFormula 2 0 3 2 = 96 := by
  refine ⟨?_, ?_, ?_, by decide, by decide⟩
  · exact card_continuations_zero (Equiv.refl (Fin 0)) 0 [] (validPrefix_nil _ _)
  · exact card_continuations_empty_msg (Equiv.refl (Fin 1)) 3 [] (validPrefix_nil _ _) (by omega)
  · have hvalid : ValidPrefix (Equiv.refl (Fin 1)) 5
        ([(.single 0, (0 : Fin 2)), (.left 0, 0)] :
          List (Tweak (Fin 1) (Fin 1) (Fin 1) × Fin 2)) := by
      refine ⟨by decide, by decide⟩
    have hexh :
        (untouchedSingletons (Equiv.refl (Fin 1))
          ([(.single 0, (0 : Fin 2)), (.left 0, 0)] :
            List (Tweak (Fin 1) (Fin 1) (Fin 1) × Fin 2))).card +
        (untouchedPairs (Equiv.refl (Fin 1))
          ([(.single 0, (0 : Fin 2)), (.left 0, 0)] :
            List (Tweak (Fin 1) (Fin 1) (Fin 1) × Fin 2))).card < 1 := by
      decide
    exact card_continuations_exhausted (Equiv.refl (Fin 1)) 5 _ hvalid hexh

end ExclusiveTweakCount

#print axioms ExclusiveTweakCount.threeGuards_iff_not_mem_usedClasses
#print axioms ExclusiveTweakCount.listRun_equiv_classRun
#print axioms ExclusiveTweakCount.reachable_iff_validPrefix
#print axioms ExclusiveTweakCount.outputTweakAllowed_iff_tweakClass_eq
#print axioms ExclusiveTweakCount.validPrefix_allowedTweaks_disjoint
#print axioms ExclusiveTweakCount.validPrefix_outputTweak_unique
#print axioms ExclusiveTweakCount.card_continuations
#print axioms ExclusiveTweakCount.card_continuationList
#print axioms ExclusiveTweakCount.card_continuations_zero
#print axioms ExclusiveTweakCount.card_continuations_empty_msg
#print axioms ExclusiveTweakCount.card_continuations_exhausted
#print axioms ExclusiveTweakCount.card_continuations_zero_pairs
#print axioms ExclusiveTweakCount.card_continuations_unpaired
#print axioms ExclusiveTweakCount.card_continuations_zero_singletons
#print axioms ExclusiveTweakCount.card_continuations_pairs_only
#print axioms ExclusiveTweakCount.repeated_message_legal_on_distinct_classes
#print axioms ExclusiveTweakCount.same_class_rejected_regardless_of_message
#print axioms ExclusiveTweakCount.guardSame_necessary
#print axioms ExclusiveTweakCount.guardPartnerLeft_necessary
#print axioms ExclusiveTweakCount.guardPartnerRight_necessary
#print axioms ExclusiveTweakCount.test_grv017682_counts
#print axioms ExclusiveTweakCount.test_nonempty_prefix_with_rejections
#print axioms ExclusiveTweakCount.test_nontrivial_bijection
#print axioms ExclusiveTweakCount.test_boundaries_and_specializations
