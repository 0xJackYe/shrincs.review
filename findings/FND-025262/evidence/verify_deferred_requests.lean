/-
Clean-room standalone Lean 4.36.0 verification for FND-025262.
Zero upstream code copied or adapted. Uses only Lean 4 core library.

Models a 3-bit register `RegState = (Bool × Bool) × Bool` (`((reqBit, y), anc)`)
with a 1-point boolean oracle `h : Bool` (`|x, y⟩ ↦ |x, xor y h⟩`) and 1 fresh
reprogramming register `f : Bool`, comparing unmeasured coherent execution against
immediate-measurement execution at a reprogramming request controlled by
`c : RegState → Bool`.
-/

namespace CleanRoomDeferredCheck

/-- Register state `((reqBit, y), anc)`:
    - `reqBit : Bool` controls whether a request occurs on reachable (`anc = false`) states,
    - `y : Bool` is the query answer register (`y ↦ xor y h`),
    - `anc : Bool` is a workspace ancilla initialized to `false`. -/
abbrev RegState := (Bool × Bool) × Bool

/-- Exact integer-amplitude wavevector over `RegState`. -/
abbrev Wave := RegState → Int

/-- Full coherent system state: register `RegState`, oracle bit `h : Bool`, fresh bit `f : Bool`. -/
abbrev SysWave := RegState → Bool → Bool → Int

/-- Coherent operations: unitaries (involutive basis permutations), oracle queries, and requests. -/
inductive ToyOp where
  | unitary (perm : RegState → RegState) (hInv : ∀ s, perm (perm s) = s)
  | query
  | request (c : RegState → Bool)

/-- Project a register wavevector onto `{s | c s = b}`. -/
def projCtrl (c : RegState → Bool) (b : Bool) (ψ : Wave) : Wave :=
  fun s => if c s == b then ψ s else 0

/-- Clean-room counterpart of universal state-oblivious control preservation:
    - unitaries must commute with `projCtrl c b` on *every* wavevector `ψ`,
    - queries must preserve `c` on *every* basis tuple `s` and answer delta `dy`. -/
def KeepsCtrlUniversal (c : RegState → Bool) : ToyOp → Prop
  | .unitary perm _ =>
      ∀ (b : Bool) (ψ : Wave) (s : RegState),
        projCtrl c b ψ (perm s) = projCtrl c b (fun s' => ψ (perm s')) s
  | .query =>
      ∀ (s : RegState) (dy : Bool),
        c ((s.1.1, xor s.1.2 dy), s.2) = c s
  | .request _ => True

/-- Clean-room counterpart of syntactic per-operation classical-request checking. -/
def SyntacticClassical : List ToyOp → Prop
  | [] => True
  | .request c :: ops => (∀ op, op ∈ ops → KeepsCtrlUniversal c op) ∧ SyntacticClassical ops
  | _ :: ops => SyntacticClassical ops

/-- Execute one operation coherently on `SysWave`. -/
def stepCoh : ToyOp → SysWave → SysWave
  | .unitary perm _, w => fun s h f => w (perm s) h f
  | .query, w => fun s h f => w ((s.1.1, xor s.1.2 h), s.2) h f
  | .request c, w => fun s h f =>
      if c s then w s f h else w s h f

/-- Execute a list of operations coherently. -/
def runCoh : List ToyOp → SysWave → SysWave
  | [], w => w
  | op :: ops, w => runCoh ops (stepCoh op w)

def allBools : List Bool := [false, true]

def allStates : List RegState :=
  [((false, false), false), ((false, false), true),
   ((false, true),  false), ((false, true),  true),
   ((true,  false), false), ((true,  false), true),
   ((true,  true),  false), ((true,  true),  true)]

/-- Marginal register weight at basis state `s`, summed over final `(h, f)` and uniform
    initial `(h0, f0) ∈ Bool × Bool`. -/
def stateWeightCoh (c : RegState → Bool) (postOps : List ToyOp)
    (init : Wave) (s : RegState) : Int :=
  allBools.foldl (fun accH0 h0 =>
    accH0 + allBools.foldl (fun accF0 f0 =>
      let initSys : SysWave := fun s' h f => if (h == h0) && (f == f0) then init s' else 0
      let wFinal := runCoh (.request c :: postOps) initSys
      accF0 + allBools.foldl (fun accH h =>
        accH + allBools.foldl (fun accF f =>
          accF + (wFinal s h f) * (wFinal s h f)) 0) 0) 0) 0

/-- Immediate-measurement marginal register weight at basis state `s`. -/
def stateWeightMeas (c : RegState → Bool) (postOps : List ToyOp)
    (init : Wave) (s : RegState) : Int :=
  stateWeightCoh c postOps (projCtrl c false init) s +
    stateWeightCoh c postOps (projCtrl c true init) s

/-- Total acceptance weight for any computational-basis predicate `accept`. -/
def sumAccept (accept : RegState → Bool) (weight : RegState → Int) : Int :=
  allStates.foldl (fun acc s => acc + if accept s then weight s else 0) 0

