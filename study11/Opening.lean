/-
  Why only the first sentence matters: a machine-checked proof.

  A reply's first sentence is ready and starts playing at time 0, for `p1` seconds. The rest of the reply is a list of
  (render time, play time) pairs, rendered back to back from time 0. A sentence starts playing when the previous one
  has finished AND it is rendered. That is the definition (`playEnd`); everything else is proved from it.

  Main results:
  * `deadAir_eq`   : dead air = max(0, max_j (R_j - P_j)), where R_j is when sentence j is rendered and P_j when it
                     would start with no stall (`terms` lists exactly those R_j - P_j values).
  * `noStall_iff`  : dead air = 0  ↔  every prefix renders no later than the audio ahead of it ends.
  * Statement mutations: three plausible-looking variants are false, each refuted by a concrete reply.
-/
namespace Stream

def mx (a b : Int) : Int := if a ≤ b then b else a

/-- Absolute playback semantics. `e` = when the previous sentence finishes playing, `R` = when the previous render
finished. Each pair is (render time, play time) of the next sentence. Returns when the last sentence finishes. -/
def playEnd : Int → Int → List (Int × Int) → Int
  | e, _, [] => e
  | e, R, (r, p) :: xs => playEnd (mx e (R + r) + p) (R + r) xs

def sumP : List (Int × Int) → Int
  | [] => 0
  | (_, p) :: xs => p + sumP xs

/-- Dead air: when the reply actually ends, minus when it would end with no stall. -/
def deadAir (p1 : Int) (xs : List (Int × Int)) : Int := playEnd p1 0 xs - (p1 + sumP xs)

/-- The lead of render time over planned start time, R_j - P_j, for each later sentence j, starting from lead `c`. -/
def terms : Int → List (Int × Int) → List Int
  | _, [] => []
  | c, (r, p) :: xs => (c + r) :: terms (c + r - p) xs

def foldMax : Int → List Int → Int
  | g, [] => g
  | g, t :: ts => foldMax (mx g t) ts

/-- The accumulated-gap recursion (Lindley form). -/
def gap : Int → Int → List (Int × Int) → Int
  | g, _, [] => g
  | g, c, (r, p) :: xs => gap (mx g (c + r)) (c + r - p) xs

theorem mx_add (a b d : Int) : mx (a + d) (b + d) = mx a b + d := by
  unfold mx; split <;> split <;> omega

theorem gap_shift (xs : List (Int × Int)) : ∀ g c d : Int, gap (g + d) (c + d) xs = gap g c xs + d := by
  induction xs with
  | nil => intro g c d; simp [gap]
  | cons x xs ih =>
    intro g c d
    obtain ⟨r, p⟩ := x
    simp only [gap]
    have h1 : c + d + r = (c + r) + d := by omega
    have h2 : (c + r) + d - p = (c + r - p) + d := by omega
    rw [h1, mx_add, h2, ih]

theorem playEnd_eq (xs : List (Int × Int)) : ∀ e R : Int, playEnd e R xs = e + sumP xs + gap 0 (R - e) xs := by
  induction xs with
  | nil => intro e R; simp [playEnd, sumP, gap]
  | cons x xs ih =>
    intro e R
    obtain ⟨r, p⟩ := x
    simp only [playEnd, sumP, gap]
    rw [ih]
    have hm : mx e (R + r) = e + mx 0 (R - e + r) := by unfold mx; split <;> split <;> omega
    rw [hm]
    have hs := gap_shift xs 0 (R - e + r - p - mx 0 (R - e + r)) (mx 0 (R - e + r))
    have h3 : (0 : Int) + mx 0 (R - e + r) = mx 0 (R - e + r) := by omega
    have h4 : R - e + r - p - mx 0 (R - e + r) + mx 0 (R - e + r) = R - e + r - p := by omega
    rw [h3, h4] at hs
    have h5 : R + r - (e + mx 0 (R - e + r) + p) = R - e + r - p - mx 0 (R - e + r) := by omega
    rw [h5, hs]
    omega

theorem gap_eq_foldMax (xs : List (Int × Int)) : ∀ g c : Int, gap g c xs = foldMax g (terms c xs) := by
  induction xs with
  | nil => intro g c; simp [gap, terms, foldMax]
  | cons x xs ih =>
    intro g c
    obtain ⟨r, p⟩ := x
    simp only [gap, terms, foldMax]
    exact ih _ _

