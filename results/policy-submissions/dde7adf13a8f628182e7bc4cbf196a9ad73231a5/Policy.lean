import ForShor.ShorVerification.Framework.ToomCookTable
import ForShor.ShorVerification.Framework.Policy
import ForShor.ShorVerification.Submission.Decide
import ForShor.ShorVerification.Framework.PhaseLeaf

namespace TreePolicySubmission

open Shor Operations

abbrev band0K : ℕ := 8

def band0Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 2, Point.int (-2), Point.frac 2, Point.frac (-2), Point.int (-1), Point.int 1, Point.int (-3), Point.frac 3, Point.frac (-3), Point.frac 4, Point.frac (-4), Point.int 4, Point.int (-4)]

def band0Ops : Prog band0K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 7
  , valid_ops.addScaled 4 6 false 2
  , valid_ops.addScaled 2 4 false 2
  , valid_ops.addScaled 4 0 true 0
  , valid_ops.addScaled 6 4 false 2
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.addScaled 5 7 false 2
  , valid_ops.addScaled 3 5 false 2
  , valid_ops.shiftL 5 2
  , valid_ops.addScaled 5 7 false 0
  , valid_ops.addScaled 1 3 false 2
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 true 2
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.addScaled 2 6 true 2
  , valid_ops.addScaled 6 2 false 2
  , valid_ops.shiftL 3 4
  , valid_ops.addScaled 3 5 false 0
  , valid_ops.shiftL 1 2
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.addScaled 3 1 false 4
  , valid_ops.addScaled 3 6 false 1
  , valid_ops.phaseProduct 3
  , valid_ops.addScaled 3 6 true 2
  , valid_ops.phaseProduct 3
  , valid_ops.addScaled 3 6 false 1
  , valid_ops.addScaled 6 2 true 2
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.shiftR 2 2
  , valid_ops.addScaled 6 4 true 2
  , valid_ops.addScaled 4 6 true 1
  , valid_ops.shiftL 6 3
  , valid_ops.addScaled 6 4 false 0
  , valid_ops.addScaled 2 0 true 1
  , valid_ops.addScaled 4 2 false 0
  , valid_ops.addScaled 3 5 true 0
  , valid_ops.shiftR 3 4
  , valid_ops.addScaled 5 1 false 0
  , valid_ops.shiftR 5 2
  , valid_ops.addScaled 1 7 false 0
  , valid_ops.shiftR 1 2
  , valid_ops.addScaled 3 5 true 1
  , valid_ops.addScaled 1 7 false 1
  , valid_ops.shiftL 7 3
  , valid_ops.addScaled 7 1 true 0
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.addScaled 4 1 false 0
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 1 true 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 1 false 0
  , valid_ops.shiftL 6 3
  , valid_ops.addScaled 6 4 false 0
  , valid_ops.shiftL 0 6
  , valid_ops.addScaled 0 6 false 0
  , valid_ops.shiftL 6 3
  , valid_ops.addScaled 6 0 false 0
  , valid_ops.addScaled 1 7 true 3
  , valid_ops.shiftL 5 6
  , valid_ops.addScaled 5 1 true 0
  , valid_ops.shiftL 1 3
  , valid_ops.addScaled 1 5 true 0
  , valid_ops.addScaled 6 1 false 0
  , valid_ops.addScaled 6 1 false 1
  , valid_ops.phaseProduct 6
  , valid_ops.addScaled 6 1 true 1
  , valid_ops.addScaled 6 1 true 0
  , valid_ops.addScaled 6 0 true 3
  , valid_ops.addScaled 0 6 true 0
  , valid_ops.shiftR 0 9
  , valid_ops.addScaled 6 2 false 4
  , valid_ops.addScaled 2 0 false 4
  , valid_ops.addScaled 6 2 false 6
  , valid_ops.addScaled 5 3 false 3
  , valid_ops.addScaled 1 5 false 1
  , valid_ops.addScaled 1 5 false 3
  , valid_ops.addScaled 1 6 false 0
  , valid_ops.addScaled 1 6 false 1
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 1 6 true 1
  , valid_ops.addScaled 1 6 true 2
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 1 6 false 0
  , valid_ops.addScaled 1 6 false 1
  , valid_ops.addScaled 4 2 false 3
  , valid_ops.addScaled 6 4 true 3
  , valid_ops.addScaled 6 0 false 9
  , valid_ops.addScaled 6 4 true 0
  , valid_ops.shiftR 6 6
  , valid_ops.addScaled 2 6 false 1
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.addScaled 4 2 false 3
  , valid_ops.addScaled 6 0 false 0
  , valid_ops.addScaled 4 0 true 0
  , valid_ops.shiftL 4 4
  , valid_ops.addScaled 4 6 false 0
  , valid_ops.addScaled 1 5 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.addScaled 5 1 true 0
  , valid_ops.addScaled 5 7 true 3
  , valid_ops.addScaled 7 5 true 0
  , valid_ops.shiftR 7 3
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.addScaled 3 1 true 1
  , valid_ops.addScaled 5 7 true 1
  , valid_ops.shiftL 3 4
  , valid_ops.addScaled 3 1 false 0
  , valid_ops.addScaled 5 7 false 4
  , valid_ops.addScaled 3 1 false 8
  , valid_ops.addScaled 7 5 false 4
  , valid_ops.addScaled 7 3 false 4
  , valid_ops.addScaled 7 4 false 2
  , valid_ops.phaseProduct 7
  , valid_ops.addScaled 7 4 true 3
  , valid_ops.phaseProduct 7
  , valid_ops.addScaled 7 4 false 2
  , valid_ops.addScaled 2 6 true 1
  , valid_ops.addScaled 4 2 true 8
  , valid_ops.addScaled 2 0 true 4
  , valid_ops.addScaled 4 2 false 0
  , valid_ops.addScaled 0 4 false 4
  , valid_ops.addScaled 7 3 true 4
  , valid_ops.addScaled 3 7 false 4
  , valid_ops.addScaled 0 3 false 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 3 true 3
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 3 false 2
  , valid_ops.addScaled 0 4 true 4
  , valid_ops.addScaled 2 6 false 0
  , valid_ops.addScaled 4 6 true 8
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.shiftR 4 4
  , valid_ops.addScaled 7 5 true 4
  , valid_ops.addScaled 3 1 true 0
  , valid_ops.shiftR 3 4
  , valid_ops.addScaled 5 1 false 0
  , valid_ops.addScaled 3 5 true 4
  , valid_ops.addScaled 5 7 true 4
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
  [Point.int 0, Point.frac 0, Point.frac 2, Point.frac (-2), Point.frac 3, Point.int (-1), Point.int 1, Point.int 2, Point.int (-2)]

