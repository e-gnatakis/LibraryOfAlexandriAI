-- Each list is an F2 sum of matrix units. Repeated indices are allowed.
namespace Exp020F
abbrev Inputs := List (Fin 16)
abbrev Masks := List (Nat × Nat × Nat)

def parity (m : Nat) (xs : Inputs) : Bool :=
  xs.foldr (fun a r => Bool.xor (decide ((m / (2 ^ a.val)) % 2 = 1)) r) false

def gate (x y : Bool) (w : Nat) : Nat := if x && y then w else 0

def scheme (ts : Masks) (xs ys : Inputs) : Nat :=
  ts.foldr (fun t r => gate (parity t.1 xs) (parity t.2.1 ys) t.2.2 ^^^ r) 0

def unitProduct (a b : Fin 16) : Nat :=
  if a.val % 4 = b.val / 4 then (2 : Nat) ^ (4 * (b.val % 4) + a.val / 4) else 0

theorem shuffle (a b c d : Nat) :
    (a ^^^ b) ^^^ (c ^^^ d) = (a ^^^ c) ^^^ (b ^^^ d) := by
  rw [Nat.xor_assoc, Nat.xor_assoc, ← Nat.xor_assoc b c d,
      Nat.xor_comm b c, Nat.xor_assoc c b d]

theorem gateLeft (x y z : Bool) (w : Nat) :
    gate (Bool.xor x y) z w = gate x z w ^^^ gate y z w := by
  cases x <;> cases y <;> cases z <;> simp [gate]

theorem gateRight (x y z : Bool) (w : Nat) :
    gate x (Bool.xor y z) w = gate x y w ^^^ gate x z w := by
  cases x <;> cases y <;> cases z <;> simp [gate]

theorem addLeft (ts : Masks) (a : Fin 16) (xs ys : Inputs) :
    scheme ts (a :: xs) ys = scheme ts [a] ys ^^^ scheme ts xs ys := by
  induction ts with
  | nil => exact (Nat.zero_xor 0).symm
  | cons t ts ih =>
    simp only [scheme, List.foldr_cons] at ih ⊢
    rw [ih]
    simp only [parity, List.foldr_cons, List.foldr_nil, Bool.xor_false]
    rw [gateLeft, shuffle]

theorem addRight (ts : Masks) (b : Fin 16) (xs ys : Inputs) :
    scheme ts xs (b :: ys) = scheme ts xs [b] ^^^ scheme ts xs ys := by
  induction ts with
  | nil => exact (Nat.zero_xor 0).symm
  | cons t ts ih =>
    simp only [scheme, List.foldr_cons] at ih ⊢
    rw [ih]
    simp only [parity, List.foldr_cons, List.foldr_nil, Bool.xor_false]
    rw [gateRight, shuffle]

theorem zeroLeft (ts : Masks) (ys : Inputs) : scheme ts [] ys = 0 := by
  induction ts with
  | nil => rfl
  | cons t ts ih => simp [scheme, parity, gate] at ih ⊢; exact ih

theorem zeroRight (ts : Masks) (xs : Inputs) : scheme ts xs [] = 0 := by
  induction ts with
  | nil => rfl
  | cons t ts ih => simp [scheme, parity, gate] at ih ⊢; exact ih

theorem extendPairs (ts : Masks)
    (h : ∀ a b : Fin 16, scheme ts [a] [b] = unitProduct a b)
    (xs ys : Inputs) :
    scheme ts xs ys =
      xs.foldr (fun a r => (ys.foldr (fun b s => unitProduct a b ^^^ s) 0) ^^^ r) 0 := by
  have one (a : Fin 16) : scheme ts [a] ys =
      ys.foldr (fun b s => unitProduct a b ^^^ s) 0 := by
    induction ys with
    | nil => exact zeroRight ts [a]
    | cons b bs ih => rw [addRight, h, ih, List.foldr_cons]
  induction xs with
  | nil => exact zeroLeft ts ys
  | cons a as' ih => rw [addLeft, one, ih, List.foldr_cons]

-- Keep all computational definitions in the checked statement itself.
set_option maxHeartbeats 8000000 in
set_option maxRecDepth 8192 in
theorem all_products (xs ys : List (Fin 16)) :
    let ts : List (Nat × Nat × Nat) := [
      (0x0004, 0x0100, 0x0013),
      (0x0064, 0x0890, 0x1002),
      (0x0054, 0x0405, 0x0102),
      (0x0044, 0x0d95, 0x0002),
      (0x0001, 0x0001, 0x0105),
      (0x0101, 0x039b, 0x0004),
      (0x0501, 0x0302, 0x0014),
      (0x0367, 0x0090, 0x1000),
      (0x3002, 0x0045, 0x0108),
      (0x6002, 0x0320, 0x0018),
      (0x2002, 0x0375, 0x0008),
      (0x3057, 0x0005, 0x0100),
      (0x6507, 0x0300, 0x0010),
      (0x1000, 0x3046, 0x0c08),
      (0x9008, 0x3002, 0x0cd8),
      (0x8008, 0x7402, 0x0ca8),
      (0x0301, 0x0098, 0x1004),
      (0x9a08, 0x3000, 0x84d0),
      (0x0a08, 0x3020, 0xc0d4),
      (0x0808, 0xb820, 0xc064),
      (0x0020, 0x58c0, 0xa002),
      (0x00a8, 0x5040, 0xab02),
      (0xc008, 0x5400, 0x0ba8),
      (0xc058, 0x0400, 0x0320),
      (0x4828, 0x5820, 0x8020),
      (0x0400, 0x9a02, 0x0064),
      (0x0088, 0xd048, 0xa602),
      (0x0098, 0x9008, 0x7602),
      (0x6a08, 0x0020, 0x8090),
      (0xc0a8, 0x5000, 0x8b20),
      (0x0008, 0x1000, 0x7bdf),
      (0x0c08, 0x9800, 0x7064),
      (0x1110, 0x000e, 0x0400),
      (0x30a8, 0x0040, 0x8900),
      (0x8880, 0xe000, 0x8420),
      (0x0c68, 0x0800, 0x3020),
      (0x4440, 0x0e00, 0x0020),
      (0x2220, 0x00e0, 0x8000),
      (0x0002, 0x0010, 0x1009),
      (0x0c98, 0x9000, 0x7420),
      (0x4000, 0x5620, 0x00a8),
      (0x0010, 0x940c, 0x0602),
      (0x0398, 0x0008, 0x5400),
      (0x1288, 0x3048, 0x8400),
      (0x0200, 0x30a8, 0xc004),
      (0x8418, 0x9402, 0x0420),
      (0x9508, 0x0002, 0x0450)]
    let dot := fun (m : Nat) (zs : List (Fin 16)) =>
      zs.foldr (fun a r => Bool.xor (decide ((m / (2 ^ a.val)) % 2 = 1)) r) false
    let cell := fun (a b : Fin 16) =>
      if a.val % 4 = b.val / 4 then (2 : Nat) ^ (4 * (b.val % 4) + a.val / 4) else 0
    ts.foldr (fun t r =>
      (if dot t.1 xs && dot t.2.1 ys then t.2.2 else 0) ^^^ r) 0 =
      xs.foldr (fun a r => (ys.foldr (fun b s => cell a b ^^^ s) 0) ^^^ r) 0 := by
  intro ts
  exact extendPairs ts (by decide +kernel) xs ys
end Exp020F
