import ForShor.ShorVerification.Framework.ToomCookTable
import ForShor.ShorVerification.Framework.Policy
import ForShor.ShorVerification.Submission.Decide
import ForShor.ShorVerification.Framework.FullRunDesign
import ForShor.ShorVerification.Framework.ComparatorChoice

namespace PolicySubmission

open Shor Operations

abbrev band0K : ℕ := 7
def band0Pts : List Point := [Point.int 0, Point.frac 0, Point.int 2, Point.int (-2), Point.frac 2, Point.frac (-2), Point.int 1, Point.int (-1), Point.int 3, Point.int (-3), Point.frac 3, Point.frac 4, Point.frac (-4)]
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
  , valid_ops.addScaled 4 1 false 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 1 true 2
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 1 false 1
  , valid_ops.addScaled 2 0 false 4
  , valid_ops.addScaled 2 6 true 2
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.shiftR 4 2
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 4 false 0
  , valid_ops.addScaled 1 5 false 0
  , valid_ops.addScaled 1 5 true 4
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 true 2
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 1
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
  , valid_ops.addScaled 4 3 false 0
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 3 true 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 3 false 0
  , valid_ops.shiftL 6 3
  , valid_ops.addScaled 6 4 false 0
  , valid_ops.shiftL 0 6
  , valid_ops.addScaled 0 6 false 0
  , valid_ops.shiftL 6 3
  , valid_ops.addScaled 6 0 false 0
  , valid_ops.shiftL 1 3
  , valid_ops.addScaled 1 3 false 0
  , valid_ops.addScaled 6 1 false 0
  , valid_ops.addScaled 6 1 false 1
  , valid_ops.phaseProduct 6
  , valid_ops.addScaled 6 1 true 1
  , valid_ops.addScaled 6 1 true 2
  , valid_ops.phaseProduct 6
  , valid_ops.addScaled 6 1 false 0
  , valid_ops.addScaled 6 1 false 1
  , valid_ops.addScaled 6 0 true 3
  , valid_ops.addScaled 0 6 true 0
  , valid_ops.shiftR 0 9
  , valid_ops.addScaled 6 2 false 4
  , valid_ops.addScaled 2 0 false 4
  , valid_ops.addScaled 6 2 false 6
  , valid_ops.addScaled 1 5 true 6
  , valid_ops.addScaled 1 5 true 4
  , valid_ops.addScaled 6 1 false 0
  , valid_ops.addScaled 6 1 false 1
  , valid_ops.phaseProduct 6
  , valid_ops.addScaled 6 1 true 0
  , valid_ops.addScaled 6 1 true 1
  , valid_ops.addScaled 4 2 false 3
  , valid_ops.addScaled 6 4 true 0
  , valid_ops.shiftR 6 3
  , valid_ops.addScaled 6 0 false 6
  , valid_ops.addScaled 6 4 true 0
  , valid_ops.shiftR 6 3
  , valid_ops.addScaled 2 6 false 1
  , valid_ops.addScaled 4 2 false 3
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.addScaled 6 0 false 0
  , valid_ops.addScaled 4 0 true 0
  , valid_ops.shiftL 4 4
  , valid_ops.addScaled 4 6 false 0
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.addScaled 3 5 true 0
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.addScaled 3 1 true 1
  , valid_ops.addScaled 3 1 false 4
  , valid_ops.addScaled 5 3 false 4
  , valid_ops.addScaled 5 1 false 0
  , valid_ops.addScaled 4 5 false 2
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 5 true 3
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 5 false 2
  , valid_ops.addScaled 2 6 true 0
  , valid_ops.addScaled 4 6 true 0
  , valid_ops.shiftR 4 4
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

