# Function
Functions are sequences of executable statements.
```rust
fn main() {
  value: = 2
  if value == 3 {
    print("hello world!")
  }
}
```

Parameters can have default values.
```rust
spawn fn(name: Str, scale: Float = 1.0) { ... }

spawn("left_troll")
spawn("right_troll", 2.0)
```

Functions can have return types.
```rust
fn query_name () Str {}
```

Functions can have error return types. See errors section for more info.
```rust
fn query_name(isRunning: Bool) Str!Int { ... }
```

An anonymous struct can be used in-place of the parameter list in a function.

```rust
fn register(struct{
    name: Str
    age: Int
    payload: List.<UInt8>
}) {
    // ...
}

register(:.{
    name = "Lisa"
    age = 20
    payload = [2, 28, 9, 9]
})
```

Note that only one anonymous struct is allowed in-place of the parameter list.
Doc comments work as expected for the anonymous struct.