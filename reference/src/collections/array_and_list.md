# Array and List

### Array

```swift

items: Array.<Int, 3> = Array.<Int, 3>[0, 3, 9]

// Omitted type annotations
items: = Array[0, 3, 9]

```
An array is a generic, indexable collection of fixed length.
The array type has two generic parameters:
a type and a UInt value.

Items of an array are accessed with their index.
An index may be any integer type.

```rust
thirdItem: = items[2]

// Negative integers are allowed.
// The index in this case becomes an offset from the very end of the array.
lastItem: = items[-1]
```

The valid indices for an array are (-length, length) exclusive,
where length is the number of items in the array.
If the index is out of bounds, a panic will occur.

```
// The length is accessed with the len method
itemCount: = items.len()
```

### List

```swift
items: List.<Int> = List.<Int>[3, 4, 8]
```

A list is an ordered generic collection. It is a growable array that is backed by memory allocation. List is implemented as a double-ended growable list. It can be used both as a stack and queue.

```
// Indices work as expected for lists.
firstItem: = items[0]
// The length of a list is accessible with the `len` field
itemCount: = items.len
```

Items are primarily added to the list using the insert and remove methods.

```
items: = List[3, 8, 6]
items.insert(999, 3)
// items is now [3, 8, 6, 999]
firstItem: = items.remove(0)
// items is now [8, 6, 999]
lastItem: = items.remove() // defaults to end of list
// items is now [8, 6]

// The push method can be used to add an item to the end of the list.
items.push(111)
// items is now [8, 6, 111]
```

Sequences can be used to access regions of the list.
```
// Items is [11, 22, 33, 44, 55]
region: List.<Int> = items[Seq(1..3)]
// region is [22, 33]
```



