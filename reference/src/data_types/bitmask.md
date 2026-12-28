# Bitmask

```C#
#bitmask
enum Options{
	PreferSpeed = 0,
	Dynamic = 1,
	HighCapacity = 2,
}

my_flags: Options = Options.PreferSpeed

my_flags = my_flags | Options.Dynamic

my_flags.contains(Options.HighCapacity)
```

A bitmask is by default non-zero. Adding a question mark is a substitute for this. Note that this doesn't change the size of the type. Instead, an internal value of zero is used to represent the none variant.

```rust
options: Options? = none
```