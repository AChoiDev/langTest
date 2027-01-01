# Introduction

Turbo is a quick and easy programming language for prototyping and frontend development.
This books serves as a reference guide for Turbo for new developers and project contributors.
In the guide, you will learn the language's:
- Project Goals
- Syntax & Grammar
- Type System
- General Library Utilities

Each article should have plenty of examples and supplementary information for how
each feature is used and what they are used for.

For project contributors, a list of test cases is appended to each feature article.
Each list item tests the feature to ensure that it works.
Use the reference guide to keep track of what features are covered by our test suite.

### Goals and Motivation

Turbo was conceived because the options were lacking
for a responsive and easy-to-use language.
Many alternatives usually have one or more of the following:
- Poor debugging
- Confusing build processes
- GC hiccups
- Slow compiler

Any of which can drastically slow the development process
or provide an unresponsive experience to the end user.

Turbo was designed to address these problems.
- The Turbo development team provides dedicated debugging support in many popular IDEs and editors.
- All build scripts are written in Turbo. No scripting languages necessary.
- No tracing garbage collection. Allocations are tracked by reference counts instead.
- Turbo uses a fork of QBE, a faster language backend when compared to LLVM.

