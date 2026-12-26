# Special Primitives

The language has a number of non-numeric primitives that serve a variety of purposes.

### Option

Ex.
```cs
val: ?Int = 989
val = none
```

The Option type is a primitive that evaluates to either the none value or an instance of its generic parameter.
A question mark is prepended to a type to indicate that it has been wrapped by the option type.
The internal value of the Option can be accessed with the `when` statement.
```cs
when optVal is val: Int {
    optVal = val + 1
} else is None {
    print("None!")
}
```
The inner value of the Option type is accessed via the variable declaration on the right-hand of the `is` keyword.

There are a number of other ways to access the Option contents. Please see the standard library for more information.


### Void

`Void` is a zero-sized type that several expressions default to. The block expression for example evaluates to `Void` if no tail expression is specified. Note that the `Void` type does not automatically make other types that use it zero-sized types. For example, a shared reference pointer to `Void` still takes up space.

### Never

The `Never` type represents a value that can never be created.
This means any region of code, that requires the prior evaluation of a never value, will not execute.

The `Never` type has several uses.
For one, all function code blocks must evaluate to the never type. Essentially, this means a function must either panic or return before it finishes.
However, if a function returns `Void`, then the `Never` requirement is relaxed. Instead, the function will be treated as if it returned `Void` at the very end.
`Never` is also used as the return type of functions that are guaranteed to panic. This can be useful when defining custom panic functions or assertions.
`Never` also has a special rule in regard to the error type of a function. If a function's error type is `Never`, then the function's output does not require error handling to obtain the return value.
It is used heavily in conversions such as the implementors of the `as` function. The `as` function handles both fallible and infallible type conversions, which is indicated by whether the `Never` type is used or not for the error type.
Another property of the `Never` type is that it coerces into any other type. This is useful for handling code paths that are work-in-progress or unreachable (even if the compiler cannot prove it so).

The rules for how `Never` is propagated through expressions can be complex. Please see each expression's section on `Never` propagation for more info.