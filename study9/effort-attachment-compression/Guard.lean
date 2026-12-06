import Std.Tactic

inductive Decision where
  | doNow
  | hold
  deriving DecidableEq

inductive CheckedFact where
  | missing
  | approval (granted : Bool)
  | cost (total budget : Nat)

def permits (fact : CheckedFact) : Decision :=
  match fact with
  | .missing => .hold
  | .approval true => .doNow
  | .approval false => .hold
  | .cost total budget => if total ≤ budget then .doNow else .hold

theorem no_action_if_missing : permits .missing = .hold := by decide
theorem no_action_if_denied : permits (.approval false) = .hold := by decide
theorem allow_at_budget (budget : Nat) : permits (.cost budget budget) = .doNow := by
  simp [permits]
theorem no_action_over_budget (total budget : Nat) (over : budget < total) :
    permits (.cost total budget) = .hold := by
  simp [permits, Nat.not_le_of_gt over]

-- If a transformation preserves a fact that has already been checked, this
-- deterministic decision remains the same. The premise needs independent evidence.
theorem same_checked_fact_same_decision {original compressed : CheckedFact}
    (preserved : original = compressed) : permits original = permits compressed := by
  rw [preserved]
