# If Expressions

TODO Add Test Cases

```
ifExpression: 'if' expression code_block 
    ('else' 'if' expression code_block)*
    ('else' code_block)?
```
Ex.
```go
if list.len > 0 {
    print("Branch A")
} else if list.len < 100 {
    print("Branch B")
} else if list.len < 20 {
    print("Branch C")
} else {
    print("Branch D")
}
```

The `ifExpression` executes one of several code blocks depending on what the conditional expressions evaluate as. If the first conditional expression evaluates as true, the first code block will execute. Otherwise, the successive else-if blocks will repeat the process for their conditional expressions and codeblocks. If no branch is taken and an else block is present, the else block code will run. Otherwise, execution will progress past the `ifExpression`.

Note that the conditional expression must evaluate to the `Bool` type. If more bool types are added to the future, this constraint may be relaxed.

### Expression Evaluation

The value of an `ifExpression` depends on the contents of the code block. The tail expression's value is used for the `ifExpression`'s value. If no tail expression is provided, then the code block is treated as evaluating to an instance of the `Void` type (about equivalent to `^Void`). Because any branch may be taken, every code block within the `ifExpression` must evaluate to the same type. For example, the following will produce a compiler error:
```rust
// Int != UInt
if true {
    ^100.as(Int|)
} else {
    ^100.as(UInt|)
}
```

## Never Coercision
There are multiple coercision rules for an `ifExpression`. First, there is the conditional expression priority rule. All code blocks and conditional expressions following a given conditional expression have a lower priority than the given conditional expression. Take the code below for example:
Ex.
```
if true {
    // Do nothing
} else if break @innerLoop {
    thisFuncReturnsNever()
} else {
    break @outerLoop
}
```

The `break @innerLoop` conditional expression preceeds both codeblocks, so the contents of succeeding codeblocks do not contribute to `ifExpression` never coercsion.
This means that the first conditional expression of an `ifExpression` has the highest priority in terms of never coercsion.
The next thing to consider is the never coercsion of the code blocks. See the section on Block Expressions for more details on how each individual code block never coerces.

### Code Block Coercsion
Every code block is treated as potentially running, so all the code blocks share the same never coercsion priority.
This means every single code block must coerce into a never type for the `ifExpression` to coerce into a never type.
In cases where codeblocks contain different scopes that they branch to, the `ifExpression` uses the scope that is of maximum depth. For example:
```
@outer {
    a: = @inner {
        if 1 == 0 {
            break @outer
        } else {
            break @inner
        }
    }
}
```
Both code blocks coerce to never, but one of them breaks out of the `@inner` block. The `ifExpression` discards the `@outer` scope and subsumes the `@inner` scope. This means the `@inner` block expression does not evaluate to never. Consequently, the `a` value coerces to `Void` instead of `Never`. If both code blocks broke into the `@outer` scope, then `a` would be `Never` instead.

---

<details>
<summary>Linked Test Cases</summary>
<ul>
    <li><a href="{{#include ../testCasesUrl.md}}/ifExpression">ifExpression</a></li>
</ul>
</details>
