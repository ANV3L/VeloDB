import os
from interpreter.parser import SQLParser
from interpreter.interpreter import SQLInterpreter

class VDB:
    def __init__(self, data_root: str = None):
        self.data_root = data_root or os.path.join(os.getcwd(), 'data')
        self.parser = SQLParser()
        self.interpreter = SQLInterpreter(self.data_root)
    
    def execute(self, sql_query: str) -> str:
        try:
            ast = self.parser.parse(sql_query.strip())

            result = self.interpreter.execute(ast)
            
            return result
            
        except Exception as e:
            return f"ERROR: {str(e)}"

_vdb = None

def execute_sql(query: str, data_root: str = None) -> str:
    global _vdb
    if _vdb is None:
        _vdb = VDB(data_root)
    return _vdb.execute(query)

def get_vdb(data_root: str = None) -> VDB:
    return VDB(data_root)

if __name__ == '__main__':
    from vdb import VDB

    vdb = VDB()

    print("--- Создание базы данных ---")
    print(vdb.execute("CREATE DATABASE bike_shop;"))
    print(vdb.execute("SET DATABASE bike_shop;"))

    print("\n--- Таблицы ---")

    print("Таблица components")

    print(vdb.execute("""
    CREATE TABLE components (
        id INTEGER PRIMARY KEY,
        type TEXT NOT NULL,
        name TEXT NOT NULL,
        description TEXT,
        cost REAL NOT NULL
    );
    """))

    print("\nТаблица bicycles")

    print(vdb.execute("""
    CREATE TABLE bicycles (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        description TEXT
    );
    """))

    print("\nТаблица bicycle_components")

    print(vdb.execute("""
    CREATE TABLE bicycle_components (
        bicycle_id INTEGER NOT NULL,
        component_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL
    );
    """))

    print("\n--- Закидываем тестовые данные ---")

    print("\nДобавление компонентов:")
    components_data = [
        (1, "рама", "Алюминиевая рама XL", "Легкая алюминиевая рама размера XL", 15000.0),
        (2, "колесо", "Колесо 26 дюймов", "Колесо горного велосипеда 26 дюймов", 3500.0),
        (3, "руль", "Руль прямой", "Прямой руль для горного велосипеда", 2800.0),
        (4, "седло", "Спортивное седло", "Удобное спортивное седло", 1200.0),
        (5, "педаль", "Педали MTB", "Педали для горного велосипеда", 800.0),
        (6, "тормоз", "Дисковый тормоз", "Гидравлический дисковый тормоз", 4500.0),
        (7, "цепь", "Цепь 9-speed", "9-скоростная цепь", 1500.0),
        (8, "кассета", "Кассета 9-speed", "9-скоростная кассета", 2200.0),
    ]

    for comp_id, comp_type, name, description, cost in components_data:
        result = vdb.execute(f"""
        INSERT INTO components VALUES ({comp_id}, "{comp_type}", "{name}", "{description}", {cost});
        """)
        print(f"{name}: {result}")

    print("\nДобавление велосипедов")
    bicycles_data = [
        (1, "Mountain Explorer", "Горный велосипед для начинающих"),
        (2, "Trail Master Pro", "Профессиональный горный велосипед"),
        (3, "City Cruiser", "Городской велосипед для комфортной езды"),
    ]

    for bike_id, name, description in bicycles_data:
        result = vdb.execute(f"""
        INSERT INTO bicycles VALUES ({bike_id}, "{name}", "{description}");
        """)
        print(f"{name}: {result}")

    print("\nСвязывание велосипедов с компонентами:")

    mountain_explorer_components = [
        (1, 1, 1),
        (1, 2, 2),
        (1, 3, 1),
        (1, 4, 1),
        (1, 5, 2),
        (1, 6, 2),
        (1, 7, 1),
        (1, 8, 1),
    ]

    trail_master_components = [
        (2, 1, 1),
        (2, 2, 2),
        (2, 3, 1),
        (2, 4, 1),
        (2, 5, 2),
        (2, 6, 4),
        (2, 7, 1),
        (2, 8, 1),
    ]

    city_cruiser_components = [
        (3, 1, 1),
        (3, 2, 2),
        (3, 3, 1),
        (3, 4, 1),
        (3, 5, 2),
    ]

    all_bike_components = mountain_explorer_components + trail_master_components + city_cruiser_components

    for bike_id, comp_id, quantity in all_bike_components:
        result = vdb.execute(f"""
        INSERT INTO bicycle_components VALUES ({bike_id}, {comp_id}, {quantity});
        """)
        print(f"Велосипед {bike_id} + {comp_id} x{quantity}: {result}")

    print("\n--- Просмотр данных ---")

    print("\n Все компоненты")
    print(vdb.execute("SELECT * FROM components;"))

    print("\nВсе велосипеды")
    print(vdb.execute("SELECT * FROM bicycles;"))

    print("\nСвязи велосипед-компоненты")
    print(vdb.execute("SELECT * FROM bicycle_components;"))

    print("Компоненты Mountain Explorer")
    print(vdb.execute("SELECT * FROM bicycle_components;"))

    print("\nСтоимости компонентов")
    print(vdb.execute("SELECT * FROM components;"))

    print("\nРАСЧЕТ СТОИМОСТИ для сверки")
    print("Mountain Explorer (ID=1):")
    print("- Рама: 15000 x 1 = 15000")
    print("- Колеса: 3500 x 2 = 7000")
    print("- Руль: 2800 x 1 = 2800")
    print("- Седло: 1200 x 1 = 1200")
    print("- Педали: 800 x 2 = 1600")
    print("- Тормоза: 4500 x 2 = 9000")
    print("- Цепь: 1500 x 1 = 1500")
    print("- Кассета: 2200 x 1 = 2200")
    print("ИТОГО: 40,300 руб.")

    print("\nTrail Master Pro (ID=2):")
    print("- Рама: 15000 x 1 = 15000")
    print("- Колеса: 3500 x 2 = 7000")
    print("- Руль: 2800 x 1 = 2800")
    print("- Седло: 1200 x 1 = 1200")
    print("- Педали: 800 x 2 = 1600")
    print("- Тормоза: 4500 x 4 = 18000")  # больше тормозов!
    print("- Цепь: 1500 x 1 = 1500")
    print("- Кассета: 2200 x 1 = 2200")
    print("ИТОГО: 49,300 руб.")

    print("\nCity Cruiser (ID=3):")
    print("- Рама: 15000 x 1 = 15000")
    print("- Колеса: 3500 x 2 = 7000")
    print("- Руль: 2800 x 1 = 2800")
    print("- Седло: 1200 x 1 = 1200")
    print("- Педали: 800 x 2 = 1600")
    print("ИТОГО: 27,600 руб.")
