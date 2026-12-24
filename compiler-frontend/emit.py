from dataclasses import dataclass

from lang_yacc import AssignmentStatement, Bool, BreakExpr, Call, DotOp, Expr, ExprBlock, Function, IfExpr, LangFile, LangStruct, SkipExpr, WhileExpr, Return, StatementList, StatementVariable, String, StructInit, TyCon, BinOp, Number, Group, IdExpr

@dataclass
class StructInfo:
    size: int
    alignment: int
    # tuple of type name and field offset
    fields: dict[str, tuple[str, int]]

# registry of structure types
struct_types: dict[str, StructInfo] = {}

# map function variable names to types
# TODO make this per function safe
var_types: dict[str, str] = {}

def emit_file(ast: LangFile) -> str:
    output = []

    # output globals
    output.append('data $panicFlag = { w 0 }')

    # output cprintf intrinsic
    output.append('function $cprintf(l %fmt, w %item) {')
    output.append('@start')
    output.append('    call $printf(l %fmt, ..., w %item)')
    output.append('    ret')
    output.append('}')

    for item in ast.definitions:
        if isinstance(item, LangStruct):
            assert item.name not in struct_types
            assert item.name == 'Triple'
            struct_types[item.name] = StructInfo(
                12, 
                4, 
                { 'a': ('UInt32', 0), 'b': ('UInt32', 4), 'c': ('Bool', 8) }
            )

    # Emit Functions
    for definition in ast.definitions:
        if isinstance(definition, Function):
            emit_func(definition, output)
        elif isinstance(definition, LangStruct):
            emit_struct(definition, output)
        else:
            raise Exception('Unhandled definition')

    # Emit string constants
    global cstr_static_registry
    count = 0
    for s in cstr_static_registry:
        output.append('data $staticCStr_i{} = {{ b \"{}\", b 0 }}'.format(count, s))
        count += 1

    return '\n'.join(output)

def emit_struct(ast: LangStruct, output: list[str]):
    # TODO
    pass

# TODO get rid of this global variable. it's hideous
current_function: Function

# Preconditions:
# - All type variables must be set to type constants
# - Unique variable declarations
# - Variable declarations proceed assignments
# - Analysis must succeed
def emit_func(ast: Function, output: list[str]):
    global current_function
    current_function = ast
    if ast.name == 'main':
        assert ast.ty.name == 'Void'


    # Emit param to func header
    param_list_output = []
    for param in ast.params:
        (param_name, param_ty) = param
        if param_ty.name in ['UInt', 'Int', 'StaticCStr']:
            param_list_output.append('l %{}'.format(param_name))
        elif param_ty.name in ['UInt32', 'Int32', 'Bool']:
            param_list_output.append('w %{}'.format(param_name))
        elif param_ty.name in ['Void']:
            pass
        elif param_ty.name in ['Never']:
            # Early return because a function
            # with a never argument can never be called.
            # Ever.
            return
        else:
            raise Exception('Unexpected ty in params')

    param_list_output_str = ', '.join(param_list_output)

    # Output Function header
    if ast.ty.name in ['UInt', 'Int']:
        output.append('export function l ${}({}) {{'.format(ast.name, param_list_output_str))
    elif ast.ty.name in ['UInt32', 'Int32']:
        output.append('export function w ${}({}) {{'.format(ast.name, param_list_output_str))
    elif ast.ty.name in ['Void', 'Never']:
        output.append('export function ${}({}) {{'.format(ast.name, param_list_output_str))
    else:
        raise Exception('unexpceted return type')



    output.append('@start')

    # Return value may be left uninitialized if a panic occurs.
    # Therefore we initialize the return temporary to zero here.
    if ast.ty.name in ['UInt', 'Int', 'StaticCStr']:
        output.append('%tmp_ret =l copy 0')
    elif ast.ty.name in ['UInt32', 'Int32', 'Bool']:
        output.append('%tmp_ret =w copy 0')
    elif ast.ty.name in ['Void', 'Never']:
        # Does not return a temporary in this case
        pass

    # Emit argument local variables
    for param in ast.params:
        (param_name, param_ty) = param
        if param_ty.name in ['UInt', 'Int', 'StaticCStr']:
            output.append('    %{}_StackPtr =l alloc8 8'.format(param_name))
            output.append('    storel %{}, %{}_StackPtr'.format(param_name, param_name))
        elif param_ty.name in ['UInt32', 'Int32', 'Bool']:
            output.append('    %{}_StackPtr =l alloc4 4'.format(param_name))
            output.append('    storew %{}, %{}_StackPtr'.format(param_name, param_name))
        elif param_ty.name in ['Void']:
            # TODO handle alignment of void type
            # We still need to emit a stack pointer
            # because you can get the address of a local variable.
            output.append('    %{}_StackPtr =l alloc4 0'.format(param_name))
        else:
            raise Exception('Unexpected ty in params')

    # Emit local variables
    global var_types
    var_types = {}

    # Functions can't have tail expressions
    emit_statement_list(ast.statements, None, output)

    output.append('@fn_end')

    # Entry function
    if ast.name == 'main':

        panic_flag_val_id = make_anon()
        output.append('    %anon_i{} =w loadw $panicFlag'.format(panic_flag_val_id))
        output.append('    jnz %anon_i{}, @print_panic, @end_print_panic'.format(panic_flag_val_id))
        output.append('@print_panic')
        terminated_msg = make_static_cstr('Program terminated unexpectedly!\\n')
        output.append('    call $printf(l $staticCStr_i{}, ...)'.format(terminated_msg))
        output.append('@end_print_panic')

    # Inject a return if we don't return anything
    if ast.ty.name in ['Void', 'Never']:
        output.append('    ret')
    else:
        output.append('    ret %tmp_ret')
    output.append('}')