def band1Ops : Prog band1K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 4
  , valid_ops.shiftL 0 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.addScaled 4 2 false 2
  , valid_ops.addScaled 4 0 false 3
  , valid_ops.shiftL 2 1
  , valid_ops.addScaled 2 1 false 0
  , valid_ops.addScaled 4 3 false 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 2 3 false 1
  , valid_ops.addScaled 3 1 false 2
  , valid_ops.addScaled 4 3 true 2
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 2 false 1
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.shiftR 2 1
  , valid_ops.addScaled 4 2 false 0
  , valid_ops.addScaled 4 0 false 5
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 0 true 2
  , valid_ops.addScaled 4 0 true 5
  , valid_ops.addScaled 4 2 true 3
  , valid_ops.addScaled 4 3 false 2
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 3 1 true 2
  , valid_ops.addScaled 4 1 false 1
  , valid_ops.addScaled 4 3 false 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 0 true 1
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.shiftR 0 1
  , valid_ops.addScaled 0 4 false 4
  , valid_ops.addScaled 1 3 false 2
  , valid_ops.addScaled 2 3 false 2
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 true 2
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.addScaled 1 3 true 2
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.shiftR 2 2
  , valid_ops.addScaled 0 4 true 4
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

abbrev band3K : ℕ := 3

def band3Pts : List Point :=
  [Point.int 0, Point.int (-2), Point.int (-1), Point.int 1, Point.frac 0]

def band3Ops : Prog band3K :=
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

abbrev band4K : ℕ := 2

def band4Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 1]

def band4Ops : Prog band4K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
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

abbrev band5K : ℕ := 5

def band5Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 2, Point.frac 2, Point.frac (-2), Point.frac 3, Point.frac (-3), Point.int (-1), Point.int 1]

def band5Ops : Prog band5K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 3 4 false 1
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.addScaled 2 3 false 3
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.addScaled 2 3 true 3
  , valid_ops.addScaled 4 1 true 1
  , valid_ops.addScaled 3 4 true 1
  , valid_ops.addScaled 2 3 false 1
  , valid_ops.addScaled 4 2 false 0
  , valid_ops.addScaled 4 0 false 4
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 3 true 2
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 3 1 false 0
  , valid_ops.addScaled 3 1 false 2
  , valid_ops.addScaled 4 0 false 0
  , valid_ops.addScaled 2 3 false 1
  , valid_ops.shiftR 2 2
  , valid_ops.addScaled 4 2 false 0
  , valid_ops.addScaled 4 0 false 6
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 4 false 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 3 true 2
  , valid_ops.addScaled 2 3 true 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 4 true 0
  , valid_ops.addScaled 2 1 false 3
  , valid_ops.addScaled 2 3 false 1
  , valid_ops.shiftR 2 2
  , valid_ops.addScaled 4 0 true 6
  , valid_ops.addScaled 4 2 true 2
  , valid_ops.addScaled 4 0 true 4
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 3 1 true 3
  , valid_ops.addScaled 4 3 false 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 0 true 0
  , valid_ops.addScaled 4 3 true 0
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.addScaled 3 1 true 0
  ]

