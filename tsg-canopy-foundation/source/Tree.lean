/-
  Canopy · executable admission contract for static tree measurements.
  Input: micrometres, +Z up. All tests use integers; no mesh generation code is shared.
  An accepted measurement is not a proof that the mesh was measured faithfully.
-/
import Lean.Data.Json
open Lean

abbrev Row := Array Int

structure Branch where
  parent : Int
  slot : Int
  level : Nat
  rings : Array Row
  deriving Inhabited, FromJson

structure Tree where
  seed : Nat
  branches : Array Branch
  leaves : Array Row
  top : Int
  deriving Inhabited, FromJson

structure Grove where
  schema : String
  unit : String
  height : Int
  scaffolds : Nat
  trees : Array Tree
  deriving FromJson

def sq (n : Int) := n*n
def gap2 (a b : Row) (i j : Nat) :=
  sq (a[i]! - b[j]!) + sq (a[i+1]! - b[j+1]!) + sq (a[i+2]! - b[j+2]!)

-- Lateral (2) may also emerge directly from the crown of the trunk.
def validChild (p c : Nat) : Bool :=
  (p == 0 && (c == 1 || c == 2 || c == 5)) ||
  (p ≥ 1 && p ≤ 3 && c == p+1)

def verify (t : Tree) (h : Int) (scaffolds : Nat) : Except String Unit := do
  let bs := t.branches
  let tol2 := sq (h / 5000)
  unless bs.size > 1 && t.leaves.size > 0 do throw "missing branches or leaves"
  let mut nRoots := 0
  let mut nLimbs := 0
  let mut nTwigs := 0
  for i in [:bs.size] do
    let b := bs[i]!
    unless b.rings.size ≥ 2 do throw s!"ring count {i}"
    let mut prev := h
    for j in [:b.rings.size] do
      let r := b.rings[j]!
      unless r.size == 4 do throw s!"ring format {i}:{j}"
      unless 0 < r[3]! && r[3]! ≤ prev+2 do throw s!"radius/taper {i}:{j}"
      unless r[2]! ≤ t.top+2 && 8*r[2]! ≥ -h do throw s!"ring elevation {i}:{j}"
      if j > 0 && gap2 r b.rings[j-1]! 0 0 == 0 then throw s!"degenerate axis {i}:{j}"
      prev := r[3]!
    let start := b.rings[0]!
    let tip := b.rings.back!
    unless tip[3]! < start[3]! do throw s!"no end taper {i}"
    if i == 0 then
      unless b.level == 0 && b.parent == -1 && b.slot == -1 && gap2 start #[0,0,0] 0 0 ≤ tol2
        && 100*tip[2]! ≥ 85*h && 100*tip[2]! ≤ 110*h do throw "trunk origin or height"
    else
      -- Strict descent of the parent index eliminates disconnected cycles.
      unless b.parent ≥ 0 && b.parent.toNat < i do throw s!"parent order {i}"
      let parent := bs[b.parent.toNat]!
      unless validChild parent.level b.level do throw s!"level mismatch {i}"
      unless b.slot ≥ 0 && b.slot.toNat < parent.rings.size do throw s!"parent socket {i}"
      let host := parent.rings[b.slot.toNat]!
      unless gap2 start host 0 0 ≤ tol2 do throw s!"detached branch {i}"
      unless start[3]! ≤ host[3]!+2 do throw s!"oversized child {i}"
      if b.level == 5 then
        unless tip[2]! ≤ 0 do throw s!"floating root {i}"
        nRoots := nRoots+1
      if b.level == 1 then nLimbs := nLimbs+1
      if b.level == 4 then nTwigs := nTwigs+1
  unless nRoots ≥ 3 && nLimbs == scaffolds && nTwigs ≥ nLimbs do throw "branching counts"
  unless t.top ≥ h*9/10 && t.top ≤ h*16/10 do throw "crown height"
  let mut counts := Array.replicate bs.size 0
  let mut peak : Int := 0
  for i in [:t.leaves.size] do
    let leaf := t.leaves[i]!
    unless leaf.size == 8 do throw s!"leaf format {i}"
    let idx := leaf[0]!.toNat
    let slot := leaf[1]!.toNat
    unless leaf[0]! ≥ 0 && idx < bs.size do throw s!"invalid host {i}"
    let b := bs[idx]!
    unless b.level == 4 && leaf[1]! ≥ 0 && slot < b.rings.size do throw s!"leaf socket {i}"
    unless gap2 leaf b.rings[slot]! 2 0 ≤ tol2 do throw s!"detached petiole {i}"
    let length2 := gap2 leaf leaf 2 5
    unless sq (h/100) ≤ length2 && length2 ≤ sq (h/14) do throw s!"leaf length {i}"
    unless 10*leaf[7]! ≥ h && leaf[7]! ≤ t.top+2 && sq leaf[5]! + sq leaf[6]! ≤ sq (h*3/2)
      do throw s!"outside canopy {i}"
    peak := max peak leaf[7]!
    counts := counts.set! idx (counts[idx]!+1)
  unless t.top - peak ≤ h/12 do throw "empty upper crown"
  for i in [:bs.size] do
    if bs[i]!.level == 4 then
      unless counts[i]! ≥ 3 && counts[i]! ≤ 16 do throw s!"twig occupancy {i}"

def audit (g : Grove) : Except String Unit := do
  unless g.schema == "canopy/1" && g.unit == "um" do throw "format or units"
  unless 1000000 ≤ g.height && g.height ≤ 20000000 && 6 ≤ g.scaffolds && g.scaffolds ≤ 12 do
    throw "invalid design scale or scaffold budget"
  unless 1 ≤ g.trees.size && g.trees.size ≤ 3 do throw "tree count"
  let mut ids : Array Nat := #[]
  for t in g.trees do
    if ids.contains t.seed then throw "duplicate seed"
    ids := ids.push t.seed
    match verify t g.height g.scaffolds with
    | .ok () => pure ()
    | .error e => throw s!"seed {t.seed}: {e}"

def main (args : List String) : IO UInt32 := do
  let [path] := args | IO.eprintln "usage: lean --run Tree.lean trees.json"; return 2
  let s ← IO.FS.readFile path
  match Json.parse s >>= fromJson? (α := Grove) >>= audit with
  | .ok () => IO.println "PASS canopy/1"; return 0
  | .error e => IO.eprintln s!"FAIL {e}"; return 1
