import ForShor.ShorVerification.Framework.ToomCookTable
import ForShor.ShorVerification.Framework.Policy
import ForShor.ShorVerification.Submission.Decide
import ForShor.ShorVerification.Framework.PhaseLeaf
import ForShor.ShorVerification.Framework.FullRunDesign
import ForShor.ShorVerification.Framework.ComparatorChoice

namespace TreePolicySubmission

open Shor Operations

abbrev band0K : ℕ := 7

def band0Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int (-2), Point.int 2, Point.frac (-2), Point.frac 2, Point.int (-1), Point.int 1, Point.int (-3), Point.int 3, Point.frac (-3), Point.frac (-4), Point.frac 4]

def band0Ops : Prog band0K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 6
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.shiftL 4 4
  , valid_ops.addScaled 4 2 false 0
  , valid_ops.addScaled 4 6 false 6
  , valid_ops.addScaled 3 5 false 2
  , valid_ops.addScaled 5 1 true 0
  , valid_ops.addScaled 1 3 false 2
  , valid_ops.addScaled 4 1 true 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 1 false 2
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 1 true 1
  , valid_ops.addScaled 2 0 false 4
  , valid_ops.addScaled 2 6 true 2
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.shiftR 4 2
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 4 false 0
  , valid_ops.addScaled 1 5 false 0
  , valid_ops.addScaled 1 5 true 4
  , valid_ops.addScaled 2 1 true 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 2
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 true 1
  , valid_ops.addScaled 2 4 true 0
  , valid_ops.shiftR 2 2
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.shiftR 2 2
  , valid_ops.addScaled 4 6 true 0
  , valid_ops.shiftR 4 2
  , valid_ops.addScaled 4 6 true 1
  , valid_ops.shiftL 6 3
  , valid_ops.addScaled 6 4 false 0
  , valid_ops.addScaled 2 0 true 1
  , valid_ops.addScaled 4 2 false 0
  , valid_ops.addScaled 1 5 false 4
  , valid_ops.addScaled 1 3 true 2
  , valid_ops.addScaled 3 1 true 1
  , valid_ops.shiftL 1 3
  , valid_ops.addScaled 1 3 false 0
  , valid_ops.addScaled 3 5 true 0
  , valid_ops.addScaled 4 3 true 0
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 3 false 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 3 true 0
  , valid_ops.shiftL 6 3
  , valid_ops.addScaled 6 4 false 0
  , valid_ops.shiftL 0 6
  , valid_ops.addScaled 0 6 false 0
  , valid_ops.shiftL 6 3
  , valid_ops.addScaled 6 0 false 0
  , valid_ops.shiftL 1 3
  , valid_ops.addScaled 1 3 false 0
  , valid_ops.addScaled 6 1 true 0
  , valid_ops.addScaled 6 1 true 1
  , valid_ops.phaseProduct 6
  , valid_ops.addScaled 6 1 false 1
  , valid_ops.addScaled 6 1 false 2
  , valid_ops.phaseProduct 6
  , valid_ops.addScaled 0 2 false 3
  , valid_ops.shiftL 0 3
  , valid_ops.addScaled 0 6 true 0
  , valid_ops.addScaled 6 0 false 0
  , valid_ops.shiftR 6 2
  , valid_ops.addScaled 0 6 false 0
  , valid_ops.shiftR 6 1
  , valid_ops.addScaled 0 5 false 8
  , valid_ops.addScaled 0 5 true 4
  , valid_ops.addScaled 1 5 true 6
  , valid_ops.addScaled 1 5 true 4
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.addScaled 0 6 true 0
  , valid_ops.shiftR 0 3
  , valid_ops.addScaled 0 2 true 3
  , valid_ops.addScaled 0 2 true 0
  , valid_ops.shiftR 0 6
  , valid_ops.addScaled 6 4 true 3
  , valid_ops.addScaled 6 4 true 0
  , valid_ops.shiftR 6 6
  , valid_ops.addScaled 4 6 true 0
  , valid_ops.addScaled 6 0 true 0
  , valid_ops.addScaled 2 6 false 0
  , valid_ops.addScaled 2 0 true 1
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.addScaled 3 5 true 0
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.addScaled 3 1 true 1
  , valid_ops.addScaled 3 1 false 4
  , valid_ops.addScaled 5 3 false 4
  , valid_ops.addScaled 5 1 false 0
  , valid_ops.addScaled 2 0 false 4
  , valid_ops.addScaled 4 2 false 4
  , valid_ops.addScaled 6 4 false 4
  , valid_ops.addScaled 6 5 true 2
  , valid_ops.phaseProduct 6
  , valid_ops.addScaled 6 5 false 3
  , valid_ops.phaseProduct 6
  , valid_ops.addScaled 6 5 true 2
  , valid_ops.addScaled 6 4 true 4
  , valid_ops.addScaled 4 2 true 4
  , valid_ops.addScaled 2 0 true 4
  , valid_ops.addScaled 5 3 true 4
  , valid_ops.addScaled 3 1 true 4
  ]

