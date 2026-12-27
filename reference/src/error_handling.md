# Error Handling

A function can include error information in the return types. The following example returns a`Str` in the valid path and `Int` in the error path.
```rust
fn queryName(isRunning: Bool) Str!Int { ... }
```

The error type can be excluded to use the default error type.
```rust
fn queryName(isRunning: Bool) Str! { ... }
```
TODO determine what the default error type behavior is.

Functions can return an error by using the `throw` statement.
```rust
if entities.len() == 0 {
  throw "Invalid entity count"
}
```

Errors cannot be ignored easily.
```csharp
// This is a compiler error
queryName(false)
```

The `catch` operator can recover from an error. The right code block expression is used in the error path.
```csharp
result: = queryName(true) catch e: Int {^"Code \(e) returned."}

// can infer the error value type
result: = queryName(false) catch e: {
	^"Longer error string that needs its own line - \(e)"
}
```

The `pass` operator is a useful shorthand that returns an error up the call stack.
```csharp
result: = queryName(true).pass
// roughly translates to
result: = queryName(true) catch e: {
  throw e.as()
} 
```

A question mark can be appended to `catch` to make the end-value an optional value.
```rust
result: Str? = queryName(true) catch? e: {
    print(e)
}
```
In the above example, `result` is a string in the success case and a none value in the failure case.
Note that in the failure case the error value should still be handled.

Some errors are impractical to handle. This is what the `risk` function is for.
```rust
result: = queryName(false).risk("Risky computation!")
result: = queryName(false).risk() // Error string can be omitted
```
Running an error path with a `risk` results in a panic. A panic usually results in the runtime halting. `risk` should be used when the error is unrecoverable or logically not possible.

TODO find a way to discourage just using risk all over the place. Maybe a release vs debug build thing?

A panic can intentionally be triggered with the `fatal` function.
```rust
fatal("Generic message")
```

```rust
// TODO Maybe this?
when queryName(true) ok val: {

} else err e: {
    
}
```

TODO try blocks? When expressions?