# Emit Statements in a block
def emit_statement_list(statements: StatementList, tail: Expr | None, output) -> str:
    global var_types

    for statement in statements:
        if isinstance(statement, AssignmentStatement):
            if statement.init:
                # Emit local variable
                assert isinstance(statement.lh_expr.type, TyCon) # True if analysis succeeded
                var_types[statement.lh_expr.name] = statement.lh_expr.type.name
                if statement.lh_expr.type.name in ['UInt', 'Int', 'StaticCStr']:
                    output.append('    %{}_StackPtr =l alloc8 8'.format(statement.lh_expr.name))
                elif statement.lh_expr.type.name in ['UInt32', 'Int32', 'Bool']:
                    output.append('    %{}_StackPtr =l alloc4 4'.format(statement.lh_expr.name))
                elif statement.lh_expr.type.name in struct_types:
                    # Output a stack ptr with custom allocation size for struct
                    struct_ty_name = statement.lh_expr.type.name 
                    assert struct_ty_name in struct_types
                    struct_info = struct_types[struct_ty_name]
                    if struct_info.alignment == 4:
                        output.append('    %{}_StackPtr =l alloc4 {}'.format(statement.lh_expr.name, struct_info.size))
                    elif struct_info.alignment == 8:
                        output.append('    %{}_StackPtr =l alloc8 {}'.format(statement.lh_expr.name, struct_info.size))
                    else:
                        raise Exception('unexpected alignment')
                elif statement.lh_expr.type.name in ['Void']:
                    # You can still take the address of a void value.
                    output.append('    %{}_StackPtr =l alloc4 0'.format(statement.lh_expr.name))
                elif statement.lh_expr.type.name in ['Never']:
                    # A variable that is never will never be assigned a value.
                    # Therefore you cannot take the address of it during emission.
                    # Therefore it doesn't need a stack pointer variable.
                    pass
                else:
                    print(statement.lh_expr)
                    raise Exception('unsupported emission type')

            tmp = emit_expr(statement.rh_expr, output)
            # Check for never type
            rh_expr_ty = statement.rh_expr.type # type: ignore
            assert isinstance(rh_expr_ty, TyCon)
            if rh_expr_ty.name == 'Never':
                # Stop emitting statements or even the tail expression
                return 'Never'

            # Store the final expression value into the assigned variable
            ty_name = var_types[statement.lh_expr.name]
            if ty_name in ['UInt', 'Int', 'StaticCStr']:
                output.append('    storel {}, %{}_StackPtr'.format(tmp, statement.lh_expr.name))
            elif ty_name in ['UInt32', 'Int32', 'Bool']:
                output.append('    storew {}, %{}_StackPtr'.format(tmp, statement.lh_expr.name))
            elif ty_name in struct_types:
                # Copy pointer from expression
                raise Exception('Handle field copying')
            elif ty_name in ['Void']:
                # Do nothing
                pass
            else:
                raise Exception('unhandled ty')
        elif isinstance(statement, Expr):
            # discard temp
            _ = emit_expr(statement, output)

            # Do not continue emitting statements if never
            expr_ty = statement.type # type: ignore
            assert isinstance(expr_ty, TyCon)
            if expr_ty.name == 'Never':
                # Stop emitting statements or even the tail expression
                return 'Never'
        else:
            print(statement)
            raise Exception('unhandled ty')

    if tail != None:
        return emit_expr(tail, output)
    else:
        return 'Void'
        
