import Std

/- Discrete time in milliseconds. Nat subtraction saturates at zero.
   W is work on the critical path to a correct, approved answer.
   L counts early work only if it remains valid when the caller finishes. -/
namespace VoiceTiming

def usableLead (valid : Bool) (lead : Nat) : Nat :=
  if valid then lead else 0

def ready (work lead : Nat) : Nat := work - lead
def bridgeEnd (start duration : Nat) : Nat := start + duration
def usefulStart (work lead start duration : Nat) : Nat :=
  max (bridgeEnd start duration) (ready work lead)
def gap (work lead start duration : Nat) : Nat :=
  ready work lead - bridgeEnd start duration

theorem gap_zero_iff (work lead start duration : Nat) :
    gap work lead start duration = 0 ↔ work ≤ lead + start + duration := by
  unfold gap ready bridgeEnd
  omega

theorem deadline_iff (work lead start duration deadline : Nat) :
    usefulStart work lead start duration ≤ deadline ↔
      start + duration ≤ deadline ∧ work ≤ lead + deadline := by
  unfold usefulStart bridgeEnd ready
  simp only [Nat.max_def]
  split <;> omega

theorem useful_cannot_start_before_ready (work lead start duration : Nat) :
    ready work lead ≤ usefulStart work lead start duration := by
  unfold usefulStart bridgeEnd ready
  simp only [Nat.max_def]
  split <;> omega

theorem longer_bridge_cannot_speed_answer (work lead start short long : Nat)
    (ordered : short ≤ long) :
    usefulStart work lead start short ≤ usefulStart work lead start long := by
  unfold usefulStart bridgeEnd ready
  simp only [Nat.max_def]
  split <;> split <;> omega

theorem longer_bridge_cannot_increase_gap (work lead start short long : Nat)
    (ordered : short ≤ long) :
    gap work lead start long ≤ gap work lead start short := by
  unfold gap bridgeEnd
  omega

theorem invalid_prediction_has_zero_credit (work lead start duration : Nat) :
    usefulStart work (usableLead false lead) start duration =
      usefulStart work 0 start duration := by
  rfl

example (lead : Nat) : gap 7000 lead 500 1000 = 0 ↔ 5500 ≤ lead := by
  rw [gap_zero_iff]
  omega

example (lead : Nat) :
    usefulStart 7000 lead 500 1000 ≤ 2000 ↔ 5000 ≤ lead := by
  rw [deadline_iff]
  omega

example (work lead : Nat) : ¬ usefulStart work lead 0 2136 ≤ 2000 := by
  rw [deadline_iff]
  omega

end VoiceTiming
