
import os
import hmac
import psycopg2

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, render_template_string
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")

QUESTIONS = [
    {
        "question": "Что такое информатика?",
        "answers": [
            "Наука о погоде",
            "Наука об информации и способах её обработки",
            "Наука о животных",
            "Наука о растениях"
        ],
        "correct": 1,
        "explanation": "Информатика изучает информацию, способы её хранения, обработки и передачи."
    },
    {
        "question": "Какое устройство является устройством ввода?",
        "answers": ["Монитор", "Принтер", "Клавиатура", "Колонки"],
        "correct": 2,
        "explanation": "Клавиатура используется для ввода информации в компьютер."
    },
    {
        "question": "Сколько бит содержится в одном байте?",
        "answers": ["4", "8", "16", "32"],
        "correct": 1,
        "explanation": "Один байт состоит из восьми бит."
    },
    {
        "question": "Как называется главная память компьютера?",
        "answers": ["Оперативная память", "Флешка", "Жёсткий диск", "Дискета"],
        "correct": 0,
        "explanation": "Оперативная память (ОЗУ) временно хранит данные, необходимые процессору."
    },
    {
        "question": "Какое расширение обычно имеют файлы Python?",
        "answers": [".html", ".css", ".py", ".jpg"],
        "correct": 2,
        "explanation": "Файлы с программным кодом Python обычно имеют расширение .py."
    },
    {
        "question": "Что такое алгоритм?",
        "answers": [
            "Компьютерная игра",
            "Последовательность действий для решения задачи",
            "Вид компьютера",
            "Графическое изображение"
        ],
        "correct": 1,
        "explanation": "Алгоритм — это точная последовательность действий для достижения результата."
    },
    {
        "question": "Как называется всемирная компьютерная сеть?",
        "answers": ["Bluetooth", "Windows", "Internet", "Excel"],
        "correct": 2,
        "explanation": "Интернет — глобальная система объединённых компьютерных сетей."
    },
    {
        "question": "Какое устройство выводит изображение?",
        "answers": ["Мышь", "Монитор", "Микрофон", "Сканер"],
        "correct": 1,
        "explanation": "Монитор предназначен для отображения визуальной информации."
    },
    {
        "question": "Что означает HTML?",
        "answers": [
            "Язык разметки гипертекста",
            "Операционная система",
            "Антивирус",
            "Графический редактор"
        ],
        "correct": 0,
        "explanation": "HTML используется для создания структуры веб-страниц."
    },
    {
        "question": "Какой язык программирования мы используем для проекта?",
        "answers": ["JavaScript", "C++", "Python", "Pascal"],
        "correct": 2,
        "explanation": "Основная программа нашего проекта написана на Python."
    },
    {
        "question": "Что такое браузер?",
        "answers": [
            "Устройство для печати",
            "Программа для просмотра сайтов",
            "Язык программирования",
            "Компьютерная мышь"
        ],
        "correct": 1,
        "explanation": "Браузер позволяет открывать и просматривать веб-сайты."
    },
    {
        "question": "Как называется вредоносная программа?",
        "answers": ["Вирус", "Текстовый документ", "Архив", "Таблица"],
        "correct": 0,
        "explanation": "Компьютерный вирус — разновидность вредоносного программного обеспечения."
    },
    {
        "question": "Что такое база данных?",
        "answers": [
            "Набор случайных картинок",
            "Организованная совокупность данных",
            "Музыкальный файл",
            "Компьютерная игра"
        ],
        "correct": 1,
        "explanation": "База данных предназначена для хранения и организации информации."
    },
    {
        "question": "Какое число является двоичным?",
        "answers": ["102", "205", "1011", "348"],
        "correct": 2,
        "explanation": "В двоичной системе используются только цифры 0 и 1."
    },
    {
        "question": "Для чего нужен CSS?",
        "answers": [
            "Для оформления веб-страниц",
            "Для очистки компьютера",
            "Для создания паролей",
            "Для записи звука"
        ],
        "correct": 0,
        "explanation": "CSS отвечает за внешний вид сайта: цвета, шрифты, размеры и расположение элементов."
    }
]


def get_db():
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("Не настроена переменная DATABASE_URL")

    return psycopg2.connect(database_url)


