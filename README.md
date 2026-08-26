# "Same Steel" Is Not "Same Size"

Four viewers objected to a column comparison from the same premise: that four
columns made of the same steel ought to be the same **size**. One of them did
the arithmetic and quoted Euler,

```
P_cr = π² E I / (K L)²
```

to argue for the **opposite** ranking.

**It is the right formula, and it agrees with the video.**

```
python -m pip install -r requirements.txt
python reproduce.py               # under a second
python reproduce.py --no-plot     # numbers only
```

---

## What "the same steel" actually fixes

**Area.** 0.004000 m² in every column. It does not fix the size.

| | outer | I |
|---|---|---|
| solid rod | **71.4 mm** | 1.2732e-06 m⁴ |
| hollow tube | 170.0 mm | 1.3177e-05 m⁴ |
| box | 170.0 mm | **1.7933e-05 m⁴** |
| I-section | **180.0 mm** | 1.9174e-06 m⁴ |

Same metal, two and a half times the outer dimension — a fixed amount of steel
can be spread out thin or bunched up. And **I**, the one term in the formula
that is *not* shared between the four, moves **14.08×**.

`I` is not about how much metal there is. It is about how far from the middle
it sits. All of a tube's steel is out at the edge doing the most it can; half a
solid rod's sits near the centre line where, for bending, it does almost
nothing.

## Their formula, with I in it

| | P_cr |
|---|---|
| **box** | **3,933,220 N** |
| hollow tube | 2,889,987 N |
| I-section | 420,530 N |
| solid rod | 279,253 N |

`E` is the same steel, `K` the same ends, `L` the same 3 m — so `P_cr ∝ I`, and
the spread **is** the I ratio to the last digit.

**box > tube > I-section > rod**, which is exactly the ranking that was being
disputed. The commenter's own arithmetic supports it.

---

## And the formula does not give the load

This matters more than the argument does.

`P_cr` is what a perfectly straight, infinitely strong, ideal column buckles
at. None of these four is that — every one **yields first**:

| | actually carries | reaches this much of P_cr |
|---|---|---|
| solid rod | 249,233 N | **89 %** |
| I-section | 356,399 N | 85 % |
| hollow tube | 899,508 N | 31 % |
| box | 943,973 N | **24 %** |

And the one Euler flatters most is the opposite of what the picture suggests:
the **box**, fattest and strongest of the four, reaches only a quarter of its
Euler load, because its `P_cr` is so large that yielding arrives long before
buckling could.

**Euler ranks them. It does not size them.** Using `P_cr` as a working capacity
here is out by three to four times.

## How this is checked

`reference/reference_canonical.json` holds the numbers to reproduce, written
from the **original study's own output**, not from this package. The Euler load
is a closed form, so the tolerance is 10⁻⁹ — and it agrees to about 10⁻¹¹.

If a package arguing about a formula cannot reproduce the number already
published for that formula, it has no business quoting either.

## Limitations

* **no local buckling of the thin walls** — 7.9 mm on a 170 mm tube. That is
  the next check a real design would do, and it would hurt the two winners
  most. This is the honest limit on the result.
* one end condition (K = 1), one length, one imperfection amplitude
* **weak-axis buckling only** — for the I-section that is the axis through the
  web, not the one it is usually drawn about. Using the strong axis would
  flatter it by eleven times.
* no residual stresses from rolling or welding
* the capacities are the original study's own, from its nonlinear column
  solver, not recomputed here to suit this argument

## Files

| | |
|---|---|
| `reproduce.py` | everything: the four sections, the formula, the checks |
| `reference/reference_canonical.json` | the published numbers, from the original study |
| `results/results.json` | what this run produced |
| `results/sections.png` | the four sections on one shared scale, and both load sets |

If something in here is wrong, please say so. That is the most useful thing you
can send back.
