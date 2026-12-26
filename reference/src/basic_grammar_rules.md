# Basic Grammar Rules

### Statements

```
statement : (expression | assignment) ';'
```
Ex. `run_process()`

Statements are the items that compose code blocks. Note that the lexer automatically inserts semicolons duing the lexer phase. This means language users will typically not write out semicolon.


```
assignment : pattern ':' type? '=' expression
```
Ex. `my_val: UInt = 100`

An assignment can either initialize a new variable or assign a value to a pre-initialized variable. Either case requires an expression to be provided on the righthand side of the `=` character.


### Code Blocks

```
codeBlock : L_CURLY statement* (CARET expression)? R_CURLY
```
Ex.
```
{
    a: = 100
    b: = a * 2
    ^b
}
```

A `codeBlock` consists of a list of statements followed by a tail expression. Both are optional. When a `codeBlock` executes, each statement is ran in order. The tail expression is executed at the end and outputted in a manner depending on the control flow construct used.

### Patterns

TODO

### Type

TODO
