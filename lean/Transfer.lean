import Std

/- Consequences of the local graph arguments, expressed at their
   combinatorial and arithmetic interfaces. No graph library is assumed. -/
namespace Transfer

-- With t=2 a monochromatic far side of colour zero leaves
-- exactly one colour-one vertex. r counts those ports on the near
-- side. allPort and splitPair express the two input cut inequalities:
-- put both roots outside the shore, then put one root on each side.
theorem farSide (t r size : Nat) (two : t = 2) (pos : 0 < size)
    (allPort : 3 ≤ t+r) (nontrivial : size ≥ 2 → 4 ≤ t+r)
    (splitPair : 4 ≤ t+1+(2-r)) : r = 1 ∧ size = 1 := by
  omega

theorem adjacent (a b t u r s rest : Nat)
    (cost : t+u+rest ≤ 4) (ta : 2 ≤ t) (tb : 2 ≤ u)
    (ha : 0 < a) (hb : 0 < b)
    (pa : 3 ≤ t+r) (pb : 3 ≤ u+s)
    (na : a ≥ 2 → 4 ≤ t+r) (nb : b ≥ 2 → 4 ≤ u+s)
    (fa : 4 ≤ t+1+(2-r)) (fb : 4 ≤ u+1+(2-s)) :
    rest = 0 ∧ a+b = 2 ∧ r = 1 ∧ s = 1 := by
  have A := farSide t r a (by omega) ha pa na fa
  have B := farSide u s b (by omega) hb pb nb fb
  omega

-- In a cycle containing three entire old blocks, each block must
-- pair its incident used ports locally on their respective sides.
structure LocalPairs (l r : Nat) : Prop where
  left : l = 0 ∨ l = 2
  right : r = 0 ∨ r = 2
  used : l+r > 0

-- The two "open" hypotheses say that no seam with local paths
-- at both ends is allowed to close a proper subcycle.
theorem triple (w a b c d z : Nat)
    (A : LocalPairs w a) (B : LocalPairs b c) (C : LocalPairs d z)
    (seamAB : a = b) (seamBC : c = d)
    (openAB : ¬ (a = 2 ∧ b = 2)) (openBC : ¬ (c = 2 ∧ d = 2)) : False := by
  have := B.used
  have := A.right
  have := C.left
  omega

-- Two blocks as a candidate. Count outer ends l,r. Every side
-- has to pair locally. A path using the common seam cannot leave
-- both ends joined locally on one extreme.
theorem double (l k r : Nat) (A : LocalPairs l k) (B : LocalPairs k r)
    (ends : l+r = 2) (openL : l = 2 → k = 0) (openR : r = 2 → k = 0)
    (cross : k > 0) : False := by
  have := A.left
  have := B.right
  omega

-- The arc left on the root has length 2(e−1). The other arc
-- has length 2q or 4q. The return costs four.
theorem ordinary (g : Nat) (odd : g % 2 = 1) (h : 7 ≤ g) :
    1 + 2*((g-5)/2) = g-4 ∧ 1 + 2*((g-5)/2) + 4 = g := by omega

theorem padded (g : Nat) (odd : g % 2 = 1) (h : 9 ≤ g) :
    let e := if (g-1) % 4 = 0 then 1 else 2
    let q := (g-3-2*e)/4
    q ≥ 1 ∧ 2*(e-1) + 1 + 4*q = g-4 ∧ 2*(e-1) + 1 + 4*q + 4 = g := by
  dsimp
  split <;> omega

-- Equalise the even source orders. There are a groups at m+2,
-- and Q-a at m. The regrouping uses 12Q+10 exterior vertices.
theorem regroup (N Q : Nat) (large : N ≥ 10) (even : N % 2 = 0)
    (pos : 0 < Q) :
    let m := 2*((N-10)/(2*Q))
    let a := (N-10)%(2*Q)/2
    a < Q ∧ (Q-a)*m + a*(m+2) + 10 = N := by
  let a := (N-10)%(2*Q)/2
  have lt : a < Q := by
    have := Nat.mod_lt (N-10) (show 0 < 2*Q by omega)
    unfold a
    omega
  have div := Nat.mod_add_div (N-10) (2*Q)
  have par : (N-10)%(2*Q) = 2*a := by
    rw [Nat.mul_assoc] at div
    unfold a
    omega
  refine ⟨lt, ?_⟩
  change (Q-a)*(2*((N-10)/(2*Q))) + a*(2*((N-10)/(2*Q))+2) + 10 = N
  rw [Nat.mul_add a, ← Nat.add_assoc, ← Nat.add_mul, Nat.sub_add_cancel (Nat.le_of_lt lt),
      ← Nat.mul_assoc, Nat.mul_comm Q 2, Nat.mul_comm a 2]
  omega

theorem accounting (orders Q pieces : Nat) (size : pieces + 12*Q = orders) :
    pieces + (12*Q+10) = orders+10 := by omega

-- In the girth-twelve supplement the tree count yields the first
-- inequality. For m=60,61 the distant starts require two losses each.
theorem cage (m : Nat) (cyclic : 6 ≤ m)
    (walks : 63*m ≤ m*m + 186)
    (losses : m ≤ 61 → 2*(2*m-60) ≤ 64) : 62 ≤ m := by
  by_cases h : m ≤ 61
  · have := losses h
    have le : m ≤ 46 := by omega
    have step : m ≤ 10 := by
      have := Nat.mul_le_mul_left m le
      rw [Nat.mul_comm m 46] at this
      omega
    have := Nat.mul_le_mul_left m step
    rw [Nat.mul_comm m 10] at this
    omega
  · omega

#print axioms farSide
#print axioms adjacent
#print axioms triple
#print axioms double
#print axioms ordinary
#print axioms padded
#print axioms regroup
#print axioms accounting
#print axioms cage
end Transfer
