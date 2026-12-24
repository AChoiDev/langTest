from lang_yacc import AssignmentStatement, Bool, BreakExpr, ExprBlock, Call, DotOp, Expr, LangFile, IfExpr, LangStruct, SkipExpr, WhileExpr, Return, StatementVariable, String, StructInit, TyVar, BinOp, Number, Group, TyCon, Ty, Function, IdExpr

def print_ast(node, depth: int):
    pre_txt = '- ' * depth
    if isinstance(node, LangFile):
        print(pre_txt + 'File')
        for definition in node.definitions:
            print_ast(definition, depth + 1)
    elif isinstance(node, LangStruct):
        print(pre_txt + 'Struct {}'.format(node.name))
        for field in node.items:
            (field_name, field_ty) = field
            print(pre_txt + '- ' + field_name + ': ' + field_ty.name)
    elif isinstance(node, Function):
        print(pre_txt + 'Function "{}", {}'.format(node.name, node.ty))

        for statement in node.statements:
            print_ast(statement, depth + 1)
    elif isinstance(node, Return):
        print(pre_txt + 'Return statement ' + str(node.type))
        if node.expr != None:
            print_ast(node.expr, depth + 1)
    elif isinstance(node, AssignmentStatement):
        print(pre_txt + 'Assignment init({}) of {}'.format(node.init, node.lh_expr))
        print_ast(node.rh_expr, depth + 1)
    elif isinstance(node, Bool):
        print(pre_txt + str(node))
    elif isinstance(node, String):
        print(pre_txt + str(node))
    elif isinstance(node, Number):
        print(pre_txt + str(node))
    elif isinstance(node, DotOp):
        print(pre_txt + 'DotOp of ' + str(node.type))
        print_ast(node.left, depth + 1)
        print_ast(node.right, depth + 1)
    elif isinstance(node, BinOp):
        print(pre_txt + 'BinOp {} of {}'.format(node.op, node.type))
        print_ast(node.left, depth + 1)
        print_ast(node.right, depth + 1)
    elif isinstance(node, IdExpr):
        print(pre_txt + str(node))
    elif isinstance(node, IfExpr):
        print(pre_txt + 'If ' + str(node.type))
        print(pre_txt + 'condition:')
        print_ast(node.condition, depth + 1)
        print(pre_txt + 'statements:')
        for statement in node.if_block.statements:
            print_ast(statement, depth + 1)
        if node.if_block.tail != None:
            print(pre_txt + 'tail:')
            print_ast(node.if_block.tail, depth + 1)
        if node.else_block != None:
            print(pre_txt + 'else statements:')
            for statement in node.else_block.statements:
                print_ast(statement, depth + 1)
            if node.else_block.tail != None:
                print(pre_txt + 'else tail:')
                print_ast(node.else_block.tail, depth + 1)
    elif isinstance(node, StructInit):
        print(pre_txt + 'StructInit of')
        print_ast(node.name, depth)
        for item in node.field_assign_list:
            (field_id, expr) = item
            print(pre_txt + '- field ' + field_id)
            print_ast(expr, depth + 1)
    elif isinstance(node, Call):
        print(pre_txt + 'call \"' + node.name + '\" of ' + str(node.type))
        for expr in node.inputs:
            print_ast(expr, depth + 1)
    elif isinstance(node, ExprBlock):
        print(pre_txt + 'block ' + str(node.type))
        for statement in node.block.statements:
            print_ast(statement, depth + 1)
        print(pre_txt + 'tail of block')
        if node.block.tail != None:
            print_ast(node.block.tail, depth + 1)
    elif isinstance(node, Group):
        print(pre_txt + 'group of ' + str(node.type))
        print_ast(node.value, depth + 1)
    elif isinstance(node, WhileExpr):
        print(pre_txt + 'while of ' + str(node.type) + ' at ' + str(node.exit_scope))
        print(pre_txt + 'while condition:')
        print_ast(node.cond, depth + 1)
        print(pre_txt + 'while statements:')
        for statement in node.block.statements:
            print_ast(statement, depth + 1)
        print(pre_txt + 'tail of block')
        if node.block.tail != None:
            print_ast(node.block.tail, depth + 1)
    elif isinstance(node, BreakExpr):
        print(pre_txt + 'break ' + str(node.type) + ' to ' + str(node.exit_id))
        if node.expr != None:
            print_ast(node.expr, depth + 1)
    elif isinstance(node, SkipExpr):
        print(pre_txt + 'Skip to {}'.format(node.exit_id))
    else:
        print('Unexpected node: ' + str(node))
        raise Exception('unexpected node')