theorem sumAccept_congr (accept : RegState → Bool) (w1 w2 : RegState → Int)
    (h : ∀ s, w1 s = w2 s) :
    sumAccept accept w1 = sumAccept accept w2 := by
  have hfun : w1 = w2 := funext h
  rw [hfun]

/-- Arbitrary integer-amplitude superposition supported on `anc = false`. -/
def initAncFalse (a00 a01 a10 a11 : Int) : Wave
  | ((false, false), false) => a00
  | ((false, true),  false) => a01
  | ((true,  false), false) => a10
  | ((true,  true),  false) => a11
  | (_,              true)  => 0

/-! ### Counterexample 1: Post-request unitary non-diagonal only on unreachable `anc = true` -/

def ctrlReqBit (s : RegState) : Bool := s.1.1

def cnotAncToReq (s : RegState) : RegState :=
  ((xor s.1.1 s.2, s.1.2), s.2)

theorem cnotAncToReq_inv (s : RegState) : cnotAncToReq (cnotAncToReq s) = s := by
  rcases s with ⟨⟨r, y⟩, a⟩
  cases r <;> cases y <;> cases a <;> rfl

def opAncGated : ToyOp := .unitary cnotAncToReq cnotAncToReq_inv

theorem ancGated_rejected :
    ¬ SyntacticClassical [.request ctrlReqBit, opAncGated] := by
  intro h
  have hk := h.1 opAncGated (List.Mem.head _) false
    (fun s => if s == ((false, false), true) then 1 else 0)
    ((true, false), true)
  exact absurd hk (by decide)

theorem ancGated_coherent_eq_measured (a00 a01 a10 a11 : Int) (accept : RegState → Bool) :
    sumAccept accept (stateWeightCoh ctrlReqBit [opAncGated] (initAncFalse a00 a01 a10 a11)) =
      sumAccept accept (stateWeightMeas ctrlReqBit [opAncGated] (initAncFalse a00 a01 a10 a11)) := by
  apply sumAccept_congr
  intro s
  rcases s with ⟨⟨r, y⟩, a⟩
  cases r <;> cases y <;> cases a <;>
    simp [stateWeightMeas, stateWeightCoh, runCoh, stepCoh, opAncGated,
          cnotAncToReq, ctrlReqBit, projCtrl, initAncFalse, allBools] <;>
    omega

/-! ### Counterexample 2: Post-request query when `c` reads `y` only on unreachable `anc = true` -/

def ctrlAncReadsY (s : RegState) : Bool :=
  if s.2 then s.1.2 else s.1.1

theorem queryAnc_rejected :
    ¬ SyntacticClassical [.request ctrlAncReadsY, .query] := by
  intro h
  have hk := h.1 .query (List.Mem.head _) ((false, false), true) true
  exact absurd hk (by decide)

theorem queryAnc_coherent_eq_measured (a00 a01 a10 a11 : Int) (accept : RegState → Bool) :
    sumAccept accept (stateWeightCoh ctrlAncReadsY [.query] (initAncFalse a00 a01 a10 a11)) =
      sumAccept accept (stateWeightMeas ctrlAncReadsY [.query] (initAncFalse a00 a01 a10 a11)) := by
  apply sumAccept_congr
  intro s
  rcases s with ⟨⟨r, y⟩, a⟩
  cases r <;> cases y <;> cases a <;>
    simp [stateWeightMeas, stateWeightCoh, runCoh, stepCoh,
          ctrlAncReadsY, projCtrl, initAncFalse, allBools] <;>
    omega

/-! ### Counterexample 3: Reversible intermediate unitary pair `[U, U⁻¹]` after a request -/

def flipReqBit (s : RegState) : RegState :=
  ((!s.1.1, s.1.2), s.2)

theorem flipReqBit_inv (s : RegState) : flipReqBit (flipReqBit s) = s := by
  rcases s with ⟨⟨r, y⟩, a⟩
  cases r <;> cases y <;> cases a <;> rfl

def opFlipReq : ToyOp := .unitary flipReqBit flipReqBit_inv

theorem reversiblePair_rejected :
    ¬ SyntacticClassical [.request ctrlReqBit, opFlipReq, opFlipReq] := by
  intro h
  have hk := h.1 opFlipReq (List.Mem.head _) false
    (fun s => if s == ((false, false), false) then 1 else 0)
    ((true, false), false)
  exact absurd hk (by decide)

theorem reversiblePair_coherent_eq_measured (a00 a01 a10 a11 : Int) (accept : RegState → Bool) :
    sumAccept accept (stateWeightCoh ctrlReqBit [opFlipReq, opFlipReq] (initAncFalse a00 a01 a10 a11)) =
      sumAccept accept (stateWeightMeas ctrlReqBit [opFlipReq, opFlipReq] (initAncFalse a00 a01 a10 a11)) := by
  apply sumAccept_congr
  intro s
  rcases s with ⟨⟨r, y⟩, a⟩
  cases r <;> cases y <;> cases a <;>
    simp [stateWeightMeas, stateWeightCoh, runCoh, stepCoh, opFlipReq,
          flipReqBit, ctrlReqBit, projCtrl, initAncFalse, allBools] <;>
    omega

end CleanRoomDeferredCheck
