from lark import Lark, Transformer
from dataclasses import dataclass
from typing import List, Optional, Any


@dataclass
class ASTNode: pass


@dataclass
class Statement(ASTNode): pass


@dataclass
class SetDatabaseStatement(Statement):
    name: str


@dataclass
class CreateDatabaseStatement(Statement):
    name: str


@dataclass
class DropDatabaseStatement(Statement):
    name: str


@dataclass
class ColumnDef(ASTNode):
    name: str
    data_type: str
    modifiers: List[str]


@dataclass
class CreateTableStatement(Statement):
    name: str
    columns: List[ColumnDef]


@dataclass
class DropTableStatement(Statement):
    name: str


@dataclass
class InsertStatement(Statement):
    table: str
    values: List[Any]


@dataclass
class SelectStatement(Statement):
    projection: Any
    from_clause: str
    where: Optional[Any] = None


@dataclass
class DeleteStatement(Statement):
    table: str
    where: Optional[Any] = None


@dataclass
class BinaryOp(ASTNode):
    left: Any
    op: str
    right: Any


@dataclass
class ColumnRef(ASTNode):
    table: Optional[str]
    name: str


class SQLTransformer(Transformer):

    def name(self, items):
        return str(items[0])

    def integer(self, items):
        return int(str(items[0]).replace('_', ''))

    def real(self, items):
        return float(str(items[0]).replace('_', ''))

    def string(self, items):
        return str(items[0]).strip('"')

    def boolean(self, items):
        return str(items[0]).upper() == 'TRUE'

    def null(self, items):
        return None

    def text_type(self, items):
        return "TEXT"

    def logic_type(self, items):
        return "LOGIC"

    def integer_type(self, items):
        return "INTEGER"

    def real_type(self, items):
        return "REAL"

    def data_type(self, items):
        if len(items) == 0:
            raise ValueError("data_type получил пустой список!")

        result = str(items[0]).upper()
        return result

    def primary_key_mod(self, items):
        return "PRIMARY KEY"

    def unique_mod(self, items):
        return "UNIQUE"

    def not_null_mod(self, items):
        return "NOT NULL"

    def modifier(self, items):
        if len(items) == 0:
            raise ValueError("modifier получил пустой список!")

        result = str(items[0])
        return result

    def create_database_stmt(self, items):
        return CreateDatabaseStatement(items[0])

    def drop_database_stmt(self, items):
        return DropDatabaseStatement(items[0])

    def set_db_stmt(self, items):
        return SetDatabaseStatement(str(items[0]))

    def column_definition(self, items):
        if len(items) < 2:
            raise ValueError(f"column_definition: ожидалось минимум 2 элемента, получено {len(items)}")

        name = items[0]
        data_type = items[1]
        modifiers = list(items[2:]) if len(items) > 2 else []

        result = ColumnDef(name=name, data_type=data_type, modifiers=modifiers)
        return result

    def column_definition_list(self, items):
        result = list(items)
        return result

    def create_table_stmt(self, items):
        if len(items) < 2:
            raise ValueError(f"CREATE TABLE: ожидалось name и columns, получено {items}")

        table_name = items[0]
        columns = items[1]

        result = CreateTableStatement(name=table_name, columns=columns)
        return result

    def drop_table_stmt(self, items):
        return DropTableStatement(name=items[0])

    def insert_stmt(self, items):
        return InsertStatement(table=items[0], values=items[1])

    def star_proj(self, items):
        return '*'

    def projection(self, items):
        return items[0]

    def projection_list(self, items):
        return list(items)

    def projection_item(self, items):
        if len(items) == 1:
            return items[0]
        return {'expr': items[0], 'alias': items[1]}

    def table_source(self, items):
        if len(items) == 1:
            return items[0]
        return {'table': items[0], 'alias': items[1]}

    def table_alias(self, items):
        return items[0]

    def select_stmt(self, items):
        projection = items[0]
        table_source = items[1]

        if isinstance(table_source, dict):
            table_source = table_source['table']

        where_clause = None

        return SelectStatement(
            projection=projection,
            from_clause=table_source,
            where=where_clause
        )

    def delete_stmt(self, items):
        where_clause = items[1] if len(items) > 1 else None
        return DeleteStatement(table=items[0], where=where_clause)

    def expression_list(self, items):
        return list(items)

    def name_list(self, items):
        return list(items)

    def literal(self, items):
        return items[0]

    def column_reference(self, items):
        if len(items) == 1:
            return ColumnRef(table=None, name=items[0])
        return ColumnRef(table=items[0], name=items[1])

    def comparison_expr(self, items):
        if len(items) == 3:
            return BinaryOp(left=items[0], op=str(items[1]), right=items[2])
        return items[0]


class SQLParser:
    def __init__(self):
        try:
            with open('interpreter/grammar.lark', 'r', encoding='utf-8') as f:
                grammar_text = f.read()
        except FileNotFoundError:
            with open('grammar.lark', 'r', encoding='utf-8') as f:
                grammar_text = f.read()

        self.lark = Lark(grammar_text, parser='lalr', transformer=SQLTransformer())

    def parse(self, sql):
        try:
            result = self.lark.parse(sql)
            return result
        except Exception as e:
            import traceback
            traceback.print_exc()
            raise