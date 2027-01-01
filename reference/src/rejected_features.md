# Rejected Features



### Why Not LLVM?
LLVM has many advantages in portability and runtime performance,
but it is slow to compile and is dauntingly complex.
These downsides can drastically impact compile times
and the compiler development process.

QBE was chosen as an alternative to LLVM.
QBE is not perfect though.
Its outputted binaries are not competitive with LLVM in runtime performance.
This may not be much an issue as our performance target is not that high.
However portability may be an issue as QBE has limited platform support.
For this reason, LLVM may be revisited at a later time

### Dynamic Typing

Although dynamic typing can improve prototyping and iteration times,
it tends to scale badly with project complexity, robustness, and runtime speed.
For these reasons, the language uses an inferred, strong type system.


### Match Syntax

```rust
match expression {
    pattern => expression,
    pattern => {
        expression
    }
}
```

A primary language goal is to reduce indentations wherever possible.
Traditional switch and match statements tend to introduce two indentations per each code branch.
This can make code difficult to read and write in.
Use the `when` statement as a replacement for match and switch statements.


### Snake Case

Snake case has a number benefits when compared to camel case.
However, it has been rejected because of language interop.
Functions and values defined in C-Style languages (notably C & C++)
tend to be in camel case.
When creating wrappers or translations of libraries written in these languages,
there tends to be considerible friction when translating between language cases.



