import os
import json
import random
import secrets

import psycopg2
from flask import Flask, render_template, render_template_string, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "infotest-secret-key")


def get_db():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("Не настроена переменная DATABASE_URL")
    return psycopg2.connect(database_url)


def init_db():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            # Старая таблица результатов не удаляется и не изменяется.
            cur.execute("""
                CREATE TABLE IF NOT EXISTS test_results (
                    id SERIAL PRIMARY KEY,
                    score INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Здесь временно хранятся вопросы конкретного прохождения.
            cur.execute("""
                CREATE TABLE IF NOT EXISTS quiz_sessions (
                    token TEXT PRIMARY KEY,
                    questions TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cur.execute("""
                DELETE FROM quiz_sessions
                WHERE created_at < CURRENT_TIMESTAMP - INTERVAL '1 day'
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


def make_question(question, correct_answer, wrong_answers, explanation):
    answers = [str(correct_answer)] + [str(x) for x in wrong_answers]
    random.shuffle(answers)
    return {
        "question": question,
        "answers": answers,
        "correct": answers.index(str(correct_answer)),
        "explanation": explanation
    }


def build_question_bank():
    questions = [
        make_question("Что изучает информатика?",
            "Информацию и способы её обработки",
            ["Погоду и климат", "Строение растений", "Только устройство компьютеров"],
            "Информатика изучает информацию, способы её хранения, обработки, передачи и использования."),
        make_question("Сколько бит содержится в одном байте?", "8",
            ["2", "4", "16"],
            "Один байт состоит из 8 бит."),
        make_question("Какое устройство является устройством ввода?", "Клавиатура",
            ["Монитор", "Принтер", "Колонки"],
            "Клавиатура передаёт компьютеру введённые пользователем символы."),
        make_question("Какое устройство выводит изображение?", "Монитор",
            ["Мышь", "Сканер", "Микрофон"],
            "Монитор выводит визуальную информацию на экран."),
        make_question("Что такое алгоритм?", "Точная последовательность действий для решения задачи",
            ["Компьютерная игра", "Название детали компьютера", "Любой набор случайных команд"],
            "Алгоритм — конечная и понятная последовательность команд для достижения результата."),
        make_question("Какое расширение обычно имеют файлы Python?", ".py",
            [".html", ".jpg", ".mp3"],
            "Файлы с исходным кодом Python обычно сохраняются с расширением .py."),
        make_question("Для чего используется HTML?", "Для создания структуры веб-страниц",
            ["Для управления питанием компьютера", "Для обработки звука", "Для защиты от вирусов"],
            "HTML задаёт структуру страницы: заголовки, абзацы, ссылки, изображения и другие элементы."),
        make_question("Для чего используется CSS?", "Для оформления веб-страниц",
            ["Для хранения паролей", "Для создания операционной системы", "Для вычисления корней уравнений"],
            "CSS задаёт внешний вид страницы: цвета, шрифты, отступы и расположение элементов."),
        make_question("Что такое браузер?", "Программа для просмотра сайтов",
            ["Устройство для печати", "Язык программирования", "Вид компьютерной памяти"],
            "Браузер открывает и отображает веб-страницы."),
        make_question("Что такое база данных?", "Организованная совокупность данных",
            ["Набор случайных картинок", "Компьютерная игра", "Только текстовый файл"],
            "База данных позволяет организованно хранить, искать и изменять информацию."),
        make_question("Какая память хранит данные временно во время работы программ?", "Оперативная память (ОЗУ)",
            ["Жёсткий диск", "Флеш-накопитель", "DVD-диск"],
            "ОЗУ хранит данные, которые нужны процессору прямо сейчас. При выключении питания её содержимое обычно теряется."),
        make_question("Как называется всемирная компьютерная сеть?", "Интернет",
            ["Bluetooth", "USB", "HTML"],
            "Интернет — глобальная сеть, объединяющая множество компьютерных сетей."),
        make_question("Какие цифры используются в двоичной системе счисления?", "0 и 1",
            ["От 0 до 7", "От 0 до 9", "Только 1 и 2"],
            "Основание двоичной системы равно 2, поэтому в ней используются только цифры 0 и 1."),
        make_question("Какое число является двоичным?", "101101",
            ["10201", "208", "3101"],
            "Двоичная запись может содержать только нули и единицы."),
        make_question("Чему равна сумма 1 + 1 в двоичной системе?", "10",
            ["2", "11", "1"],
            "В двоичной системе 1 + 1 даёт 0 в текущем разряде и перенос 1 в следующий. Поэтому результат — 10₂."),
        make_question("Что означает команда print() в Python?", "Выводит информацию на экран",
            ["Считывает файл", "Останавливает компьютер", "Создаёт папку"],
            "Функция print() выводит переданные ей значения в консоль."),
        make_question("Какой символ используется для комментария в Python?", "#",
            ["//", "<!--", "$"],
            "В Python текст после символа # в строке считается комментарием."),
        make_question("Какой тип данных в Python хранит целые числа?", "int",
            ["str", "bool", "list"],
            "Тип int предназначен для целых чисел, например 7 или -12."),
        make_question("Какой тип данных хранит текст в Python?", "str",
            ["int", "float", "bool"],
            "Строки имеют тип str и обычно записываются в кавычках."),
        make_question("Как записывается условие «равно» в Python?", "==",
            ["=", "!=", "=>"],
            "Оператор == сравнивает два значения. Один знак = используется для присваивания."),
        make_question("Что делает цикл for?", "Повторяет действия для элементов последовательности",
            ["Удаляет программу", "Выключает компьютер", "Только сравнивает числа"],
            "Цикл for перебирает элементы последовательности и выполняет тело цикла для каждого элемента."),
        make_question("Что такое переменная в программе?", "Именованное место для хранения значения",
            ["Физическая часть компьютера", "Ошибка программы", "Вид принтера"],
            "Переменная связывает имя со значением, которое программа может использовать и изменять."),
        make_question("Какое значение имеет выражение 5 // 2 в Python?", "2",
            ["2.5", "3", "1"],
            "Оператор // выполняет целочисленное деление: дробная часть отбрасывается."),
        make_question("Какое значение имеет выражение 5 % 2 в Python?", "1",
            ["2", "2.5", "0"],
            "Оператор % возвращает остаток от деления. При делении 5 на 2 остаток равен 1."),
        make_question("Что такое компьютерный вирус?", "Вредоносная программа",
            ["Устройство ввода", "Операционная система", "Формат изображения"],
            "Компьютерный вирус — вредоносная программа, способная распространяться и выполнять нежелательные действия."),
        make_question("Что такое операционная система?", "Программное обеспечение, управляющее компьютером",
            ["Только браузер", "Текстовый документ", "Устройство хранения"],
            "Операционная система управляет ресурсами компьютера и обеспечивает запуск приложений."),
        make_question("Какое из перечисленных устройств является носителем информации?", "Флеш-накопитель",
            ["Монитор", "Клавиатура", "Колонки"],
            "Флеш-накопитель предназначен для долговременного хранения и переноса файлов."),
        make_question("Сколько килобайт в одном мегабайте при двоичном способе подсчёта?", "1024",
            ["100", "1000", "8"],
            "В традиционной школьной информатике 1 Мбайт = 1024 Кбайт."),
        make_question("Сколько байт в 2 Кбайтах?", "2048",
            ["2000", "1024", "256"],
            "2 × 1024 = 2048 байт."),
        make_question("Что такое кодирование информации?", "Представление информации с помощью условных знаков",
            ["Удаление информации", "Выключение компьютера", "Увеличение громкости"],
            "Кодирование — преобразование информации в форму, удобную для хранения, передачи или обработки."),
        make_question("Как называется наименьшая единица измерения информации?", "Бит",
            ["Байт", "Килобайт", "Мегабайт"],
            "Бит может принимать одно из двух значений: 0 или 1."),
        make_question("Какое логическое действие даёт истину, если оба условия истинны?", "И (AND)",
            ["ИЛИ (OR)", "НЕ (NOT)", "XOR"],
            "Логическое И истинно только тогда, когда истинны оба операнда."),
        make_question("Какое логическое действие меняет истину на ложь и наоборот?", "НЕ (NOT)",
            ["И (AND)", "ИЛИ (OR)", "Сложение"],
            "Операция НЕ инвертирует логическое значение: NOT True = False."),
        make_question("Что получится при логическом ИЛИ: 0 OR 1?", "1",
            ["0", "2", "Не определено"],
            "ИЛИ даёт 1, если хотя бы один из операндов равен 1."),
        make_question("Как называется схема, в которой действия выполняются одно за другим?", "Линейный алгоритм",
            ["Циклический алгоритм", "Разветвляющийся алгоритм", "Случайный алгоритм"],
            "В линейном алгоритме команды выполняются последовательно, без ветвлений и повторений."),
        make_question("Как называется алгоритм с выбором одного из путей по условию?", "Разветвляющийся",
            ["Линейный", "Циклический", "Архивный"],
            "В разветвляющемся алгоритме дальнейшие действия зависят от результата проверки условия."),
        make_question("Что такое файл?", "Именованная область данных на носителе",
            ["Только папка", "Часть клавиатуры", "Вид алгоритма"],
            "Файл — набор данных, сохранённый под определённым именем."),
        make_question("Как называется программа для работы с электронными таблицами?", "Табличный процессор",
            ["Графический драйвер", "Браузер", "Архиватор"],
            "Табличный процессор позволяет работать с таблицами, формулами и диаграммами."),
    ]

    # Каждый запуск создаёт новые числовые примеры.
    for _ in range(4):
        number = random.randint(2, 31)
        binary = format(number, "b")
        questions.append(make_question(
            f"Переведи двоичное число {binary}₂ в десятичную систему.",
            str(number),
            [str(number + random.randint(1, 5)), str(max(0, number - random.randint(1, 3))), str(number * 2)],
            f"Разложим число по степеням двойки: {binary}₂ = {number}₁₀. "
            f"Например, для записи {binary}₂ складываются значения разрядов, где стоит 1."
        ))

        number = random.randint(3, 45)
        binary = format(number, "b")
        questions.append(make_question(
            f"Переведи десятичное число {number}₁₀ в двоичную систему.",
            binary,
            [format(number + 1, "b"), format(number + 2, "b"), format(max(1, number - 1), "b")],
            f"Делим {number} на 2 и записываем остатки, затем читаем их снизу вверх. "
            f"Получаем {binary}₂."
        ))

        a, b = random.randint(1, 15), random.randint(1, 15)
        total = a + b
        questions.append(make_question(
            f"Сложи двоичные числа {format(a, 'b')}₂ + {format(b, 'b')}₂.",
            format(total, "b"),
            [format(total + 1, "b"), format(total + 2, "b"), format(total + 3, "b")],
            f"Переведём числа в десятичную систему: {a} + {b} = {total}. "
            f"Переводим сумму обратно в двоичную систему: {total}₁₀ = {format(total, 'b')}₂."
        ))

        kilobytes = random.randint(2, 12)
        questions.append(make_question(
            f"Сколько байт содержится в {kilobytes} Кбайтах?",
            str(kilobytes * 1024),
            [str(kilobytes * 1000), str(kilobytes * 512), str(kilobytes * 2048)],
            f"В 1 Кбайте 1024 байта. Умножаем: {kilobytes} × 1024 = {kilobytes * 1024} байт."
        ))

        bits = random.choice([16, 24, 32, 40, 48, 64])
        questions.append(make_question(
            f"Сколько байт составляют {bits} бит?",
            str(bits // 8),
            [str(bits // 4), str(bits * 8), str(bits // 16)],
            f"В одном байте 8 бит. Делим {bits} на 8: {bits} ÷ 8 = {bits // 8} байт."
        ))

    return questions


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/quiz")
def quiz():
    bank = build_question_bank()
    selected_questions = random.sample(bank, 20)

    token = secrets.token_urlsafe(24)
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO quiz_sessions (token, questions) VALUES (%s, %s)",
                (token, json.dumps(selected_questions, ensure_ascii=False))
            )
        conn.commit()
    finally:
        conn.close()

    session["quiz_token"] = token
    return render_template("quiz.html", questions=selected_questions)


@app.route("/result", methods=["POST"])
def result():
    token = session.pop("quiz_token", None)
    if not token:
        return redirect(url_for("quiz"))

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT questions FROM quiz_sessions WHERE token = %s", (token,))
            row = cur.fetchone()
            cur.execute("DELETE FROM quiz_sessions WHERE token = %s", (token,))
        conn.commit()
    finally:
        conn.close()

    if not row:
        return redirect(url_for("quiz"))

    questions = json.loads(row[0])
    score = 0
    results = []

    for i, question in enumerate(questions):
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
                "INSERT INTO test_results (score, total) VALUES (%s, %s)",
                (score, len(questions))
            )
        conn.commit()
    finally:
        conn.close()

    return render_template(
        "result.html",
        score=score,
        total=len(questions),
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
            body { font-family: Arial, sans-serif; background: #101827; color: white; padding: 25px; }
            h1 { color: #72aaff; }
            .info { background: #1d2b42; padding: 15px; border-radius: 12px; margin: 20px 0; }
            table { width: 100%; border-collapse: collapse; background: #1d2b42; margin-top: 20px; }
            th, td { padding: 13px; border-bottom: 1px solid #40516b; text-align: left; }
            th { color: #72aaff; }
            a { color: #72aaff; }
            footer { margin-top: 35px; text-align: center; color: #9aa9bd; }
            @media(max-width: 600px) { body { padding: 10px; } table { font-size: 13px; } th, td { padding: 8px; } }
        </style>
    </head>
    <body>
        <h1>Результаты участников</h1>
        <div class="info"><h3>Всего прохождений: {{ records|length }}</h3></div>
        <table>
            <tr><th>Участник</th><th>Баллы</th><th>Дата</th></tr>
            {% for item in records %}
            <tr>
                <td>Участник №{{ loop.index }}</td>
                <td>{{ item[0] }} из {{ item[1] }}</td>
                <td>{{ item[2].strftime('%d.%m.%Y %H:%M') }}</td>
            </tr>
            {% else %}
            <tr><td colspan="3">Пока никто не прошёл тест.</td></tr>
            {% endfor %}
        </table>
        <p><a href="/">Вернуться на главную</a></p>
        <footer>Разработано Тиграном Татаряном</footer>
    </body>
    </html>
    """, records=records)


if __name__ == "__main__":
    app.run(debug=True)