/-- Theorem 1: dead air is exactly the largest render lead, floored at zero. -/
theorem deadAir_eq (p1 : Int) (xs : List (Int × Int)) : deadAir p1 xs = foldMax 0 (terms (-p1) xs) := by
  unfold deadAir
  rw [playEnd_eq, gap_eq_foldMax]
  have : (0 : Int) - p1 = -p1 := by omega
  rw [this]
  omega

theorem foldMax_ge (ts : List Int) : ∀ g : Int, g ≤ foldMax g ts := by
  induction ts with
  | nil => intro g; simp [foldMax]
  | cons t ts ih =>
    intro g
    simp only [foldMax]
    have := ih (mx g t)
    have : g ≤ mx g t := by unfold mx; split <;> omega
    omega

theorem foldMax_eq_iff (ts : List Int) : ∀ g : Int, foldMax g ts = g ↔ ∀ t ∈ ts, t ≤ g := by
  induction ts with
  | nil => intro g; simp [foldMax]
  | cons t ts ih =>
    intro g
    simp only [foldMax, List.mem_cons, forall_eq_or_imp]
    constructor
    · intro h
      by_cases ht : t ≤ g
      · have hm : mx g t = g := by unfold mx; split <;> omega
        rw [hm] at h
        exact ⟨ht, (ih g).mp h⟩
      · have hm : mx g t = t := by unfold mx; split <;> omega
        rw [hm] at h
        have := foldMax_ge ts t
        omega
    · intro ⟨ht, hall⟩
      have hm : mx g t = g := by unfold mx; split <;> omega
      rw [hm]
      exact (ih g).mpr hall

/-- Corollary 2: no dead air if and only if every render lead R_j - P_j is at most zero. -/
theorem noStall_iff (p1 : Int) (xs : List (Int × Int)) : deadAir p1 xs = 0 ↔ ∀ t ∈ terms (-p1) xs, t ≤ 0 := by
  rw [deadAir_eq]
  exact foldMax_eq_iff _ 0

/-! ## Statement mutations: each plausible variant is false, shown on a concrete reply. -/

/-- M1: "a reply never stalls" is false: a 1-unit first sentence followed by a 2-unit render stalls. -/
theorem M1_false : ¬ (∀ p1 xs, deadAir p1 xs = 0) := by
  intro h
  have := h 1 [(2, 1)]
  revert this; decide

/-- Total render time of the later sentences, and total play time ahead of them (first sentence plus all but the last). -/
def sumR (xs : List (Int × Int)) : Int := (xs.map Prod.fst).foldl (· + ·) 0
def sumPlayAhead (p1 : Int) (xs : List (Int × Int)) : Int := p1 + ((xs.map Prod.snd).dropLast).foldl (· + ·) 0

/-- M3: "no stall iff total render ≤ total play ahead" is false (a slow early sentence that later ones make up for). -/
theorem M3_false : ¬ (∀ p1 xs, deadAir p1 xs = 0 ↔ sumR xs ≤ sumPlayAhead p1 xs) := by
  intro h
  have := h 0 [(1, 1), (0, 0)]
  revert this; decide

/-- M5: "dead air is the SUM of the positive leads" is false (gaps overlap; the largest one is what counts). -/
theorem M5_false : ¬ (∀ p1 xs, deadAir p1 xs = ((terms (-p1) xs).map (fun t => mx 0 t)).foldl (· + ·) 0) := by
  intro h
  have := h 0 [(1, 0), (0, 0)]
  revert this; decide

/-! ## Study 11: a clip plays first, and the opening sentences are already made.

`bridge` is the clip's length and `ready` the play times of the sentences made before the caller stopped. The rest `xs`
is made one after another from the moment the caller stops. All of `bridge` and `ready` is audio already in hand. -/

def total : List Int → Int
  | [] => 0
  | p :: ps => p + total ps

def silence (bridge : Int) (ready : List Int) (xs : List (Int × Int)) : Int := deadAir (bridge + total ready) xs

def fits (ahead : Int) (xs : List (Int × Int)) : Prop := ∀ t ∈ terms (-ahead) xs, t ≤ 0

theorem silence_zero_iff (bridge : Int) (ready : List Int) (xs : List (Int × Int)) :
    silence bridge ready xs = 0 ↔ fits (bridge + total ready) xs := noStall_iff _ _

theorem terms_mono (xs : List (Int × Int)) : ∀ c d k : Int, d ≤ c → (∀ t ∈ terms c xs, t ≤ k) → ∀ t ∈ terms d xs, t ≤ k := by
  induction xs with
  | nil => intro c d k _ _ t ht; simp [terms] at ht
  | cons x xs ih =>
    intro c d k hd h t ht
    obtain ⟨r, p⟩ := x
    simp only [terms, List.mem_cons, forall_eq_or_imp] at h ht
    rcases ht with rfl | ht
    · have := h.1; omega
    · exact ih (c + r - p) (d + r - p) k (by omega) h.2 t ht

