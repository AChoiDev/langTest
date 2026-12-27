# Numeric Primitives

All numeric primitives support arithmetic operators within reason.
For non-composite primitives like integers and floats, these operate as you would expect.
However, linear algebra primitives operate with a few subtle differences.
Please see the arthimetic operator sections for more information.

### Integers
```
Int // 64-bit signed integer
UInt // 64-bit unsigned integer

Int128 // 128-bit signed integer
UInt128 // 128-bit unsigned integer

Int32 // 32-bit signed integer
UInt32 // 32-bit unsigned integer

Int16 // 16-bit signed integer
UInt16 // 16-bit unsigned integer

Int8 // 8-bit signed integer
UInt8 // 8-bit unsigned integer
```

### Floating-Point (IEEE 754)
```
Float // 32-bit single precision
DFloat // 64-bit double precision
```

Extended floating point types may be added at another time (e.g., half precision).

### Linear Algebra
```
Vec4, Vec3, Vec2 // Vectors with Float components
Mat4, Mat3, Mat2 // Square matrices with Float components
Quat // Quaternion with Float components
Complex // Complex number with Float components

DVec4, DVec3, DVec2 // Vectors with DFloat components
DMat4, DMat3, DMat2 // Square matrices with DFloat components
DQuat // Quaternion with DFloat components
DComplex // Complex number with DFloat components
```