theorem band0Hpts : band0Pts.length = q band0K := rfl

def band0 : ShorLoweringSetup where
  k := band0K
  hk := by decide
  pts := band0Pts
  hpts := band0Hpts
  good := goodToomCookPoints_of_distinct band0Hpts (by decide +kernel)
  ops := band0Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band1K : ℕ := 5

def band1Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int (-2), Point.int 2, Point.int 1, Point.int (-1), Point.frac 3, Point.frac (-2), Point.frac 2]

def band1Ops : Prog band1K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 4
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.addScaled 1 3 false 2
  , valid_ops.addScaled 2 1 true 1
  , valid_ops.addScaled 2 4 false 4
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 2
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.shiftR 2 1
  , valid_ops.addScaled 1 3 true 2
  , valid_ops.shiftL 0 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.addScaled 2 4 true 3
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.shiftR 2 1
  , valid_ops.addScaled 2 3 true 0
  , valid_ops.addScaled 4 2 false 0
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 3 true 1
  , valid_ops.addScaled 4 1 true 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 3 true 2
  , valid_ops.addScaled 4 0 false 2
  , valid_ops.addScaled 4 1 true 4
  , valid_ops.addScaled 4 0 false 5
  , valid_ops.addScaled 4 2 false 3
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.shiftL 2 1
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.addScaled 4 2 true 1
  , valid_ops.addScaled 4 0 true 5
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 2 3 true 0
  , valid_ops.addScaled 4 1 false 4
  , valid_ops.addScaled 2 1 true 0
  , valid_ops.addScaled 4 3 false 2
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 0 true 3
  , valid_ops.addScaled 4 2 true 1
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.shiftR 0 1
  , valid_ops.addScaled 2 3 true 0
  , valid_ops.shiftR 2 1
  ]

theorem band1Hpts : band1Pts.length = q band1K := rfl

def band1 : ShorLoweringSetup where
  k := band1K
  hk := by decide
  pts := band1Pts
  hpts := band1Hpts
  good := goodToomCookPoints_of_distinct band1Hpts (by decide +kernel)
  ops := band1Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band2K : ℕ := 3

def band2Pts : List Point :=
  [Point.frac 0, Point.frac (-2), Point.int (-1), Point.int 1, Point.int 0]

def band2Ops : Prog band2K :=
  [ valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 true 1
  , valid_ops.addScaled 2 0 false 2
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 0
  , valid_ops.addScaled 2 0 true 2
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 true 0
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.phaseProduct 0
  ]

theorem band2Hpts : band2Pts.length = q band2K := rfl

def band2 : ShorLoweringSetup where
  k := band2K
  hk := by decide
  pts := band2Pts
  hpts := band2Hpts
  good := goodToomCookPoints_of_distinct band2Hpts (by decide +kernel)
  ops := band2Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band3K : ℕ := 2

def band3Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 1]

def band3Ops : Prog band3K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
  ]

theorem band3Hpts : band3Pts.length = q band3K := rfl

def band3 : ShorLoweringSetup where
  k := band3K
  hk := by decide
  pts := band3Pts
  hpts := band3Hpts
  good := goodToomCookPoints_of_distinct band3Hpts (by decide +kernel)
  ops := band3Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band4K : ℕ := 3

def band4Pts : List Point :=
  [Point.int 0, Point.int (-2), Point.int (-1), Point.int 1, Point.frac 0]

def band4Ops : Prog band4K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 1
  , valid_ops.addScaled 0 2 false 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.addScaled 0 2 true 2
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.addScaled 0 2 true 0
  , valid_ops.phaseProduct 2
  ]

theorem band4Hpts : band4Pts.length = q band4K := rfl

