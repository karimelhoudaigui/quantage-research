import Std

namespace QuantAge.RydbergCounts

/-- One bitstring count together with that bitstring's number of excited sites. -/
structure Count where
  shots : Nat
  excitations : Nat

def totalShots : List Count → Nat
  | [] => 0
  | row :: rows => row.shots + totalShots rows

def numerator : List Count → Nat
  | [] => 0
  | row :: rows => row.excitations * row.shots + numerator rows

/-- A bound for the integer numerator of the excitation density averaged over
shots. Site population and pair coexcitation use the bound one after assigning
each bitstring its binary weight. -/
theorem numerator_le_sites_mul_shots (rows : List Count) (sites : Nat)
    (valid : ∀ row ∈ rows, row.excitations ≤ sites) :
    numerator rows ≤ sites * totalShots rows := by
  induction rows with
  | nil =>
    exact Nat.zero_le _
  | cons row rest ih =>
    have first := valid row List.mem_cons_self
    have remaining : ∀ entry ∈ rest, entry.excitations ≤ sites :=
      fun entry member => valid entry (List.mem_cons_of_mem row member)
    rw [numerator, totalShots, Nat.mul_add]
    exact Nat.add_le_add (Nat.mul_le_mul_right row.shots first) (ih remaining)

end QuantAge.RydbergCounts

#print axioms QuantAge.RydbergCounts.numerator_le_sites_mul_shots
