# String Expression

TODO add expression grammar for strings

String literals provide strings of characters that can be used for text processing.
By default, all strings resolve to the `Str` type,
which is a UTF-8 encoded, growable string.
Note that all `Str` values initialized this way are backed by static memory, not the heap 
(with the exception of formatted strings).

```rust
name: Str = "George"
age: = 20

formattedString: Str = "George is \(age) years old."
cStr: StaticCStr = c"George is here."
byteStr: List.<UInt8> = b"George: \x52"
rawString: Str = r"George says \u{211D}."
// TODO add raw byte string literals
// TODO add escape character documentation

multiLineString: Str = "
    Hello,
    world!
    "
```
### Escape Characters

TODO

### Multi-line String Literals

By default, string literals support multi-line formatting.
If the opening quotation mark is followed by a newline,
Each successive line of text is indented by the difference
between the closing quotation mark and the line's indentation.

For example:

```rust
multiLineString: Str = "
    None.
        One.
            Two.
    "
```

The string above makes the following output when printed:

```
No.
    One.
        Two.
```

Note that the newline following the opening quotation is discarded, including any whitespace between them.
Similarly, any white space between the closing quotation and the end of the last line are discarded.
This includes the newline between them.

Here is the multiline string in non-multi-line form:

<pre>"No.\n    One.\n        Two."</pre>

### String Formatting

Strings that contain any formatting section are formatted strings.
A formatting section is wrapped in parenthesis and prepended with a backslash.

Ex. `"Hello \(variableName)!"`

Note that full expressions are not supported in formatted sections.
Instead, the name of a variable in the surrounding scope must be used.

TODO explain decimals and other formatting specifiers

### Byte String

TODO

### Raw String Literals

TODO

### StaticCStr

When interopping with libraries that expect C-styled strings,
the letter `c` can be prepended to the literal to make it a `StaticCStr` literal.
This means the string will be resolved as `StaticCStr`.
A `StaticCStr` is immutable,
so in practice this will only make a statically-allocated, null-terminated c-string. 
For mutable c-strings, you may need to use a byte string instead.

Note that prepending `c` can only be done if the string is not formatting anything.
This is because formatted strings require a dynamic memory allocation.

---

<details>
<summary>Linked Test Cases</summary>
<ul>
    <li><a href="{{#include ../testCasesUrl.md}}/stringExpression">stringExpression</a></li>
</ul>
</details>