-- SPDX-License-Identifier: MIT
-- Recorded observations in a finite register model.
import Std

set_option autoImplicit false

namespace RecordedStages

/- A basis index may include the entire oracle environment. No property of the
scalar field beyond zero is needed to identify amplitudes coordinate by
coordinate. In particular the argument applies to entangled complex states. -/

abbrev State (B C : Type) := B → C

section Observation
variable {B C O : Type} [Zero C] [DecidableEq O]

def cut (c : B → O) (o : O) (v : State B C) : State B C :=
  fun i => if c i = o then v i else 0

structure Stage (B C O : Type) where
  read : B → O
  act : State B C → State B C

abbrev Plan (B C O : Type) := List (Stage B C O)

def run : Plan B C O → State B C → State B C
  | [], v => v
  | a :: p, v => run p (a.act v)

def logAt (p : Plan B C O) (i : B) : List O := p.map (fun a => a.read i)


/-- Unnormalised branch after projecting at each boundary. Wrong-length
histories are assigned the zero vector. -/
def branch : Plan B C O → List O → State B C → State B C
  | [], [], v => v
  | a :: p, o :: h, v => branch p h (a.act (cut a.read o v))
  | _, _, _ => fun _ => 0

/-- The control is fixed only from its own boundary forward. This asks for
commutation on one specified trajectory through the subsequent stages. -/
def Preserved (c : B → O) : Plan B C O → State B C → Prop
  | [], _ => True
  | a :: p, v =>
    (∀ o, a.act (cut c o v) = cut c o (a.act v)) ∧ Preserved c p (a.act v)

/-- Include projected prefixes in the domain of the commutation checks.
One coherent path alone would not license the induction on measured branches. -/
def Ready : Plan B C O → State B C → Prop
  | [], _ => True
  | a :: p, v => Preserved a.read (a :: p) v ∧
      ∀ o, Ready p (a.act (cut a.read o v))

theorem pass_cut (c : B → O) (o : O) (p : Plan B C O) (v : State B C)
    (h : Preserved c p v) : run p (cut c o v) = cut c o (run p v) := by
  induction p generalizing v with
  | nil => rfl
  | cons a p ih =>
    rw [Preserved] at h
    rw [run, h.1 o, ih _ h.2, run]

/-- Deferred measurement, including the complete joint outcome record. -/
theorem defer (p : Plan B C O) (v : State B C) (hv : Ready p v)
    (h : List O) (i : B) :
    branch p h v i = if logAt p i = h then run p v i else 0 := by
  induction p generalizing v h with
  | nil => cases h <;> simp [logAt, branch, run]
  | cons a p ih =>
    cases h with
    | nil => simp [logAt, branch]
    | cons o h =>
      rw [Ready] at hv
      have he := congrFun (pass_cut a.read o (a :: p) v hv.1) i
      rw [run, cut] at he
      rw [branch, ih _ (hv.2 o), he]
      simp only [logAt, List.map_cons, List.cons.injEq]
      by_cases ha : a.read i = o <;> by_cases hb : p.map (fun b => b.read i) = h <;>
        simp [ha, hb]


variable {M : Type} [Zero M] [Add M]

private theorem sumOne {D : Type} [DecidableEq D]
    (lz : ∀ x : M, 0 + x = x) (rz : ∀ x : M, x + 0 = x)
    (d : D) (m : M) (ds : List D) (nd : ds.Nodup) :
    (ds.map (fun b => if d = b then m else 0)).sum = if d ∈ ds then m else 0 := by
  induction ds with
  | nil => simp
  | cons a ds ih =>
    obtain ⟨ha, ht⟩ := List.nodup_cons.mp nd
    rw [List.map_cons, List.sum_cons, ih ht]
    by_cases e : d = a
    · subst d
      simp [ha, rz]
    · simp [e, lz]

/-- Use squared norm for w and list the accepting basis coordinates in event.
Summing over histories leaves each accepting coordinate's mass unchanged.
It suffices to enumerate possible logs, once each, plus any impossible ones. -/
theorem event_mass (w : C → M) (z : w 0 = 0)
    (lz : ∀ x : M, 0 + x = x) (rz : ∀ x : M, x + 0 = x)
    (p : Plan B C O) (v : State B C) (hv : Ready p v)
    (event : List B) (logs : List (List O)) (nd : logs.Nodup)
    (full : ∀ i ∈ event, logAt p i ∈ logs) :
    (event.map (fun i => (logs.map (fun h => w (branch p h v i))).sum)).sum =
      (event.map (fun i => w (run p v i))).sum := by
  apply congrArg List.sum
  apply List.map_congr_left
  intro i hi
  have eqn : (fun h => w (branch p h v i)) =
      (fun h => if logAt p i = h then w (run p v i) else 0) := by
    funext h
    rw [defer p v hv h i]
    split <;> simp [z]
  rw [eqn, sumOne lz rz _ _ _ nd, if_pos (full i hi)]

end Observation


section Controls
variable {B C O : Type} [Zero C] [DecidableEq O]

/-- A sufficient operator-level test. The list grows only when an observation
is made. Future request wires are unconstrained. -/
def Causal : List (B → O) → Plan B C O → Prop
  | _, [] => True
  | old, a :: p =>
    (∀ c ∈ a.read :: old, ∀ v o, a.act (cut c o v) = cut c o (a.act v)) ∧
    Causal (a.read :: old) p

theorem causal_keeps (p : Plan B C O) (old : List (B → O))
    (ok : Causal old p) (c : B → O) (hc : c ∈ old) (v : State B C) :
    Preserved c p v := by
  induction p generalizing old v with
  | nil => trivial
  | cons a p ih =>
    rw [Causal] at ok
    have hx := List.mem_cons_of_mem a.read hc
    exact ⟨ok.1 c hx v, ih _ ok.2 hx _⟩