abbrev band1K : ℕ := 6
def band1Pts : List Point := [Point.int 0, Point.frac 0, Point.int 2, Point.int (-2), Point.int 1, Point.int (-1), Point.frac 3, Point.frac 2, Point.frac (-2), Point.frac 4, Point.frac (-4)]
def band1Ops : Prog band1K :=
  [ valid_ops.shiftL 0 12
  , valid_ops.shiftR 0 12
  , valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 5
  , valid_ops.shiftL 4 4
  , valid_ops.addScaled 4 0 false 0
  , valid_ops.addScaled 4 2 false 2
  , valid_ops.shiftL 5 2
  , valid_ops.addScaled 5 3 false 0
  , valid_ops.shiftL 5 2
  , valid_ops.addScaled 5 1 false 0
  , valid_ops.addScaled 4 5 false 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 5 true 2
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 5 false 1
  , valid_ops.addScaled 4 2 false 2
  , valid_ops.addScaled 2 0 false 1
  , valid_ops.addScaled 4 2 false 3
  , valid_ops.addScaled 2 0 false 3
  , valid_ops.addScaled 4 0 true 0
  , valid_ops.shiftR 4 4
  , valid_ops.addScaled 5 3 false 2
  , valid_ops.addScaled 3 1 false 1
  , valid_ops.addScaled 5 3 false 3
  , valid_ops.addScaled 3 1 false 3
  , valid_ops.addScaled 5 1 true 0
  , valid_ops.shiftR 5 4
  , valid_ops.addScaled 4 5 false 0
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 5 true 1
  , valid_ops.phaseProduct 4
  , valid_ops.addScaled 4 5 false 0
  , valid_ops.addScaled 4 2 false 3
  , valid_ops.addScaled 5 3 false 3
  , valid_ops.addScaled 5 4 false 0
  , valid_ops.addScaled 5 4 false 1
  , valid_ops.phaseProduct 5
  , valid_ops.addScaled 5 4 true 0
  , valid_ops.addScaled 5 4 true 1
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.addScaled 2 0 false 2
  , valid_ops.addScaled 4 0 false 0
  , valid_ops.addScaled 4 2 true 2
  , valid_ops.addScaled 5 1 false 0
  , valid_ops.addScaled 5 3 true 0
  , valid_ops.addScaled 3 1 false 2
  , valid_ops.addScaled 5 3 true 2
  , valid_ops.addScaled 5 4 false 1
  , valid_ops.phaseProduct 5
  , valid_ops.addScaled 5 4 true 2
  , valid_ops.phaseProduct 5
  , valid_ops.addScaled 5 4 false 1
  , valid_ops.addScaled 4 2 false 3
  , valid_ops.addScaled 2 0 false 1
  , valid_ops.addScaled 4 2 false 2
  , valid_ops.addScaled 4 0 false 6
  , valid_ops.addScaled 5 3 false 3
  , valid_ops.addScaled 3 1 false 1
  , valid_ops.addScaled 5 1 false 6
  , valid_ops.addScaled 5 3 false 2
  , valid_ops.addScaled 5 4 false 2
  , valid_ops.phaseProduct 5
  , valid_ops.addScaled 5 4 true 3
  , valid_ops.phaseProduct 5
  , valid_ops.addScaled 5 4 false 2
  , valid_ops.addScaled 4 2 true 4
  , valid_ops.addScaled 2 0 true 4
  , valid_ops.addScaled 5 3 true 4
  , valid_ops.addScaled 3 1 true 4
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

abbrev band2K : ℕ := 5
def band2Pts : List Point := [Point.int 0, Point.frac 0, Point.int (-2), Point.int 2, Point.int 1, Point.int (-1), Point.frac 3, Point.frac (-2), Point.frac 2]
def band2Ops : Prog band2K :=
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

abbrev band3K : ℕ := 6
def band3Pts : List Point := [Point.int 0, Point.frac 0, Point.int 2, Point.int (-2), Point.frac 2, Point.frac (-2), Point.int 1, Point.int (-1), Point.int 3, Point.frac 3, Point.frac (-3)]
def band3Ops : Prog band3K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 5
  , valid_ops.addScaled 2 4 false 2
  , valid_ops.addScaled 4 0 true 0
  , valid_ops.addScaled 0 2 false 2
  , valid_ops.addScaled 3 5 false 2
  , valid_ops.addScaled 5 1 true 0
  , valid_ops.addScaled 1 3 false 2
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.addScaled 0 4 true 4
  , valid_ops.addScaled 0 4 false 0
  , valid_ops.addScaled 1 5 true 4
  , valid_ops.addScaled 1 5 false 0
  , valid_ops.addScaled 1 0 false 1
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 1 0 true 2
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 1 0 false 1
  , valid_ops.addScaled 0 4 false 4
  , valid_ops.addScaled 0 2 true 2
  , valid_ops.addScaled 2 0 true 1
  , valid_ops.shiftL 0 3
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.addScaled 2 4 true 0
  , valid_ops.addScaled 1 5 false 4
  , valid_ops.addScaled 1 3 true 2
  , valid_ops.addScaled 3 1 true 1
  , valid_ops.shiftL 1 3
  , valid_ops.addScaled 1 3 false 0
  , valid_ops.addScaled 3 5 true 0
  , valid_ops.addScaled 2 3 false 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 3 true 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 3 false 0
  , valid_ops.shiftL 0 3
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.shiftL 1 3
  , valid_ops.addScaled 1 3 false 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 5 false 4
  , valid_ops.addScaled 0 4 true 4
  , valid_ops.addScaled 0 4 true 6
  , valid_ops.shiftL 1 2
  , valid_ops.addScaled 1 0 true 0
  , valid_ops.addScaled 0 1 true 2
  , valid_ops.addScaled 1 5 true 6
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.shiftR 0 2
  , valid_ops.addScaled 1 0 true 1
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 1 0 false 1
  , valid_ops.addScaled 1 0 false 0
  , valid_ops.addScaled 0 2 true 0
  , valid_ops.shiftR 0 3
  , valid_ops.addScaled 2 4 true 0
  , valid_ops.addScaled 0 2 true 0
  , valid_ops.shiftR 0 3
  , valid_ops.addScaled 2 0 true 1
  , valid_ops.addScaled 4 0 false 0
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.addScaled 3 5 true 0
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.shiftR 1 3
  , valid_ops.addScaled 3 1 true 1
  , valid_ops.addScaled 5 1 false 0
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

abbrev band4K : ℕ := 6
def band4Pts : List Point := [Point.int 0, Point.frac 0, Point.frac 2, Point.frac (-2), Point.int (-1), Point.int 1, Point.int 3, Point.int 2, Point.int (-2), Point.int 4, Point.int (-4)]
def band4Ops : Prog band4K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 5
  , valid_ops.shiftL 1 4
  , valid_ops.addScaled 1 5 false 0
  , valid_ops.addScaled 1 3 false 2
  , valid_ops.shiftL 0 2
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.shiftL 0 2
  , valid_ops.addScaled 0 4 false 0
  , valid_ops.addScaled 1 0 false 1
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 1 0 true 2
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 1 0 false 1
  , valid_ops.addScaled 1 3 false 2
  , valid_ops.addScaled 3 5 false 1
  , valid_ops.addScaled 1 3 false 3
  , valid_ops.addScaled 3 5 false 3
  , valid_ops.addScaled 1 5 true 0
  , valid_ops.shiftR 1 4
  , valid_ops.addScaled 0 2 false 2
  , valid_ops.addScaled 2 4 false 1
  , valid_ops.addScaled 0 2 false 3
  , valid_ops.addScaled 2 4 false 3
  , valid_ops.addScaled 0 4 true 0
  , valid_ops.shiftR 0 4
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 1 3 false 3
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.addScaled 0 2 false 3
  , valid_ops.addScaled 0 3 false 3
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 1
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.addScaled 3 5 false 2
  , valid_ops.addScaled 1 5 false 0
  , valid_ops.addScaled 1 3 true 2
  , valid_ops.addScaled 0 4 false 0
  , valid_ops.addScaled 0 2 true 0
  , valid_ops.addScaled 2 4 false 2
  , valid_ops.addScaled 0 2 true 2
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.addScaled 1 3 false 3
  , valid_ops.addScaled 3 5 false 1
  , valid_ops.addScaled 1 3 false 2
  , valid_ops.addScaled 1 5 false 6
  , valid_ops.addScaled 0 2 false 3
  , valid_ops.addScaled 2 4 false 1
  , valid_ops.addScaled 0 4 false 6
  , valid_ops.addScaled 0 2 false 2
  , valid_ops.addScaled 0 1 false 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 3
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 2
  , valid_ops.addScaled 1 3 true 4
  , valid_ops.addScaled 3 5 true 4
  , valid_ops.addScaled 0 2 true 4
  , valid_ops.addScaled 2 4 true 4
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

abbrev band5K : ℕ := 4
def band5Pts : List Point := [Point.frac 0, Point.int 0, Point.int 2, Point.int (-2), Point.int (-1), Point.int 1, Point.frac 2]
def band5Ops : Prog band5K :=
  [ valid_ops.phaseProduct 3
  , valid_ops.phaseProduct 0
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.addScaled 2 3 false 3
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 true 2
  , valid_ops.addScaled 2 3 true 4
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.addScaled 2 0 false 2
  , valid_ops.addScaled 2 1 true 1
  , valid_ops.addScaled 2 3 false 2
  , valid_ops.shiftR 2 2
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.addScaled 2 3 false 1
  , valid_ops.phaseProduct 2
  , valid_ops.shiftL 2 1
  , valid_ops.addScaled 2 0 true 1
  , valid_ops.addScaled 2 0 false 3
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.addScaled 2 3 true 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 0 true 3
  , valid_ops.addScaled 2 1 true 2
  , valid_ops.addScaled 2 3 true 0
  , valid_ops.shiftR 2 1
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

abbrev band6K : ℕ := 4
def band6Pts : List Point := [Point.int 0, Point.frac 0, Point.frac 2, Point.frac (-2), Point.frac (-3), Point.int 1, Point.int (-1)]
def band6Ops : Prog band6K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 3
  , valid_ops.addScaled 2 0 false 2
  , valid_ops.addScaled 3 2 false 1
  , valid_ops.addScaled 3 1 false 2
  , valid_ops.phaseProduct 3
  , valid_ops.addScaled 3 2 true 2
  , valid_ops.phaseProduct 3
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.addScaled 3 2 true 0
  , valid_ops.addScaled 3 1 false 2
  , valid_ops.addScaled 3 0 true 4
  , valid_ops.addScaled 3 1 false 0
  , valid_ops.phaseProduct 3
  , valid_ops.addScaled 3 2 false 2
  , valid_ops.addScaled 2 0 true 1
  , valid_ops.addScaled 3 0 false 4
  , valid_ops.addScaled 3 1 true 3
  , valid_ops.phaseProduct 3
  , valid_ops.addScaled 3 2 true 0
  , valid_ops.addScaled 2 3 true 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 3 false 0
  , valid_ops.addScaled 3 1 true 0
  , valid_ops.addScaled 2 0 true 0
  ]
theorem band6Hpts : band6Pts.length = q band6K := rfl
def band6 : ShorLoweringSetup where
  k := band6K
  hk := by decide
  pts := band6Pts
  hpts := band6Hpts
  good := goodToomCookPoints_of_distinct band6Hpts (by decide +kernel)
  ops := band6Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band7K : ℕ := 4
def band7Pts : List Point := [Point.frac 0, Point.int 0, Point.int 2, Point.int (-2), Point.int (-1), Point.int 1, Point.frac 2]
def band7Ops : Prog band7K :=
  [ valid_ops.phaseProduct 3
  , valid_ops.phaseProduct 0
  , valid_ops.shiftL 2 2
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.addScaled 2 3 false 3
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 true 2
  , valid_ops.addScaled 2 3 true 4
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 0 true 0
  , valid_ops.addScaled 2 0 false 2
  , valid_ops.addScaled 2 1 true 1
  , valid_ops.addScaled 2 3 false 2
  , valid_ops.shiftR 2 2
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.addScaled 2 3 false 1
  , valid_ops.phaseProduct 2
  , valid_ops.shiftL 2 1
  , valid_ops.addScaled 2 0 true 1
  , valid_ops.addScaled 2 0 false 3
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.addScaled 2 3 true 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 0 true 3
  , valid_ops.addScaled 2 1 true 2
  , valid_ops.addScaled 2 3 true 0
  , valid_ops.shiftR 2 1
  ]
theorem band7Hpts : band7Pts.length = q band7K := rfl
def band7 : ShorLoweringSetup where
  k := band7K
  hk := by decide
  pts := band7Pts
  hpts := band7Hpts
  good := goodToomCookPoints_of_distinct band7Hpts (by decide +kernel)
  ops := band7Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band8K : ℕ := 3
def band8Pts : List Point := [Point.frac 0, Point.int 0, Point.int (-1), Point.int 1, Point.int (-2)]
def band8Ops : Prog band8K :=
  [ valid_ops.phaseProduct 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 2 1 true 0
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.addScaled 0 2 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 2 1 false 0
  , valid_ops.addScaled 0 2 true 2
  , valid_ops.addScaled 0 1 false 1
  ]
theorem band8Hpts : band8Pts.length = q band8K := rfl
def band8 : ShorLoweringSetup where
  k := band8K
  hk := by decide
  pts := band8Pts
  hpts := band8Hpts
  good := goodToomCookPoints_of_distinct band8Hpts (by decide +kernel)
  ops := band8Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band9K : ℕ := 3
def band9Pts : List Point := [Point.int 0, Point.frac 0, Point.int (-1), Point.int 1, Point.frac (-2)]
def band9Ops : Prog band9K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.addScaled 2 0 false 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.addScaled 2 0 true 2
  , valid_ops.addScaled 2 1 false 1
  ]
