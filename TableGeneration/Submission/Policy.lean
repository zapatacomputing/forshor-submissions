import ForShor.ShorVerification.Framework.ToomCookTable
import ForShor.ShorVerification.Framework.Policy
import ForShor.ShorVerification.Submission.Decide

namespace TreePolicySubmission

open Shor Operations

abbrev band0K : ℕ := 8

def band0Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 1, Point.int (-1), Point.int 3, Point.int (-3), Point.int 2, Point.int (-2), Point.int 4, Point.int (-4), Point.frac 2, Point.frac (-2), Point.frac 3, Point.frac (-3), Point.frac (-4)]

def band0Ops : Prog band0K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 7
  , valid_ops.addScaled 0 2 false 0
  , valid_ops.addScaled 1 3 false 0
  , valid_ops.addScaled 4 6 false 0
  , valid_ops.addScaled 5 7 false 0
  , valid_ops.addScaled 0 4 false 0
  , valid_ops.addScaled 1 5 false 0
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.addScaled 0 2 false 3
  , valid_ops.addScaled 1 3 false 3
  , valid_ops.addScaled 0 6 false 3
  , valid_ops.addScaled 1 7 false 3
  , valid_ops.addScaled 4 6 false 3
  , valid_ops.addScaled 5 7 false 3
  , valid_ops.addScaled 0 4 false 4
  , valid_ops.addScaled 1 5 false 4
  , valid_ops.addScaled 0 4 false 6
  , valid_ops.addScaled 1 5 false 6
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 1
  , valid_ops.addScaled 0 1 true 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.addScaled 0 4 true 0
  , valid_ops.addScaled 1 5 true 0
  , valid_ops.addScaled 0 4 true 6
  , valid_ops.addScaled 1 5 true 6
  , valid_ops.addScaled 4 6 false 3
  , valid_ops.addScaled 5 7 false 3
  , valid_ops.addScaled 2 6 false 4
  , valid_ops.addScaled 3 7 false 4
  , valid_ops.addScaled 0 2 true 2
  , valid_ops.addScaled 1 3 true 2
  , valid_ops.addScaled 4 6 true 0
  , valid_ops.addScaled 5 7 true 0
  , valid_ops.addScaled 0 2 true 0
  , valid_ops.addScaled 1 3 true 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 1
  , valid_ops.addScaled 0 2 false 2
  , valid_ops.addScaled 1 3 false 2
  , valid_ops.addScaled 0 2 false 3
  , valid_ops.addScaled 1 3 false 3
  , valid_ops.addScaled 2 6 true 4
  , valid_ops.addScaled 3 7 true 4
  , valid_ops.addScaled 0 4 true 4
  , valid_ops.addScaled 1 5 true 4
  , valid_ops.addScaled 0 4 false 8
  , valid_ops.addScaled 1 5 false 8
  , valid_ops.addScaled 0 1 false 2
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 3
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 false 2
  , valid_ops.addScaled 0 2 true 4
  , valid_ops.addScaled 1 3 true 4
  , valid_ops.addScaled 0 4 true 8
  , valid_ops.addScaled 1 5 true 8
  , valid_ops.addScaled 4 6 true 4
  , valid_ops.addScaled 5 7 true 4
  , valid_ops.addScaled 5 3 false 2
  , valid_ops.addScaled 4 2 false 2
  , valid_ops.addScaled 5 1 false 4
  , valid_ops.addScaled 4 0 false 4
  , valid_ops.addScaled 7 5 false 2
  , valid_ops.addScaled 6 4 false 2
  , valid_ops.addScaled 7 6 false 1
  , valid_ops.phaseProduct 7
  , valid_ops.addScaled 7 6 true 2
  , valid_ops.phaseProduct 7
  , valid_ops.addScaled 7 6 false 1
  , valid_ops.addScaled 7 5 true 2
  , valid_ops.addScaled 6 4 true 2
  , valid_ops.addScaled 5 3 false 0
  , valid_ops.addScaled 4 2 false 0
  , valid_ops.addScaled 3 1 false 4
  , valid_ops.addScaled 2 0 false 4
  , valid_ops.addScaled 5 3 false 2
  , valid_ops.addScaled 4 2 false 2
  , valid_ops.addScaled 5 1 false 0
  , valid_ops.addScaled 4 0 false 0
  , valid_ops.addScaled 7 5 false 0
  , valid_ops.addScaled 6 4 false 0
  , valid_ops.addScaled 7 5 false 3
  , valid_ops.addScaled 6 4 false 3
  , valid_ops.addScaled 7 6 false 0
  , valid_ops.addScaled 7 6 false 1
  , valid_ops.phaseProduct 7
  , valid_ops.addScaled 7 6 true 1
  , valid_ops.addScaled 7 6 true 2
  , valid_ops.phaseProduct 7
  , valid_ops.addScaled 7 6 false 0
  , valid_ops.addScaled 7 6 false 1
  , valid_ops.addScaled 7 5 true 3
  , valid_ops.addScaled 6 4 true 3
  , valid_ops.addScaled 7 5 true 0
  , valid_ops.addScaled 6 4 true 0
  , valid_ops.addScaled 5 1 true 0
  , valid_ops.addScaled 4 0 true 0
  , valid_ops.addScaled 5 3 true 0
  , valid_ops.addScaled 4 2 true 0
  , valid_ops.addScaled 5 1 false 6
  , valid_ops.addScaled 4 0 false 6
  , valid_ops.addScaled 5 3 false 3
  , valid_ops.addScaled 4 2 false 3
  , valid_ops.addScaled 7 5 false 4
  , valid_ops.addScaled 6 4 false 4
  , valid_ops.addScaled 7 6 true 2
  , valid_ops.phaseProduct 7
  , valid_ops.addScaled 7 6 false 2
  , valid_ops.addScaled 7 5 true 4
  , valid_ops.addScaled 6 4 true 4
  , valid_ops.addScaled 5 3 true 4
  , valid_ops.addScaled 4 2 true 4
  , valid_ops.addScaled 3 1 true 4
  , valid_ops.addScaled 2 0 true 4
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