theorem ready_of_causal (p : Plan B C O) (old : List (B → O))
    (ok : Causal old p) (v : State B C) : Ready p v := by
  induction p generalizing old v with
  | nil => trivial
  | cons a p ih =>
    rw [Causal] at ok
    have hx : a.read ∈ a.read :: old := by simp
    exact ⟨⟨ok.1 _ hx _, causal_keeps _ _ ok.2 _ hx _⟩, fun _ => ih _ ok.2 _⟩

/-- A basis permutation acts on amplitudes by pullback along its inverse.
Commutation is pointwise and does not require a product state. -/
theorem pull_cut (g : B → B) (c : B → O) (hg : ∀ i, c (g i) = c i)
    (v : State B C) (o : O) : (cut c o v) ∘ g = cut c o (v ∘ g) := by
  funext i
  simp [Function.comp, cut, hg]

variable {W A : Type}

/-- Inverse basis action for a permutation oracle tensored with identity. -/
def onWire (g : W → W) (i : W × A) : W × A := (g i.1, i.2)

theorem onWire_inverse (g f : W → W) (h : ∀ i, g (f i) = i) (i : W × A) :
    onWire g (onWire f i) = i := by
  simp [onWire, h]

theorem oracle_keeps_log (g : W → W) (log : A → O)
    (v : State (W × A) C) (o : O) :
    (cut (fun i => log i.2) o v) ∘ onWire g =
      cut (fun i => log i.2) o (v ∘ onWire g) :=
  pull_cut (onWire g) (fun i => log i.2) (fun _ => rfl) v o

/-- A fresh blank bit can store a copy before a scratch bit is overwritten.
Both operations are permutations of the full basis, including nonblank inputs. -/
abbrev Bits := Bool × Bool × Bool

def save (b : Bits) : Bits := (b.1, b.2.1, b.2.2 ^^ b.1)
def update (b : Bits) : Bits := (b.1 ^^ b.2.1, b.2)
def history (b : Bits) : Bool := b.2.2
def scratch (b : Bits) : Bool := b.1

theorem copy_update (b : Bits) :
    save (save b) = b ∧ update (update b) = b ∧
    history (update (save (b.1, b.2.1, false))) = b.1 ∧
    scratch (update (save (b.1, b.2.1, false))) = (b.1 ^^ b.2.1) := by
  rcases b with ⟨r, a, h⟩
  cases r <;> cases a <;> cases h <;> decide

theorem history_ok (v : State Bits C) (o : Bool) :
    (cut history o v) ∘ update = cut history o (v ∘ update) :=
  pull_cut update history (fun _ => rfl) v o

/-- On a genuinely occupied basis state, testing the scratch wire as an
old control fails. There are no unreachable-input or gate-cancellation issues. -/
theorem scratch_fails (a : C) (ha : a ≠ 0) :
    let v : State Bits C := fun i => if i = (false, true, false) then a else 0
    (cut scratch false v) ∘ update ≠ cut scratch false (v ∘ update) := by
  intro v eqn
  have h := congrFun eqn (true, true, false)
  exact ha (by simpa [cut, scratch, Function.comp, update, v] using h)

end Controls


section Memory
variable {W D H C O : Type} [Zero C] [DecidableEq O]

/-- Independent action on each history sector. The working state includes
arbitrary scratch, ancillary and current request registers. -/
def byHistory (acts : H → State W C → State W C) (v : State (W × H) C) :
    State (W × H) C :=
  fun i => acts i.2 (fun w => v (w, i.2)) i.1

theorem byHistory_commutes (acts : H → State W C → State W C)
    (hz : ∀ h, acts h (fun _ => 0) = fun _ => 0)
    (c : H → O) (v : State (W × H) C) (o : O) :
    byHistory acts (cut (fun i => c i.2) o v) =
      cut (fun i => c i.2) o (byHistory acts v) := by
  funext i
  by_cases e : c i.2 = o <;> simp [byHistory, cut, e, hz]

/-- Transpose the blank marker and a desired label. This implements a
reversible copy for arbitrary finite outcome alphabets without a group law. -/
def exchange [DecidableEq D] (blank d y : D) :=
  if y = blank then d else if y = d then blank else y

theorem exchange_twice [DecidableEq D] (blank d y : D) :
    exchange blank d (exchange blank d y) = y := by
  by_cases h : y = blank
  · subst y
    by_cases e : d = blank <;> simp [exchange, e]
  · by_cases e : y = d
    · subst y
      simp [exchange, h]
    · simp [exchange, h, e]

def store [DecidableEq D] (blank : D) (read : W → D) (i : W × D) : W × D :=
  (i.1, exchange blank (read i.1) i.2)

theorem store_involution [DecidableEq D] (blank : D) (read : W → D) (i : W × D) :
    store blank read (store blank read i) = i := by
  simp [store, exchange_twice]

/-- Each block of the state produced by a coherent copy is exactly one
unnormalised projection of the input. -/
theorem store_slice (blank : O) (read : W → O) (v : State W C) (o : O) :
    let start : State (W × O) C := fun i => if i.2 = blank then v i.1 else 0
    (fun w => start (store blank read (w, o))) = cut read o v := by
  intro start
  funext w
  by_cases h : o = blank
  · subst o
    simp [start, store, exchange, cut]
  · by_cases e : read w = o
    · simp [start, store, exchange, cut, h, e]
    · simp [start, store, exchange, cut, h, e, Ne.symm e]

end Memory


/- For adaptive programs keep the result register as a direct sum of history
sectors. A query acts on the work wire in the requesting sectors. We account
for real queries along each history, separately from a fixed circuit's slots. -/
section Adaptive
variable {W C D : Type}

inductive Process (W C D : Type) where
  | stop
  | gate (act : State W C → State W C) (next : Process W C D)
  | query (next : Process W C D)
  | record (isCall : Bool) (read : W → D) (next : D → Process W C D)

def QBound (q : Nat → Nat) : Process W C D → Nat → Nat → Prop
  | .stop, _, _ => True
  | .gate _ p, j, k => QBound q p j k
  | .query p, j, k => QBound q p j (k+1)
  | .record false _ f, j, k => ∀ d, QBound q (f d) j k
  | .record true _ f, j, k => k ≤ q j ∧ ∀ d, QBound q (f d) (j+1) k

