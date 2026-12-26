
import ply.yacc as yacc
from dataclasses import dataclass

# Get the token map from the lexer.  This is required.
from lang_lex import tokens

start = 'file'

precedence = (
    ('nonassoc', 'ID'),
    ('nonassoc', 'KEY_and', 'KEY_or'),
    ('nonassoc', 'LESSER', 'GREATER', 'EQUAL_EQUAL', 'LESSER_EQUAL', 'GREATER_EQUAL', 'NOT_EQUAL'),
    # TODO add the other operators
    ('right', 'DOT'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'ASTERICK', 'FORWARD_SLASH', 'PERCENT'),
    ('right', 'UMINUS', 'BANG'),
)

class Expr: pass

class Ty: pass

type_count = 10


@dataclass
class TyVar(Ty):
    id: int

    def __init__(self):
        global type_count
        self.id = type_count
        type_count += 1

# Type Constructor
# TODO generics
@dataclass
class TyCon(Ty):
    name: str


exit_id_count = 0
@dataclass
class ExitId:
    _id: int
    def __init__(self):
        global exit_id_count
        self._id = exit_id_count
        exit_id_count += 1

exit_scope_id = 0
@dataclass
class ExitScopeId:
    _id: int
    def __init__(self):
        global exit_scope_id
        self._id = exit_scope_id
        exit_scope_id += 1

@dataclass
class BinOp(Expr):
    left: Expr
    right: Expr
    op: str
    type: Ty

@dataclass
class DotOp(Expr):
    left: Expr
    right: Expr
    type: Ty

@dataclass
class UnaryOp(Expr):
    value: Expr
    op: str
    type: Ty

@dataclass
class IdExpr(Expr):
    value: str
    type: Ty

@dataclass
class Group(Expr):
    value: Expr
    type: Ty

@dataclass
class Number(Expr):
    value: str
    type: Ty

@dataclass
class String(Expr):
    value: str
    type: Ty

@dataclass
class Bool(Expr):
    value: bool
    type: TyCon

@dataclass
class StatementVariable:
    name: str
    type: Ty | None

@dataclass
class AssignmentStatement:
    lh_expr: StatementVariable
    rh_expr: Expr
    init: bool

@dataclass
class Return(Expr):
    expr: Expr | None
    type: TyCon

@dataclass
class ExprBlock(Expr):
    block: CodeBlock
    type: Ty
    # TODO add exit scope ID here when named blocks are done

def p_expr_block(p):
    'expression : code_block'
    block: CodeBlock = p[1]

    ty = None
    if block.tail == None and len(block.statements) == 0:
        ty = TyCon('Void')
    else:
        ty = TyVar()

    p[0] = ExprBlock(p[1], ty)

@dataclass
class CodeBlock:
    statements: StatementList
    tail: Expr | None

def p_code_tail(p):
    'code_block : L_CURLY CARET expression SEMICOLON R_CURLY'
    p[0] = CodeBlock([], p[3])

def p_code_block_tail(p):
    'code_block : L_CURLY statement_list CARET expression SEMICOLON R_CURLY'
    p[0] = CodeBlock(p[2], p[4])

def p_code_block(p):
    'code_block : L_CURLY statement_list R_CURLY'
    p[0] = CodeBlock(p[2], None)

def p_empty_block(p):
    'code_block : L_CURLY R_CURLY'
    p[0] = CodeBlock([], None)

def p_infer_assignment_statement(p):
    'statement : ID COLON EQUAL expression SEMICOLON'
    p[0] = AssignmentStatement(StatementVariable(p[1], TyVar()), p[4], True)

def p_assignment_statement(p):
    'statement : ID COLON ID EQUAL expression SEMICOLON'
    p[0] = AssignmentStatement(StatementVariable(p[1], TyCon(p[3])), p[5], True)

def p_reassignment_statement(p):
    'statement : ID EQUAL expression SEMICOLON'
    p[0] = AssignmentStatement(StatementVariable(p[1], TyVar()), p[3], False)



@dataclass
class Call(Expr):
    name: str
    type: Ty
    inputs: list[Expr]

def p_expr_call_empty(p):
    'expression : ID L_PAREN R_PAREN'
    p[0] = Call(p[1], TyVar(), [])

def p_expr_call_some(p):
    'expression : ID L_PAREN expression_list R_PAREN'
    p[0] = Call(p[1], TyVar(), p[3])

