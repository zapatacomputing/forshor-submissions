import ForShor.ShorVerification.Framework.ToomCookTable
import ForShor.ShorVerification.Implementation.PhaseTripleProduct.Statement

namespace PTPPolicySubmission

open Shor Operations

abbrev t0K : ℕ := 6

def t0Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 1, Point.int (-1), Point.frac 2, Point.frac (-2), Point.int 2, Point.int (-2), Point.frac 8, Point.frac (-8), Point.int 8, Point.int (-8), Point.frac 4, Point.frac (-4), Point.int 4, Point.int (-4)]

def t0Ops : Prog t0K :=
  [ valid_ops.shiftL 2 16
  , valid_ops.addScaled 2 0 false 16
  , valid_ops.shiftR 2 16
  , valid_ops.phaseProduct 0
  , valid_ops.shiftL 2 15
  , valid_ops.addScaled 2 4 false 15
  , valid_ops.shiftR 2 15
  , valid_ops.shiftL 3 16
  , valid_ops.addScaled 3 1 false 16
  , valid_ops.shiftR 3 16
  , valid_ops.phaseProduct 5
  , valid_ops.shiftL 3 15
  , valid_ops.addScaled 3 5 false 15
  , valid_ops.shiftR 3 15
  , valid_ops.shiftL 2 14
  , valid_ops.addScaled 2 3 false 14
  , valid_ops.shiftR 2 14
  , valid_ops.phaseProduct 2
  , valid_ops.shiftL 2 14
  , valid_ops.addScaled 2 3 true 15
  , valid_ops.shiftR 2 14
  , valid_ops.phaseProduct 2
  , valid_ops.shiftL 2 14
  , valid_ops.addScaled 2 3 false 14
  , valid_ops.shiftR 2 14
  , valid_ops.shiftL 2 14
  , valid_ops.addScaled 2 0 false 15
  , valid_ops.shiftR 2 14
  , valid_ops.shiftL 0 17
  , valid_ops.addScaled 0 4 true 17
  , valid_ops.shiftR 0 17
  , valid_ops.shiftL 3 14
  , valid_ops.addScaled 3 1 false 15
  , valid_ops.shiftR 3 14
  , valid_ops.shiftL 3 2
  , valid_ops.shiftL 2 2
  , valid_ops.shiftL 3 12
  , valid_ops.addScaled 3 5 false 12
  , valid_ops.shiftR 3 12
  , valid_ops.shiftL 1 15
  , valid_ops.addScaled 1 5 true 15
  , valid_ops.shiftR 1 15
  , valid_ops.shiftL 3 12
  , valid_ops.addScaled 3 1 false 14
  , valid_ops.shiftR 3 12
  , valid_ops.shiftL 2 12
  , valid_ops.addScaled 2 4 false 12
  , valid_ops.shiftR 2 12
  , valid_ops.shiftL 2 12
  , valid_ops.addScaled 2 0 false 14
  , valid_ops.shiftR 2 12
  , valid_ops.shiftL 3 11
  , valid_ops.addScaled 3 2 false 12
  , valid_ops.shiftR 3 11
  , valid_ops.phaseProduct 3
  , valid_ops.shiftL 3 11
  , valid_ops.addScaled 3 2 true 13
  , valid_ops.shiftR 3 11
  , valid_ops.phaseProduct 3
  , valid_ops.shiftL 3 11
  , valid_ops.addScaled 3 2 false 12
  , valid_ops.shiftR 3 11
  , valid_ops.shiftL 3 12
  , valid_ops.addScaled 3 1 false 12
  , valid_ops.shiftR 3 12
  , valid_ops.shiftL 2 12
  , valid_ops.addScaled 2 0 false 12
  , valid_ops.shiftR 2 12
  , valid_ops.shiftL 3 11
  , valid_ops.addScaled 3 1 true 15
  , valid_ops.shiftR 3 11
  , valid_ops.shiftL 2 12
  , valid_ops.addScaled 2 0 true 16
  , valid_ops.shiftR 2 12
  , valid_ops.shiftL 2 10
  , valid_ops.addScaled 2 3 false 11
  , valid_ops.shiftR 2 10
  , valid_ops.phaseProduct 2
  , valid_ops.shiftL 2 10
  , valid_ops.addScaled 2 3 true 12
  , valid_ops.shiftR 2 10
  , valid_ops.phaseProduct 2
  , valid_ops.shiftL 2 10
  , valid_ops.addScaled 2 3 false 11
  , valid_ops.shiftR 2 10
  , valid_ops.shiftL 3 4
  , valid_ops.shiftL 3 7
  , valid_ops.addScaled 3 5 false 7
  , valid_ops.shiftR 3 7
  , valid_ops.shiftL 2 4
  , valid_ops.shiftL 2 8
  , valid_ops.addScaled 2 4 false 8
  , valid_ops.shiftR 2 8
  , valid_ops.shiftL 2 8
  , valid_ops.addScaled 2 4 true 16
  , valid_ops.shiftR 2 8
  , valid_ops.shiftL 4 17
  , valid_ops.addScaled 4 0 false 17
  , valid_ops.shiftR 4 17
  , valid_ops.shiftL 3 7
  , valid_ops.addScaled 3 5 true 15
  , valid_ops.shiftR 3 7
  , valid_ops.shiftL 2 10
  , valid_ops.addScaled 2 4 true 14
  , valid_ops.shiftR 2 10
  , valid_ops.shiftL 5 16
  , valid_ops.addScaled 5 1 false 16
  , valid_ops.shiftR 5 16
  , valid_ops.shiftL 3 10
  , valid_ops.addScaled 3 5 true 14
  , valid_ops.shiftR 3 10
  , valid_ops.shiftL 2 4
  , valid_ops.addScaled 2 4 false 16
  , valid_ops.shiftR 2 4
  , valid_ops.shiftL 3 4
  , valid_ops.addScaled 3 5 false 16
  , valid_ops.shiftR 3 4
  , valid_ops.shiftL 3 1
  , valid_ops.addScaled 3 2 false 4
  , valid_ops.shiftR 3 1
  , valid_ops.phaseProduct 3
  , valid_ops.shiftL 3 1
  , valid_ops.addScaled 3 2 true 5
  , valid_ops.shiftR 3 1
  , valid_ops.phaseProduct 3
  , valid_ops.shiftL 3 1
  , valid_ops.addScaled 3 2 false 4
  , valid_ops.shiftR 3 1
  , valid_ops.shiftL 3 4
  , valid_ops.addScaled 3 1 false 4
  , valid_ops.shiftR 3 4
  , valid_ops.shiftL 2 4
  , valid_ops.addScaled 2 0 false 4
  , valid_ops.shiftR 2 4
  , valid_ops.shiftL 3 3
  , valid_ops.addScaled 3 1 true 15
  , valid_ops.shiftR 3 3
  , valid_ops.shiftL 2 4
  , valid_ops.addScaled 2 0 true 16
  , valid_ops.shiftR 2 4
  , valid_ops.addScaled 2 3 false 3
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 3 true 4
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 3 false 3
  , valid_ops.shiftL 3 3
  , valid_ops.addScaled 3 5 true 3
  , valid_ops.shiftR 3 3
  , valid_ops.shiftR 3 6
  , valid_ops.shiftL 3 9
  , valid_ops.addScaled 3 5 false 13
  , valid_ops.shiftR 3 9
  , valid_ops.shiftL 2 4
  , valid_ops.addScaled 2 4 true 4
  , valid_ops.shiftR 2 4
  , valid_ops.shiftL 5 16
  , valid_ops.addScaled 5 1 true 16
  , valid_ops.shiftR 5 16
  , valid_ops.shiftL 3 4
  , valid_ops.shiftR 2 6
  , valid_ops.shiftL 2 10
  , valid_ops.addScaled 2 4 false 14
  , valid_ops.shiftR 2 10
  , valid_ops.shiftL 3 5
  , valid_ops.addScaled 3 5 false 5
  , valid_ops.shiftR 3 5
  , valid_ops.shiftL 4 17
  , valid_ops.addScaled 4 0 true 17
  , valid_ops.shiftR 4 17
  , valid_ops.shiftL 2 4
  , valid_ops.shiftL 3 5
  , valid_ops.addScaled 3 5 true 15
  , valid_ops.shiftR 3 5
  , valid_ops.shiftL 2 6
  , valid_ops.addScaled 2 4 false 6
  , valid_ops.shiftR 2 6
  , valid_ops.shiftL 2 6
  , valid_ops.addScaled 2 4 true 16
  , valid_ops.shiftR 2 6
  , valid_ops.shiftL 3 6
  , valid_ops.addScaled 3 2 false 8
  , valid_ops.shiftR 3 6
  , valid_ops.phaseProduct 3
  , valid_ops.shiftL 3 6
  , valid_ops.addScaled 3 2 true 9
  , valid_ops.shiftR 3 6
  , valid_ops.phaseProduct 3
  , valid_ops.shiftL 3 6
  , valid_ops.addScaled 3 2 false 8
  , valid_ops.shiftR 3 6
  , valid_ops.shiftL 3 8
  , valid_ops.addScaled 3 1 false 8
  , valid_ops.shiftR 3 8
  , valid_ops.shiftL 3 7
  , valid_ops.addScaled 3 1 true 15
  , valid_ops.shiftR 3 7
  , valid_ops.shiftL 2 8
  , valid_ops.addScaled 2 0 false 8
  , valid_ops.shiftR 2 8
  , valid_ops.shiftL 2 8
  , valid_ops.addScaled 2 0 true 16
  , valid_ops.shiftR 2 8
  , valid_ops.shiftL 1 15
  , valid_ops.addScaled 1 5 false 15
  , valid_ops.shiftR 1 15
  , valid_ops.shiftL 2 5
  , valid_ops.addScaled 2 3 false 7
  , valid_ops.shiftR 2 5
  , valid_ops.phaseProduct 2
  , valid_ops.shiftL 2 5
  , valid_ops.addScaled 2 3 true 8
  , valid_ops.shiftR 2 5
  , valid_ops.phaseProduct 2
  , valid_ops.shiftL 2 5
  , valid_ops.addScaled 2 3 false 7
  , valid_ops.shiftR 2 5
  , valid_ops.shiftL 0 17
  , valid_ops.addScaled 0 4 false 17
  , valid_ops.shiftR 0 17
  , valid_ops.shiftL 2 8
  , valid_ops.addScaled 2 4 true 16
  , valid_ops.shiftR 2 8
  , valid_ops.shiftL 3 7
  , valid_ops.addScaled 3 5 true 15
  , valid_ops.shiftR 3 7
  , valid_ops.shiftL 3 12
  , valid_ops.addScaled 3 1 true 12
  , valid_ops.shiftR 3 12
  , valid_ops.shiftL 2 12
  , valid_ops.addScaled 2 0 true 12
  , valid_ops.shiftR 2 12
  , valid_ops.shiftR 2 4
  , valid_ops.shiftR 3 4
  ]