/-- The list records the cumulative number of queries before each call.
Queries after the last call leave this list empty. -/
def traceCost : Process W C D → List D → Nat → List Nat
  | .stop, _, _ => []
  | .gate _ p, h, k => traceCost p h k
  | .query p, h, k => traceCost p h (k+1)
  | .record _ _ _, [], _ => []
  | .record b _ f, d :: h, k =>
      if b then k :: traceCost (f d) h k else traceCost (f d) h k

def Within (q : Nat → Nat) : Nat → List Nat → Prop
  | _, [] => True
  | j, k :: ks => k ≤ q j ∧ Within q (j+1) ks

theorem before_each (q : Nat → Nat) (p : Process W C D) (j k : Nat)
    (ok : QBound q p j k) (h : List D) :
    Within q j (traceCost p h k) := by
  induction p generalizing j k h with
  | stop => simp [traceCost, Within]
  | gate a p ih => exact ih _ _ ok _
  | query p ih => exact ih _ _ ok _
  | record b r f ih =>
    cases h with
    | nil => simp [traceCost, Within]
    | cons d h =>
      cases b with
      | false => exact ih d _ _ (ok d) h
      | true => exact ⟨ok.1, ih d _ _ (ok.2 d) h⟩

variable [Zero C] [DecidableEq D]

def measured (oracle : State W C → State W C) :
    Process W C D → State W C → List D → State W C
  | .stop, v, [] => v
  | .stop, _, _ :: _ => fun _ => 0
  | .gate a p, v, h => measured oracle p (a v) h
  | .query p, v, h => measured oracle p (oracle v) h
  | .record _ _ _, _, [] => fun _ => 0
  | .record _ r f, v, d :: h => measured oracle (f d) (cut r d v) h

/-- Each recording step is a permutation on the work basis and a fresh
blank register, followed by a block action indexed by its content. -/
def copied (blank : D) (oracle : State W C → State W C) :
    Process W C D → State W C → List D → State W C
  | .stop, v, [] => v
  | .stop, _, _ :: _ => fun _ => 0
  | .gate a p, v, h => copied blank oracle p (a v) h
  | .query p, v, h => copied blank oracle p (oracle v) h
  | .record _ _ _, _, [] => fun _ => 0
  | .record _ r f, v, d :: h =>
    let init : State (W × D) C := fun i => if i.2 = blank then v i.1 else 0
    copied blank oracle (f d) (fun w => init (store blank r (w, d))) h

theorem adaptive_copy (blank : D) (oracle : State W C → State W C)
    (p : Process W C D) (v : State W C) (h : List D) :
    copied blank oracle p v h = measured oracle p v h := by
  induction p generalizing v h with
  | stop => cases h <;> rfl
  | gate a p ih => exact ih (a v) h
  | query p ih => exact ih (oracle v) h
  | record b r f ih =>
    cases h with
    | nil => rfl
    | cons d h =>
      rw [copied, measured]
      exact (ih d _ h).trans (congrArg (fun u => measured oracle (f d) u h)
        (store_slice blank r v d))


theorem adaptive_bound (blank : D) (oracle : State W C → State W C)
    (p : Process W C D) (v : State W C) (q : Nat → Nat) (ok : QBound q p 0 0) :
    ∀ h, copied blank oracle p v h = measured oracle p v h ∧
      Within q 0 (traceCost p h 0) :=
  fun h => ⟨adaptive_copy blank oracle p v h, before_each q p 0 0 ok h⟩

/-- A single oracle slot may be bypassed in selected sectors without
assuming controlled-oracle access. Route a dummy wire to the oracle instead.
A uniform dummy makes the incoming amplitude independent of that wire. -/
def route (enabled : Bool) (i : W × W) : W × W :=
  if enabled then i else (i.2, i.1)

theorem route_self (b : Bool) (i : W × W) : route b (route b i) = i := by
  cases b <;> rfl

omit [Zero C] [DecidableEq D] in
theorem routed_slot (enabled : D → Bool) (g : W → W) (amp : State (D × W) C)
    (d : D) (i : W × W) :
    let sw := route (W := W) (enabled d)
    amp (d, (sw (onWire g (sw i))).1) =
      if enabled d then amp (d, g i.1) else amp (d, i.1) := by
  cases e : enabled d <;> rfl

/-- A prefix bound is not an exact fixed schedule. With costs (1,0) and
(0,1), both cumulative bounds are one, but the two stage maxima sum to two. -/
theorem maxima_example :
    let now : Process Bool Nat Bool := .record true (fun _ => true) (fun _ => .stop)
    let later : Process Bool Nat Bool := .record true (fun _ => true) (fun _ => .query now)
    let p := Process.record false id
      (fun d => if d then Process.query (.record true (fun _ => true) (fun _ => now))
        else later)
    QBound (fun _ => 1) p 0 0 ∧
      traceCost p [true, true, true] 0 = [1, 1] ∧
      traceCost p [false, true, true] 0 = [0, 1] ∧
      measured id p (fun _ => 1) [true, true, true] true = 1 ∧
      measured id p (fun _ => 1) [false, true, true] false = 1 ∧
      ∀ a b : Nat, 1 ≤ a → 1 ≤ b → 1 < a + b := by
  dsimp
  refine ⟨?_, rfl, rfl, rfl, rfl, by omega⟩
  intro d
  cases d <;> simp [QBound]

end Adaptive

/- Counting certificates below are over the ordered input list of one
execution. Assumptions on such lists will be quantified over both experiments.
No condition on the query count after the final call enters the certificate. -/
section Supply
variable {L : Type} [DecidableEq L]

