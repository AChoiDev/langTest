# Jump Expressions

### Return
```
returnExpression: "ret" expression
```
The return expression finishes the function when it is ran.
The expression used right of the "ret" token is returned as the return value of the function.

All return expressions are of the `Never` type and propagate up the expression tree
until it stops at the function scope itself.
Note that the return expression's `Never` does not itself propagate to the function's return type.
A panic is required in order to do that.

### Break
```
breakExpression: "break" ("@" ID)? expression
```
TODO

### Next and Skip
```
nextExpression: "next" ("@" ID)? expression
skipExpression: "skip" ("@" ID)? expression
```

TODO
