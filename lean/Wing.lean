import Std

/- Finite positive certificate for the 18-vertex Ellingham–Horton wing.
   The ordered graph is the edge list of the puncture, without w0w1 and cd.
   Each list records omitted edge indices, including the deleted vertex's star.
   For connectivity only, restore 0--7 if both its ends survive. -/
namespace Paths
abbrev Edge := Nat × Nat
def edges : List Edge :=
 [(0,5),(0,7),(0,12),(1,2),(1,6),(1,13),(2,3),(2,14),(3,4),(3,15),
  (4,5),(4,16),(5,17),(6,11),(6,12),(7,8),(7,13),(8,9),(8,14),
  (9,10),(9,15),(10,11),(10,16),(11,17),(14,17)]

def rows : List (List Nat) :=
 [[0,3,8,14,15,20,21,24],[0,3,8,13,16,17,22,24],[0,3,8,14,16,17,21,24],
  [0,1,2,3,8,13,17,22,24],[0,3,4,5,8,15,20,21,24],[1,3,6,7,10,14,17,22,23],
  [0,4,6,8,9,16,17,21,24],[1,3,8,10,11,14,17,21,24],[0,4,6,10,12,16,18,20,21],
  [0,4,6,11,13,14,15,19,24],[1,3,9,10,13,15,16,19,24],[0,3,8,14,15,17,18,22,23],
  [1,5,6,10,13,17,19,20,24],[1,3,8,12,14,18,19,21,22],[0,3,8,13,16,18,20,21,23],
  [2,3,9,10,14,16,17,21,24],[0,5,6,11,14,16,17,21,24],[1,5,7,9,10,13,18,19,24],
  [0,3,9,11,14,15,20,21,24],[0,3,9,11,13,16,17,22,24],[1,3,8,12,14,17,22,23,24]]

def ends (i : Nat) : Edge :=
  if i == 0 then (15,12) else if i == 1 then (16,13) else if i == 2 then (13,12)
  else if [0,2,4,6,8,10,13,15,17].contains (i-3) then (16,12) else (15,13)

def propagate (s : Nat) (e : Edge) : Nat :=
  if s.testBit e.1 || s.testBit e.2 then s ||| 2^e.1 ||| 2^e.2 else s

def check (i : Nat) : Bool :=
  let omitted := rows[i]?.getD []
  let z := if i < 3 then 18 else i-3
  let (x,y) := ends i
  let selected := edges.zipIdx.filterMap fun (e,j) => if omitted.contains j then none else some e
  let augmented := if z == 0 || z == 7 then selected else (0,7)::selected
  let reach := (List.range 18).foldl (fun s _ => augmented.foldl propagate s) (2^x)
  x != z && y != z && x != y && (List.range 18).all fun v =>
    (reach.testBit v == (v != z)) &&
    ((selected.countP fun (u,w) => v == u || v == w) ==
        if v == z then 0 else if v == x || v == y then 1 else 2)

set_option maxRecDepth 8000
set_option maxHeartbeats 4000000
theorem routes : (List.range 21).all check = true := by decide +kernel

/- Abstract counting step in the five-block proof. At least four seams
   are used, and only vertices in blocks containing endpoints can join them. -/
theorem seams (used ends : Nat) (many : 4 ≤ used) (few : ends ≤ 2)
    (connected : used ≤ ends+1) : False := by omega

/- Directed cut arithmetic for a pole split. r is the number of ports
   on the first (nonsingleton) shore. No split has only one internal edge. -/
theorem internalCut (r t : Nat) (first : 4 ≤ t+r) (second : 3 ≤ t+4-r) :
    2 ≤ t := by omega

#print axioms routes
#print axioms seams
#print axioms internalCut
end Paths

/- Four ends give excess one at *every* vertex, so the omitted edges
   are a perfect matching. Pick a different neighbour of each left
   vertex. A separating bit mask is checked edge by edge, including
   both terminal closures and all five possible expansion edges. -/
namespace Paths
def left : List Nat := [0,2,4,6,8,10,13,15,17]
def right : List Nat := [1,3,5,7,9,11,12,14,16]
def edge (x y : Nat) : Edge := (min x y, max x y)

def search : List Nat → List Nat → List (List Edge)
  | [], _ => [[]]
  | x::xs, ys => ys.flatMap fun y =>
    if edges.contains (edge x y) then
      (search xs (ys.erase y)).map (edge x y :: ·)
    else []

def augmented (m : List Edge) : List Edge :=
  [(15,16),(12,13),(0,7),(1,6),(3,4),(9,10),(14,17)] ++
  edges.filter fun e => !(m.contains e)

def separated (m : List Edge) : Bool :=
  let es := augmented m
  let s := (List.range 18).foldl (fun t _ => es.foldl propagate t) 1
  s.testBit 0 && (List.range 18).any (fun x => !s.testBit x) &&
    es.all fun (x,y) => s.testBit x == s.testBit y

set_option maxRecDepth 12000
set_option maxHeartbeats 6000000

theorem fourEnds :
    (search left right).length = 20 ∧
    (search left right).all separated = true := by decide +kernel

-- A matching specified as a function on the left is always enumerated.
theorem complete (f : Nat → Nat) (xs ys : List Nat)
    (ok : ∀ x ∈ xs, f x ∈ ys ∧ edge x (f x) ∈ edges)
    (hd : (xs.map f).Nodup) :
    (xs.map fun x => edge x (f x)) ∈ search xs ys := by
  induction xs generalizing ys with
  | nil => simp [search]
  | cons x xs ih =>
    obtain ⟨hy, he⟩ := ok x (by simp)
    rw [List.map_cons, List.nodup_cons] at hd
    rw [search, List.mem_flatMap]
    refine ⟨f x, hy, ?_⟩
    simp only [List.contains_iff_mem.mpr he, if_true]
    apply List.mem_map.mpr
    refine ⟨_, ih (ys.erase (f x)) ?_ hd.2, rfl⟩
    intro z hz
    obtain ⟨h, e⟩ := ok z (by simp [hz])
    have diff : f z ≠ f x := fun eq => hd.1 (List.mem_map.mpr ⟨z, hz, eq⟩)
    exact ⟨(List.mem_erase_of_ne diff).mpr h, e⟩

theorem obstruction (f : Nat → Nat)
    (ok : ∀ x ∈ left, f x ∈ right ∧ edge x (f x) ∈ edges)
    (hd : (left.map f).Nodup) :
    separated (left.map fun x => edge x (f x)) = true :=
  List.all_eq_true.mp fourEnds.2 _ (complete f left right ok hd)

#print axioms fourEnds
#print axioms complete
#print axioms obstruction
end Paths
