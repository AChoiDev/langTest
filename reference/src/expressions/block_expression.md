# Block Expression
```
blockExpression: (ID "@")? codeBlock
```
Ex.
```rust
{
    a: = 3
    b = a + 1
    ^b
}
```

TODO add break label syntax

A block expression is about equivalent to a codeBlock in terms of its execution and never propagation rules.
Statements are ran in the order that they are written, with the tail expression ran last.
The tail expression is used as the value of the blockExpression.
If no tail expression is present, then the `Void` value will be used instead.

The earlier occurrence of a never statement/tail-expression takes priority for never propagation.
```rust
{
    ret 3 // This statement takes priority in never propagation

    fatal("Panic!")
}
```