abbrev band2K : ℕ := 4

def band2Pts : List Point :=
  [Point.frac 0, Point.int 0, Point.int 2, Point.int (-2), Point.int (-1), Point.int 1, Point.frac 2]

def band2Ops : Prog band2K :=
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

abbrev band3K : ℕ := 4

def band3Pts : List Point :=
  [Point.frac 0, Point.int 0, Point.int 2, Point.int (-2), Point.int (-1), Point.int 1, Point.frac 2]

def band3Ops : Prog band3K :=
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

abbrev band5K : ℕ := 3

def band5Pts : List Point :=
  [Point.frac 0, Point.frac (-2), Point.int (-1), Point.int 1, Point.int 0]

def band5Ops : Prog band5K :=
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

abbrev band6K : ℕ := 2

def band6Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 1]

def band6Ops : Prog band6K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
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

abbrev band7K : ℕ := 3

def band7Pts : List Point :=
  [Point.int 0, Point.int (-2), Point.int (-1), Point.int 1, Point.frac 0]

def band7Ops : Prog band7K :=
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

abbrev band8K : ℕ := 2

def band8Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 1]

def band8Ops : Prog band8K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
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

def band9Pts : List Point :=
  [Point.int 0, Point.int (-2), Point.int (-1), Point.int 1, Point.frac 0]

def band9Ops : Prog band9K :=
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

abbrev band10K : ℕ := 2

def band10Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 1]

def band10Ops : Prog band10K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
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

def band11Pts : List Point :=
  [Point.int 0, Point.int (-2), Point.int (-1), Point.int 1, Point.frac 0]

def band11Ops : Prog band11K :=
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

abbrev band12K : ℕ := 2

def band12Pts : List Point :=
  [Point.int 0, Point.frac 0, Point.int 1]

def band12Ops : Prog band12K :=
  [ valid_ops.phaseProduct 0
  , valid_ops.phaseProduct 1
  , valid_ops.addScaled 0 1 false 0
  , valid_ops.phaseProduct 0
  , valid_ops.addScaled 0 1 true 0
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

def bands : ShorPolicySubmission where
  bands := [(1000000, band0), (999999, band1), (999998, band2), (269, band3), (72, band4), (62, band5), (61, band6), (60, band7), (58, band8), (57, band9), (55, band10), (54, band11), (53, band12)]
  sorted := by decide
  widthRule := .exact

def tree : ShorLoweringTree :=
  .node 0 15 ![.node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 2 7 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands], .bands, .bands, .node 1 9 ![.bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands, .bands]]

def policy : ShorTreeSubmission where
  bands := bands
  tree := tree
  wellFormed := by decide +kernel

end TreePolicySubmission
