# ============================================================
# Лабораторная работа: БД «Абитуриенты»
# Среда: GitHub Codespaces (облако), Python 3 + SQLite
# ============================================================
import sqlite3

conn = sqlite3.connect('lab.db')          # файл в Codespace
conn.execute("PRAGMA foreign_keys = ON;") # включаем FK
cur = conn.cursor()

# ---------- DDL ----------
cur.executescript("""
DROP TABLE IF EXISTS Оценки;
DROP TABLE IF EXISTS Экзамены;
DROP TABLE IF EXISTS Абитуриенты;

CREATE TABLE Абитуриенты (
    Номер_абитуриента     INTEGER PRIMARY KEY,
    Фамилия               TEXT NOT NULL,
    Имя                   TEXT NOT NULL,
    Отчество              TEXT,
    Номер_аттестата       TEXT NOT NULL UNIQUE,
    Дата_выдачи_аттестата TEXT NOT NULL
);
CREATE TABLE Экзамены (
    Код_экзамена    INTEGER PRIMARY KEY,
    Предмет         TEXT NOT NULL,
    Дата_проведения TEXT NOT NULL,
    Тип_экзамена    TEXT NOT NULL
                    CHECK (Тип_экзамена IN ('вступительный','школьный','олимпиада')),
    Факультет       TEXT NOT NULL
);
CREATE TABLE Оценки (
    Код_экзамена      INTEGER NOT NULL,
    Номер_абитуриента INTEGER NOT NULL,
    Оценка            INTEGER NOT NULL CHECK (Оценка BETWEEN 1 AND 5),
    PRIMARY KEY (Код_экзамена, Номер_абитуриента),
    FOREIGN KEY (Код_экзамена) REFERENCES Экзамены(Код_экзамена)
        ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Номер_абитуриента) REFERENCES Абитуриенты(Номер_абитуриента)
        ON DELETE CASCADE ON UPDATE CASCADE
);
""")

# ---------- DML ----------
cur.executescript("""
INSERT INTO Абитуриенты VALUES
(1,'Иванов','Иван','Иванович','АТ-001','2024-06-15'),
(2,'Петрова','Мария','Сергеевна','АТ-002','2024-06-16'),
(3,'Сидоров','Алексей','Петрович','АТ-003','2024-06-17'),
(4,'Кузнецова','Анна','Олеговна','АТ-004','2024-06-18'),
(5,'Морозов','Дмитрий','Андреевич','АТ-005','2024-06-19'),
(6,'Волкова','Елена','Игоревна','АТ-006','2024-06-20');

INSERT INTO Экзамены VALUES
(101,'Математика','2024-07-01','вступительный','ФИТ'),
(102,'Русский язык','2024-07-03','вступительный','ФИТ'),
(103,'Физика','2024-07-05','вступительный','ФИТ'),
(104,'Математика','2024-07-02','вступительный','ФЭН'),
(105,'Информатика','2024-07-06','вступительный','ФИТ');

INSERT INTO Оценки VALUES
(101,1,5),(102,1,4),(103,1,4),
(101,2,4),(102,2,5),(105,2,5),
(101,3,3),(102,3,4),
(104,4,5),(102,4,4),
(101,5,2),(105,5,3);
""")
conn.commit()

# ---------- Красивый вывод ----------
def show(title, sql):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    if not rows:
        print("(нет строк)"); return
    widths = [max(len(str(c)), *(len(str(r[i])) for r in rows)) for i, c in enumerate(cols)]
    print(" | ".join(str(c).ljust(widths[i]) for i, c in enumerate(cols)))
    print("-+-".join("-" * w for w in widths))
    for r in rows:
        print(" | ".join(str(v).ljust(widths[i]) for i, v in enumerate(r)))
    print(f"({len(rows)} строк)")

# ---------- Запросы ----------
show("ЗАПРОС 1: Фамилии и оценки на всех экзаменах", """
SELECT a.Фамилия, e.Предмет, o.Оценка
FROM Абитуриенты a
JOIN Оценки o   ON o.Номер_абитуриента = a.Номер_абитуриента
JOIN Экзамены e ON e.Код_экзамена      = o.Код_экзамена
ORDER BY a.Фамилия, e.Предмет;
""")

show("ЗАПРОС 2: Оценки по математике (оценка ↓, фамилия ↑)", """
SELECT a.Фамилия, o.Оценка
FROM Абитуриенты a
JOIN Оценки o   ON o.Номер_абитуриента = a.Номер_абитуриента
JOIN Экзамены e ON e.Код_экзамена      = o.Код_экзамена
WHERE e.Предмет = 'Математика'
ORDER BY o.Оценка DESC, a.Фамилия ASC;
""")

show("ЗАПРОС 3: Абитуриенты без оценок", """
SELECT a.Номер_абитуриента, a.Фамилия, a.Имя, a.Отчество
FROM Абитуриенты a
LEFT JOIN Оценки o ON o.Номер_абитуриента = a.Номер_абитуриента
WHERE o.Номер_абитуриента IS NULL;
""")

# ---------- Проверка ограничений ----------
print("\n" + "=" * 60)
print("ПРОВЕРКА ОГРАНИЧЕНИЙ ЦЕЛОСТНОСТИ")
print("=" * 60)
tests = [
    ("CHECK (оценка 10)",         "INSERT INTO Оценки VALUES (101,6,10);"),
    ("UNIQUE (дубль аттестата)",  "INSERT INTO Абитуриенты VALUES (7,'Т','Т','Т','АТ-001','2024-01-01');"),
    ("FOREIGN KEY (экзамен 999)", "INSERT INTO Оценки VALUES (999,1,5);"),
    ("NOT NULL (пустая фамилия)", "INSERT INTO Абитуриенты VALUES (8,NULL,'И','О','АТ-008','2024-01-01');"),
]
for name, sql in tests:
    try:
        cur.execute(sql); conn.commit()
        print(f"  [ПЛОХО] {name}: ограничение НЕ сработало")
    except Exception as e:
        print(f"  [OK]    {name}: {e}")

# ---------- Каскадное удаление ----------
print("\n" + "=" * 60)
print("ПРОВЕРКА ON DELETE CASCADE")
print("=" * 60)
cur.execute("DELETE FROM Абитуриенты WHERE Номер_абитуриента = 5;")
cur.execute("SELECT COUNT(*) FROM Оценки WHERE Номер_абитуриента = 5;")
print(f"  После удаления абитуриента №5 осталось его оценок: {cur.fetchone()[0]} (должно быть 0)")

# вернуть данные обратно, чтобы БД осталась полной
cur.execute("INSERT INTO Абитуриенты VALUES (5,'Морозов','Дмитрий','Андреевич','АТ-005','2024-06-19');")
cur.execute("INSERT INTO Оценки VALUES (101,5,2),(105,5,3);")
conn.commit()

conn.close()
print("\nГотово. Файл БД: lab.db")