from dataclasses import dataclass
import typing

from lang_yacc import AssignmentStatement, Bool, Call, DotOp, Expr, ExprBlock, LangFile, IfExpr, LangStruct, Return, StatementList, StatementVariable, String, StructInit, TyVar, BinOp, Number, Group, TyCon, Ty, Function, IdExpr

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

errors = []

class TypeResolver:
    substitutions: dict[int, Ty]

    def __init__(self):
        self.substitutions = {}

    def unify(self, left: Ty, right: Ty):
        global errors
        if isinstance(left, TyCon) and isinstance(right, TyCon):
            # Invalid constraint
            if left.name != right.name:
                errors.append('Types are not the same: {} {}'.format(left.name, right.name))
        elif isinstance(left, TyVar) and isinstance(right, TyVar) and left.id == right.id:
            # Do Nothing, constraint is A = A
            pass
        elif isinstance(right, TyVar):
            right_subst = self.substitutions.get(right.id)
            if right_subst != None:
                self.unify(left, right_subst)
            
            # TODO handle generics occurs in check here

            self.substitutions[right.id] = left
        elif isinstance(left, TyVar):
            left_subst = self.substitutions.get(left.id)
            if left_subst != None:
                self.unify(right, left_subst)
            
            # TODO handle generics occurs in check here

            self.substitutions[left.id] = right
        else:
            print('Constraint: ', (left, right))
            raise Exception('unhandled constraint case')

    def get_base_type(self, ty: Ty) -> Ty:
        if type(ty) is TyCon:
            return ty
        elif type(ty) is TyVar:
            subst = self.substitutions.get(ty.id)
            if subst != None:
                return self.get_base_type(subst)
            else:
                return ty
        else:
            print(ty)
            raise Exception('unhandled variant of Ty')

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

    # Inject panic function meta
    func_table['panic'] = FuncMeta(
        'panic',
        TyCon('Never'),
        [('msg', TyCon('StaticCStr'))]
    )

    # analyze each function separately
    for definition in ast.definitions:
        if isinstance(definition, Function):
            analyze_fn(definition, func_table, struct_table)

    # TODO analyze structs

