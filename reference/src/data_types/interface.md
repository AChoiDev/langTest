# Interface

Interfaces provide properties and functions that a type must implement.
Interfaces can be used for dynamic dispatch and generics.

```csharp
interface IWindow{
  fn render() !Err
}
```

TODO Associated types a la Rust?

```csharp
interface IIndexable{
  type Key
  fn id() Str
  fn my.index(input: Key)
}
```

Interface implementations
```rust
impl IIndexable for Series {
  decl Key = Int
  fn id() Str {
	  return "series"
  }
  fn my.index(input Key) {
    return this.get(input)
  }
}
```
TODO make this syntax not have extra nesting

TODO Interface generics?
TODO maybe just have generics and dynamic dispatch as part of the same system?
```rust
fn record(input: impl IIndexable) { ... }
```

TODO do we need a dyn keyword?
Interface dynamic dispatch.
```rust
fn record(input: dyn IIndexable) { ... }
```

Interfaces can be upcasted. They cannot be downcasted.
For downcasting, use runtime reflection Any.