private theorem cover_length (xs ys : List L) (nd : xs.Nodup) (sub : xs ⊆ ys) :
    xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hx, hxs⟩ := List.nodup_cons.mp nd
    have hy : x ∈ ys := sub (by simp)
    have hsub : xs ⊆ ys.erase x := by
      intro a ha
      have h : a ≠ x := by intro e; subst a; contradiction
      exact (List.mem_erase_of_ne h).mpr (sub (List.mem_cons_of_mem x ha))
    have hh := ih (ys.erase x) hxs hsub
    have pos : 0 < ys.length := List.length_pos_of_mem hy
    rw [List.length_erase_of_mem hy] at hh
    simp only [List.length_cons]
    omega

/-- Fresh relative to every prior genuine label, to the forbidden list,
and to the other padding calls. No distinctness of the genuine list is used. -/
def Fresh (forbidden added : List L) : Prop :=
  added.Nodup ∧ ∀ x ∈ added, x ∉ forbidden

theorem supply (domain forbidden : List L) (nd : domain.Nodup) (n : Nat)
    (room : forbidden.length + n ≤ domain.length) :
    ∃ added : List L, added.length = n ∧ added ⊆ domain ∧ Fresh forbidden added := by
  induction n generalizing forbidden with
  | zero => exact ⟨[], by simp [Fresh]⟩
  | succ n ih =>
    have pick : ∃ x ∈ domain, x ∉ forbidden := by
      apply Classical.byContradiction
      intro bad
      have sub : domain ⊆ forbidden := by
        intro a ha
        exact Classical.byContradiction (fun h => bad ⟨a, ha, h⟩)
      have short := cover_length domain forbidden nd sub
      omega
    obtain ⟨x, hx, outside⟩ := pick
    obtain ⟨ys, hlen, sub, hy, miss⟩ :=
      ih (x :: forbidden) (by simp only [List.length_cons]; omega)
    refine ⟨x :: ys, by simp [hlen], ?_, List.nodup_cons.mpr ⟨?_, hy⟩, ?_⟩
    · intro a ha
      rcases List.mem_cons.mp ha with rfl | h
      · exact hx
      · exact sub h
    · exact fun h => miss x h (by simp)
    · intro a ha
      rcases List.mem_cons.mp ha with rfl | h
      · exact outside
      · exact fun ha => miss a h (List.mem_cons_of_mem _ ha)

theorem before_supply (domain used : List L) (nd : domain.Nodup) (m : L) (r : Nat)
    (run : used.length ≤ r) (card : r+1 ≤ domain.length) :
    ∃ added : List L, used.length + added.length = r ∧ added ⊆ domain ∧
      Fresh used added ∧ m ∉ added := by
  obtain ⟨a, len, sub, ha, miss⟩ :=
    supply domain (m :: used) nd (r - used.length) (by simp only [List.length_cons]; omega)
  exact ⟨a, by omega, sub, ⟨ha, fun x hx he => miss x hx (List.mem_cons_of_mem m he)⟩,
    fun hm => miss m hm (by simp)⟩

theorem after_supply (domain used : List L) (nd : domain.Nodup) (r : Nat)
    (run : used.length ≤ r) (card : r ≤ domain.length) :
    ∃ added : List L, used.length + added.length = r ∧ added ⊆ domain ∧
      Fresh used added := by
  obtain ⟨a, len, sub, ha⟩ :=
    supply domain used nd (r - used.length) (by omega)
  exact ⟨a, by omega, sub, ha⟩

/-- With zero genuine calls, excluding even one domain label forces the extra
unit in the domain bound. -/
theorem before_necessary (domain added : List L) (m : L) (hm : m ∈ domain)
    (sub : added ⊆ domain) (nd : added.Nodup) (away : m ∉ added) :
    added.length + 1 ≤ domain.length :=
  cover_length (m :: added) domain (List.nodup_cons.mpr ⟨away, nd⟩)
    (by intro a ha; rcases List.mem_cons.mp ha with rfl | h; exact hm; exact sub h)

end Supply


section Charges
variable {L : Type} [DecidableEq L]

/-- qAt j is the actual cumulative query count before call j (zero based).
The second summand counts only earlier returns with the very same input. -/
def KBound (xs : List L) (qAt allowance : Nat → Nat) : Prop :=
  ∀ pre x rest, xs = pre ++ x :: rest →
    qAt pre.length + pre.count x ≤ allowance pre.length

private theorem nodup_once (xs : List L) (nd : xs.Nodup) (x : L) :
    xs.count x ≤ 1 := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    obtain ⟨no, nd⟩ := List.nodup_cons.mp nd
    by_cases ha : a = x
    · subst a
      rw [List.count_cons_self, List.count_eq_zero.mpr no]
      decide
    · simpa [List.count_cons, ha] using ih nd

theorem fresh_cap (used added : List L) (fr : Fresh used added)
    (t : Nat) (ht : 0 < t) (htimes : ∀ x, used.count x ≤ t) :
    ∀ x, (used ++ added).count x ≤ t := by
  intro x
  rw [List.count_append]
  by_cases h : x ∈ added
  · rw [List.count_eq_zero.mpr (fr.2 x h), Nat.zero_add]
    exact Nat.le_trans (nodup_once added fr.1 x) ht
  · rw [List.count_eq_zero.mpr h, Nat.add_zero]
    exact htimes x

def allowance5 (q t j : Nat) := q + min (t-1) j

theorem allowance_one (q : Nat) : allowance5 q 1 = fun _ => q := by
  funext j
  unfold allowance5
  omega

theorem repeated_count (xs : List L) (qAt : Nat → Nat) (q t : Nat)
    (htimes : ∀ x, xs.count x ≤ t) (hq : ∀ j < xs.length, qAt j ≤ q) :
    KBound xs qAt (allowance5 q t) := by
  intro pre x rest e
  have hj := hq pre.length (by rw [e, List.length_append, List.length_cons]; omega)
  have ht := htimes x
  rw [e, List.count_append, List.count_cons_self] at ht
  have hp := List.count_le_length x pre
  unfold allowance5
  omega

