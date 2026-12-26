# Expressions
```
expression: ifExpression 
          | numberExpression
          | stringExpression
          | boolExpression
          | dotExpression
          | binOpExpression
          | unaryOpExpression
          | idExpression
          | callExpression
          | groupExpression
          | blockExpression
          | whenExpression
          | mapExpression
          | whileExpression
          | forExpression
          | breakExpression
          | skipExpression
          | returnExpression
          | structInitExpression
```

Expressions are chunks of code that have a typed evaluation.
These evaluations are dependent on the contents of the expression and several contextual pieces of information (for example, the type inferencer).
Note that statements and expressions are distinct items. Every expression can take the form of a statement by way of an expression statement, but a statement may only be used for an expression by means of a code block.