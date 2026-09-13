Let **$N$** = total rows in the database, and **$B$** = max items per 4KB page (a fixed constant: `13` rows for leaf pages, ~`510` children for internal pages).

---

### 1. Why walking the tree + binary-searching each page is STILL $O(\log N)$

Break down the two pieces of `table_find`:
- **How many pages deep is the tree?** $\log_B(N)$ levels *(for $B = 500$ and $10\text{ million}$ rows, that's only ~**3 pages**)*.
- **Work inside each page (binary search):** $\log_2(B)$ comparisons *(at most ~9 comparisons inside an internal page, ~4 inside a leaf page)*.

Multiply them together:
$$\text{Total comparisons} = \log_B(N) \times \log_2(B)$$

By the logarithm change-of-base rule, **$\log(B)$ cancels out completely**:
$$\frac{\log_2 N}{\log_2 B} \times \log_2 B = \mathbf{\log_2(N)}$$

So binary-searching inside each node does **not** make it slower than $O(\log N)$ — it gives the exact same $O(\log N)$ CPU comparisons as a binary tree, while needing only **$\log_B(N)$ disk reads** (3–4 page reads instead of 20+!).

---

### 2. Step-by-Step Complexity for Each Operation

| Operation | Step 1 (Find spot) | Step 2 (Do the work) | Total Time |
|---|---|---|---|
| **Search by `id`** (`table_find`) | Walk $\log_B(N)$ pages $\times \log_2(B)$ binary search | Read the 1 matching cell: $O(1)$ | **$O(\log N)$** |
| **Insert** (`execute_insert`) | `table_find`: $O(\log N)$ | Shift at most `13` cells in 1 leaf page ($O(1)$); worst-case split up $\log_B(N)$ levels: $O(\log_B N)$ | **$O(\log N)$** |
| **Range Select** (`WHERE id BETWEEN a AND b` yielding $k$ rows) | `table_find(a)`: $O(\log N)$ | Walk forward through $k$ rows via `cursor_advance`: $O(k)$ | **$O(\log N + k)$** |
| **Full `select`** | `table_start`: $O(\log N)$ to leftmost leaf | `while` loop visits & prints all $N$ rows: $O(N)$ | **$O(N)$** |

---

### Why `select` (without `WHERE`) is $O(N)$, not $O(\log N)$
Even though `Cursor` abstracts the position, **printing every row in the table (`execute_select`) still has to visit all $N$ rows** (`O(N)`). Where the B-Tree makes queries $O(\log N)$ is when you search for a specific `id` (`table_find`) or a small range (`WHERE id >= 100 AND id <= 110`).




 B+ Trees work this way:

1. **`table_start()` (`table_find(table, 0)`)** walks down the tree **once** to land on the **minimum `id`** in the table (`leftmost_leaf_page, cell 0`).
2. **`cursor_advance()`** then walks straight across the bottom layer **leaf $\rightarrow$ leaf $\rightarrow$ leaf** via `next_leaf` until `next_leaf == 0` — **never climbing back up and down internal nodes!**

That's the exact same trick that makes range queries (`WHERE id >= 100 AND id <= 200`) fast too: jump down to the start key once, then just glide right across the leaf linked list.