theorem band5Hpts : band5Pts.length = q band5K := rfl

def band5 : ShorLoweringSetup where
  k := band5K
  hk := by decide
  pts := band5Pts
  hpts := band5Hpts
  good := goodToomCookPoints_of_distinct band5Hpts (by decide +kernel)
  ops := band5Ops
  consumes := by decide +kernel
  returns := by decide +kernel

def bands : ShorPolicySubmission where
  bands := [(4096, band0), (4086, band1), (4076, band2), (4066, band3), (4056, band4), (4046, band5)]
  sorted := by decide
  widthRule := .exact
  negation := .oneQubit

def sub0 : ShorLoweringTree := .node 2 5 (fun _ => .leaf)
def sub1 : ShorLoweringTree := .node 3 5 (fun _ => .leaf)
def sub2 : ShorLoweringTree := .node 4 3 (fun _ => .leaf)
def sub3 : ShorLoweringTree := .node 2 5 (fun i => match i.1 with | 1 => sub2 | _ => .leaf)
def sub4 : ShorLoweringTree := .node 1 9 (fun i => match i.1 with | 2 => sub1 | 3 => sub1 | 4 => sub3 | 5 => sub1 | 7 => sub3 | 8 => sub3 | _ => sub0)
def sub5 : ShorLoweringTree := .node 1 9 (fun i => match i.1 with | 0 => sub0 | 1 => sub0 | 4 => sub3 | 6 => sub0 | _ => sub1)
def sub6 : ShorLoweringTree := .node 2 5 (fun i => match i.1 with | 3 => sub2 | _ => .leaf)
def sub7 : ShorLoweringTree := .node 1 9 (fun i => match i.1 with | 0 => sub1 | 1 => sub0 | 4 => sub6 | 5 => sub0 | 6 => sub1 | _ => sub3)
def sub8 : ShorLoweringTree := .node 3 5 (fun i => match i.1 with | 1 => sub2 | 3 => sub2 | _ => .leaf)
def sub9 : ShorLoweringTree := .node 1 9 (fun i => match i.1 with | 2 => sub3 | 3 => sub3 | 4 => sub8 | 7 => sub3 | 8 => sub3 | _ => sub0)
def sub10 : ShorLoweringTree := .node 2 5 (fun i => match i.1 with | 1 => sub2 | 3 => sub2 | _ => .leaf)
def sub11 : ShorLoweringTree := .node 1 9 (fun i => match i.1 with | 1 => sub0 | 2 => sub8 | 3 => sub3 | 4 => sub10 | 7 => sub10 | 8 => sub10 | _ => sub1)
def sub12 : ShorLoweringTree := .node 2 5 (fun i => match i.1 with | 2 => sub2 | 3 => sub2 | _ => .leaf)
def sub13 : ShorLoweringTree := .node 5 9 (fun i => match i.1 with | 0 => sub1 | 1 => sub1 | 2 => sub12 | 3 => sub8 | 4 => sub3 | _ => sub0)
def sub14 : ShorLoweringTree := .node 2 5 (fun i => match i.1 with | 0 => .leaf | 4 => .leaf | _ => sub2)
def sub15 : ShorLoweringTree := .node 1 9 (fun i => match i.1 with | 2 => sub8 | 3 => sub8 | 4 => sub14 | 5 => sub1 | 6 => sub3 | 7 => sub10 | 8 => sub10 | _ => sub0)
def sub16 : ShorLoweringTree := .node 1 9 (fun i => match i.1 with | 0 => sub0 | 1 => sub0 | 4 => sub14 | 5 => sub1 | 6 => sub3 | _ => sub8)
def sub17 : ShorLoweringTree := .node 0 15 (fun i => match i.1 with | 0 => sub4 | 1 => sub5 | 6 => sub9 | 7 => sub9 | 8 => sub11 | 9 => sub13 | 10 => sub13 | 11 => sub15 | 12 => sub15 | 13 => sub16 | 14 => sub16 | _ => sub7)

def tree : ShorLoweringTree := sub17

def policy : ShorTreeSubmission where
  bands := bands
  tree := tree
  wellFormed := by decide +kernel

def submittedPhaseLeaf : Shor.PhaseLeaf := .rotations .mixedFallback

end TreePolicySubmission