theorem band9Hpts : band9Pts.length = q band9K := rfl
def band9 : ShorLoweringSetup where
  k := band9K
  hk := by decide
  pts := band9Pts
  hpts := band9Hpts
  good := goodToomCookPoints_of_distinct band9Hpts (by decide +kernel)
  ops := band9Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band10K : ℕ := 3
def band10Pts : List Point := [Point.frac 0, Point.int 0, Point.int (-1), Point.int 1, Point.int (-2)]
def band10Ops : Prog band10K :=
  [ valid_ops.phaseProduct 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 2 1 true 0
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.addScaled 0 2 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 2 1 false 0
  , valid_ops.addScaled 0 2 true 2
  , valid_ops.addScaled 0 1 false 1
  ]
theorem band10Hpts : band10Pts.length = q band10K := rfl
def band10 : ShorLoweringSetup where
  k := band10K
  hk := by decide
  pts := band10Pts
  hpts := band10Hpts
  good := goodToomCookPoints_of_distinct band10Hpts (by decide +kernel)
  ops := band10Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band11K : ℕ := 3
def band11Pts : List Point := [Point.int 0, Point.frac 0, Point.int (-1), Point.int 1, Point.frac (-2)]
def band11Ops : Prog band11K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 1 false 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 2 0 false 0
  , valid_ops.addScaled 2 0 false 1
  , valid_ops.phaseProduct 2
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.addScaled 2 0 true 2
  , valid_ops.addScaled 2 1 false 1
  ]
