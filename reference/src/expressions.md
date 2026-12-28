# Expressions
```
expression: ifExpression 
          | numberExpression
          | stringExpression
          | boolExpression
          | dotExpression
          | binOpExpression
          | unaryOpExpression
          | idExpression
          | callExpression
          | groupExpression
          | blockExpression
          | whenExpression
          | mapExpression
          | whileExpression
          | forExpression
          | breakExpression
          | skipExpression
          | returnExpression
          | structInitExpression
```

Expressions are chunks of code that have a typed evaluation.
These evaluations are dependent on the contents of the expression and several contextual pieces of information (for example, the type inferencer).
Note that statements and expressions are distinct items. Every expression can take the form of a statement by way of an expression statement, but a statement may only be used for an expression by means of a code block.


## Basic Expressions

### Boolean Literal

```
boolExpression: "true" | "false"
```

A boolean literal may only be true or false.
By default, the boolean literal resolves to a `Bool` type.
The `Bool` type is a 32-bit sized integer with `1` as true and `0` as false
In the future, there may be expanded boolean types of different sizes.

```rust
val: = true
isFalse: = false
```

TODO move this section to the operators section.
Logical "AND" & "OR" & "NOT". An exclamation mark is still used for logical "NOT".
```python
if running or walking {
  println("traveling on feet")
} else if in_car and car_is_moving {
  println("traveling by car")
} else if !traveling {
  println("not traveling)
}
```

### Group Expression
```
groupExpression: "(" expression ")"
```

The group expression evaluates exactly as the expression that it wraps.
This also applies to `Never` propagation.
The group expression inherits all the `Never` properties of its wrapped expression.

### Auto Expression
```
autoExpression: "auto"
```
The `auto` expression evaluates to the default value of its inferred type.
To specify the type, use the `as` function:

```rust
auto.as(MyType|)
```
See the "Default Value" sections in the data type articles for more information.

### Identifier Expression
```
idExpression: ID
```

By itself, the ID evaluates to a local variable declared earlier in the function.
However, when it is used as the right-hand section of a dot operator,
it is used to identify a field of the left-hand expression.
In this case, it is not assigned a concrete type.

