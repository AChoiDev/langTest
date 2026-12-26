TODO make all of these lists collapsable or at least scrollable



### Basic Tokens
These are tokens that can be represented as an exact string of characters. Note that this excludes keywords because those overlap with the identifier token definition.

- **GREATER_EQUAL**: Numeric comparison operator
- **LESSER_EQUAL**: Numeric comparison operator
- **GREATER**: Numeric comparison operator
- **LESSER**: Numeric comparison operator
- **NOT_EQUAL**: Boolean comparison operator
- **EQUAL_EQUAL**: Boolean comparison operator
- **PLUS**: Numeric arithmetic operator
- **MINUS**: Numeric arithmetic operator
- **ASTERICK**: Numeric arithmetic operator
- **FORWARD_SLASH**: Numeric arithmetic operator
- **PERCENT**: Numeric arithmetic operator
- **LEFT_SHIFT**: Numeric arithmetic operator
- **RIGHT_SHIFT**: Numeric arithmetic operator
- **AMPERSAND**: Numeric arithmetic operator
- **PIPE**: Numeric arithmetic operator
- **DOT**: Field access operator
- **DOT2**: Integer sequence operator
- **DOT2_EQUAL**: Integer sequence operator
- **L_PAREN**: Syntactic sequence indicator
- **R_PAREN**: Syntactic sequence indicator
- **L_SQUARE**: Syntactic sequence indicator
- **R_SQUARE**: Syntactic sequence indicator
- **L_CURLY**: Syntactic sequence indicator
- **R_CURLY**: Syntactic sequence indicator
- **SEMICOLON**: Syntactic sequence indicator
- **COMMA**: Syntactic sequence indicator
- **CARET**: Syntactic sequence indicator
- **EQUAL**: Statement operator
- **BANG**: Boolean arithmetic operator
- **COLON**: Type declaration operator
- **COLON_DOT**: Type declaration operator

### NUMBER Token
TODO

### ID Token
TODO

### SEMICOLON Insertion
TODO

### COMMENT & DOC_COMMENT Tokens
TODO

### Other Tokenizer Rules
TODO

### Keywords
The words below are given their own individual token. They will not be parsed as an identifier by the lexer.

- **if**: Used in "if" expressions
- **else**: Used in "if" expressions
- **ret:** Used to return from a function
- **break**: Used to terminate a loop expression
- **when**: Used in "when" expressions
- **in**: Used in "for" and "map" expressions
- **while**: Used in "while" expressions
- **is**: Used in "while" and "when" expressions
- **map**: Used in "map-in" expressions
- **throw**: Used in "throw" expressions
- **then:** Used in "map-in" expressions
- **for**: Used in "for" loop expressions
- **skip**: Used in loop expressions
- **next**: Used in "map" expressions
- **or**: Boolean operator
- **and**: Boolean operator
- **xor**: Boolean operator
- **true**: Boolean literal
- **false**: Boolean literal
- **auto**: Evaluates as a type-inferred default value
- **iter**: Used in loop expressions. Evaluates to the index of iteration.
- **fn**: Used to declare a function.
- **struct**: Used to declare a type with fields.
- **union**: Used to declare a type with variants.
- **enum**: Used to declare a type with enumerated integer variants.
- **interface**: Used to declare a collection of implementable members.
- **alias**: Used to declare a type alias.
- **dup**: Used to duplicate a value.
- **none**: Literal for Option type.
- **unsafe**: Used to declare a scope, function, or interface that is unsafe to handle.
- **me**: Evaluates as method's object
- **Me**: Evaluates as the type of a method's object

### Reserved Keywords
These are keywords that are currently not used for anything. They may be used in the future.

- **try**: May be used for error handling
- **catch**: May be used for error handling.
- **continue**: May be used for control flow.
- **cont:** May be used for control flow.
- **loop**: May be used for control flow.
- **await**: May be used for async.
- **async**: May be used for async.
- **task**: May be used for async.
- **promise**: May be used for async.
- **yield**: May be used for async.
- **import**: May be used for module management.
- **use**: May be used for module management.
- **using**: May be used for module management.
- **ext**: May be used for declaration.
- **from**: May be used for module management.
- **get**: May be used for declaration.
- **set**: May be used for declaration.
- **init**: May be used for declaration.
- **into**: May be used for expressions.
- **let**: May be used for declaration.
- **join**: May be used for expressions.
- **on**: May be used for expressions.
- **object**: May be used for expressions.
- **obj**: May be used for expressions.
- **box**: May be used for expressions.
- **record**: May be used for declaration.
- **safe**: May be used for declaration.
- **var**: May be used for declaration.
- **mut**: May be used for declaration.
- **val**: May be used for declaration.
- **with**: May be used for expressions.
- **by**: May be used for expressions.
- **go**: May be used for expressions.
- **dynamic**: May be used for declaration.
- **do**: May be used for expressions.
- **end**: May be used for expressions.
- **new**: May be used for expressions.
- **base**: May be used for expressions.
- **byte**: May be used for declarations.
- **bit**: May be used for declarations.
- **class**: May be used for declarations.
- **delegate**: May be used for declarations.
- **event**: May be used for declarations.
- **internal**: May be used for declarations.
- **case**: May be used for expressions.
- **null**: May be used for expressions.
- **nil**: May be used for expressions.
- **out**: May be used for declarations.
- **override**: May be used for declarations.
- **priv**: May be used for declarations.
- **private**: May be used for declarations.
- **visibility**: May be used for declarations.
- **visible**: May be used for declarations.
- **pub**: May be used for declarations.
- **public**: May be used for declarations.
- **ref**: May be used for declarations.
- **switch**: May be used for declarations.
- **using**: May be used for declarations.
- **virtual**: May be used for declarations.
- **volatile**: May be used for declarations.
- **thread**: May be used for declarations.
- **atomic**: May be used for declarations.
- **sync**: May be used for async.
- **send**: May be used for async.
- **ty**: May be used for declarations.
- **type**: May be used for declarations.
- **of**: May be used for expressions.
- **where**: May be used for expressions.
- **what**: May be used for expressions.
- **which**: May be used for expressions.
- **ok**: May be used for expressions.
- **not**: May be used for expressions.
- **fin**: May be used for expressions.
- **some**: May be used for expressions.

### Implicit Reserved Keywords
The capitalized version of every keyword is in of itself a reserved keyword unless it is already a non-reserved keyword (e.g., "Me"). For instance, "While" is a reserved keyword. "Event" is also a reserved keyword because "event" is a reserved keyword.