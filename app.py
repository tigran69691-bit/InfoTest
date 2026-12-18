
import os
import hmac
import psycopg2
from flask import Flask, render_template, request, redirect, url_for, session, render_template_string

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")

def get_db():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL не настроен")
    return psycopg2.connect(database_url)

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS test_results (
            id SERIAL PRIMARY KEY,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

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

    return render_template(
        "result.html",
        score=score,
        total=len(QUESTIONS),
        results=results
    )


if __name__ == "__main__":
    app.run(debug=True)
