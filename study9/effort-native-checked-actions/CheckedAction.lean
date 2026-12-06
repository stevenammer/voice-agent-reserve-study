import Std.Tactic

inductive Rule where
  | approval (answer : Option Bool)
  | budget (total limit : Option Nat)
  deriving DecidableEq

def Rule.eligible : Rule → Bool
  | .approval (some true) => true
  | .budget (some total) (some limit) => total ≤ limit
  | _ => false

structure Check where
  thread : Nat
  revision : Nat
  action : String
  rule : Rule

structure Current where
  thread : Nat
  revision : Nat

def checkedTap (current : Current) (check : Check) (displayed : String) : Option String :=
  if current.thread = check.thread ∧ current.revision = check.revision ∧ displayed = check.action
      ∧ check.rule.eligible = true then some check.action else none

theorem denied_blocks (current : Current) (check : Check) (displayed : String)
    (denied : check.rule = .approval (some false)) :
    checkedTap current check displayed = none := by
  simp [checkedTap, denied, Rule.eligible]

theorem unknown_blocks (current : Current) (check : Check) (displayed : String)
    (unknown : check.rule = .approval none) :
    checkedTap current check displayed = none := by
  simp [checkedTap, unknown, Rule.eligible]

theorem budget_equality_allows (current : Current) (check : Check) (amount : Nat)
    (thread : current.thread = check.thread) (revision : current.revision = check.revision)
    (rule : check.rule = .budget (some amount) (some amount)) :
    checkedTap current check check.action = some check.action := by
  simp [checkedTap, thread, revision, rule, Rule.eligible]

theorem over_budget_blocks (current : Current) (check : Check) (displayed : String)
    (total limit : Nat) (rule : check.rule = .budget (some total) (some limit)) (over : limit < total) :
    checkedTap current check displayed = none := by
  simp [checkedTap, rule, Rule.eligible, Nat.not_le_of_gt over]

theorem stale_blocks (current : Current) (check : Check) (displayed : String)
    (stale : current.revision ≠ check.revision) :
    checkedTap current check displayed = none := by
  simp [checkedTap, stale]

theorem foreign_source_blocks (current : Current) (check : Check) (displayed : String)
    (foreign : current.thread ≠ check.thread) :
    checkedTap current check displayed = none := by
  simp [checkedTap, foreign]

theorem substituted_text_blocks (current : Current) (check : Check) (displayed : String)
    (substituted : displayed ≠ check.action) :
    checkedTap current check displayed = none := by
  simp [checkedTap, substituted]