# Make an anonymous temporary
anon_count = -1
def make_anon() -> int:
    global anon_count
    anon_count += 1
    return anon_count

# Make a block label
label_count = -1
def make_label_id() -> int:
    global label_count
    label_count += 1
    return label_count

# Make a c string static const
cstr_static_registry = []
def make_static_cstr(val: str):
    global cstr_static_registry
    cstr_static_registry.append(val)
    return len(cstr_static_registry) - 1

NUMERIC_TYPES = [
    'UInt',
    'Int', 
    'UInt32',
    'Int32'
]

gl_map_exit_scope_id_to_end_label_id: dict[int, int] = {}

def emit_expr(node, output: list[str]) -> str:
    global current_function # TODO don't use global

    if isinstance(node, ExprBlock):
        return emit_statement_list(node.block.statements, node.block.tail, output)
    elif isinstance(node, BinOp):
        assert node.left.type.name == node.right.type.name # type: ignore
        numeric_operands = node.left.type.name in NUMERIC_TYPES and node.right.type.name in NUMERIC_TYPES # type: ignore
        bool_operands = node.left.type.name == 'Bool' and node.right.type.name == 'Bool' # type: ignore
        operand_ty: TyCon = node.left.type # type: ignore

        # Map node operator to qbe operator
        qbe_op = None
        if node.op == '+':
            qbe_op = 'add'
            assert numeric_operands
        elif node.op == '*':
            qbe_op = 'mul'
            assert numeric_operands
        elif node.op == '-':
            qbe_op = 'sub'
            assert numeric_operands
        elif node.op == '/':
            qbe_op = 'div'
            assert numeric_operands
        elif node.op == '%':
            qbe_op = 'rem'
            assert numeric_operands
        elif node.op == 'and':
            qbe_op = 'and'
            assert bool_operands
        elif node.op == 'or':
            qbe_op = 'or'
            assert bool_operands
        elif node.op == '==':
            # TODO handle overloaded equal operator
            if operand_ty.name in ['Bool', 'Int32', 'UInt32']:
                qbe_op = 'ceqw'
            elif operand_ty.name in ['Int', 'UInt']:
                qbe_op = 'ceql'
            else:
                raise Exception('unhandled')
        elif node.op == '!=':
            # TODO handle overloaded equal operator
            qbe_op = 'ne'
        elif node.op in ['<=', '<', '>=', '>']:
            # TODO handle float types here
            cmp_dict = {'<=': 'le', '<': 'lt', '>=': 'ge', '>': 'gt'}
            cmp_component = cmp_dict[node.op]
            size_dict = {'Int': 'l', 'Int32': 'w', 'UInt': 'l', 'UInt32': 'w'}
            size_component = size_dict[operand_ty.name]
            signed_dict = {'Int': 's', 'Int32': 's', 'UInt': 'u', 'UInt32': 'u'}
            signed_component = signed_dict[operand_ty.name]
            qbe_op = 'c' + signed_component + cmp_component + size_component
        else: 
            raise Exception('unsupported operator')
        assert qbe_op != None

        ty_name = node.type.name # type: ignore

        # Output operand expression instructions
        # Early return if expression value is never
        lh_expr = emit_expr(node.left, output)
        if node.left.type.name == 'Never': # type: ignore
            return 'Never'

        rh_expr = emit_expr(node.right, output)
        if node.right.type.name == 'Never': # type: ignore
            return 'Never'


        # TODO Check if overflow occurs before attempting operation when numeric
        # if node.op in ['+', '-', '/', '*']:
            # emit_overflow_underflow_test(node.op, operand_ty, output, lh_expr, rh_expr)

        # Output instruction for binary operation
        anon_id = make_anon()

        if ty_name in ['UInt', 'Int']:
            output.append('    %anon_i{} =l {} {}, {}'.format(anon_id, qbe_op, lh_expr, rh_expr))
        elif ty_name in ['Int32', 'UInt32']:
            output.append('    %anon_i{} =w {} {}, {}'.format(anon_id, qbe_op, lh_expr, rh_expr))
        elif ty_name in ['Bool']:
            output.append('    %anon_i{} =w {} {}, {}'.format(anon_id, qbe_op, lh_expr, rh_expr))
        else:
            raise Exception('unhandled type')

        return '%anon_i{}'.format(anon_id)
    elif isinstance(node, Bool):
        assert node.type.name == 'Bool'
        if node.value == True:
            return '1'
        else:
            return '0'
    elif isinstance(node, String):
        ty_name = node.type.name # type: ignore
        assert ty_name == 'StaticCStr'

        return '$staticCStr_i' + str(make_static_cstr(node.value))
    elif isinstance(node, BreakExpr):
        if node.expr != None:
            raise Exception('Unsupported at this time')
        else:
            exit_scope = current_function.exit_scope_mappings[node.exit_id._id]
            end_label_id = gl_map_exit_scope_id_to_end_label_id[exit_scope._id]
            output.append('    jmp @while_end_i{}'.format(end_label_id))
            break_label_id = make_label_id()
            output.append('@break_i{}'.format(break_label_id))
            return 'Never'
    elif isinstance(node, SkipExpr):
        exit_scope = current_function.exit_scope_mappings[node.exit_id._id]
        end_label_id = gl_map_exit_scope_id_to_end_label_id[exit_scope._id]
        output.append('    jmp @while_start_i{}'.format(end_label_id))
        break_label_id = make_label_id()
        output.append('@continue_i{}'.format(break_label_id))
        return 'Never'

    elif isinstance(node, Return):
        if node.expr != None:
            tmp = emit_expr(node.expr, output)
            expr_ty = node.expr.type # type: ignore
            assert isinstance(expr_ty, TyCon)
            if expr_ty.name == 'Never':
                # Early return if expression is never
                return 'Never'
            elif expr_ty.name in ['UInt', 'Int', 'StaticCStr']:
                output.append('    %tmp_ret =l copy {}'.format(tmp))
            elif expr_ty.name in ['UInt32', 'Int32', 'Bool']:
                output.append('    %tmp_ret =w copy {}'.format(tmp))
            elif expr_ty.name in ['Void']:
                # do nothing
                pass
            else:
                raise Exception('unhandled return type')
            output.append('    jmp @fn_end')
            return 'Never'
        else:
            output.append('    jmp @fn_end')
            return 'Never'

    elif isinstance(node, Number):
        assert node.type.name in ['UInt', 'Int', 'UInt32'] # type: ignore
        ty_name = node.type.name # type: ignore
        return str(node.value)
    elif isinstance(node, Group):
        # No need to return early if inner expression is Never
        # We don't do any extra instructions for Group
        return emit_expr(node.value, output)
    elif isinstance(node, IdExpr):
        ty_name = node.type.name # type: ignore

        # We should never need to emit an ID expression
        # if it is never
        assert ty_name != 'Never'

        if ty_name in ['UInt', 'Int', 'StaticCStr']:
            anon_id = make_anon()
            output.append('    %anon_i{} =l loadl %{}_StackPtr'.format(anon_id, node.value))
            return '%anon_i{}'.format(anon_id)
        elif ty_name in ['Int32', 'UInt32', 'Bool']:
            anon_id = make_anon()
            output.append('    %anon_i{} =w loadw %{}_StackPtr'.format(anon_id, node.value))
            return '%anon_i{}'.format(anon_id)
        elif ty_name in struct_types:
            return '%{}_StackPtr'.format(node.value)
        elif ty_name in ['Void']: # size zero case
            return 'Void'
        else:
            print(node)
            raise Exception('unhandled type')
    elif isinstance(node, WhileExpr):

        assert node.block.tail == None
        label_id = make_label_id()
        gl_map_exit_scope_id_to_end_label_id[node.exit_scope._id] = label_id
        output.append('@while_start_i{}'.format(label_id))
        cond_expr = emit_expr(node.cond, output)
        # Don't emit rest of code if condition never resolves
        if node.cond.type.name == 'Never': # type: ignore
            return 'Never'
        output.append('    jnz {}, @while_body_start_i{}, @while_end_i{}'.format(cond_expr, label_id, label_id))
        output.append('@while_body_start_i{}'.format(label_id))
        emit_statement_list(node.block.statements, None, output)
        output.append('    jmp @while_start_i{}'.format(label_id))
        output.append('@while_end_i{}'.format(label_id))

        return 'Never'
    elif isinstance(node, IfExpr):
        assert node.condition.type.name in ['Bool', 'Never'] # type: ignore

        condition = emit_expr(node.condition, output)

        # Do not want to emit rest of if expression when condition is never
        if node.condition.type.name == 'Never': # type: ignore
            return 'Never'

        # id for emitting jump labels in if expression
        label_id = make_label_id()


        # id for output tmp
        output_tmp = None
        if node.type.name not in ['Void', 'Never']: # type: ignore
            output_tmp = '%anon_i{}'.format(make_anon())
        else:
            output_tmp = node.type.name # type: ignore

        output_ty: str = node.type.name # type: ignore
        if node.else_block != None:

            output.append('    jnz {}, @if_i{}, @else_i{}'.format(condition, label_id, label_id))
            output.append('@if_i{}'.format(label_id))
            if_block_output = emit_statement_list(node.if_block.statements, node.if_block.tail, output)
            if node.if_block.tail != None:
                if output_ty in ['UInt', 'Int', 'StaticCStr']:
                    output.append('    {} =l copy {}'.format(output_tmp, if_block_output))
                elif output_ty in ['UInt32', 'Int32', 'Bool']:
                    output.append('    {} =w copy {}'.format(output_tmp, if_block_output))
                elif output_ty in ['Void', 'Never']:
                    # Do nothing. We aren't storing any output
                    pass
                else:
                    raise Exception('Unhandled if block type')

            output.append('    jmp @end_if_i{}'.format(label_id))
            output.append('@else_i{}'.format(label_id))
            else_block_output = emit_statement_list(node.else_block.statements, node.else_block.tail, output)
            if node.else_block.tail != None:
                if output_ty in ['UInt', 'Int', 'StaticCStr']:
                    output.append('    {} =l copy {}'.format(output_tmp, else_block_output))
                elif output_ty in ['UInt32', 'Int32', 'Bool']:
                    output.append('    {} =w copy {}'.format(output_tmp, else_block_output))
                elif output_ty in ['Void', 'Never']:
                    # Do nothing. We aren't storing any output
                    pass
                else:
                    raise Exception('Unhandled if block type')

        else:
            # The if block can't possibly evaluate to anything
            # other than void or never.
            # An else block is required for that.

            if node.if_block.tail != None:
                assert node.if_block.tail.type.name in ['Never', 'Void'] # type: ignore

            output.append('    jnz {}, @if_i{}, @end_if_i{}'.format(condition, label_id, label_id))
            output.append('@if_i{}'.format(label_id))

            # Discard output
            _ = emit_statement_list(node.if_block.statements, node.if_block.tail, output)

        output.append('@end_if_i{}'.format(label_id))

        return output_tmp

    elif isinstance(node, Call):
        ty_name = node.type.name # type: ignore

        # Emit for each call expression
        input_emissions = []
        for input in node.inputs:
            emission = emit_expr(input, output)
            input_ty_name = input.type.name # type: ignore

            call_ty = None
            if input_ty_name in ['Never']:
                # Do not emit rest of expressions and call instruction
                # if expression is never
                return 'Never'
            elif input_ty_name in ['UInt', 'Int', 'StaticCStr']:
                call_ty = 'l'
            elif input_ty_name in ['UInt32', 'Int32', 'Bool']:
                call_ty = 'w'
            elif input_ty_name in ['Void']:
                call_ty = 'Void'
            else:
                raise Exception('unexepected call type')

            if call_ty != 'Void':
                # Skip if void
                input_emissions.append(
                    call_ty + ' ' + emission
                )
        args_emission = ', '.join(input_emissions)

        # Output function call
        if node.name == 'panic':
            # Print message and set panic flag
            # overload function call for panics
            output.append('    call $printf({}, ...)'.format(args_emission))
            output.append('    storew 1, $panicFlag')
            output.append('    jmp @fn_end')

            return 'Never'
        elif ty_name in ['UInt', 'Int']:
            anon_id = make_anon()
            output.append('    %anon_i{} =l call ${}({})'.format(anon_id, node.name, args_emission))

            # Jump to function end if panic flag set
            panic_flag_val_id = make_anon()
            output.append('    %anon_i{} =w loadw $panicFlag'.format(panic_flag_val_id))
            label_id = make_label_id()
            output.append('    jnz %anon_i{}, @fn_end, @no_panic_i{}'.format(panic_flag_val_id, label_id))
            output.append('@no_panic_i{}'.format(label_id))

            return '%anon_i{}'.format(anon_id)
        elif ty_name in ['UInt32', 'Int32']:
            anon_id = make_anon()
            output.append('    %anon_i{} =w call ${}({})'.format(anon_id, node.name, args_emission))

            # Jump to function end if panic flag set
            panic_flag_val_id = make_anon()
            output.append('    %anon_i{} =w loadw $panicFlag'.format(panic_flag_val_id))
            label_id = make_label_id()
            output.append('    jnz %anon_i{}, @fn_end, @no_panic_i{}'.format(panic_flag_val_id, label_id))
            output.append('@no_panic_i{}'.format(label_id))

            return '%anon_i{}'.format(anon_id)
        elif ty_name in ['Void', 'Never']:
            # Do not store any output from the function call
            output.append('    call ${}({})'.format(node.name, args_emission))

            # Jump to function end if panic flag set
            panic_flag_val_id = make_anon()
            output.append('    %anon_i{} =w loadw $panicFlag'.format(panic_flag_val_id))
            label_id = make_label_id()
            output.append('    jnz %anon_i{}, @fn_end, @no_panic_i{}'.format(panic_flag_val_id, label_id))
            output.append('@no_panic_i{}'.format(label_id))

            return ty_name
        else:
            print('ty: ' + str(ty_name))
            raise Exception('unexepected call type')

    elif isinstance(node, StructInit):
        assert isinstance(node.type, TyCon)

        # Maps the field name 
        # to the value for initialization.
        # We defer this to handle the never case
        field_value_tmp_map: dict[str, str] = {}

        # Emit expressions
        for item in node.field_assign_list:
            (field_name, assignment_expr) = item
            field_value_tmp = emit_expr(assignment_expr, output)

            # Early return when never.
            # The following expressions should not be processed.
            if assignment_expr.type.name == 'Never': # type: ignore
                return 'Never'

            field_value_tmp_map[field_name] = field_value_tmp

        struct_ty_name = node.type.name

        output_tmp = make_anon()

        # Allocate space for structure
        assert struct_ty_name in struct_types
        struct_info = struct_types[struct_ty_name]
        if struct_info.alignment == 4:
            output.append('    %anon_i{} =l alloc4 {}'.format(output_tmp, struct_info.size))
        elif struct_info.alignment == 8:
            output.append('    %anon_i{} =l alloc8 {}'.format(output_tmp, struct_info.size))
        else:
            raise Exception('unexpected alignment')

        # Write to field addresses
        for item in node.field_assign_list:
            (field_name, _) = item
            field_value_tmp = field_value_tmp_map[field_name]

            field_address_tmp_id = make_anon()

            assert field_name in struct_info.fields
            (field_ty_name, field_offset) = struct_info.fields[field_name]

            # Obtain field address
            output.append('    %anon_i{} =l add {}, %anon_i{}'.format(field_address_tmp_id, field_offset, output_tmp))

            # Write expression value to field address
            if field_ty_name in ['UInt', 'Int']:
                output.append('    storel {}, %anon_i{}'.format(field_value_tmp, field_address_tmp_id))
            elif field_ty_name in ['UInt32', 'Int32', 'Bool']:
                output.append('    storew {}, %anon_i{}'.format(field_value_tmp, field_address_tmp_id))
            else: 
                raise Exception('field type not handled')

        return '%anon_i{}'.format(output_tmp)

    elif isinstance(node, DotOp):
        assert isinstance(node.type, TyCon)
        assert isinstance(node.left.type, TyCon) # type: ignore
        lh_ty_name = node.left.type.name # type: ignore
        lh_expr_tmp = emit_expr(node.left, output)

        if isinstance(node.right, IdExpr):
            # right-hand expression should not be Never
            # We should have early returned at this point

            rh_field_name = node.right.value
            assert lh_ty_name in struct_types
            struct_info = struct_types[lh_ty_name]

            # Retrieve the field offset
            assert rh_field_name in struct_info.fields
            (_, field_offset) = struct_info.fields[rh_field_name]

            # if type is struct, the lh expression temporary will be a struct pointer

            # Obtain address of field
            field_address_tmp_id = make_anon()
            output.append('    %anon_i{} =l add {}, {}'.format(field_address_tmp_id, lh_expr_tmp, field_offset))

            field_val_tmp_id = make_anon()
            # Load value into new temporary
            if node.type.name in ['UInt', 'Int']:
                output.append('    %anon_i{} =l loadl %anon_i{}'.format(field_val_tmp_id, field_address_tmp_id))
            elif node.type.name in ['UInt32', 'Int32', 'Bool']:
                output.append('    %anon_i{} =w loadw %anon_i{}'.format(field_val_tmp_id, field_address_tmp_id))
            else:
                raise Exception('unexected field access type')

            return '%anon_i{}'.format(field_val_tmp_id)
        elif isinstance(node.right, Call):
            # remember to handle never type
            raise Exception('Methods not supported at this time')
        else:
            raise Exception('bad rh expr type in dot operator')

        


        
    print(node)
    raise Exception('unhandled expression')

