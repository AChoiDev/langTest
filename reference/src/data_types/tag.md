# Tag

A tag is a type that has no internal state. They are "zero-valued".
```rust
tag Fast
```

Tags can be assigned values for use in enums.
```rust
tag Standard = 0
tag Express = 1

tag AppleBarrel = "apple_barrel"
tag OrangeBarrel = "orange_barrel"
```
TODO maybe do this with reflection instead?

Can convert tags to their value (if they have one).
```rust
val Str = AppleBarrel.as(Str|)
```