/-- Preparing one more sentence never breaks a plan that already works, as long as making speech takes time ≥ 0. -/
theorem one_more_is_safe (a r p : Int) (xs : List (Int × Int)) (hr : 0 ≤ r) (h : fits a ((r, p) :: xs)) : fits (a + p) xs := by
  unfold fits at *
  simp only [terms, List.mem_cons, forall_eq_or_imp] at h
  exact terms_mono xs (-a + r - p) (-(a + p)) 0 (by omega) h.2

/-- A queue that delays the rest by `q` is harmless exactly when every lead has at least `q` to spare. -/
theorem delay_iff (xs : List (Int × Int)) : ∀ c q : Int, (∀ t ∈ terms (c + q) xs, t ≤ 0) ↔ ∀ t ∈ terms c xs, t ≤ -q := by
  induction xs with
  | nil => intro c q; simp [terms]
  | cons x xs ih =>
    intro c q
    obtain ⟨r, p⟩ := x
    simp only [terms, List.mem_cons, forall_eq_or_imp]
    have e : c + q + r - p = (c + r - p) + q := by omega
    rw [e, ih]
    constructor
    · intro ⟨h1, h2⟩; exact ⟨by omega, h2⟩
    · intro ⟨h1, h2⟩; exact ⟨by omega, h2⟩

def fitsB (ahead : Int) (xs : List (Int × Int)) : Bool := (terms (-ahead) xs).all (fun t => decide (t ≤ 0))

theorem fitsB_iff (a : Int) (xs : List (Int × Int)) : fitsB a xs = true ↔ fits a xs := by simp [fitsB, fits]

/-- How many MORE sentences to prepare, given `ahead` seconds of audio in hand. This is the rule in slow.py. -/
def fewest : Int → List (Int × Int) → Nat
  | _, [] => 0
  | a, (r, p) :: xs => if fitsB a ((r, p) :: xs) then 0 else 1 + fewest (a + p) xs

def ahead : Int → List (Int × Int) → Nat → Int
  | a, _, 0 => a
  | a, [], _ => a
  | a, (_, p) :: xs, n + 1 => ahead (a + p) xs n

/-- The rule's answer works: no silence. -/
theorem fewest_works (xs : List (Int × Int)) : ∀ a : Int, fits (ahead a xs (fewest a xs)) (xs.drop (fewest a xs)) := by
  induction xs with
  | nil => intro a t ht; simp [fewest, terms] at ht
  | cons x xs ih =>
    intro a
    obtain ⟨r, p⟩ := x
    by_cases h : fitsB a ((r, p) :: xs) = true
    · simp only [fewest, h, ite_true, ahead, List.drop]; exact (fitsB_iff _ _).mp h
    · have e : fewest a ((r, p) :: xs) = fewest (a + p) xs + 1 := by simp [fewest, h]; omega
      rw [e]; simp only [ahead, List.drop]; exact ih (a + p)

/-- And nothing smaller does: with fewer sentences ready, the reply has a silence. -/
theorem fewest_is_least (xs : List (Int × Int)) : ∀ (a : Int) (n : Nat), n < fewest a xs → ¬ fits (ahead a xs n) (xs.drop n) := by
  induction xs with
  | nil => intro a n h; simp [fewest] at h
  | cons x xs ih =>
    intro a n hn
    obtain ⟨r, p⟩ := x
    by_cases h : fitsB a ((r, p) :: xs) = true
    · simp [fewest, h] at hn
    · cases n with
      | zero => simp only [ahead, List.drop]; intro hf; exact h ((fitsB_iff _ _).mpr hf)
      | succ n =>
        have e : fewest a ((r, p) :: xs) = fewest (a + p) xs + 1 := by simp [fewest, h]; omega
        rw [e] at hn; simp only [ahead, List.drop]; exact ih (a + p) n (by omega)

/-- Mutation: "one sentence ready is always enough" is false when speech is slow. -/
theorem one_is_enough_false : ¬ (∀ bridge p xs, silence bridge [p] xs = 0) := by
  intro h; have := h 0 1 [(2, 1)]; revert this; decide

end Stream
#print axioms Stream.fewest_works
#print axioms Stream.fewest_is_least
#print axioms Stream.one_more_is_safe
#print axioms Stream.delay_iff
