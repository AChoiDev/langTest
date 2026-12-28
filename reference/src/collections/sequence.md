# Sequence

Sequences are collections of integers represented by a start point and end point.

```rust
// 0, 1, 2, 3, 4, 5, 6, 7, 8, 9
seq: = Seq.<UInt>(0..10)
implicitSeq: = Seq(0..10)

// 1, 2, 3, .., 9
digits: = Seq(1..=9)

// 3, 2, 1
countDown: = Seq(1..4).reverse()

// 4, 5, 6, ... inf
manyNumbers: = Seq(4..)

// 0, 1, 2, ... inf
wholeNumbers: = Seq(..)

// len
items: = Seq(0..myList.len())
```

Sequences can be iterated through.
```rust
for i in Seq(0..myList.len()) {
  print(i)
}

// Sequences can be negative
// -9, -8, -7, ..., 0
val: = Seq(-9..1)
```

TODO can sequences be descending?


