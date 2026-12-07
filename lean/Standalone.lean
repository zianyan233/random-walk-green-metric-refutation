import Mathlib

/-! The data and the two target propositions for replay in a plain Mathlib
environment. The OMA audit checks both proposition equalities by reflexivity. -/

namespace GreenNote

def step {n : ℕ} (s : Fin n × Bool) : Fin n → ℤ :=
  Pi.single s.1 (if s.2 then 1 else -1)

def walks (n k : ℕ) (x : Fin n → ℤ) : ℕ :=
  (Finset.univ.filter (fun w : Fin k → Fin n × Bool => ∑ j, step (w j) = x)).card

noncomputable def G (n : ℕ) (x : Fin n → ℤ) : ℝ :=
  ∑' k : ℕ, (walks n k x : ℝ) / (2 * n : ℝ) ^ k

noncomputable def d (n : ℕ) (x y : Fin n → ℤ) : ℝ :=
  if x = y then 0 else G n (x - y) ^ ((1 : ℝ) / (2 - (n : ℝ)))

def MetricConjecture : Prop :=
  ∀ n : ℕ, 3 ≤ n →
    (∀ x y : Fin n → ℤ, d n x y = d n y x) ∧
    (∀ x y : Fin n → ℤ, x ≠ y → 0 < d n x y) ∧
    (∀ x y z : Fin n → ℤ, d n x z ≤ d n x y + d n y z)

def H2 : Prop := ∀ n : ℕ, 3 ≤ n → ∀ x y : Fin n → ℤ, x ≠ y → 0 < d n x y

end GreenNote
