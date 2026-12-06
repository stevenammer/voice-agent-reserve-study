import Std.Tactic

-- All durations use the same unit.
theorem split_faster_iff_savings_exceed_remote_cost (direct compressed remote : Int) :
    compressed + remote < direct ↔ remote < direct - compressed := by
  omega

-- This exact form stays valid when the two paths take the same time.
theorem equal_cost_when_savings_equal_remote_cost (direct compressed remote : Int)
    (h : direct - compressed = remote) : compressed + remote = direct := by
  omega
