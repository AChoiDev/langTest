from dataclasses import dataclass
import typing
from errors import errors

from lang_yacc import AssignmentStatement, Bool, BreakExpr, Call, DotOp, ExitId, ExitScopeId, Expr, ExprBlock, LangFile, IfExpr, LangStruct, SkipExpr, WhileExpr, Return, StatementList, StatementVariable, String, StructInit, TyVar, BinOp, Number, Group, TyCon, Ty, Function, IdExpr
from never_analysis import gl_deferred_never_vars, propagate_never_for_fn
from ty_resolver import TypeResolver

@dataclass
class FnMeta:
    return_ty: TyCon
    params: list[TyCon]

METHOD_TABLE: dict[str, dict[str, FnMeta]] = {
    'UInt': {
        'divCeil': FnMeta(TyCon('UInt'), [TyCon('UInt')])
    },
    'Int': {
        'divCeil': FnMeta(TyCon('Int'), [TyCon('Int')])
    },
}


@dataclass
class FuncMeta:
    name: str
    return_ty: TyCon
    params: list[tuple[str, TyCon]]

def analyze(ast: LangFile):

    # create type and func table
    func_table: dict[str, FuncMeta] = {}
    struct_table: dict[str, LangStruct] = {}
    for definition in ast.definitions:
        if isinstance(definition, Function):
            if definition.name in func_table:
                raise Exception('func duplicate found')
            func_table[definition.name] = FuncMeta(
                definition.name, definition.ty, definition.params
            )
        elif isinstance(definition, LangStruct):
            if definition.name in struct_table:
                raise Exception('func duplicate found')
            struct_table[definition.name] = definition

    # Inject intrinsic functions
    func_table['panic'] = FuncMeta(
        'panic',
        TyCon('Never'),
        [('msg', TyCon('StaticCStr'))]
    )
    func_table['cprintf'] = FuncMeta(
        'cprintf',
        TyCon('Void'),
        [
            ('fmt', TyCon('StaticCStr')), 
            ('item', TyCon('UInt32'))
        ]
    )

    # analyze each function separately
    for definition in ast.definitions:
        if isinstance(definition, Function):
            analyze_fn(definition, func_table, struct_table)

    # TODO analyze structs