/-- The post-verification charge counts verifier calls to the oracle when
there is padding. No assertion is made about where verification queries. -/
def afterQueries (direct : Nat → Nat) (genuine total verification j : Nat) :=
  if j < genuine then direct j else total + verification

theorem after_count (used added : List L) (direct : Nat → Nat)
    (total verification q v : Nat)
    (hd : used.Nodup) (fr : Fresh used added)
    (hq : ∀ j < used.length, direct j ≤ q) (ht : total ≤ q) (hv : verification ≤ v) :
    KBound (used ++ added) (afterQueries direct used.length total verification)
      (fun _ => q + v) := by
  have one := fresh_cap used added fr 1 (by decide) (nodup_once used hd)
  have cost : ∀ j < (used ++ added).length,
      afterQueries direct used.length total verification j ≤ q + v := by
    intro j _
    unfold afterQueries
    split
    · exact Nat.le_trans (hq j (by assumption)) (Nat.le_add_right q v)
    · omega
  simpa only [allowance_one] using repeated_count _ _ (q+v) 1 one cost

/-- In the absence of added calls the final verifier does not enter any
call's charge, irrespective of its query count. -/
theorem after_full (used : List L) (direct : Nat → Nat)
    (total verification q : Nat)
    (hd : used.Nodup) (hq : ∀ j < used.length, direct j ≤ q) :
    KBound used (afterQueries direct used.length total verification) (fun _ => q) := by
  have cost : ∀ j < used.length,
      afterQueries direct used.length total verification j ≤ q := by
    intro j hj
    simpa [afterQueries, hj] using hq j hj
  simpa only [allowance_one] using repeated_count _ _ q 1 (nodup_once used hd) cost

/-- The extra query cannot simply be dropped in a direct count proof. -/
theorem q_alone_fails :
    ¬ KBound [false] (afterQueries (fun _ => 0) 0 0 1) (fun _ => 0) := by
  intro bad
  have := bad [] false [] rfl
  exact Nat.not_succ_le_zero 0 this

end Charges

section Sum

def charge (f : Nat → Nat) : Nat → Nat
  | 0 => 0
  | n+1 => charge f n + f n

theorem flat_charge (q n : Nat) : charge (fun _ => q) n = n*q := by
  induction n with
  | zero => simp [charge]
  | succ n ih => simp [charge, ih, Nat.succ_mul]

private theorem ramp (t n : Nat) (h : n ≤ t) :
    2 * charge (fun j => min (t-1) j) n = n*(n-1) := by
  induction n with
  | zero => simp [charge]
  | succ n ih =>
    have lo : n ≤ t-1 := by omega
    rw [charge, Nat.min_eq_right lo, Nat.mul_add, ih (by omega)]
    cases n with
    | zero => rfl
    | succ n =>
      simp only [Nat.succ_sub_one, Nat.succ_mul, Nat.mul_succ]
      omega

private theorem plateau (t n : Nat) :
    charge (fun j => min (t-1) j) (t+n) =
      charge (fun j => min (t-1) j) t + n*(t-1) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Nat.add_succ, charge, Nat.min_eq_left (by omega), ih, Nat.succ_mul]
    omega