# def emit_overflow_underflow_test(op: str, operand_ty: TyCon, output: list[str], lh_expr: str, rh_expr: str):
#     assert op in ['+', '-', '/', '*']

#     MAX_UINT_STR = '18446744073709551615'
#     MAX_INT_STR = '9223372036854775807'
#     MIN_INT_STR = '-9223372036854775808'
#     MAX_UINT32_STR = '4294967295'
#     # TODO define this constant only once
#     overflow_msg_id = make_static_cstr('Overflow encountered!\\n')
#     if op == '+':
#         if operand_ty.name == 'UInt':
#             leftover_anon_id = make_anon()
#             output.append('    %anon_i{} =l sub {}, {}'.format(leftover_anon_id, MAX_UINT_STR, rh_expr))
#             cmp_anon_id = make_anon()
#             output.append('    %anon_i{} =w cugtl {}, %anon_i{}'.format(cmp_anon_id, lh_expr, leftover_anon_id))

#             # Overflow branching
#             overflow_label_id = make_label_id()
#             output.append('    jnz %anon_i{}, @overflow_start_i{}, @overflow_end_i{}'.format(cmp_anon_id, leftover_anon_id, leftover_anon_id))
#             output.append('@overflow_start_i{}'.format(overflow_label_id))
#             output.append('    call $cprintf(l $staticCStr_i{}, w 0)'.format(overflow_msg_id))
#             output.append('    storew 1, $panicFlag')
#             output.append('    jmp @fn_end')
#             output.append('@overflow_end_i{}'.format(overflow_label_id))
#         elif operand_ty.name == 'UInt32':
#             leftover_anon_id = make_anon()
#             output.append('    %anon_i{} =w sub {}, {}'.format(leftover_anon_id, MAX_UINT32_STR, rh_expr))
#             cmp_anon_id = make_anon()
#             output.append('    %anon_i{} =w cugtw {}, %anon_i{}'.format(cmp_anon_id, lh_expr, leftover_anon_id))