def analyze_fn(ast: Function, func_table: dict[str, FuncMeta], struct_table: dict[str, LangStruct]):
    global errors
    global gl_deferred_never_vars

    exit_scope_mapping: dict[int, ExitScopeId] = {}
    resolver = TypeResolver()

    default_constraints = []

    # Reset deferred never vars global
    gl_deferred_never_vars = set()

    # Constraints processed from the dot operator
    dot_op_constraints: list[tuple[Expr, TyVar, Expr]] = []

    @dataclass
    class Scope:
        category: str
        variables: dict[str, TyVar]
        has_break: bool

        type: Ty | None
        exit_scope: ExitScopeId | None

    # Invariant: every variable name is unique within the stack
    # This may be relaxed in the future
    scope_stack: list[Scope] = []

    def mark_scope_start(category: str, ty: Ty | None, exit_scope: ExitScopeId | None):
        scope_stack.append(Scope(category, {}, False, ty, exit_scope))

    def mark_scope_end() -> Scope:
        return scope_stack.pop()

    def get_var(name: str) -> TyVar | None:
        for scope in reversed(scope_stack):
            val = scope.variables.get(name)
            if val != None:
                return val

        return None

    def add_var(name: str) -> TyVar:
        assert get_var(name) == None
        val = TyVar()
        scope_stack[-1].variables[name] = val
        return val

    mark_scope_start('fn', None, ast.exit_scope)

    def get_current_loop() -> Scope | None:
        for scope in reversed(scope_stack):
            if scope.category in ['loop', 'for', 'while']:
                return scope

        return None

    # Analyse parameter list
    for param in ast.params:
        var_name = param[0]
        ty = param[1]
        assert isinstance(ty, TyCon)

        ty_var = add_var(var_name)

        # TODO add a constraint here between default value and var type

        resolver.unify(ty, ty_var)

    # Initialize type inference metadata
    def traverse(node):

        if isinstance(node, Function):
            if node.ty.name == 'Never':
                errors.append('Never types are not supported in return values yet')
            for statement in node.statements:
                traverse(statement)
        elif isinstance(node, Return):
            # return expression must match type of function's return type
            if node.expr != None:
                if ast.ty.name != 'Never':
                    resolver.unify(node.expr.type, ast.ty) # type: ignore
                traverse(node.expr)
            else:
                resolver.unify(ast.ty, TyCon('Void'))
        elif isinstance(node, AssignmentStatement):
            var_name = node.lh_expr.name

            # Add variable to function variable table

            if node.init:
                if get_var(var_name) == None:
                    add_var(var_name)
                else:
                    errors.append('Variable \"{}\" already defined in scope!'.format(var_name))

            ty_var = get_var(var_name)
            if ty_var != None:
                resolver.unify(ty_var, node.rh_expr.type) # type: ignore

                # Check explicit type declaration
                if node.lh_expr.type != None:
                    # TODO handle types that are never wrappers/aliases
                    if isinstance(node.lh_expr.type, TyCon) and node.lh_expr.type.name == 'Never':
                        gl_deferred_never_vars.add(var_name)
                        print(gl_deferred_never_vars)
                    else:
                        resolver.unify(node.lh_expr.type, ty_var)
            else:
                errors.append('Variable \"{}\" not defined in scope!'.format(var_name))

            # Regardless of errors, we want to traverse the rh expression
            traverse(node.rh_expr)

        elif isinstance(node, DotOp):
            assert isinstance(node.right, IdExpr) or isinstance(node.right, Call)
            assert isinstance(node.type, TyVar)

            traverse(node.left)

            # Defer the dot op constraints
            if isinstance(node.right, IdExpr):
                dot_op_constraints.append((node.left, node.type, node.right))
            elif isinstance(node.right, Call):
                dot_op_constraints.append((node.left, node.type, node.right))
                # Still traverse call's parameters
                for input in node.right.inputs:
                    traverse(input)
            else:
                errors.append('Unsupported righthand expression for dot operator')
            
        elif isinstance(node, BinOp):

            if node.op in ['+', '-', '/', '*', '%']:
                resolver.unify(node.type, node.left.type) # type: ignore
                resolver.unify(node.type, node.right.type) # type: ignore
            elif node.op in ['==', '!=', '<', '>', '<=', '>=']:
                resolver.unify(node.left.type, node.right.type) # type: ignore
                resolver.unify(node.type, TyCon('Bool'))
            else:
                raise Exception('Unhandled operator')
            traverse(node.left)
            traverse(node.right)
        elif isinstance(node, String):
            pass
        elif isinstance(node, Number):
            if type(node.type) == TyVar:
                default_constraints.append((node.type, TyCon('Int')))
        elif isinstance(node, Bool):
            pass
        elif isinstance(node, Group):
            resolver.unify(node.type, node.value.type) # type: ignore
            traverse(node.value)
        elif isinstance(node, IdExpr):
            if node.value == 'Void':
                resolver.unify(node.type, TyCon('Void'))
                return

            decl_ty = get_var(node.value)
            if decl_ty != None:
                resolver.unify(decl_ty, node.type)
            else:
                errors.append('Declaration missing for {}'.format(node.value))
        elif isinstance(node, IfExpr):
            resolver.unify(node.condition.type, TyCon('Bool')) # type: ignore
            traverse(node.condition)

            mark_scope_start('if_block', node.type, None)
            for statement in node.if_block.statements:
                traverse(statement)

            if node.if_block.tail != None:
                traverse(node.if_block.tail)
                resolver.unify(node.type, node.if_block.tail.type) # type: ignore
            else:
                resolver.unify(node.type, TyCon('Void'))
            mark_scope_end()
                
            if node.else_block != None:
                mark_scope_start('else_block', node.type, None)
                for statement in node.else_block.statements:
                    traverse(statement)
                if node.else_block.tail != None:
                    traverse(node.else_block.tail)
                    resolver.unify(node.type, node.else_block.tail.type) # type: ignore
                else:
                    resolver.unify(node.type, TyCon('Void'))
                mark_scope_end()
            else:
                # No else block means this node can only be void or never
                resolver.unify(node.type, TyCon('Void'))
        elif isinstance(node, Call):
            func = func_table.get(node.name)
            assert func != None
            assert len(func.params) == len(node.inputs)

            # return type must match call type
            resolver.unify(node.type, func.return_ty)

            # Iterate through params
            # Apply constraint from inputs to param types
            for i in range(len(node.inputs)):
                input_expr = node.inputs[i]
                (_, param_ty) = func.params[i]
                traverse(input_expr)
                resolver.unify(input_expr.type, param_ty) # type: ignore
        elif isinstance(node, StructInit):
            # Do NOT traverse node name
            assert isinstance(node.name, IdExpr) # TODO output this error
            # TODO check for struct type after we traverse the assignment statements

            # The expression for the struct's name should not be a concrete type
            resolver.unify(node.name.type, TyCon('Identifier'))

            struct_name = node.name.value

            retrieved_struct: LangStruct = struct_table[struct_name] # type: ignore

            # must have equivalent contents
            assert len(retrieved_struct.items) == len(node.field_assign_list)
            def to_set(l: list[tuple[str, typing.Any]]) -> dict[str, typing.Any]:
                s = {}
                for item in l:
                    (name, value) = item
                    s[name] = value
                assert len(s) == len(l)
                return s

            field_defs: dict[str, TyCon] = to_set(retrieved_struct.items)
            field_assignments: dict[str, Expr] = to_set(node.field_assign_list)
            assert field_defs.keys() == field_assignments.keys()

            resolver.unify(node.type, TyCon(struct_name))

            # Analyze each assignment
            for item in node.field_assign_list:
                (field_name, assigned_expr) = item
                f_def_ty = field_defs[field_name]
                # assignment type must match struct definition
                resolver.unify(f_def_ty, assigned_expr.type) # type: ignore
                traverse(assigned_expr)
        elif isinstance(node, ExprBlock):
            mark_scope_start('block', node.type, None)
            for statement in node.block.statements:
                traverse(statement)

            # Handle Tail
            if node.block.tail != None:
                traverse(node.block.tail)
                tail_ty = node.block.tail.type # type: ignore
                resolver.unify(node.type, tail_ty)
            else:
                resolver.unify(node.type, TyCon('Void'))
            mark_scope_end()
        elif isinstance(node, WhileExpr):
            mark_scope_start('while', node.type, node.exit_scope)
            resolver.unify(node.cond.type, TyCon('Bool')) # type: ignore
            traverse(node.cond)

            for statement in node.block.statements:
                traverse(statement)

            if node.block.tail != None:
                errors.append('Tail expressions are not allowed for loop blocks.')
                traverse(node.block.tail)
            loop_scope = mark_scope_end()
            if loop_scope.has_break == False:
                resolver.unify(node.type, TyCon('Void'))

        elif isinstance(node, BreakExpr):
            current_loop = get_current_loop()
            if current_loop == None:
                errors.append('Break expression outside of loop.')
            else:
                assert current_loop.type != None
                assert current_loop.exit_scope != None
                assert current_loop.category in ['while']

                current_loop.has_break = True
                exit_scope_mapping[node.exit_id._id] = current_loop.exit_scope

                if node.expr != None:
                    resolver.unify(node.expr.type, current_loop.type) # type: ignore
                else:
                    resolver.unify(TyCon('Void'), current_loop.type)

            if node.expr != None:
                traverse(node.expr)
        elif isinstance(node, SkipExpr):
            current_loop = get_current_loop()
            if current_loop == None:
                errors.append('Skip expression outside of loop.')
            else:
                assert current_loop.exit_scope != None
                assert current_loop.category in ['while']

                exit_scope_mapping[node.exit_id._id] = current_loop.exit_scope

        else:
            print('unknown node: ')
            print(node)
            raise Exception("unknown ast type detected")
    
    traverse(ast)

    # Next apply dot operator constraints
    while len(dot_op_constraints) > 0:
        item = dot_op_constraints.pop(0)
        (lh_expr, dot_op_ty, rh_expr) = item
        lh_expr_base_ty = resolver.get_base_type(lh_expr.type) # type: ignore
        # The dot op's first item must have its type known by now
        # This is essential for applying the dot operator
        if not isinstance(lh_expr_base_ty, TyCon):
            errors.append('Could not infer type of left-hand operand in dot expression')
            continue

        if isinstance(rh_expr, IdExpr):
            # Treat as struct field
            dot_op_field_name = rh_expr.value

            struct_def = struct_table[lh_expr_base_ty.name]

            matches = [x for x in struct_def.items if x[0] == dot_op_field_name]
            assert len(matches) == 1
            (_, field_def_ty) = matches[0]
            resolver.unify(dot_op_ty, field_def_ty)
        elif isinstance(rh_expr, Call):
            lh_ty_name = lh_expr_base_ty.name

            methods = METHOD_TABLE.get(lh_ty_name)
            if methods == None:
                methods = {}

            if rh_expr.name not in methods:
                errors.append('Method not found for type {}'.format(lh_ty_name))
                continue

            method_meta = methods[rh_expr.name]

            # return type must match call type
            resolver.unify(dot_op_ty, method_meta.return_ty)

            if len(rh_expr.inputs) != len(method_meta.params):
                errors.append('Unexpected number of arguments for method {}'.format(rh_expr.name))
                continue

            # Iterate through params
            # Apply constraint from inputs to param types
            for i in range(len(rh_expr.inputs)):
                input_expr = rh_expr.inputs[i]
                param_ty = method_meta.params[i]
                unify(input_expr.type, param_ty) # type: ignore

        else:
            raise Exception('Invalid right hand expression for dot operator')

    # Apply default constraints to type variables that don't map to type constructors
    for (ty_var, ty_con) in default_constraints:
        if type(resolver.get_base_type(ty_var)) is TyVar:
            resolver.unify(ty_var, ty_con)

    # This should not fail as long as no errors have been encountered yet
    resolver.traverse_replace_concrete(ast)

    func_statement_never = propagate_never_for_fn(ast, exit_scope_mapping)

    if ast.ty.name != 'Void' and func_statement_never == False:
        errors.append('Function does not terminate.')

    for var_name in gl_deferred_never_vars:
        errors.append('variable was not Never: {}'.format(var_name))

    # Report errors
    if len(errors) > 0:
        print("Error during type analysis:")
        print(errors)
        raise Exception('Errors ocurred during type analysis')

    ast.exit_scope_mappings = exit_scope_mapping
