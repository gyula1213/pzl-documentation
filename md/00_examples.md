# 0. fejezet – PZL példákból

:::lang hu
Ez a fejezet konkrét rejtvényeken keresztül vezeti be a PZL használatát.
:::

:::lang en
This chapter introduces PZL through concrete puzzle examples.
:::

---

## 0.1 Első példa: 4×4 Sudoku

:::lang hu
Ez a legegyszerűbb induló példa: egy kis sudoku kezdőállapottal és megoldással.
:::

:::lang en
This is the simplest starting example: a small Sudoku with givens and a solution.
:::

### PZL

```pzl
name:sudoku_4x4_sample
type:sudoku
size:4

predef:
.;.;.;.
.;1;.;.
.;.;4;.
.;.;.;.

solution:
1;2;3;4
3;4;1;2
2;1;4;3
4;3;2;1
```

### Rejtvény / Puzzle

![4x4 Sudoku](../out/sudoku_4x4_sample.svg)

### Megoldás / Solution

![4x4 Sudoku solution](../out/sudoku_4x4_sample_sol.svg)

### Mit érdemes észrevenni? / What to notice?

:::lang hu
- A rejtvény egy ismert típusból indul ki.
- A PZL-ben megjelenik a kezdőállapot és a kitöltött megoldás.
:::

:::lang en
- The puzzle starts from a known type.
- The PZL file contains both the initial state and the completed solution.
:::

---

## 0.2 Doppelblock

:::lang hu
Ez egy Móricka minta a lenyitható megoldáshoz.
:::

:::lang en
This is a dummy example for testing collapsible solutions.
:::

### PZL

```pzl
name:doppelblock
type:doppelblock
# TODO: ide jön majd a teljes PZL
```

### Rejtvény / Puzzle

![Doppelblock](../out/doppelblock.svg)

<details>
<summary>Megoldás / Solution</summary>

![Doppelblock solution](../out/doppelblock_sol.svg)

</details>