#             # Overflow branching
#             overflow_label_id = make_label_id()
#             output.append('    jnz %anon_i{}, @overflow_start_i{}, @overflow_end_i{}'.format(cmp_anon_id, leftover_anon_id, leftover_anon_id))
#             output.append('@overflow_start_i{}'.format(overflow_label_id))
#             output.append('    call $cprintf(l $staticCStr_i{}, w 0)'.format(overflow_msg_id))
#             output.append('    storew 1, $panicFlag')
#             output.append('    jmp @fn_end')
#             output.append('@overflow_end_i{}'.format(overflow_label_id))
#         elif operand_ty.name == 'Int':
#             first_cmp_anon_id = make_anon()
#             max_leftover_anon_id = make_anon()
#             second_cmp_anon_id = make_anon()
#             cmp_anon_id = make_anon()
#             output.append('    %anon_i{} =w csgtl {}, 0'.format(first_cmp_anon_id, rh_expr))
#             output.append('    %anon_i{} =l sub {}, {}'.format(max_leftover_anon_id, MAX_INT_STR, rh_expr))
#             output.append('    %anon_i{} =w csgtl {}, %anon_id{}'.format(second_cmp_anon_id, lh_expr, max_leftover_anon_id))
            
#             raise Exception('TODO')
#         elif operand_ty.name == 'Int32':
#             raise Exception('TODO')
#         else:
#             raise Exception('TODO')
#     elif op == '-':
#         raise Exception('TODO')
#     elif op == '/':
#         raise Exception('TODO')
#     elif op == '*':
#         raise Exception('TODO')
#     else:
#         raise Exception('Unhandled operation')