theorem band11Hpts : band11Pts.length = q band11K := rfl
def band11 : ShorLoweringSetup where
  k := band11K
  hk := by decide
  pts := band11Pts
  hpts := band11Hpts
  good := goodToomCookPoints_of_distinct band11Hpts (by decide +kernel)
  ops := band11Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band12K : ℕ := 3
def band12Pts : List Point := [Point.frac 0, Point.int 0, Point.int (-1), Point.int 1, Point.int (-2)]
def band12Ops : Prog band12K :=
  [ valid_ops.phaseProduct 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 2 1 true 0
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.addScaled 0 2 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 2 1 false 0
  , valid_ops.addScaled 0 2 true 2
  , valid_ops.addScaled 0 1 false 1
  ]
theorem band12Hpts : band12Pts.length = q band12K := rfl
def band12 : ShorLoweringSetup where
  k := band12K
  hk := by decide
  pts := band12Pts
  hpts := band12Hpts
  good := goodToomCookPoints_of_distinct band12Hpts (by decide +kernel)
  ops := band12Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band13K : ℕ := 2
def band13Pts : List Point := [Point.int 0, Point.frac 0, Point.int 1]
def band13Ops : Prog band13K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.shiftL 0 22
  , valid_ops.shiftR 0 22
  ]
theorem band13Hpts : band13Pts.length = q band13K := rfl
def band13 : ShorLoweringSetup where
  k := band13K
  hk := by decide
  pts := band13Pts
  hpts := band13Hpts
  good := goodToomCookPoints_of_distinct band13Hpts (by decide +kernel)
  ops := band13Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band14K : ℕ := 2
