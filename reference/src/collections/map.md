# Set and Map

### Map

Maps use hash tables to map hashable key objects to value objects. They have a dedicated syntax for initializing a Map literal. A map is backed by dynamic memory allocation.
```scala
counts: = Map.<Str, Int>[
  "hello" -> 34,
  "hi" -> 100,
  "hey" -> 20,
]
hi_count: = counts["hi"]
// hi_count is 100
```

### Set

Set is a special case of Map where the value type is `Void`. 
```scala
names: = Set.<Str>[
    "George",
    "Lisa",
    "Alex",
]
```