from lang_yacc import AssignmentStatement, BinOp, Bool, BreakExpr, Call, ExitId, ExitScopeId, Expr, ExprBlock, Function, Group, IdExpr, IfExpr, SkipExpr, WhileExpr, Number, Return, StatementList, String, TyCon

# TODO get rid of this global variable
gl_deferred_never_vars: set[str] = set()

gl_break_depth = 0

PANIC_EXIT_SCOPE = ExitScopeId()

def propagate_never_for_fn(ast: Function, exit_mapping: dict[int, ExitScopeId]):
    def propagate_for_block(statement_list: StatementList, tail: Expr | None) -> ExitScopeId | None:
        global gl_deferred_never_vars

        # Make sure to propagate never past the first never
        # But make sure to only use the first never encountered in the statement list
        #
        # Example:
        # break
        # return
        #
        # The break occurs first, which overrides the scope ID of the return

        found_scope_id = None

        for statement in statement_list:
            if isinstance(statement, AssignmentStatement):
                prop_res = propagate_never(statement.rh_expr)
                if prop_res != None:
                    if found_scope_id == None:
                        found_scope_id = prop_res

                    if statement.lh_expr.name in gl_deferred_never_vars:
                        gl_deferred_never_vars.remove(statement.lh_expr.name)
            else:
                prop_res = propagate_never(statement)
                if prop_res != None and found_scope_id == None:
                    found_scope_id = prop_res

        if tail != None:
            prop_res = propagate_never(tail)
            if prop_res != None and found_scope_id == None:
                found_scope_id = prop_res

        return found_scope_id

    global gl_break_depth
    gl_break_depth = 0

    scope_to_depth_map: dict[int, int] = {}
    def mark_breakable_scope_start(scope: ExitScopeId):
        global gl_break_depth
        gl_break_depth += 1
        scope_to_depth_map[scope._id] = gl_break_depth

    def mark_breakable_scope_end():
        global gl_break_depth
        gl_break_depth -= 1



    def propagate_never(node) -> ExitScopeId | None:

        if isinstance(node, Function):
            val = propagate_for_block(node.statements, None)
            return val
        elif isinstance(node, BinOp):
            assert isinstance(node.type, TyCon)
            left_val = propagate_never(node.left)
            right_val = propagate_never(node.right)

            # Left takes priority
            if left_val != None:
                node.type = TyCon('Never')
                return left_val
            if right_val != None:
                node.type = TyCon('Never')
                return right_val

            return None

        elif isinstance(node, IdExpr):
            assert isinstance(node.type, TyCon)

            # IdExpr can never be the root cause of a Never.
            # It had to be assigned a never value before being used.
            # So it cannot propagate a never value by itself.

            return None
        elif isinstance(node, Group):
            prop_res = propagate_never(node.value)
            if prop_res != None:
                node.type = TyCon('Never')
            return prop_res
        elif isinstance(node, ExprBlock):
            prop_res = propagate_for_block(node.block.statements, node.block.tail)
            if prop_res != None:
                node.type = TyCon('Never')
            return prop_res
        elif isinstance(node, Return):
            # Expression takes priority
            if node.expr != None:
                prop_res = propagate_never(node.expr)
                if prop_res != None:
                    return prop_res

            return ast.exit_scope
        elif isinstance(node, String):
            return None
        elif isinstance(node, Number):
            return None
        elif isinstance(node, Call):
            exit_scope_found = None
            for expr in node.inputs:
                prop_res = propagate_never(expr)
                if prop_res != None and exit_scope_found == None:
                    exit_scope_found = prop_res

            ret_ty = node.type
            assert isinstance(ret_ty, TyCon)

            if exit_scope_found != None:
                node.type = TyCon('Never')
                return exit_scope_found

            # The function itself may return Never.
            # It does not necessarily need to be the arguments
            # that cause the Never.
            # If the function returns, then it panics, so we must treat
            # the propagation as a panic.
            if ret_ty.name == 'Never': # type: ignore
                return PANIC_EXIT_SCOPE
            else:
                return None
        elif isinstance(node, Bool):
            return None
        elif isinstance(node, IfExpr):
            # An If expression is never in two cases:
            # 1. The condition expression is never.
            # 2. Both the if block and else block are never.
            # Prioritize the condition exit scope over the if & else blocks.
            # Otherwise, take the exit scope with the minimum depth
            # among the if and else blocks.

            cond_prop = propagate_never(node.condition)
            if_block_never = propagate_for_block(node.if_block.statements, None)
            else_block_never = None

            if node.else_block != None:
                else_block_never = propagate_for_block(node.else_block.statements, None)


            # Condition expression takes priority
            if cond_prop != None:
                node.type = TyCon('Never')
                return cond_prop

            # Take maximum depth between these nevers
            if if_block_never != None and else_block_never != None:
                node.type = TyCon('Never')
                depth_if_never = scope_to_depth_map[if_block_never._id]
                depth_else_never = scope_to_depth_map[else_block_never._id]
                if depth_if_never >= depth_else_never:
                    return if_block_never
                else:
                    return else_block_never

            return None
        elif isinstance(node, WhileExpr):
            cond_prop_res = propagate_never(node.cond)

            mark_breakable_scope_start(node.exit_scope)
            # Propagate into statements
            prop_res = propagate_for_block(node.block.statements, node.block.tail)
            mark_breakable_scope_end()

            # Condition propagation takes priority
            if cond_prop_res != None:
                node.type = TyCon('Never')
                return cond_prop_res

            # Absorb the propagation if the exit scope ends at the loop
            if prop_res != None:
                if node.exit_scope == prop_res:
                    pass
                else:
                    node.type = TyCon('Never')
                    return prop_res

            return None
        elif isinstance(node, BreakExpr):
            # Expression takes priority
            if node.expr != None:
                prop_res = propagate_never(node.expr)
                if prop_res != None:
                    return prop_res

            return exit_mapping[node.exit_id._id]
        elif isinstance(node, SkipExpr):
            return exit_mapping[node.exit_id._id]

        print(node)
        raise Exception('Unhandled coercision')

    output = propagate_never(ast)

    # TODO turn this into a proper error
    
    if ast.ty.name != 'Void':
        assert output == ast.exit_scope or output == PANIC_EXIT_SCOPE