def analyze_fn(ast: Function, func_table: dict[str, FuncMeta], struct_table: dict[str, LangStruct]):
    global errors

    resolver = TypeResolver()

    default_constraints = []

    # Constraints processed from the dot operator
    dot_op_constraints: list[tuple[Expr, TyVar, Expr]] = []

    # Map variable name to type variable
    function_vars = {}

    # Analyse params
    for param in ast.params:
        var_name = param[0]
        ty = param[1]
        assert isinstance(ty, TyCon)
        assert function_vars.get(var_name) == None

        function_vars[var_name] = TyVar()

        # TODO add a constraint here between default value and var type

        resolver.unify(ty, function_vars[var_name])

    # Initialize type inference metadata
    def traverse(node):

        if isinstance(node, Function):
            for statement in node.statements:
                traverse(statement)
        elif isinstance(node, Return):
            # return expression must match type of function's return type
            if node.expr != None:
                resolver.unify(node.expr.type, ast.ty) # type: ignore
                traverse(node.expr)
            else:
                resolver.unify(ast.ty, TyCon('Void'))
        elif isinstance(node, AssignmentStatement):
            var_name = node.lh_expr.name

            # Add variable to function variable table
            # TODO use init param to check
            # if this statement initializes the variable
            if function_vars.get(var_name) == None:
                function_vars[var_name] = TyVar()
            resolver.unify(function_vars[var_name], node.rh_expr.type) # type: ignore

            # Check explicit type declaration
            if node.lh_expr.type != None:
                resolver.unify(node.lh_expr.type, function_vars[var_name])

            traverse(node.rh_expr)

            # Coerce current type to Never if right-hand is 
            # rh_expr_ty = resolver.get_base_type(node.rh_expr.type) # type: ignore
            # if isinstance(rh_expr_ty, TyCon) and rh_expr_ty.name == 'Never':
                # node.type = TyCon('Never')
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



            # if isinstance(node.right, Call) and node.right.name == 'as':
                # TODO make this more robust
                # assert len(node.right.inputs) == 1
                # as_default_constraints.append((node.left.type, node.right.inputs[0].type)) # type: ignore
            
        elif isinstance(node, BinOp):
            resolver.unify(node.type, node.left.type) # type: ignore
            resolver.unify(node.type, node.right.type) # type: ignore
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
            # TODO should Void be a keyword?
            if node.value == 'Void':
                resolver.unify(node.type, TyCon('Void'))
                return

            decl_ty = function_vars.get(node.value)
            if decl_ty != None:
                resolver.unify(decl_ty, node.type)
            else:
                print(node)
                raise Exception('Declaration missing')
        elif isinstance(node, IfExpr):
            resolver.unify(node.condition.type, TyCon('Bool')) # type: ignore
            traverse(node.condition)
            for statement in node.if_block.statements:
                traverse(statement)

            if node.if_block.tail != None:
                resolver.unify(node.type, node.if_block.tail.type) # type: ignore
            else:
                resolver.unify(node.type, TyCon('Void'))
                
            if node.else_block != None:
                for statement in node.else_block.statements:
                    traverse(statement)
                if node.else_block.tail != None:
                    resolver.unify(node.type, node.else_block.tail.type) # type: ignore
                else:
                    resolver.unify(node.type, TyCon('Void'))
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
            for statement in node.block.statements:
                traverse(statement)

            # Handle Tail
            if node.block.tail != None:
                traverse(node.block.tail)
                tail_ty = node.block.tail.type # type: ignore
                resolver.unify(node.type, tail_ty)
            else:
                resolver.unify(node.type, TyCon('Void'))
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

            # assert len(rh_expr.inputs) == 1
            # assert isinstance(rh_expr.inputs[0], IdExpr)
            # assert rh_expr.inputs[0].value in ['UInt', 'UInt32', 'Int', 'Int32']
            # if rh_expr.name == 'as':
            #     unify((dot_op_ty, TyCon(rh_expr.inputs[0].value)))
            # else:
            #     raise Exception('TODO method call syntax')
            pass
        else:
            raise Exception('Invalid right hand expression for dot operator')

    # Apply default constraints to type variables that don't map to type constructors
    for (ty_var, ty_con) in default_constraints:
        if type(resolver.get_base_type(ty_var)) is TyVar:
            resolver.unify(ty_var, ty_con)

    # Report errors
    if len(errors) > 0:
        print("Error during type analysis:")
        print(errors)
        raise Exception('Errors ocurred during type analysis')


    # Replacement step
    # Modify the abstract syntax tree to have only concrete type
    def traverse_replace_concrete(node):
        if isinstance(node, Function):
            for statement in node.statements:
                traverse_replace_concrete(statement)
        elif isinstance(node, Return):
            if node.expr != None:
                traverse_replace_concrete(node.expr)
        elif isinstance(node, AssignmentStatement):
            if node.lh_expr.type != None:
                node.lh_expr.type = resolver.get_base_type(node.lh_expr.type)
                assert isinstance(node.lh_expr.type, TyCon)
            traverse_replace_concrete(node.rh_expr)
        elif isinstance(node, BinOp):
            node.type = resolver.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
            traverse_replace_concrete(node.left)
            traverse_replace_concrete(node.right)
        elif isinstance(node, Number):
            node.type = resolver.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
        elif isinstance(node, Bool):
            pass
        elif isinstance(node, String):
            pass
        elif isinstance(node, Group):
            node.type = resolver.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
            traverse_replace_concrete(node.value)
        elif isinstance(node, IdExpr):
            node.type = resolver.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
        elif isinstance(node, IfExpr):
            node.type = resolver.get_base_type(node.type)
            assert isinstance(node.type, TyCon)

            traverse_replace_concrete(node.condition)

            for statement in node.if_block.statements:
                traverse_replace_concrete(statement)
            if node.if_block.tail != None:
                traverse_replace_concrete(node.if_block.tail)

            if node.else_block != None:
                for statement in node.else_block.statements:
                    traverse_replace_concrete(statement)
                if node.else_block.tail != None:
                    traverse_replace_concrete(node.else_block.tail)

        elif isinstance(node, Call):
            node.type = resolver.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
            for input_expr in node.inputs:
                traverse_replace_concrete(input_expr)
        elif isinstance(node, StructInit):
            # Traverse each of the assignment expressions
            for item in node.field_assign_list:
                (_, assign_expr) = item
                traverse_replace_concrete(assign_expr)

            node.type = resolver.get_base_type(node.type)
            assert isinstance(node.type, TyCon)

            # TODO handle non IdExpr
            assert isinstance(node.name, IdExpr)
            node.name.type = TyCon('Identifier')
        elif isinstance(node, DotOp):
            traverse_replace_concrete(node.left)
            node.type = resolver.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
        elif isinstance(node, ExprBlock):
            node.type = resolver.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
            for statement in node.block.statements:
                traverse_replace_concrete(statement)
            if node.block.tail != None:
                traverse_replace_concrete(node.block.tail)
        else:
            print('unknown node: ')
            print(node)
            raise Exception("unknown ast type detected")

    # This should not fail as long as no errors have been encountered yet
    traverse_replace_concrete(ast)

    def any_never(statement_list: StatementList, tail: Expr | None) -> bool:
        # Make sure to propagate never past the first never
        val = False
        for statement in statement_list:
            # Return true on first item found
            if isinstance(statement, AssignmentStatement):
                if propagate_never(statement.rh_expr):
                    val = True
            else:
                if propagate_never(statement):
                    val = True

        if tail != None:
            if propagate_never(tail):
                val = True

        return val


    def propagate_never(node) -> bool:
        if isinstance(node, Function):
            val = any_never(node.statements, None)
            return val
        elif isinstance(node, IdExpr):
            assert isinstance(node.type, TyCon)

            if node.type.name == 'Never':
                return True
            else:
                return False
        elif isinstance(node, Group):
            val = propagate_never(node.value)
            if val:
                node.type = TyCon('Never')
            return val
        elif isinstance(node, ExprBlock):
            val = any_never(node.block.statements, node.block.tail)
            if val:
                node.type = TyCon('Never')
            return val
        elif isinstance(node, Return):
            return True
        elif isinstance(node, String):
            return False
        elif isinstance(node, Number):
            return False
        elif isinstance(node, Call):
            val = False
            for expr in node.inputs:
                if propagate_never(expr):
                    val = True
                    break
            if val:
                node.type = TyCon('Never')

            # The function itself may return Never.
            # It does not necessarily need to be the arguments
            # that cause the Never
            if node.type.name == 'Never': # type: ignore
                return True
            else:
                return False
        elif isinstance(node, IfExpr):
            # An If expression is never in two cases:
            # 1. The condition expression is never.
            # 2. Both the if block and else block are never.

            cond_ty: str = node.condition.type.name # type: ignore
            if cond_ty == 'Never':
                node.type = TyCon('Never')

            if_block_never = any_never(node.if_block.statements, None)

            if node.else_block != None:
                else_block_never = any_never(node.else_block.statements, None)
                if if_block_never and else_block_never:
                    node.type = TyCon('Never')

            if node.type == TyCon('Never'):
                return True
            else:
                return False
        else:
            print(node)
            raise Exception('Unhandled coercision')

    func_statement_never = propagate_never(ast)
    if ast.ty.name != 'Void':
        if not func_statement_never:
            print(ast)
        assert func_statement_never