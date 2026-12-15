# Part 6: Advanced Challenge Exercises (Q Objects & F Expressions)

All four solutions run inside the database. They use no Python loops over rows and no
"read, then check, then write" logic in Python. The runnable code is in
`part6_challenges.py`; the models are in `challenges/models.py`.

## Challenge 1: Advanced Conditional Search & Nested Logic (Q Objects)

**Solution**

```python
from django.db.models import Q

marketing_list = Product.objects.filter(
    (Q(category__name="Electronics") & Q(price__gt=10000))
    | (Q(status="DISCOUNTED") & ~Q(warehouse_country="China"))
)
```

**Explanation**

- `Q` objects let us combine conditions with `&` (AND), `|` (OR) and `~` (NOT). Plain
  keyword arguments in `filter()` can only be joined with AND.
- The brackets make the logic explicit: group 1 is `Electronics AND price > 10000`,
  group 2 is `DISCOUNTED AND NOT warehouse in China`. The two groups are joined with OR.
- `category__name` follows the foreign key, so Django adds a JOIN to the category table.
- Result with the sample data: Laptop (group 1), Phone (group 2) and Headphones (group 1).
  Smartwatch is excluded because it is discounted but stored in China.

## Challenge 2: Dynamic Stock Threshold Alert (F Expression + Q Object)

**Solution**

```python
from django.db.models import Q, F

stock_alerts = Product.objects.filter(
    Q(stock_quantity__lte=F("reorder_level"))
    | Q(is_promotional=True, stock_quantity__lt=F("reorder_level") * 2)
)
```

**Explanation**

- Each product has its **own** threshold in `reorder_level`. A normal value such as `10`
  cannot work, because the number to compare with changes per row.
- `F("reorder_level")` is a reference to another column of the same row. The database
  compares the two columns itself, so no product is loaded into Python first.
- `F("reorder_level") * 2` does the arithmetic in SQL for the promotional rule.
- `Q(is_promotional=True, stock_quantity__lt=...)` puts two conditions in one `Q`
  (they are joined with AND), and the `|` joins the two rules with OR.
- Result: Laptop and Smartwatch (stock at or below the level), Drone and Chair
  (promotional and stock below twice the level).

## Challenge 3: Atomic Price Increase with Safety Ceiling (F Expression + Case/When)

**Solution**

```python
from decimal import Decimal
from django.db.models import F, Case, When

new_price = F("price") * Decimal("1.15")

Product.objects.filter(category__name="Gadgets").update(
    price=Case(
        When(max_allowed_price__lt=new_price, then=F("max_allowed_price")),
        default=new_price,
    )
)
```

**Explanation**

- `update()` with an `F()` expression runs one `UPDATE` statement. No product is
  loaded into Python and there is no loop.
- `Case` / `When` is the SQL `CASE WHEN ... THEN ... ELSE ... END` expression.
  If the ceiling (`max_allowed_price`) is lower than the new 15 percent price, the price is
  set to the ceiling. Otherwise (`default`) it becomes the new price.
- Because everything happens in one statement, no other request can change a price
  half-way through, and there is no memory overhead for large tables.
- Result: Smartwatch 3000 becomes 3300 (3450 would be above the 3300 ceiling),
  Desk Lamp 1000 becomes 1100 (1150 would be above the 1100 ceiling), and
  Drone 5000 becomes 5750 (below its 6000 ceiling, so the full 15 percent is applied).

## Challenge 4: Atomic Purchase Guard Constraint (Race Condition Prevention)

**Solution**

```python
def purchase(product_id, quantity):
    rows = Product.objects.filter(
        pk=product_id,
        stock_quantity__gte=quantity,          # the guard is part of the SQL
    ).update(
        stock_quantity=F("stock_quantity") - quantity,
        total_sold=F("total_sold") + quantity,
        total_revenue=F("total_revenue") + F("price") * quantity,
    )
    return rows == 1       # 1 row updated = success, 0 rows = purchase refused
```

**Explanation**

- A Python check such as `if product.stock_quantity >= X:` has a race condition. Two
  customers can both read `stock = 5`, both pass the check, and both buy 4 units, so the
  stock becomes negative.
- Here the guard `stock_quantity__gte=quantity` is part of the `WHERE` clause of the same
  `UPDATE`. The database checks the stock and changes it in one atomic step, so only a
  request that still finds enough stock can update the row.
- If the stock is too low, the `WHERE` clause matches no row, `update()` returns `0`, and
  nothing is changed. The return value tells us whether the purchase worked.
- The three fields are changed together in the same statement:
  stock goes down by X, `total_sold` goes up by X, and `total_revenue` goes up by
  `price * X`. Using `F()` means the new value is computed from the current database
  value, not from a stale Python copy.
- Result: buying 2 laptops succeeds (stock 5 to 3, sold 2, revenue 50000.00). Buying 10
  fails and leaves the data unchanged.