theorem repeated_sum (s t : Nat) (hs : 1 ≤ s) :
    2 * charge (fun j => min (t-1) j) (s*t) = (2*s-1)*t*(t-1) := by
  cases s with
  | zero => omega
  | succ k =>
    rw [Nat.succ_mul k t, Nat.add_comm (k*t), plateau, Nat.mul_add, ramp t t (by omega)]
    have hs' : 2 * (k+1) - 1 = 2*k + 1 := by omega
    rw [hs']
    simp only [Nat.add_mul, Nat.one_mul, Nat.mul_assoc]
    omega

def total5 (q s t : Nat) := s*t*q + (2*s-1)*t*(t-1)/2

theorem sum5 (q s t : Nat) (hs : 1 ≤ s) :
    charge (allowance5 q t) (s*t) = total5 q s t := by
  have split : ∀ n, charge (allowance5 q t) n =
      n*q + charge (fun j => min (t-1) j) n := by
    intro n
    induction n with
    | zero => simp [charge]
    | succ n ih =>
      rw [charge, charge, ih, Nat.succ_mul, allowance5]
      omega
  rw [split, total5, ← repeated_sum s t hs]
  omega

end Sum

section VerifyLastCost

/-- If at least g genuine calls occur on every execution, only slots with
index at least g can be padding. The verifier can have any query budget v. -/
def afterAllowance (q v g j : Nat) : Nat := q + if j < g then 0 else v

theorem after_sum (q v g r : Nat) :
    charge (afterAllowance q v g) r = r*q + (r-g)*v := by
  induction r with
  | zero => simp [charge]
  | succ r ih =>
    rw [charge, ih, afterAllowance, Nat.succ_mul r q]
    by_cases e : r < g
    · simp [e, Nat.sub_eq_zero_of_le (Nat.le_of_lt e), Nat.sub_eq_zero_of_le e]
    · rw [if_neg e, show r+1-g = (r-g)+1 by omega, Nat.succ_mul (r-g) v]
      omega

variable {L : Type} [DecidableEq L]

structure AfterPath (L : Type) where
  used : List L
  added : List L
  direct : Nat → Nat
  total : Nat
  verification : Nat

def AfterPath.ok (a : AfterPath L) (r q v g : Nat) : Prop :=
  a.used.length + a.added.length = r ∧ a.used.Nodup ∧ Fresh a.used a.added ∧
  g ≤ a.used.length ∧ (∀ j < a.used.length, a.direct j ≤ a.total) ∧
  a.total ≤ q ∧ a.verification ≤ v

theorem after_prefix_count (a : AfterPath L) (r q v g : Nat) (ok : a.ok r q v g) :
    KBound (a.used ++ a.added)
      (afterQueries a.direct a.used.length a.total a.verification) (afterAllowance q v g) := by
  obtain ⟨_, nd, fr, hg, direct, ht, hv⟩ := ok
  have one := fresh_cap a.used a.added fr 1 (by decide) (nodup_once _ nd)
  intro pre x rest e
  have h := one x
  rw [e, List.count_append, List.count_cons_self] at h
  have hz : pre.count x = 0 := by omega
  rw [hz, Nat.add_zero, afterQueries, afterAllowance]
  split
  · have hq := direct pre.length (by assumption)
    omega
  · split <;> omega

end VerifyLastCost


/- The analytic input is the *general* reads lemma (paper Lemma 5), as a
hypothesis on the two games, for every schedule. We derive schedules rather
than importing any particular probability representation or proof project. -/
section Comparison

structure Execution (L : Type) where
  inputs : List L
  before : Nat → Nat

structure Comparison (R : Type) where
  cast : Nat → R
  root : R → R
  absolute : R → R
  p : Bool → R

variable {R L : Type} [LE R] [Add R] [Sub R] [Div R] [Mul R]

/-- Interpret R as the reals, cast as the natural embedding, root as
nonnegative square root and absolute as absolute value. Both additive
directions are retained, alongside the two absolute difference inequalities. -/
def Estimates (a : Comparison R) (rows cost : Nat) : Prop :=
  let loss := a.cast cost / a.cast rows
  let radius := a.cast 2 * a.root loss
  a.absolute (a.root (a.p false) - a.root (a.p true)) ≤ radius ∧
  a.absolute (a.p false - a.p true) ≤ radius ∧
  ∀ b : Bool, a.p b ≤ a.cast 2 * a.p (!b) + a.cast 8 * loss

variable [DecidableEq L]

/-- runs b lists the possible executions in experiment b, including all
classical outcomes of nonzero probability. The supplied comparison lemma
must be for those experiments and their own probabilities. -/
def ReadsLemma (runs : Bool → Execution L → Prop) (a : Comparison R)
    (rows columns r : Nat) : Prop :=
  ∀ f : Nat → Nat, 0 < rows → 0 < r → r ≤ columns →
    (∀ b e, runs b e → e.inputs.length = r ∧ KBound e.inputs e.before f) →
    Estimates a rows (charge f r)

structure Attempts (L : Type) where
  used : List L
  added : List L
  m : L
  before : Nat → Nat

def Attempts.execution (z : Attempts L) : Execution L :=
  ⟨z.used ++ z.added, z.before⟩

def Attempts.ok (z : Attempts L) (q s t : Nat) : Prop :=
  z.used.length + z.added.length = s*t ∧
  (∀ x, z.used.count x ≤ t) ∧ Fresh z.used z.added ∧ z.m ∉ z.added ∧
  ∀ j < s*t, z.before j ≤ q

def BeforeRuns (runs : Bool → Attempts L → Prop) (b : Bool) (e : Execution L) :=
  ∃ z, runs b z ∧ z.execution = e

theorem corollary5 (runs : Bool → Attempts L → Prop) (a : Comparison R)
    (rows columns q s t : Nat) (hr : 0 < rows) (hs : 1 ≤ s) (ht : 1 ≤ t)
    (space : s*t+1 ≤ columns) (valid : ∀ b z, runs b z → z.ok q s t)
    (comparison : ReadsLemma (BeforeRuns runs) a rows columns (s*t)) :
    Estimates a rows (total5 q s t) := by
  rw [← sum5 q s t hs]
  apply comparison _ hr (Nat.mul_pos hs ht) (by omega)
  intro b e he
  obtain ⟨z, hz, rfl⟩ := he
  obtain ⟨len, lim, fr, _, bound⟩ := valid b z hz
  have hl : (z.used ++ z.added).length = s*t := by rw [List.length_append, len]
  exact ⟨hl, repeated_count _ _ q t (fresh_cap _ _ fr t ht lim)
    (fun j hj => bound j (by rw [← hl]; exact hj))⟩


def AfterPath.execution (z : AfterPath L) : Execution L :=
  ⟨z.used ++ z.added, afterQueries z.direct z.used.length z.total z.verification⟩

def AfterRuns (runs : Bool → AfterPath L → Prop) (b : Bool) (e : Execution L) :=
  ∃ z, runs b z ∧ z.execution = e

/-- Direct application to verify-then-pad. There is no swap of verification
and padding, no excluded verifier input and no locality condition on verify. -/
theorem reads_reduction_after_bound (runs : Bool → AfterPath L → Prop)
    (a : Comparison R) (rows columns r q v g : Nat) (hr : 0 < rows)
    (nr : 0 < r) (space : r ≤ columns) (valid : ∀ b z, runs b z → z.ok r q v g)
    (comparison : ReadsLemma (AfterRuns runs) a rows columns r) :
    Estimates a rows (r*q + (r-g)*v) := by
  rw [← after_sum]
  apply comparison _ hr nr space
  intro b e he
  obtain ⟨z, hz, rfl⟩ := he
  have ok := valid b z hz
  exact ⟨(List.length_append z.used z.added).trans ok.1, after_prefix_count z r q v g ok⟩

theorem one_query_verifier (runs : Bool → AfterPath L → Prop)
    (a : Comparison R) (rows columns r q : Nat) (hr : 0 < rows)
    (nr : 0 < r) (space : r ≤ columns) (valid : ∀ b z, runs b z → z.ok r q 1 0)
    (comparison : ReadsLemma (AfterRuns runs) a rows columns r) :
    Estimates a rows (r * (q+1)) := by
  simpa [Nat.mul_add] using reads_reduction_after_bound runs a rows columns r q 1 0
    hr nr space valid comparison

end Comparison

section Completion
variable {L : Type} [DecidableEq L]

/-- Use the same choice function on equal inputs in both games. It does
not consult the table, future verification results or unused random coins.
The fallback is unreachable under the proved size conditions. -/
noncomputable def spare (domain excluded : List L) (n : Nat) : List L :=
  if ok : domain.Nodup ∧ excluded.length + n ≤ domain.length then
    Classical.choose (supply domain excluded ok.1 n ok.2)
  else []

theorem spare_spec (domain excluded : List L) (n : Nat) (nd : domain.Nodup)
    (room : excluded.length + n ≤ domain.length) :
    let a := spare domain excluded n
    a.length = n ∧ a ⊆ domain ∧ Fresh excluded a := by
  unfold spare
  rw [dif_pos ⟨nd, room⟩]
  exact Classical.choose_spec (supply domain excluded nd n room)

/-- Information from an actual path through the genuine calls, followed
by a proposed verification label. The cumulative total includes direct
queries after the last genuine call and before verification. -/
structure Prefix (L : Type) where
  used : List L
  m : L
  direct : Nat → Nat
  total : Nat

def Prefix.ok (x : Prefix L) (r q : Nat) : Prop :=
  x.used.length ≤ r ∧ x.total ≤ q ∧ ∀ j < x.used.length, x.direct j ≤ x.total

noncomputable def completeBefore (domain : List L) (r : Nat) (x : Prefix L) :
    Attempts L where
  used := x.used
  added := spare domain (x.m :: x.used) (r - x.used.length)
  m := x.m
  before j := if j < x.used.length then x.direct j else x.total

noncomputable def completeAfter (domain : List L) (r : Nat) (x : Prefix L) (v : Nat) :
    AfterPath L where
  used := x.used
  added := spare domain x.used (r - x.used.length)
  direct := x.direct
  total := x.total
  verification := v


theorem before_ok (domain : List L) (x : Prefix L) (s t q : Nat)
    (nd : domain.Nodup) (sz : s*t+1 ≤ domain.length) (ok : x.ok (s*t) q)
    (groups : ∀ d, x.used.count d ≤ t) :
    (completeBefore domain (s*t) x).ok q s t ∧
    (completeBefore domain (s*t) x).added ⊆ domain := by
  obtain ⟨cap, budget, direct⟩ := ok
  obtain ⟨len, sub, nodup, away⟩ :=
    spare_spec domain (x.m :: x.used) (s*t - x.used.length) nd
      (by rw [List.length_cons]; omega)
  refine ⟨⟨?_, groups, ⟨nodup, ?_⟩, ?_, ?_⟩, sub⟩
  · unfold completeBefore
    dsimp
    omega
  · exact fun d hd hm => away d hd (List.mem_cons_of_mem _ hm)
  · exact fun he => away x.m he (by simp)
  · intro j _
    simp only [completeBefore]
    split
    · exact Nat.le_trans (direct _ (by assumption)) budget
    · exact budget

theorem after_ok (domain : List L) (x : Prefix L) (r q g v actual : Nat)
    (nd : domain.Nodup) (sz : r ≤ domain.length) (ok : x.ok r q)
    (distinct : x.used.Nodup) (lo : g ≤ x.used.length) (hv : actual ≤ v) :
    (completeAfter domain r x actual).ok r q v g ∧
    (completeAfter domain r x actual).added ⊆ domain := by
  obtain ⟨cap, budget, direct⟩ := ok
  obtain ⟨len, sub, fresh⟩ :=
    spare_spec domain x.used (r - x.used.length) nd (by omega)
  refine ⟨⟨?_, distinct, fresh, lo, direct, budget, hv⟩, sub⟩
  simp only [completeAfter]
  omega

end Completion

section FromPrefixes
variable {R L : Type} [LE R] [Add R] [Sub R] [Div R] [Mul R] [DecidableEq L]

def prePaths (domain : List L) (r : Nat) (possible : Bool → Prefix L → Prop)
    (b : Bool) (z : Attempts L) : Prop :=
  ∃ x, possible b x ∧ completeBefore domain r x = z

def postPaths (domain : List L) (r : Nat) (possible : Bool → Prefix L → Nat → Prop)
    (b : Bool) (z : AfterPath L) : Prop :=
  ∃ x actual, possible b x actual ∧ completeAfter domain r x actual = z

/-- Complete every possible prefix in each game. Only the genuine
multiplicity bound is needed. No grouping or padding assumption remains. -/
theorem attempts_from_prefixes (domain : List L) (possible : Bool → Prefix L → Prop)
    (a : Comparison R) (rows q s t : Nat) (hr : 0 < rows) (hs : 1 ≤ s) (ht : 1 ≤ t)
    (nd : domain.Nodup) (space : s*t+1 ≤ domain.length)
    (conditions : ∀ b x, possible b x → x.ok (s*t) q ∧ ∀ d, x.used.count d ≤ t)
    (comparison : ReadsLemma (BeforeRuns (prePaths domain (s*t) possible))
      a rows domain.length (s*t)) : Estimates a rows (total5 q s t) := by
  refine corollary5 _ _ _ _ q _ _ hr hs ht space ?_ comparison
  intro b z hz
  obtain ⟨x, hx, rfl⟩ := hz
  obtain ⟨good, mult⟩ := conditions b x hx
  exact (before_ok domain x s t q nd space good mult).1

/-- Verify first. The completed comparison is obtained directly from
distinct genuine calls and prefix bounds, with no order-equivalence lemma. -/
theorem after_from_prefixes (domain : List L) (possible : Bool → Prefix L → Nat → Prop)
    (a : Comparison R) (rows r q v g : Nat) (hr : 0 < rows) (nr : 0 < r)
    (nd : domain.Nodup) (space : r ≤ domain.length)
    (conditions : ∀ b x actual, possible b x actual →
      x.ok r q ∧ x.used.Nodup ∧ g ≤ x.used.length ∧ actual ≤ v)
    (comparison : ReadsLemma (AfterRuns (postPaths domain r possible))
      a rows domain.length r) : Estimates a rows (r*q + (r-g)*v) := by
  refine reads_reduction_after_bound _ _ _ _ _ q v g hr nr space ?_ comparison
  intro b z hz
  obtain ⟨x, actual, hx, rfl⟩ := hz
  obtain ⟨good, ndx, lo, hv⟩ := conditions b x actual hx
  exact (after_ok domain x r q g v actual nd space good ndx lo hv).1

end FromPrefixes

section Output
variable {L V T : Type} [DecidableEq L]

/-- Treat all rows at one input label as a single column V. Fix all random
coins first. One added call can then update its column arbitrarily and leave
the rest of the table alone. Identity updates cover the unchanged game. -/
def alter (x : L) (op : V → V) (table : L → V) : L → V :=
  fun y => if y = x then op (table y) else table y

def fill (ops : Nat → L → V → V) : List L → (L → V) → (L → V)
  | [], table => table
  | x :: xs, table => fill ops xs (alter x (ops xs.length x) table)

theorem fill_off (ops : Nat → L → V → V) (labels : List L)
    (table : L → V) (m : L) (away : m ∉ labels) :
    fill ops labels table m = table m := by
  induction labels generalizing table with
  | nil => rfl
  | cons x xs ih =>
    have ne : m ≠ x := fun e => away (by simp [e])
    have tail : m ∉ xs := fun hx => away (List.mem_cons_of_mem _ hx)
    rw [fill, ih _ tail]
    simp [alter, ne]

/-- Before verification we use only the designated column, for fixed coins
and a fixed candidate. Thus added calls before verification leave it intact. -/
theorem before_output (ops : Nat → L → V → V) (z : Attempts L)
    (q s t : Nat) (hz : z.ok q s t) (table : L → V) (verify : V → T) :
    verify (fill ops z.added table z.m) = verify (table z.m) :=
  congrArg verify (fill_off ops z.added table z.m hz.2.2.2.1)

/-- For verification first, retain the bit while executing all added calls.
The verifier may use the entire table, even the columns about to change. -/
def runAfter (ops : Nat → L → V → V) (z : AfterPath L) (table : L → V)
    (verify : (L → V) → T) : T × (L → V) :=
  (verify table, fill ops z.added table)

theorem after_output (ops : Nat → L → V → V) (z : AfterPath L)
    (table : L → V) (verify : (L → V) → T) :
    (runAfter ops z table verify).1 = verify table := rfl

end Output


section Reprogramming
variable {X Y K W H C : Type} [DecidableEq X] [DecidableEq K]

/-- X indexes a table, K indexes private slots, with one unused slot per
request. An absent request has no action on either register. -/
abbrev Bank (X Y K : Type) := (X → Y) × (K → Y)

def transpose (point : Option X) (slot : K) (a : Bank X Y K) : Bank X Y K :=
  match point with
  | none => a
  | some x =>
    (fun y => if y = x then a.2 slot else a.1 y,
     fun k => if k = slot then a.1 x else a.2 k)

theorem undo_transpose (point : Option X) (slot : K) (a : Bank X Y K) :
    transpose point slot (transpose point slot a) = a := by
  cases point with
  | none => rfl
  | some x =>
    apply Prod.ext
    · funext y
      by_cases hy : y = x <;> simp [transpose, hy]
    · funext k
      by_cases hk : k = slot <;> simp [transpose, hk]

/-- W is the work and ancilla space. H is saved history. The point may be
chosen afresh at every step and can depend on all saved observations. -/
abbrev Joint (X Y K W H : Type) := (Bank X Y K × W) × H

def request (c : H → Option X) (slot : K) (i : Joint X Y K W H) :
    Joint X Y K W H := ((transpose (c i.2) slot i.1.1, i.1.2), i.2)

theorem request_inverse (c : H → Option X) (slot : K) (i : Joint X Y K W H) :
    request c slot (request c slot i) = i := by
  simp [request, undo_transpose]

variable [Zero C]

theorem request_commutes (c old : H → Option X) (slot : K)
    (v : State (Joint X Y K W H) C) (o : Option X) :
    cut (fun i => old i.2) o v ∘ request c slot =
      cut (fun i => old i.2) o (v ∘ request c slot) :=
  pull_cut (request c slot) (fun i => old i.2) (fun _ => rfl) v o


def requestStage (c : H → Option X) (slot : K) : Stage (Joint X Y K W H) C (Option X) :=
  ⟨fun i => c i.2, fun v => v ∘ request c slot⟩

/-- Discharge the swap step under just the old history constraints. Between
two requests the plan can write new records as long as it respects earlier ones. -/
theorem request_causal (c : H → Option X) (slot : K)
    (old : List (Joint X Y K W H → Option X))
    (saved : ∀ f ∈ old, ∃ g : H → Option X, ∀ i, f i = g i.2)
    (p : Plan (Joint X Y K W H) C (Option X))
    (later : Causal ((fun i => c i.2) :: old) p) :
    Causal old (requestStage c slot :: p) := by
  refine ⟨?_, later⟩
  intro f hf v o
  rcases List.mem_cons.mp hf with rfl | before
  · exact request_commutes c c slot v o
  · obtain ⟨g, hg⟩ := saved f before
    have e : f = fun i => g i.2 := funext hg
    rw [e]
    exact request_commutes c g slot v o

omit [DecidableEq K] in
/-- Main joint-event identity for either choice of initial bank. It holds
also for entangled input. The event may observe work registers and ignore
the bank simply by including every bank coordinate at an accepting index. -/
theorem deferred_reprogramming {M : Type} [Zero M] [Add M]
    (weight : C → M) (z : weight 0 = 0)
    (lz : ∀ x : M, 0 + x = x) (rz : ∀ x : M, x + 0 = x)
    (p : Plan (Joint X Y K W H) C (Option X)) (v : State (Joint X Y K W H) C)
    (ready : Ready p v) (event : List (Joint X Y K W H)) (logs : List (List (Option X)))
    (nd : logs.Nodup) (full : ∀ i ∈ event, logAt p i ∈ logs) :
    (event.map (fun i => (logs.map (fun h => weight (branch p h v i))).sum)).sum =
      (event.map (fun i => weight (run p v i))).sum :=
  event_mass weight z lz rz p v ready event logs nd full

end Reprogramming

end RecordedStages