def p_expr_bang(p):
    'expression : BANG expression'
    p[0] = UnaryOp(p[2], p[1], TyVar())

def p_expr_uminus(p):
    'expression : MINUS expression %prec UMINUS'
    p[0] = UnaryOp(p[2], p[1], TyVar())

def p_binary_expression(p):
    '''expression : expression DOT expression
                | expression PLUS expression
                | expression MINUS expression
                | expression ASTERICK expression
                | expression KEY_and expression
                | expression KEY_or expression
                | expression FORWARD_SLASH expression
                | expression PERCENT expression
                | expression NOT_EQUAL expression
                | expression GREATER_EQUAL expression
                | expression LESSER_EQUAL expression
                | expression EQUAL_EQUAL expression
                | expression GREATER expression
                | expression LESSER expression'''

    if p[2] == '.':
        rh = p[3]
        rh.type = TyCon('Dot Identifier')

        p[0] = DotOp(p[1], rh, TyVar())
    else:
        p[0] = BinOp(p[1], p[3], p[2], TyVar())

def p_expr_num(p):
    'expression : NUMBER'
    ty = TyVar()
    p[0] = Number(p[1], ty)

def p_expr_str(p):
    'expression : STRING'
    (value, ty) = p[1]
    p[0] = String(value, TyCon(ty))

@dataclass
class Dot:
    lh: Expr
    rh: Expr
    ty: Ty

def p_expr_id(p):
    'expression : ID'
    p[0] = IdExpr(p[1], TyVar())

def p_expr_true(p):
    'expression : KEY_true'
    p[0] = Bool(True, TyCon('Bool'))

def p_expr_false(p):
    'expression : KEY_false'
    p[0] = Bool(False, TyCon('Bool'))

def p_factor_expr(p):
    'expression : L_PAREN expression R_PAREN'
    p[0] = Group(p[2], TyVar())

type StatementList = list[AssignmentStatement | Expr]

@dataclass
class WhileExpr(Expr):
    cond: Expr
    block: CodeBlock
    type: Ty
    exit_scope: ExitScopeId

def p_while_expr(p):
    'expression : KEY_while expression code_block'
    p[0] = WhileExpr(p[2], p[3], TyVar(), ExitScopeId())

@dataclass
class BreakExpr(Expr):
    expr: Expr | None
    type: Ty
    exit_id: ExitId

def p_break_expr(p):
    'expression : KEY_break expression'
    p[0] = BreakExpr(p[2], TyCon('Never'), ExitId())

def p_break_expr_empty(p):
    'expression : KEY_break'
    p[0] = BreakExpr(None, TyCon('Never'), ExitId())

@dataclass
class SkipExpr(Expr):
    type: Ty
    exit_id: ExitId

def p_skip_expr(p):
    'expression : KEY_skip'
    p[0] = SkipExpr(TyCon('Never'), ExitId())

@dataclass
class IfExpr(Expr):
    condition: Expr
    if_block: CodeBlock
    else_block: CodeBlock | None
    type: Ty

def p_if_expr(p):
    '''expression : KEY_if expression code_block
                  | KEY_if expression code_block KEY_else code_block'''
    if len(p) == 4:
        p[0] = IfExpr(p[2], p[3], None, TyVar())
    elif len(p) == 6:
        p[0] = IfExpr(p[2], p[3], p[5], TyVar())

def p_return_statement(p):
    'expression : KEY_ret expression'
    p[0] = Return(p[2], TyCon('Never'))

def p_return_void_statement(p):
    'expression : KEY_ret'
    p[0] = Return(None, TyCon('Never'))

def p_expr_statement(p):
    'statement : expression SEMICOLON'
    p[0] = p[1]

def p_statement_list(p):
    '''statement_list : statement
                      | statement_list statement'''
    
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = p[1] + [p[2]]

def p_expr_list_single(p):
    'expression_list : expression'
    p[0] = [p[1]]

def p_expr_list_multi(p):
    'expression_list : expression_list COMMA expression'
    p[0] = p[1] + [p[3]]

def p_param_list_single(p):
    'param_list : ID COLON ID'
    p[0] = [(p[1], TyCon(p[3]))]

def p_param_list_multi(p):
    'param_list : param_list COMMA ID COLON ID'
    p[0] = p[1] + [(p[3], TyCon(p[5]))]