def band4 : ShorLoweringSetup where
  k := band4K
  hk := by decide
  pts := band4Pts
  hpts := band4Hpts
  good := goodToomCookPoints_of_distinct band4Hpts (by decide +kernel)
  ops := band4Ops
  consumes := by decide +kernel
  returns := by decide +kernel

def bands : ShorPolicySubmission where
  bands := [(4096, band0), (4086, band1), (4076, band2), (4066, band3), (4056, band4)]
  sorted := by decide
  widthRule := .exact

def sub0 : ShorLoweringTree := .node 3 3 (fun _ => .leaf)

def sub1 : ShorLoweringTree := .node 2 5 ![.leaf, sub0, .leaf, .leaf, .leaf]

def sub2 : ShorLoweringTree := .node 2 5 ![.leaf, .leaf, .leaf, sub0, .leaf]

def sub3 : ShorLoweringTree := .node 4 5 ![sub0, sub0, .leaf, sub0, .leaf]

def sub4 : ShorLoweringTree := .node 2 5 ![.leaf, .leaf, sub0, sub0, .leaf]

def sub5 : ShorLoweringTree := .node 2 5 ![.leaf, sub0, sub0, .leaf, .leaf]

def sub6 : ShorLoweringTree := .node 2 5 ![sub0, sub0, .leaf, .leaf, .leaf]

def sub7 : ShorLoweringTree := .node 1 9 ![sub1, sub2, sub3, sub3, sub4, sub4, sub3, sub5, sub6]

def sub8 : ShorLoweringTree := .node 4 5 ![.leaf, sub0, .leaf, sub0, .leaf]

def sub9 : ShorLoweringTree := .node 4 5 ![.leaf, .leaf, sub0, .leaf, .leaf]

def sub10 : ShorLoweringTree := .node 2 5 ![sub0, sub0, .leaf, sub0, sub0]

def sub11 : ShorLoweringTree := .node 1 9 ![sub8, sub8, sub6, sub6, sub9, sub4, sub10, sub6, sub6]

def sub12 : ShorLoweringTree := .node 2 5 ![.leaf, sub0, sub0, sub0, sub0]

def sub13 : ShorLoweringTree := .node 1 9 ![sub2, sub9, sub12, sub12, sub5, sub5, sub12, sub3, sub10]

def sub14 : ShorLoweringTree := .node 1 9 ![sub2, sub8, sub3, sub3, sub5, sub9, sub12, sub3, sub3]

def sub15 : ShorLoweringTree := .node 1 9 ![sub2, sub2, sub3, sub3, sub5, sub9, sub12, sub3, sub3]

def sub16 : ShorLoweringTree := .node 1 9 ![sub8, sub2, sub3, sub3, sub9, sub4, sub10, sub6, sub6]

def sub17 : ShorLoweringTree := .node 4 5 ![.leaf, sub0, sub0, sub0, sub0]

def sub18 : ShorLoweringTree := .node 1 9 ![sub4, sub4, sub10, sub10, sub6, sub5, sub17, sub10, sub10]

def sub19 : ShorLoweringTree := .node 0 13 ![sub7, sub11, sub13, sub13, sub14, sub15, sub16, sub16, sub18, sub18, sub13, sub18, sub18]

def tree : ShorLoweringTree := sub19

def policy : ShorTreeSubmission where
  bands := bands
  tree := tree
  wellFormed := by decide +kernel

def submittedPhaseLeaf : Shor.PhaseLeaf := .rotations .mixedFallback

def phaseProductEntry : String := "36c68fed1c64eb68e54c3e8386b1c1ccd9128a4c"

def submittedDesign : Shor.SubmissionDesign := { readout := .semiclassical }
def submittedComparator : Shor.ComparatorChoice := .hrsPPHybrid
def submittedHybridStep3 : Shor.HybridStep3 := .flagCarry
def submittedHybridApproxCT : Shor.HybridApproxCT := { wide := some 33, carry := some 33, accum := some 33, low := some 33 }
def submittedFullRunDesign : Shor.FullRunDesign :=
  { data := some ⟨.catalytic, .approximate ⟨188050233047022327466493808, 30, by decide, by decide, by decide⟩⟩,
    work := some ⟨.catalytic, .approximate ⟨215944194942499009191240027, 30, by decide, by decide, by decide⟩⟩,
    synthesis := some .mixedFallback }

end TreePolicySubmission
