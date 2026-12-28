# Number Expression

TODO add regex to describe the number token

The number expression consists entirely of the number literal token.
The token itself supports a variety of different formats:
```
million: = 1_000_000 // 1,000,000
hex: = 0xff // 255
binary: = 0b10 // 2
fpNum: = 123.456
fpDoubleNum: = 123.456.as(DFloat|)
fpInteger: Float = 20
fpNotation: Float = 5.0E+20
```
The language infers the type of the number based on how its used.
See the section on type inference for specifics.
However, in cases where the type inferencer cannot determine the type,
a default type is used instead.
The default type is an Int when a decimal is omitted and a `Float` when a decimal is present.

Note that a number literal without a decimal point can be used for a `Float`.
This may only occur if the `Float` has the exact value of the number literal.
For example, the code below produces an error.
```
a: Float = 16_777_217 // Error!
```

---

<details>
<summary>Linked Test Cases</summary>
<ul>
    <li><a href="{{#include ../testCasesUrl.md}}/intExpression">intExpression</a></li>
    <li><a href="{{#include ../testCasesUrl.md}}/floatExpression">floatExpression</a></li>
</ul>
</details>