def init_db():
    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS test_results (
                    id SERIAL PRIMARY KEY,
                    score INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
        conn.commit()
    finally:
        conn.close()


_db_initialized = False


@app.before_request
def ensure_db():
    global _db_initialized

    if not _db_initialized:
        init_db()
        _db_initialized = True


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/quiz")
def quiz():
    return render_template("quiz.html", questions=QUESTIONS)


@app.route("/result", methods=["POST"])
def result():
    score = 0
    results = []

    for i, question in enumerate(QUESTIONS):
        selected = request.form.get(f"question_{i}")

        try:
            selected_index = int(selected)
        except (TypeError, ValueError):
            selected_index = -1

        correct = selected_index == question["correct"]

        if correct:
            score += 1

        results.append({
            "question": question["question"],
            "selected": (
                question["answers"][selected_index]
                if 0 <= selected_index < len(question["answers"])
                else "Ответ не выбран"
            ),
            "correct_answer": question["answers"][question["correct"]],
            "correct": correct,
            "explanation": question["explanation"]
        })

    # Сохраняем результат участника
    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO test_results (score, total)
                VALUES (%s, %s)
                """,
                (score, len(QUESTIONS))
            )
        conn.commit()
    finally:
        conn.close()

    return render_template(
        "result.html",
        score=score,
        total=len(QUESTIONS),
        results=results
    )


# Страница входа администратора
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        password = request.form.get("password", "")
        admin_password = os.environ.get("ADMIN_PASSWORD", "")

        if admin_password and hmac.compare_digest(
            password, admin_password
        ):
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))

        return render_template_string(LOGIN_HTML, error="Неверный пароль")

    if not session.get("admin_logged_in"):
        return render_template_string(LOGIN_HTML, error="")

    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, score, total, created_at
                FROM test_results
                ORDER BY created_at DESC
            """)
            records = cur.fetchall()

            cur.execute("""
                SELECT COUNT(*), AVG(score)
                FROM test_results
            """)
            stats = cur.fetchone()
    finally:
        conn.close()

    count = stats[0] or 0
    average = round(float(stats[1]), 2) if stats[1] is not None else 0

    rows = ""

    for participant_id, score, total, date in records:
        percent = round(score / total * 100) if total else 0

        rows += f"""
        <tr>
            <td>Участник №{participant_id}</td>
            <td>{score} из {total}</td>
            <td>{percent}%</td>
            <td>{date.strftime('%d.%m.%Y %H:%M')}</td>
        </tr>
        """

    if not rows:
        rows = '<tr><td colspan="4">Пока результатов нет</td></tr>'

    return render_template_string(
        ADMIN_HTML,
        count=count,
        average=average,
        rows=rows
    )


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("admin"))


LOGIN_HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Вход администратора</title>
<style>
body {
    font-family: Arial, sans-serif;
    background: #101827;
    color: white;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    margin: 0;
}
.box {
    background: #1d2b42;
    padding: 35px;
    border-radius: 15px;
    width: 300px;
    text-align: center;
}
input, button {
    box-sizing: border-box;
    width: 100%;
    padding: 12px;
    margin-top: 12px;
    border-radius: 7px;
    border: none;
}
button {
    background: #3985ff;
    color: white;
    cursor: pointer;
}
.error { color: #ff7777; }
</style>
</head>
<body>
<div class="box">
    <h2>Панель администратора</h2>
    <p>Введите пароль для входа</p>
    <form method="POST">
        <input type="password" name="password"
               placeholder="Пароль" required>
        <button type="submit">Войти</button>
    </form>
    <p class="error">{{ error }}</p>
</div>
</body>
</html>
"""


ADMIN_HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Результаты ИнфоТест</title>
<style>
body {
    font-family: Arial, sans-serif;
    background: #101827;
    color: white;
    padding: 25px;
}
h1 { color: #72aaff; }
.stats {
    display: flex;
    gap: 15px;
    flex-wrap: wrap;
}
.card {
    background: #1d2b42;
    padding: 20px;
    border-radius: 12px;
    min-width: 180px;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 25px;
    background: #1d2b42;
}
th, td {
    padding: 13px;
    border-bottom: 1px solid #40516b;
    text-align: left;
}
th { color: #72aaff; }
a { color: #72aaff; }
@media(max-width: 600px) {
    body { padding: 10px; }
    table { font-size: 12px; }
    th, td { padding: 8px; }
}
</style>
</head>
<body>
<h1>Панель администратора — ИнфоТест</h1>

<div class="stats">
    <div class="card">
        <h3>Всего прохождений</h3>
        <h2>{{ count }}</h2>
    </div>
    <div class="card">
        <h3>Средний результат</h3>
        <h2>{{ average }} / 15</h2>
    </div>
</div>

<h2>Результаты участников</h2>

<table>
<thead>
<tr>
    <th>Участник</th>
    <th>Баллы</th>
    <th>Процент</th>
    <th>Дата</th>
</tr>
</thead>
<tbody>
{{ rows|safe }}
</tbody>
</table>

<p><a href="/admin/logout">Выйти из аккаунта</a></p>
</body>
</html>
"""


if __name__ == "__main__":
    app.run(debug=True)