def band14Pts : List Point := [Point.int 0, Point.frac 0, Point.int 1]
def band14Ops : Prog band14K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
  ]
theorem band14Hpts : band14Pts.length = q band14K := rfl
def band14 : ShorLoweringSetup where
  k := band14K
  hk := by decide
  pts := band14Pts
  hpts := band14Hpts
  good := goodToomCookPoints_of_distinct band14Hpts (by decide +kernel)
  ops := band14Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band15K : ℕ := 2
def band15Pts : List Point := [Point.int 0, Point.frac 0, Point.int 1]
def band15Ops : Prog band15K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
  , valid_ops.shiftL 0 17
  , valid_ops.shiftR 0 17
  ]
theorem band15Hpts : band15Pts.length = q band15K := rfl
def band15 : ShorLoweringSetup where
  k := band15K
  hk := by decide
  pts := band15Pts
  hpts := band15Hpts
  good := goodToomCookPoints_of_distinct band15Hpts (by decide +kernel)
  ops := band15Ops
  consumes := by decide +kernel
  returns := by decide +kernel

abbrev band16K : ℕ := 2
def band16Pts : List Point := [Point.int 0, Point.frac 0, Point.int 1]
def band16Ops : Prog band16K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
  ]
theorem band16Hpts : band16Pts.length = q band16K := rfl
def band16 : ShorLoweringSetup where
  k := band16K
  hk := by decide
  pts := band16Pts
  hpts := band16Hpts
  good := goodToomCookPoints_of_distinct band16Hpts (by decide +kernel)
  ops := band16Ops
  consumes := by decide +kernel
  returns := by decide +kernel

def policy : ShorPolicySubmission where
  bands := [(2348, band0), (1175, band1), (349, band2), (295, band3), (294, band4), (208, band5), (149, band2), (148, band6), (125, band7), (78, band8), (61, band9), (60, band10), (59, band11), (57, band12), (44, band13), (43, band14), (38, band13), (37, band14), (34, band15), (33, band16)]
  sorted := by decide
  widthRule := .exact

def submittedDesign : Shor.SubmissionDesign := { readout := .semiclassical }
def submittedComparator : Shor.ComparatorChoice := .hrsPPHybrid
def submittedHybridStep3 : Shor.HybridStep3 := .flagCarry
def submittedHybridApproxCT : Shor.HybridApproxCT := { wide := some 33, carry := some 33, accum := some 33, low := some 33 }
def submittedFullRunDesign : Shor.FullRunDesign :=
  { data := some ⟨.catalytic, .approximate ⟨188050233047022327466493808, 30, by decide, by decide, by decide⟩⟩,
    work := some ⟨.catalytic, .approximate ⟨215944194942499009191240027, 30, by decide, by decide, by decide⟩⟩,
    synthesis := some .mixedFallback }

end PolicySubmission
