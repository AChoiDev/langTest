from lang_yacc import AssignmentStatement, Bool, BreakExpr, Call, DotOp, Expr, ExprBlock, LangFile, IfExpr, LangStruct, SkipExpr, WhileExpr, Return, StatementList, StatementVariable, String, StructInit, TyVar, BinOp, Number, Group, TyCon, Ty, Function, IdExpr
from errors import errors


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

    # Replacement step
    # Modify the abstract syntax tree to have only concrete type
    def traverse_replace_concrete(self, node):
        if isinstance(node, Function):
            for statement in node.statements:
                self.traverse_replace_concrete(statement)
        elif isinstance(node, Return):
            if node.expr != None:
                self.traverse_replace_concrete(node.expr)
        elif isinstance(node, AssignmentStatement):
            if node.lh_expr.type != None:
                node.lh_expr.type = self.get_base_type(node.lh_expr.type)
                assert isinstance(node.lh_expr.type, TyCon)
            self.traverse_replace_concrete(node.rh_expr)
        elif isinstance(node, BinOp):
            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
            self.traverse_replace_concrete(node.left)
            self.traverse_replace_concrete(node.right)
        elif isinstance(node, Number):
            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
        elif isinstance(node, Bool):
            pass
        elif isinstance(node, String):
            pass
        elif isinstance(node, Group):
            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
            self.traverse_replace_concrete(node.value)
        elif isinstance(node, IdExpr):
            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
        elif isinstance(node, IfExpr):
            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)

            self.traverse_replace_concrete(node.condition)

            for statement in node.if_block.statements:
                self.traverse_replace_concrete(statement)
            if node.if_block.tail != None:
                self.traverse_replace_concrete(node.if_block.tail)

            if node.else_block != None:
                for statement in node.else_block.statements:
                    self.traverse_replace_concrete(statement)
                if node.else_block.tail != None:
                    self.traverse_replace_concrete(node.else_block.tail)

        elif isinstance(node, Call):
            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
            for input_expr in node.inputs:
                self.traverse_replace_concrete(input_expr)
        elif isinstance(node, StructInit):
            # Traverse each of the assignment expressions
            for item in node.field_assign_list:
                (_, assign_expr) = item
                self.traverse_replace_concrete(assign_expr)

            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)

            # TODO handle non IdExpr
            assert isinstance(node.name, IdExpr)
            node.name.type = TyCon('Identifier')
        elif isinstance(node, DotOp):
            self.traverse_replace_concrete(node.left)
            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
        elif isinstance(node, ExprBlock):
            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
            for statement in node.block.statements:
                self.traverse_replace_concrete(statement)
            if node.block.tail != None:
                self.traverse_replace_concrete(node.block.tail)
        elif isinstance(node, WhileExpr):
            node.type = self.get_base_type(node.type)
            assert isinstance(node.type, TyCon)
            self.traverse_replace_concrete(node.cond)
            for statement in node.block.statements:
                self.traverse_replace_concrete(statement)
            if node.block.tail != None:
                self.traverse_replace_concrete(node.block.tail)
        elif isinstance(node, BreakExpr):
            assert node.type == TyCon('Never')
            if node.expr != None:
                self.traverse_replace_concrete(node.expr)
        elif isinstance(node, SkipExpr):
            pass
        else:
            print('unknown node: ')
            print(node)
            raise Exception("unknown ast type detected")