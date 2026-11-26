import Mathlib

namespace RLT.TI

-- TI-14: an error bound without division; multiplying by the input separation
-- avoids any assumptions on its sign. This is the exact scaled error identity.
theorem interference_error_scaled (h b u v e1 e2 : ℝ) (hne : v-u ≠ 0) :
    (((h+b*v+e2)-(h+b*u+e1))/(v-u)-b)*(v-u) = e2-e1 := by
  field_simp [hne] <;> ring

-- TI-08: pairwise phase errors from two timing offsets at a common angular rate.
theorem relative_phase_error (w t a b d1 d2 : ℝ) :
    ((w*(t+d1)+a)-(w*(t+d2)+b)) - ((w*t+a)-(w*t+b)) = w*(d1-d2) := by ring

#print axioms interference_error_scaled
#print axioms relative_phase_error
end RLT.TI
