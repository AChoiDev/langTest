from lang_yacc import AssignmentStatement, Call, Expr, ExprBlock, Function, Group, IdExpr, IfExpr, Number, Return, StatementList, String, TyCon

# TODO get rid of this global variable
gl_deferred_never_vars: set[str] = set()

def any_never(statement_list: StatementList, tail: Expr | None) -> bool:
    global gl_deferred_never_vars

    # Make sure to propagate never past the first never
    val = False
    for statement in statement_list:
        # Return true on first item found
        if isinstance(statement, AssignmentStatement):
            if propagate_never(statement.rh_expr):
                val = True
                gl_deferred_never_vars.remove(statement.lh_expr.name)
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