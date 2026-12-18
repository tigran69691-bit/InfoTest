
import os
import psycopg2

from flask import (
    Flask, render_template, request, render_template_string
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "infotest-secret-key")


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


@app.route("/results")
def results_page():
    conn = get_db()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT score, total, created_at
                FROM test_results
                ORDER BY id ASC
            """)
            records = cur.fetchall()
    finally:
        conn.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Результаты участников — ИнфоТест</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #101827;
                color: white;
                padding: 25px;
            }
            h1 { color: #72aaff; }
            .info {
                background: #1d2b42;
                padding: 15px;
                border-radius: 12px;
                margin: 20px 0;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                background: #1d2b42;
                margin-top: 20px;
            }
            th, td {
                padding: 13px;
                border-bottom: 1px solid #40516b;
                text-align: left;
            }
            th { color: #72aaff; }
            a { color: #72aaff; }
            footer {
                margin-top: 35px;
                text-align: center;
                color: #9aa9bd;
            }
            @media(max-width: 600px) {
                body { padding: 10px; }
                table { font-size: 13px; }
                th, td { padding: 8px; }
            }
        </style>
    </head>
    <body>
        <h1>Результаты участников</h1>

        <div class="info">
            <h3>Всего прохождений: {{ records|length }}</h3>
        </div>

        <table>
            <tr>
                <th>Участник</th>
                <th>Баллы</th>
                <th>Дата</th>
            </tr>

            {% for item in records %}
            <tr>
                <td>Участник №{{ loop.index }}</td>
                <td>{{ item[0] }} из {{ item[1] }}</td>
                <td>{{ item[2].strftime('%d.%m.%Y %H:%M') }}</td>
            </tr>
            {% else %}
            <tr>
                <td colspan="3">Пока никто не прошёл тест.</td>
            </tr>
            {% endfor %}
        </table>

        <p><a href="/">Вернуться на главную</a></p>

        <footer>
            Разработано Тиграном Татаряном
        </footer>
    </body>
    </html>
    """, records=records)


if __name__ == "__main__":
    app.run(debug=True)