theorem t0Hpts : t0Pts.length = PTP.pointCount t0K := by decide

def tbl0 : PTP.PTPTable := ⟨t0K, t0Pts, t0Ops⟩

abbrev t1K : ℕ := 4

def t1Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.frac 4, Point.frac (-4), Point.frac 2, Point.frac (-2), Point.frac (-1), Point.int 1, Point.int (-2), Point.int 2]

def t1Ops : Prog t1K :=
  [ valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 0 false 6
  , valid_ops.shiftR 2 2
  , valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 3
  , valid_ops.addScaled 3 2 false 2
  , valid_ops.shiftL 1 4
  , valid_ops.addScaled 1 3 false 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 3 0 true 5
  , valid_ops.addScaled 1 2 true 3
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.shiftL 3 1
  , valid_ops.addScaled 3 1 false 2
  , valid_ops.shiftR 3 1
  , valid_ops.phaseProduct 3
  , valid_ops.shiftL 1 3
  , valid_ops.addScaled 1 2 false 2
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 0 true 6
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 0 false 6
  , valid_ops.shiftR 2 4
  , valid_ops.shiftR 1 2
  , valid_ops.shiftL 3 2
  , valid_ops.addScaled 3 2 true 4
  , valid_ops.shiftR 3 2
  , valid_ops.phaseProduct 3
  , valid_ops.shiftL 3 3
  , valid_ops.addScaled 3 1 true 3
  , valid_ops.shiftR 3 3
  , valid_ops.shiftL 1 3
  , valid_ops.addScaled 1 2 false 3
  , valid_ops.shiftR 1 1
  , valid_ops.shiftL 2 4
  , valid_ops.addScaled 2 0 true 6
  , valid_ops.shiftR 2 4
  , valid_ops.addScaled 1 3 false 4
  , valid_ops.shiftR 1 4
  , valid_ops.phaseProduct 1
  , valid_ops.shiftL 1 4
  , valid_ops.addScaled 1 2 false 5
  , valid_ops.addScaled 1 0 false 5
  , valid_ops.shiftR 1 4
  , valid_ops.phaseProduct 1
  , valid_ops.shiftL 1 4
  , valid_ops.addScaled 1 3 true 4
  , valid_ops.shiftL 1 1
  , valid_ops.addScaled 1 0 true 4
  , valid_ops.shiftL 3 4
  , valid_ops.shiftR 1 4
  , valid_ops.addScaled 3 1 false 1
  , valid_ops.shiftR 3 1
  , valid_ops.shiftL 0 2
  , valid_ops.addScaled 0 3 true 1
  , valid_ops.shiftR 0 1
  , valid_ops.phaseProduct 0
  , valid_ops.shiftL 0 1
  , valid_ops.addScaled 0 3 false 1
  , valid_ops.shiftL 3 1
  , valid_ops.addScaled 3 2 false 4
  , valid_ops.shiftR 3 1
  , valid_ops.phaseProduct 3
  , valid_ops.shiftL 3 1
  , valid_ops.addScaled 3 1 true 1
  , valid_ops.shiftR 3 4
  , valid_ops.shiftR 0 2
  , valid_ops.shiftL 1 4
  , valid_ops.addScaled 1 2 true 6
  , valid_ops.shiftL 1 1
  , valid_ops.addScaled 1 0 true 5
  , valid_ops.shiftR 1 6
  ]

theorem t1Hpts : t1Pts.length = PTP.pointCount t1K := by decide

def tbl1 : PTP.PTPTable := ⟨t1K, t1Pts, t1Ops⟩

def policy : PTP.PTPPolicy where
  bands := [⟨1024, tbl0⟩, ⟨128, tbl1⟩]

def slicedAdd : Bool := true

end PTPPolicySubmission
