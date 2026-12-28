# Visibility

Struct fields are visible outside the module by default.

```
// Visible within the crate.
// Mutable within the module.
field Int

// Visible within the crate.
// Mutable within the crate.
#perm(W)
field Int

// Visible outside the crate.
// Mutable inside the module.
#perm(R,R)
field Int

// Visible outside the crate.
// Mutable inside the crate.
#perm(W,R)
field Int

// Visible outside the crate.
// Mutable outside the crate.
#perm(W,W)
field Int
```

TODO determine if hiding the field is worth it

TODO add function and constant visibliity rules