@dataclass
class Function:
    name: str
    ty: TyCon
    statements: StatementList
    params: list[tuple[str, TyCon]]
    exit_scope: ExitScopeId
    exit_scope_mappings: dict[int, ExitScopeId]

def p_fn_name(p):
    'fn_name : KEY_fn ID'
    p[0] = p[2]

# All function permutations
def p_function_all_none(p):
    'function : fn_name L_PAREN R_PAREN L_CURLY R_CURLY SEMICOLON'
    p[0] = Function(p[1], TyCon('Void'), [], [], ExitScopeId(), {})

def p_function_some_params_none_ret_none_statement(p):
    'function : fn_name L_PAREN param_list R_PAREN L_CURLY R_CURLY SEMICOLON'
    p[0] = Function(p[1], TyCon('Void'), [], p[3], ExitScopeId(), {})

def p_function_none_params_some_ret_none_statement(p):
    'function : fn_name L_PAREN R_PAREN ID L_CURLY R_CURLY SEMICOLON'
    p[0] = Function(p[1], TyCon(p[4]), [], [], ExitScopeId(), {})

def p_function_some_params_some_ret_none_statement(p):
    'function : fn_name L_PAREN param_list R_PAREN ID L_CURLY R_CURLY SEMICOLON'
    p[0] = Function(p[1], TyCon(p[5]), [], p[3], ExitScopeId(), {})

def p_function_none_params_none_ret_some_statement(p):
    'function : fn_name L_PAREN R_PAREN L_CURLY statement_list R_CURLY SEMICOLON'
    p[0] = Function(p[1], TyCon('Void'), p[5], [], ExitScopeId(), {})

def p_function_some_params_none_ret_some_statement(p):
    'function : fn_name L_PAREN param_list R_PAREN L_CURLY statement_list R_CURLY SEMICOLON'
    p[0] = Function(p[1], TyCon('Void'), p[6], p[3], ExitScopeId(), {})

def p_function_none_params_some_ret_some_statement(p):
    'function : fn_name L_PAREN R_PAREN ID L_CURLY statement_list R_CURLY SEMICOLON'
    p[0] = Function(p[1], TyCon(p[4]), p[6], [], ExitScopeId(), {})

def p_function_all_some(p):
    'function : fn_name L_PAREN param_list R_PAREN ID L_CURLY statement_list R_CURLY SEMICOLON'
    p[0] = Function(p[1], TyCon(p[5]), p[7], p[3], ExitScopeId(), {})

@dataclass
class LangStruct:
    name: str
    items: list[tuple[str, TyCon]]

@dataclass
class LangFile:
    definitions: list[Function | LangStruct]

def p_field(p):
    'field_def : ID COLON ID SEMICOLON'
    p[0] = (p[1], TyCon(p[3]))

def p_field_list_single(p):
    'field_list : field_def'
    p[0] = [p[1]]

def p_struct_def(p):
    'struct_def : KEY_struct ID L_CURLY field_list R_CURLY SEMICOLON'
    p[0] = LangStruct(p[2], p[4])

def p_field_assign(p):
    'field_assign : ID DOT_EQUAL expression SEMICOLON'
    p[0] = (p[1], p[3])

def p_field_assign_list_single(p):
    'field_assign_list : field_assign'
    p[0] = [p[1]]

def p_field_assign_list_multi(p):
    'field_assign_list : field_assign_list field_assign'
    p[0] = p[1]
    p[0].append(p[2])

@dataclass
class StructInit(Expr):
    name: Expr
    field_assign_list: list[tuple[str, Expr]]
    type: Ty

def p_struct_init(p):
    'expression : expression L_CURLY field_assign_list R_CURLY'
    p[0] = StructInit(p[1], p[3], TyVar())

def p_field_list_multi(p):
    'field_list : field_list field_def'
    p[0] = p[1]
    p[0].append(p[2])

def p_file_single(p):
    '''file : struct_def
            | function'''
    p[0] = LangFile([p[1]])

def p_file_multi(p):
    '''file : file struct_def
            | file function'''
    p[0] = p[1]
    p[0].definitions.append(p[2])

# Error rule for syntax errors
def p_error(p):
    print("Unexpected item: ", p)
    raise Exception('Syntax error while building ast!')

# Build the parser
parser = yacc.yacc(debug=False)


