from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.uix.slider import Slider
from kivy.uix.behaviors import ButtonBehavior
from kivy.core.window import Window
from kivy.core.text import LabelBase, Label as CoreLabel
from kivy.metrics import dp
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Line, Mesh, Ellipse, RoundedRectangle
import requests
import threading
import re
import math
import os
import time
import json
import datetime
import hashlib

Window.softinput_mode = 'below_target'

API_KEY = "AQ.Ab8RN6JFI_aDjAB86lV71KUAg6P4m0NW3hVnxRDD9vQV-3othQ"
MODEL = "gemini-3.5-flash-lite"
API_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"


def register_fonts():
    serif_candidates = [
        "/system/fonts/NotoSerif-Regular.ttf",
        "/system/fonts/NotoSerif.ttf",
        "/system/fonts/DroidSerif-Regular.ttf",
    ]
    sans_candidates = [
        "/system/fonts/Roboto-Regular.ttf",
        "/system/fonts/NotoSans-Regular.ttf",
        "/system/fonts/DroidSans.ttf",
    ]
    serif_path = next((p for p in serif_candidates if os.path.exists(p)), None)
    sans_path = next((p for p in sans_candidates if os.path.exists(p)), None)
    if not sans_path:
        sans_path = serif_path
    if not serif_path:
        serif_path = sans_path
    if sans_path:
        LabelBase.register(name="UIFont", fn_regular=sans_path, fn_bold=sans_path)
    if serif_path:
        LabelBase.register(name="PaperFont", fn_regular=serif_path, fn_bold=serif_path)
    return ("PaperFont" if serif_path else "Roboto"), ("UIFont" if sans_path else "Roboto")


PAPER_FONT, UI_FONT = register_fonts()

THEMES = {
    'light': {
        'name_ru': 'Светлая', 'name_en': 'Light',
        'bg': (0.95, 0.96, 0.98, 1),
        'panel': (0.90, 0.92, 0.95, 1),
        'card': (1.0, 1.0, 1.0, 1),
        'card_border': (0.82, 0.85, 0.90, 1),
        'input_bg': (0.97, 0.98, 1.0, 1),
        'input_border': (0.78, 0.82, 0.88, 1),
        'btn_bg': (0.88, 0.91, 0.95, 1),
        'btn_down': (0.80, 0.84, 0.90, 1),
        'btn_border': (0.74, 0.78, 0.85, 1),
        'accent': (0.18, 0.42, 0.86, 1),
        'accent_light': (0.45, 0.66, 0.98, 1),
        'accent_text': (1, 1, 1, 1),
        'text': (0.10, 0.12, 0.16, 1),
        'muted': (0.42, 0.46, 0.54, 1),
        'sheet_bg': (1.0, 1.0, 1.0, 1),
        'sheet_border': (0.82, 0.85, 0.90, 1),
        'ink': (0.12, 0.13, 0.16, 1),
        'ink_title': (0.16, 0.36, 0.68, 1),
        'ink_green': (0.06, 0.45, 0.22, 1),
        'ink_blue': (0.10, 0.25, 0.60, 1),
        'ink_red': (0.72, 0.15, 0.15, 1),
        'scratch_bg': (0.86, 0.88, 0.92, 1),
        'scratch_sheet': (0.995, 0.985, 0.96, 1),
        'scratch_border': (0.76, 0.79, 0.85, 1),
        'scratch_grid': (0.80, 0.87, 0.94, 1),
        'scratch_margin': (0.88, 0.58, 0.58, 0.75),
        'flame': (0.86, 0.42, 0.10, 1),
        'flame_dim': (0.78, 0.80, 0.84, 1),
        'flame_cutout': (1.0, 1.0, 1.0, 1),
        'nav_bg': (0.93, 0.95, 0.98, 1),
        'nav_active_bg': (0.85, 0.90, 0.98, 1),
    },
    'dark': {
        'name_ru': 'Тёмная', 'name_en': 'Dark',
        'bg': (0.06, 0.07, 0.09, 1),
        'panel': (0.09, 0.105, 0.14, 1),
        'card': (0.10, 0.115, 0.15, 1),
        'card_border': (0.22, 0.26, 0.34, 1),
        'input_bg': (0.12, 0.14, 0.19, 1),
        'input_border': (0.24, 0.28, 0.36, 1),
        'btn_bg': (0.15, 0.18, 0.24, 1),
        'btn_down': (0.20, 0.24, 0.32, 1),
        'btn_border': (0.24, 0.28, 0.36, 1),
        'accent': (0.20, 0.45, 0.85, 1),
        'accent_light': (0.45, 0.68, 1.0, 1),
        'accent_text': (1, 1, 1, 1),
        'text': (0.95, 0.96, 0.98, 1),
        'muted': (0.64, 0.69, 0.78, 1),
        'sheet_bg': (0.10, 0.115, 0.15, 1),
        'sheet_border': (0.24, 0.29, 0.38, 1),
        'ink': (0.92, 0.94, 0.98, 1),
        'ink_title': (0.55, 0.68, 0.86, 1),
        'ink_green': (0.55, 0.90, 0.70, 1),
        'ink_blue': (0.62, 0.80, 1.0, 1),
        'ink_red': (0.95, 0.55, 0.55, 1),
        'scratch_bg': (0.075, 0.09, 0.125, 1),
        'scratch_sheet': (0.115, 0.135, 0.175, 1),
        'scratch_border': (0.24, 0.29, 0.38, 1),
        'scratch_grid': (0.17, 0.205, 0.27, 1),
        'scratch_margin': (0.42, 0.24, 0.28, 0.75),
        'flame': (1.0, 0.56, 0.16, 1),
        'flame_dim': (0.32, 0.34, 0.40, 1),
        'flame_cutout': (0.06, 0.07, 0.09, 1),
        'nav_bg': (0.08, 0.095, 0.125, 1),
        'nav_active_bg': (0.14, 0.22, 0.36, 1),
    },
    'neon': {
        'name_ru': 'Неон', 'name_en': 'Neon',
        'bg': (0.04, 0.03, 0.09, 1),
        'panel': (0.07, 0.06, 0.14, 1),
        'card': (0.09, 0.08, 0.18, 1),
        'card_border': (0.32, 0.18, 0.55, 1),
        'input_bg': (0.10, 0.09, 0.20, 1),
        'input_border': (0.36, 0.22, 0.62, 1),
        'btn_bg': (0.13, 0.11, 0.25, 1),
        'btn_down': (0.18, 0.15, 0.34, 1),
        'btn_border': (0.36, 0.22, 0.62, 1),
        'accent': (0.72, 0.25, 0.95, 1),
        'accent_light': (0.90, 0.50, 1.0, 1),
        'accent_text': (1, 1, 1, 1),
        'text': (0.95, 0.93, 1.0, 1),
        'muted': (0.68, 0.62, 0.82, 1),
        'sheet_bg': (0.09, 0.08, 0.18, 1),
        'sheet_border': (0.40, 0.24, 0.68, 1),
        'ink': (0.94, 0.92, 1.0, 1),
        'ink_title': (0.78, 0.55, 1.0, 1),
        'ink_green': (0.45, 1.0, 0.80, 1),
        'ink_blue': (0.55, 0.82, 1.0, 1),
        'ink_red': (1.0, 0.45, 0.65, 1),
        'scratch_bg': (0.05, 0.04, 0.11, 1),
        'scratch_sheet': (0.09, 0.08, 0.17, 1),
        'scratch_border': (0.38, 0.22, 0.62, 1),
        'scratch_grid': (0.20, 0.16, 0.36, 1),
        'scratch_margin': (0.55, 0.25, 0.42, 0.75),
        'flame': (0.80, 0.35, 1.0, 1),
        'flame_dim': (0.32, 0.28, 0.44, 1),
        'flame_cutout': (0.04, 0.03, 0.09, 1),
        'nav_bg': (0.06, 0.05, 0.13, 1),
        'nav_active_bg': (0.20, 0.14, 0.38, 1),
    },
    'berry': {
        'name_ru': 'Ягода', 'name_en': 'Berry',
        'bg': (0.96, 0.93, 0.94, 1),
        'panel': (0.93, 0.87, 0.90, 1),
        'card': (1.0, 0.99, 0.99, 1),
        'card_border': (0.85, 0.70, 0.78, 1),
        'input_bg': (1.0, 0.99, 0.99, 1),
        'input_border': (0.82, 0.64, 0.74, 1),
        'btn_bg': (0.93, 0.82, 0.88, 1),
        'btn_down': (0.88, 0.74, 0.82, 1),
        'btn_border': (0.80, 0.60, 0.70, 1),
        'accent': (0.78, 0.20, 0.42, 1),
        'accent_light': (0.95, 0.45, 0.62, 1),
        'accent_text': (1, 1, 1, 1),
        'text': (0.20, 0.10, 0.14, 1),
        'muted': (0.48, 0.34, 0.40, 1),
        'sheet_bg': (1.0, 0.99, 0.99, 1),
        'sheet_border': (0.85, 0.72, 0.78, 1),
        'ink': (0.20, 0.10, 0.14, 1),
        'ink_title': (0.60, 0.15, 0.35, 1),
        'ink_green': (0.08, 0.42, 0.24, 1),
        'ink_blue': (0.20, 0.25, 0.55, 1),
        'ink_red': (0.72, 0.15, 0.25, 1),
        'scratch_bg': (0.90, 0.84, 0.87, 1),
        'scratch_sheet': (1.0, 0.99, 0.985, 1),
        'scratch_border': (0.82, 0.66, 0.74, 1),
        'scratch_grid': (0.90, 0.82, 0.86, 1),
        'scratch_margin': (0.85, 0.45, 0.55, 0.75),
        'flame': (0.85, 0.20, 0.42, 1),
        'flame_dim': (0.78, 0.70, 0.74, 1),
        'flame_cutout': (1.0, 0.99, 0.99, 1),
        'nav_bg': (0.94, 0.90, 0.92, 1),
        'nav_active_bg': (0.96, 0.82, 0.88, 1),
    },
    'forest': {
        'name_ru': 'Лес', 'name_en': 'Forest',
        'bg': (0.05, 0.09, 0.07, 1),
        'panel': (0.07, 0.12, 0.10, 1),
        'card': (0.08, 0.14, 0.11, 1),
        'card_border': (0.16, 0.32, 0.24, 1),
        'input_bg': (0.09, 0.16, 0.12, 1),
        'input_border': (0.18, 0.36, 0.26, 1),
        'btn_bg': (0.11, 0.20, 0.15, 1),
        'btn_down': (0.15, 0.28, 0.20, 1),
        'btn_border': (0.18, 0.36, 0.26, 1),
        'accent': (0.16, 0.78, 0.55, 1),
        'accent_light': (0.40, 0.95, 0.72, 1),
        'accent_text': (0.03, 0.10, 0.07, 1),
        'text': (0.93, 1.0, 0.96, 1),
        'muted': (0.62, 0.78, 0.68, 1),
        'sheet_bg': (0.08, 0.14, 0.11, 1),
        'sheet_border': (0.18, 0.36, 0.26, 1),
        'ink': (0.93, 1.0, 0.96, 1),
        'ink_title': (0.45, 0.92, 0.70, 1),
        'ink_green': (0.50, 1.0, 0.65, 1),
        'ink_blue': (0.55, 0.88, 1.0, 1),
        'ink_red': (1.0, 0.55, 0.55, 1),
        'scratch_bg': (0.06, 0.11, 0.08, 1),
        'scratch_sheet': (0.09, 0.15, 0.12, 1),
        'scratch_border': (0.18, 0.36, 0.26, 1),
        'scratch_grid': (0.14, 0.26, 0.20, 1),
        'scratch_margin': (0.30, 0.42, 0.30, 0.75),
        'flame': (0.30, 0.95, 0.60, 1),
        'flame_dim': (0.22, 0.34, 0.28, 1),
        'flame_cutout': (0.05, 0.09, 0.07, 1),
        'nav_bg': (0.06, 0.11, 0.08, 1),
        'nav_active_bg': (0.11, 0.24, 0.17, 1),
    },
}

TOPIC_CATALOG = {
    'algebra': {
        'ru': 'Алгебра', 'en': 'Algebra',
        'topics': [
            {'ru': 'Линейные уравнения', 'en': 'Linear equations', 'tasks': [
                {'q': 'Решите уравнение: $2x + 5 = 13$', 'a': '4', 's': '2x = 8, x = 4'},
                {'q': 'Решите уравнение: $3x - 7 = 11$', 'a': '6', 's': '3x = 18, x = 6'},
                {'q': 'Решите уравнение: $5x = 45$', 'a': '9', 's': 'x = 45/5 = 9'},
            ]},
            {'ru': 'Квадратные уравнения', 'en': 'Quadratic equations', 'tasks': [
                {'q': 'Найдите сумму корней: $x^2 - 5x + 6 = 0$', 'a': '5', 's': 'По теореме Виета сумма корней равна 5'},
                {'q': 'Найдите произведение корней: $x^2 - 7x + 10 = 0$', 'a': '10', 's': 'По теореме Виета произведение равно 10'},
                {'q': 'Найдите положительный корень: $x^2 - 9 = 0$', 'a': '3', 's': 'x = 3 и x = -3'},
            ]},
            {'ru': 'Арифметическая прогрессия', 'en': 'Arithmetic progression', 'tasks': [
                {'q': 'Дана прогрессия: $a_1 = 3, d = 2$. Найдите $a_5$', 'a': '11', 's': 'a_5 = 3 + 4·2 = 11'},
                {'q': 'Дана прогрессия: $a_1 = 10, d = -3$. Найдите $a_4$', 'a': '1', 's': 'a_4 = 10 + 3·(-3) = 1'},
            ]},
            {'ru': 'Геометрическая прогрессия', 'en': 'Geometric progression', 'tasks': [
                {'q': 'Дано: $b_1 = 2, q = 3$. Найдите $b_4$', 'a': '54', 's': 'b_4 = 2·3^3 = 54'},
                {'q': 'Найдите сумму первых 5 членов: $b_1 = 3, q = 2$', 'a': '93', 's': 'S = 3·(2^5 - 1)/(2 - 1) = 93'},
            ]},
            {'ru': 'Степени и корни', 'en': 'Powers and roots', 'tasks': [
                {'q': 'Вычислите: $2^{10}$', 'a': '1024', 's': '2^10 = 1024'},
                {'q': 'Вычислите: $\\sqrt{169}$', 'a': '13', 's': '13^2 = 169'},
            ]},
            {'ru': 'Логарифмы', 'en': 'Logarithms', 'tasks': [
                {'q': 'Вычислите: $\\log_2 8$', 'a': '3', 's': '2^3 = 8'},
                {'q': 'Вычислите: $\\log_{10} 100$', 'a': '2', 's': '10^2 = 100'},
            ]},
            {'ru': 'Системы уравнений', 'en': 'Systems of equations', 'tasks': [
                {'q': 'Решите систему: $x + y = 5, x - y = 1$. Найдите $x$', 'a': '3', 's': '2x = 6, x = 3'},
                {'q': 'Решите систему: $x + y = 7, x - y = 3$. Найдите $y$', 'a': '2', 's': 'x = 5, y = 2'},
            ]},
            {'ru': 'Неравенства', 'en': 'Inequalities', 'tasks': [
                {'q': 'Наименьшее целое решение: $2x > 7$', 'a': '4', 's': 'x > 3.5, наименьшее целое 4'},
                {'q': 'Наибольшее целое решение: $3x \\le 10$', 'a': '3', 's': 'x <= 3.33, наибольшее целое 3'},
            ]},
            {'ru': 'Модуль числа', 'en': 'Absolute value', 'tasks': [
                {'q': 'Решите: $|x| = 7$. Найдите положительный корень', 'a': '7', 's': 'x = 7 или -7'},
                {'q': 'Вычислите: $|-12| + |5|$', 'a': '17', 's': '12 + 5 = 17'},
            ]},
            {'ru': 'Формулы сокращённого умножения', 'en': 'Short multiplication formulas', 'tasks': [
                {'q': 'Вычислите: $(a + b)^2$ при $a = 2, b = 3$', 'a': '25', 's': '(2+3)^2 = 25'},
                {'q': 'Вычислите: $a^2 - b^2$ при $a = 5, b = 3$', 'a': '16', 's': '25 - 9 = 16'},
            ]},
        ]
    },
    'analysis': {
        'ru': 'Математический анализ', 'en': 'Calculus',
        'topics': [
            {'ru': 'Пределы', 'en': 'Limits', 'tasks': [
                {'q': 'Вычислите предел: $\\lim_{x \\to 2} (3x + 1)$', 'a': '7', 's': '3·2 + 1 = 7'},
                {'q': 'Вычислите предел: $\\lim_{x \\to 0} \\frac{\\sin x}{x}$', 'a': '1', 's': 'Первый замечательный предел'},
            ]},
            {'ru': 'Производные', 'en': 'Derivatives', 'tasks': [
                {'q': 'Найдите производную $x^2$ в точке $x = 3$', 'a': '6', 's': "(x^2)' = 2x, 2·3 = 6"},
                {'q': 'Найдите производную $x^3$ в точке $x = 2$', 'a': '12', 's': "(x^3)' = 3x^2, 3·4 = 12"},
            ]},
            {'ru': 'Интегралы', 'en': 'Integrals', 'tasks': [
                {'q': 'Вычислите: $\\int_0^1 2x\\,dx$', 'a': '1', 's': 'x^2 от 0 до 1 = 1'},
                {'q': 'Вычислите: $\\int_0^2 x\\,dx$', 'a': '2', 's': 'x^2/2 от 0 до 2 = 2'},
            ]},
            {'ru': 'Исследование функций', 'en': 'Function analysis', 'tasks': [
                {'q': 'Найдите абсциссу вершины параболы: $y = x^2 - 4x + 3$', 'a': '2', 's': 'x_0 = 4/2 = 2'},
                {'q': 'Найдите минимум функции: $y = x^2 - 6x + 5$', 'a': '-4', 's': 'Вершина при x=3, y=-4'},
            ]},
            {'ru': 'Числовые последовательности', 'en': 'Sequences', 'tasks': [
                {'q': 'Предел последовательности $1/n$ при $n \\to \\infty$', 'a': '0', 's': '1/n стремится к 0'},
            ]},
            {'ru': 'Ряды', 'en': 'Series', 'tasks': [
                {'q': 'Сумма бесконечной геометрической прогрессии: $b_1=4, q=1/2$', 'a': '8', 's': 'S = 4/(1 - 1/2) = 8'},
            ]},
            {'ru': 'Дифференциальные уравнения', 'en': 'Differential equations', 'tasks': [
                {'q': 'Найдите общее решение: $y\' = 2x$ (без C)', 'a': 'x^2', 's': 'Интеграл 2x равен x^2'},
            ]},
            {'ru': 'Пределы с неопределённостью', 'en': 'Indeterminate limits', 'tasks': [
                {'q': 'Вычислите: $\\lim_{x \\to 1} \\frac{x^2 - 1}{x - 1}$', 'a': '2', 's': 'Сокращаем на (x-1), получаем x+1 -> 2'},
            ]},
        ]
    },
    'geometry': {
        'ru': 'Геометрия и тригонометрия', 'en': 'Geometry & Trigonometry',
        'topics': [
            {'ru': 'Прямоугольный треугольник', 'en': 'Right triangle', 'tasks': [
                {'q': 'Катеты равны 6 и 8. Найдите гипотенузу', 'a': '10', 's': '√(36+64)=10'},
                {'q': 'Гипотенуза 10, катет 6. Найдите второй катет', 'a': '8', 's': '√(100-36)=8'},
            ]},
            {'ru': 'Тригонометрия', 'en': 'Trigonometry', 'tasks': [
                {'q': 'Вычислите: $\\sin 30^\\circ$', 'a': '1/2', 's': 'sin30° = 1/2'},
                {'q': 'Вычислите: $\\cos 60^\\circ$', 'a': '1/2', 's': 'cos60° = 1/2'},
                {'q': 'Вычислите: $\\mathrm{tg}\\,45^\\circ$', 'a': '1', 's': 'tg45° = 1'},
            ]},
            {'ru': 'Окружность и круг', 'en': 'Circle', 'tasks': [
                {'q': 'Найдите площадь круга радиуса 3', 'a': '9π', 's': 'S = πr^2 = 9π'},
                {'q': 'Найдите длину окружности радиуса 2', 'a': '4π', 's': 'C = 2πr = 4π'},
            ]},
            {'ru': 'Многоугольники', 'en': 'Polygons', 'tasks': [
                {'q': 'Чему равна сумма углов выпуклого четырёхугольника?', 'a': '360°', 's': '(4-2)·180° = 360°'},
                {'q': 'Чему равна сумма углов шестиугольника?', 'a': '720°', 's': '(6-2)·180° = 720°'},
            ]},
            {'ru': 'Площади фигур', 'en': 'Areas', 'tasks': [
                {'q': 'Площадь треугольника: основание 10, высота 4', 'a': '20', 's': 'S = 1/2·10·4 = 20'},
            ]},
            {'ru': 'Объёмы тел', 'en': 'Volumes', 'tasks': [
                {'q': 'Объём куба с ребром 3', 'a': '27', 's': 'V = 3^3 = 27'},
            ]},
            {'ru': 'Теорема косинусов', 'en': 'Law of cosines', 'tasks': [
                {'q': 'Стороны 3 и 5, угол между ними 60°. Найдите третью сторону', 'a': '√19', 's': 'c^2 = 9 + 25 - 2·3·5·1/2 = 19'},
            ]},
            {'ru': 'Подобие треугольников', 'en': 'Similarity', 'tasks': [
                {'q': 'Коэффициент подобия 2. Во сколько раз больше площадь?', 'a': '4', 's': 'k^2 = 4'},
            ]},
            {'ru': 'Векторы на плоскости', 'en': 'Plane vectors', 'tasks': [
                {'q': 'Найдите длину вектора $(3, 4)$', 'a': '5', 's': '√(9+16) = 5'},
            ]},
        ]
    },
    'linear': {
        'ru': 'Линейная алгебра', 'en': 'Linear algebra',
        'topics': [
            {'ru': 'Векторы', 'en': 'Vectors', 'tasks': [
                {'q': 'Найдите длину вектора $(3, 4)$', 'a': '5', 's': '√(9+16)=5'},
                {'q': 'Найдите скалярное произведение $(1, 2) \\cdot (3, 4)$', 'a': '11', 's': '1·3 + 2·4 = 11'},
            ]},
            {'ru': 'Матрицы и определители', 'en': 'Matrices', 'tasks': [
                {'q': 'Найдите определитель матрицы $[[2, 1], [3, 4]]$', 'a': '5', 's': '2·4 - 1·3 = 5'},
                {'q': 'Найдите определитель единичной матрицы 2×2', 'a': '1', 's': '1·1 - 0 = 1'},
            ]},
            {'ru': 'Системы линейных уравнений', 'en': 'Linear systems', 'tasks': [
                {'q': 'Решите: $x + y = 4, x - y = 2$. Найдите $x$', 'a': '3', 's': '2x = 6, x = 3'},
                {'q': 'Решите: $2x + y = 5, x - y = 1$. Найдите $x$', 'a': '2', 's': '3x = 6, x = 2'},
            ]},
            {'ru': 'Линейные операторы', 'en': 'Linear operators', 'tasks': [
                {'q': 'Собственное значение матрицы $[[3, 0], [0, 5]]$ (меньшее)', 'a': '3', 's': 'Диагональные элементы 3 и 5'},
            ]},
            {'ru': 'Базис и размерность', 'en': 'Basis and dimension', 'tasks': [
                {'q': 'Размерность пространства $R^3$', 'a': '3', 's': '3 координаты'},
            ]},
            {'ru': 'Ранг матрицы', 'en': 'Matrix rank', 'tasks': [
                {'q': 'Ранг матрицы $[[1, 0], [0, 1]]$', 'a': '2', 's': 'Две независимые строки'},
            ]},
            {'ru': 'Обратная матрица', 'en': 'Inverse matrix', 'tasks': [
                {'q': 'Обратная к $[[2, 0], [0, 2]]$: элемент (1,1)', 'a': '1/2', 's': '1/2 на диагонали'},
            ]},
            {'ru': 'Линейные пространства', 'en': 'Vector spaces', 'tasks': [
                {'q': 'Замкнуто ли множество всех векторов вида (a, 0) относительно сложения? (1/0)', 'a': '1', 's': 'Да, замкнуто'},
            ]},
        ]
    },
    'discrete': {
        'ru': 'Дискретная математика', 'en': 'Discrete math',
        'topics': [
            {'ru': 'Комбинаторика', 'en': 'Combinatorics', 'tasks': [
                {'q': 'Сколькими способами выбрать 2 элемента из 5?', 'a': '10', 's': 'C(5,2) = 10'},
                {'q': 'Вычислите: $5!$', 'a': '120', 's': '1·2·3·4·5 = 120'},
            ]},
            {'ru': 'Логика высказываний', 'en': 'Logic', 'tasks': [
                {'q': 'Чему равно $1 \\land 0$?', 'a': '0', 's': 'AND даёт 0'},
                {'q': 'Чему равно $1 \\lor 0$?', 'a': '1', 's': 'OR даёт 1'},
            ]},
            {'ru': 'Системы счисления', 'en': 'Number systems', 'tasks': [
                {'q': 'Переведите $1011_2$ в десятичную', 'a': '11', 's': '8 + 2 + 1 = 11'},
                {'q': 'Запишите число 16 в двоичной системе', 'a': '10000', 's': '16 = 2^4'},
            ]},
            {'ru': 'Графы', 'en': 'Graphs', 'tasks': [
                {'q': 'Чему равна степень вершины с 4 рёбрами?', 'a': '4', 's': 'Степень = число инцидентных рёбер'},
            ]},
            {'ru': 'Множества', 'en': 'Sets', 'tasks': [
                {'q': 'Сколько подмножеств у множества из 3 элементов?', 'a': '8', 's': '2^3 = 8'},
            ]},
            {'ru': 'Булевы функции', 'en': 'Boolean functions', 'tasks': [
                {'q': 'Число булевых функций от 2 переменных', 'a': '16', 's': '2^(2^2) = 16'},
            ]},
            {'ru': 'Отношения', 'en': 'Relations', 'tasks': [
                {'q': 'Число отношений на множестве из 2 элементов', 'a': '16', 's': '2^(2·2) = 16'},
            ]},
            {'ru': 'Алгоритмы и сложность', 'en': 'Algorithms', 'tasks': [
                {'q': 'Сложность бинарного поиска в худшем случае: O(log n) — какая функция? Выберите 1 если логарифм', 'a': '1', 's': 'Бинарный поиск O(log n)'},
            ]},
        ]
    },
}

TRANSLATIONS = {
    'ru': {
        'app_title': 'Математика',
        'subtitle': 'Твой умный тренажёр по математике',
        'home': 'Главная',
        'tests': 'Тесты',
        'stats': 'Статистика',
        'settings': 'Настройки',
        'auth_title': 'Добро пожаловать!',
        'auth_sub': 'Войди или создай аккаунт, чтобы начать',
        'login': 'Вход',
        'register': 'Регистрация',
        'login_btn': 'Войти',
        'register_btn': 'Создать аккаунт',
        'login_hint': 'Логин (от 5 символов)',
        'password_hint': 'Пароль (от 8 символов)',
        'wrong_pass': 'Неверный логин или пароль',
        'user_exists': 'Такой логин уже существует',
        'short_login': 'Логин должен быть не короче 5 символов',
        'short_password': 'Пароль должен быть не короче 8 символов',
        'topic_hint': 'Напиши тему или задачу...',
        'default_topic': 'геометрия 8 класс',
        'create': 'Создать',
        'directions': 'Направления',
        'topics_count': 'тем',
        'tasks_count': 'задач',
        'back': 'Назад',
        'ai_generate': 'Генерация от ИИ',
        'ai_generate_desc': 'Придумать новую задачу по этой теме с помощью ИИ',
        'builtin_tasks': 'Встроенные задачи',
        'start_test': 'Начать тест',
        'daily_goal': 'Дневная цель',
        'solved_total': 'Решено',
        'correct_total': 'Верных',
        'mastered_topics': 'Освоенные темы',
        'no_mastered': 'Пока нет освоенных тем — реши задачу!',
        'condition': 'УСЛОВИЕ',
        'answer_hdr': 'ПРАВИЛЬНЫЙ ОТВЕТ',
        'solution_hdr': 'РЕШЕНИЕ',
        'answer_hint': 'Твой ответ...',
        'check': 'Сверить',
        'scratch': 'Черновик',
        'show_answer': 'Показать ответ',
        'skip': 'Пропустить',
        'next': 'Следующая',
        'status_enter_topic': 'Напиши тему или выбери направление ниже.',
        'status_generating': 'Генерирую задачу...',
        'status_solve_hint': 'Реши задачу и введи ответ (можно чертить в «Черновике»).',
        'status_correct': '[ВЕРНО] Отлично! Ответ совпал.',
        'status_wrong': '[НЕВЕРНО] Пока неверно. Проверь или нажми «Показать ответ».',
        'status_enter_answer': 'Введи ответ или нажми «Показать ответ».',
        'status_no_task': 'Сначала создай задачу.',
        'status_answer_open': 'Ответ и решение открыты.',
        'status_net_err': 'Не удалось получить задачу.',
        'undo': 'Отменить', 'clear': 'Очистить',
        'pen': 'Ручка', 'eraser': 'Ластик', 'move': 'Двигать', 'reset': 'Сброс',
        'thickness': 'Толщ:',
        'colors': [('Бел', (0.92, 0.95, 1.0, 1)), ('Голуб', (0.35, 0.68, 1.0, 1)),
                   ('Зел', (0.40, 0.85, 0.55, 1)), ('Красн', (0.95, 0.35, 0.35, 1))],
        'colors_light': [('Чёрн', (0.12, 0.14, 0.18, 1)), ('Син', (0.08, 0.22, 0.65, 1)),
                         ('Зел', (0.08, 0.50, 0.20, 1)), ('Красн', (0.75, 0.12, 0.12, 1))],
        'scratch_empty': 'Сначала создай задачу.',
        'settings_title': 'Настройки',
        'theme_title': 'ТЕМА ПРИЛОЖЕНИЯ',
        'lang_title': 'ОСНОВНЫЕ',
        'lang_label': 'Язык',
        'lang_ru': 'Русский', 'lang_en': 'English',
        'goal_title': 'ДНЕВНАЯ ЦЕЛЬ',
        'goal_3': '3 задачи', 'goal_5': '5 задач', 'goal_10': '10 задач',
        'account_title': 'АККАУНТ И ПРОФИЛЬ',
        'logged_as': 'Вы вошли как',
        'reg_date': 'Дата регистрации',
        'logout': 'Выйти',
        'switch_account': 'Сменить аккаунт',
        'tests_title': 'Тесты и тренажёр',
        'tests_desc': 'Выбери направление и тему для тренировки или генерации задач ИИ.',
        'new_test_pack': 'Набор задач от ИИ',
        'test_q': 'Вопрос', 'test_score': 'Результат',
        'test_finish': 'Тест завершён!', 'test_restart': 'Ещё раз',
        'stats_title': 'Статистика',
        'accuracy': 'Точность',
        'today_progress': 'сегодня',
        'topic_tasks': 'Задачи по теме',
    },
    'en': {
        'app_title': 'Math Trainer',
        'subtitle': 'Your smart math practice app',
        'home': 'Home',
        'tests': 'Tests',
        'stats': 'Stats',
        'settings': 'Settings',
        'auth_title': 'Welcome!',
        'auth_sub': 'Sign in or create an account to start',
        'login': 'Sign in',
        'register': 'Sign up',
        'login_btn': 'Sign in',
        'register_btn': 'Create account',
        'login_hint': 'Login (min 5 chars)',
        'password_hint': 'Password (min 8 chars)',
        'wrong_pass': 'Wrong login or password',
        'user_exists': 'This login already exists',
        'short_login': 'Login must be at least 5 characters',
        'short_password': 'Password must be at least 8 characters',
        'topic_hint': 'Type a topic or task...',
        'default_topic': 'geometry grade 8',
        'create': 'Create',
        'directions': 'Directions',
        'topics_count': 'topics',
        'tasks_count': 'tasks',
        'back': 'Back',
        'ai_generate': 'Generate with AI',
        'ai_generate_desc': 'Create a new task on this topic using AI',
        'builtin_tasks': 'Built-in tasks',
        'start_test': 'Start test',
        'daily_goal': 'Daily goal',
        'solved_total': 'Solved',
        'correct_total': 'Correct',
        'mastered_topics': 'Mastered topics',
        'no_mastered': 'No mastered topics yet — solve a task!',
        'condition': 'CONDITION',
        'answer_hdr': 'CORRECT ANSWER',
        'solution_hdr': 'SOLUTION',
        'answer_hint': 'Your answer...',
        'check': 'Check',
        'scratch': 'Scratchpad',
        'show_answer': 'Show answer',
        'skip': 'Skip',
        'next': 'Next',
        'status_enter_topic': 'Type a topic or pick a direction below.',
        'status_generating': 'Generating task...',
        'status_solve_hint': 'Solve the task and enter answer (use Scratchpad if needed).',
        'status_correct': '[CORRECT] Great! Answer matches.',
        'status_wrong': '[WRONG] Not yet. Check or tap Show answer.',
        'status_enter_answer': 'Enter answer or tap Show answer.',
        'status_no_task': 'Create a task first.',
        'status_answer_open': 'Answer and solution opened.',
        'status_net_err': 'Failed to get a task.',
        'undo': 'Undo', 'clear': 'Clear',
        'pen': 'Pen', 'eraser': 'Eraser', 'move': 'Move', 'reset': 'Reset',
        'thickness': 'Width:',
        'colors': [('White', (0.92, 0.95, 1.0, 1)), ('Cyan', (0.35, 0.68, 1.0, 1)),
                   ('Green', (0.40, 0.85, 0.55, 1)), ('Red', (0.95, 0.35, 0.35, 1))],
        'colors_light': [('Black', (0.12, 0.14, 0.18, 1)), ('Blue', (0.08, 0.22, 0.65, 1)),
                         ('Green', (0.08, 0.50, 0.20, 1)), ('Red', (0.75, 0.12, 0.12, 1))],
        'scratch_empty': 'Create a task first.',
        'settings_title': 'Settings',
        'theme_title': 'APP THEME',
        'lang_title': 'GENERAL',
        'lang_label': 'Language',
        'lang_ru': 'Русский', 'lang_en': 'English',
        'goal_title': 'DAILY GOAL',
        'goal_3': '3 tasks', 'goal_5': '5 tasks', 'goal_10': '10 tasks',
        'account_title': 'ACCOUNT & PROFILE',
        'logged_as': 'Signed in as',
        'reg_date': 'Registration date',
        'logout': 'Sign out',
        'switch_account': 'Switch account',
        'tests_title': 'Tests & Trainer',
        'tests_desc': 'Pick a direction and topic to practice or generate AI tasks.',
        'new_test_pack': 'AI task pack',
        'test_q': 'Question', 'test_score': 'Score',
        'test_finish': 'Test finished!', 'test_restart': 'Try again',
        'stats_title': 'Statistics',
        'accuracy': 'Accuracy',
        'today_progress': 'today',
        'topic_tasks': 'Tasks on topic',
    }
}


def hash_password(pw):
    return hashlib.sha256(("mth_salt_" + pw).encode('utf-8')).hexdigest()


class Store:
    def __init__(self, path):
        self.path = path
        self.data = {
            'theme': 'dark',
            'lang': 'ru',
            'daily_goal': 5,
            'accounts': {},
            'current_user': None,
            'user_stats': {},
        }
        self.load()

    def load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, 'r', encoding='utf-8') as f:
                    d = json.load(f)
                    if isinstance(d, dict):
                        self.data.update(d)
        except Exception:
            pass
        self._ensure_stats()

    def _ensure_stats(self):
        today = datetime.date.today().isoformat()
        us = self.data.setdefault('user_stats', {})
        for login in self.data.get('accounts', {}):
            st = us.setdefault(login, {})
            st.setdefault('total_solved', 0)
            st.setdefault('total_correct', 0)
            st.setdefault('mastered_topics', {})
            if st.get('daily_date') != today:
                st['daily_date'] = today
                st['daily_solved'] = 0
            st.setdefault('daily_solved', 0)

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def register(self, login, password):
        login = login.strip()
        if len(login) < 5:
            return False, 'short_login'
        if len(password) < 8:
            return False, 'short_password'
        accs = self.data.setdefault('accounts', {})
        if login in accs:
            return False, 'user_exists'
        accs[login] = {
            'pass': hash_password(password),
            'reg_date': datetime.date.today().isoformat(),
        }
        us = self.data.setdefault('user_stats', {})
        us[login] = {
            'total_solved': 0,
            'total_correct': 0,
            'mastered_topics': {},
            'daily_date': datetime.date.today().isoformat(),
            'daily_solved': 0,
        }
        self.data['current_user'] = login
        self.save()
        return True, ''

    def login(self, login, password):
        login = login.strip()
        accs = self.data.setdefault('accounts', {})
        if login not in accs:
            return False, 'wrong_pass'
        if accs[login]['pass'] != hash_password(password):
            return False, 'wrong_pass'
        self.data['current_user'] = login
        self._ensure_stats()
        self.save()
        return True, ''

    def logout(self):
        self.data['current_user'] = None
        self.save()

    def get_stats(self):
        u = self.data.get('current_user')
        self._ensure_stats()
        if not u:
            return {'total_solved': 0, 'total_correct': 0, 'mastered_topics': {}, 'daily_solved': 0}
        return self.data['user_stats'][u]


def rounded_bg(widget, radius, color, border_color=None, border_width=1.0):
    widget.canvas.before.clear()
    with widget.canvas.before:
        Color(*color)
        RoundedRectangle(pos=widget.pos, size=widget.size, radius=[radius])
        if border_color is not None:
            Color(*border_color)
            Line(rounded_rectangle=(widget.x, widget.y, widget.width, widget.height, radius),
                 width=dp(border_width))


class RoundedCard(BoxLayout):
    def __init__(self, pal, radius=dp(14), bg_key='card', border_key='card_border', **kwargs):
        super().__init__(**kwargs)
        self.pal = pal
        self.radius = radius
        self.bg_key = bg_key
        self.border_key = border_key
        self.bind(pos=self._draw, size=self._draw)
        self._draw()

    def _draw(self, *args):
        rounded_bg(self, self.radius, self.pal[self.bg_key], self.pal[self.border_key], 1.0)


class ClickableCard(ButtonBehavior, BoxLayout):
    def __init__(self, pal, radius=dp(14), bg_key='card', border_key='card_border', **kwargs):
        kwargs.setdefault('orientation', 'vertical')
        super().__init__(**kwargs)
        self.pal = pal
        self.radius = radius
        self.bg_key = bg_key
        self.border_key = border_key
        self._pressed = False
        self.bind(pos=self._draw, size=self._draw, state=self._on_state)
        self._draw()

    def _on_state(self, *args):
        self._pressed = (self.state == 'down')
        self._draw()

    def _draw(self, *args):
        bg = self.pal[self.bg_key]
        bd = self.pal[self.border_key]
        if self._pressed:
            bg = self.pal['btn_down'] if self.bg_key != 'accent' else self.pal['accent_light']
        rounded_bg(self, self.radius, bg, bd, 1.0)


class StyledButton(Button):
    def __init__(self, pal, accent=False, **kwargs):
        kwargs.setdefault('background_normal', '')
        kwargs.setdefault('background_down', '')
        kwargs.setdefault('background_color', (0, 0, 0, 0))
        kwargs.setdefault('color', pal['text'])
        kwargs.setdefault('font_name', UI_FONT)
        super().__init__(**kwargs)
        self.pal = pal
        self.is_accent = accent
        self._is_active = False
        self._active_bg = pal['accent']
        self._active_border = pal['accent_light']
        self.bind(pos=self._draw, size=self._draw, state=self._on_state)
        self._draw()

    def set_active(self, active, active_bg=None, active_border=None):
        self._is_active = active
        if active_bg:
            self._active_bg = active_bg
        if active_border:
            self._active_border = active_border
        self._draw()

    def _on_state(self, *args):
        self._draw()

    def _draw(self, *args):
        p = self.pal
        if self.disabled:
            bg = p['btn_bg']; bd = p['btn_border']; fg = p['muted']
        elif self._is_active:
            bg = self._active_bg; bd = self._active_border
            fg = p['accent_text'] if bg == p['accent'] else p['text']
        elif self.state == 'down':
            bg = p['btn_down']; bd = p['btn_border']; fg = p['text']
        else:
            if self.is_accent:
                bg = p['accent']; bd = p['accent_light']; fg = p['accent_text']
            else:
                bg = p['btn_bg']; bd = p['btn_border']; fg = p['text']
        self.color = fg
        rounded_bg(self, dp(10), bg, bd, 1.0)


class StyledInput(BoxLayout):
    def __init__(self, pal, hint='', password=False, **kwargs):
        kwargs.setdefault('orientation', 'vertical')
        kwargs.setdefault('size_hint_y', None)
        kwargs.setdefault('height', dp(48))
        super().__init__(**kwargs)
        self.pal = pal
        self.bind(pos=self._draw, size=self._draw)
        self.input = TextInput(
            hint_text=hint,
            multiline=False,
            password=password,
            font_name=UI_FONT,
            font_size='14.5sp',
            padding=[dp(14), dp(12), dp(14), dp(12)],
            background_normal='',
            background_active='',
            background_color=(0, 0, 0, 0),
            foreground_color=pal['text'],
            hint_text_color=pal['muted'],
            cursor_color=pal['text'],
        )
        self.add_widget(self.input)
        self._draw()

    def _draw(self, *args):
        rounded_bg(self, dp(10), self.pal['input_bg'], self.pal['input_border'], 1.0)


def _cubic(p0, p1, p2, p3, n=10):
    pts = []
    for i in range(n):
        t = i / float(n)
        mt = 1.0 - t
        x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        pts.append((x, y))
    return pts


def _flame_polygon():
    segs = [
        ((0.50, 0.08), (0.78, 0.08), (0.88, 0.28), (0.82, 0.46)),
        ((0.82, 0.46), (0.78, 0.60), (0.62, 0.70), (0.56, 0.88)),
        ((0.56, 0.88), (0.55, 0.94), (0.52, 0.97), (0.50, 0.98)),
        ((0.50, 0.98), (0.48, 0.97), (0.45, 0.94), (0.44, 0.88)),
        ((0.44, 0.88), (0.38, 0.70), (0.22, 0.60), (0.18, 0.46)),
        ((0.18, 0.46), (0.12, 0.28), (0.22, 0.08), (0.50, 0.08)),
    ]
    pts = []
    for p0, p1, p2, p3 in segs:
        pts.extend(_cubic(p0, p1, p2, p3, 8))
    return pts


def _inner_flame_polygon():
    segs = [
        ((0.50, 0.26), (0.62, 0.26), (0.66, 0.40), (0.62, 0.50)),
        ((0.62, 0.50), (0.58, 0.60), (0.53, 0.66), (0.50, 0.72)),
        ((0.50, 0.72), (0.47, 0.66), (0.42, 0.60), (0.38, 0.50)),
        ((0.38, 0.50), (0.34, 0.40), (0.38, 0.26), (0.50, 0.26)),
    ]
    pts = []
    for p0, p1, p2, p3 in segs:
        pts.extend(_cubic(p0, p1, p2, p3, 8))
    return pts


FLAME_OUTER = _flame_polygon()
FLAME_INNER = _inner_flame_polygon()


class FlameIcon(Widget):
    def __init__(self, color=(1, 0.55, 0.15, 1), dim_color=(0.4, 0.4, 0.4, 1),
                 cutout_color=(0.06, 0.07, 0.09, 1), **kwargs):
        super().__init__(**kwargs)
        self.flame_color = color
        self.dim_color = dim_color
        self.cutout_color = cutout_color
        self.progress = 1.0
        self.bind(pos=self._draw, size=self._draw)

    def set_progress(self, p):
        self.progress = max(0.0, min(1.0, p))
        self._draw()

    def _draw(self, *args):
        self.canvas.clear()
        w, h = self.size
        if w < 4 or h < 4:
            return
        x, y = self.pos
        active_color = self.flame_color if self.progress > 0.001 else self.dim_color

        def to_verts(pts):
            verts = []
            for px, py in pts:
                verts.extend([x + px * w, y + py * h, 0, 0])
            return verts

        with self.canvas:
            Color(*active_color)
            Mesh(vertices=to_verts(FLAME_OUTER), indices=list(range(len(FLAME_OUTER))), mode='triangle_fan')
            Color(*self.cutout_color)
            Mesh(vertices=to_verts(FLAME_INNER), indices=list(range(len(FLAME_INNER))), mode='triangle_fan')


def sanitize_unicode(s):
    s = s.replace('→', '->').replace('←', '<-')
    s = s.replace('−', '-')
    s = s.replace('₀', '_0').replace('₁', '_1').replace('₂', '_2')
    s = s.replace('₃', '_3').replace('₄', '_4').replace('₅', '_5')
    s = s.replace('₆', '_6').replace('₇', '_7').replace('₈', '_8').replace('₉', '_9')
    s = s.replace('ₙ', '_n')
    s = s.replace('⁰', '^0').replace('¹', '^1').replace('²', '^2')
    s = s.replace('³', '^3').replace('⁴', '^4').replace('⁵', '^5')
    s = s.replace('⁶', '^6').replace('⁷', '^7').replace('⁸', '^8').replace('⁹', '^9')
    s = s.replace('ⁿ', '^n')
    return s


def read_braced(s, idx):
    if idx >= len(s) or s[idx] != '{':
        return None, idx
    depth = 0
    start = idx + 1
    i = idx
    while i < len(s):
        if s[i] == '{':
            depth += 1
        elif s[i] == '}':
            depth -= 1
            if depth == 0:
                return s[start:i], i + 1
        i += 1
    return None, idx


def latex_inline_to_unicode(s):
    if not s:
        return ""
    s = sanitize_unicode(s)
    s = s.replace("$$", "$").replace(r"\(", "$").replace(r"\)", "$")
    s = s.replace(r"\[", "").replace(r"\]", "")
    s = s.strip()
    for _ in range(3):
        s2 = re.sub(r"\\(?:text|mathrm|mathbf|operatorname)\{([^{}]*)\}", r"\1", s)
        if s2 == s:
            break
        s = s2
    s = re.sub(r"\\begin\{pmatrix\}(.*?)\\end\{pmatrix\}",
               lambda m: "[" + m.group(1).replace("\\\\", "; ").replace("&", ", ") + "]",
               s, flags=re.S)
    for _ in range(6):
        m = re.search(r"\\frac\s*\{", s)
        if not m:
            break
        num, j1 = read_braced(s, m.end() - 1)
        if num is None:
            break
        while j1 < len(s) and s[j1].isspace():
            j1 += 1
        if j1 >= len(s) or s[j1] != '{':
            break
        den, j2 = read_braced(s, j1)
        if den is None:
            break
        num_c = latex_inline_to_unicode(num)
        den_c = latex_inline_to_unicode(den)
        if re.fullmatch(r"[A-Za-z0-9\.]+", num_c) and re.fullmatch(r"[A-Za-z0-9\.]+", den_c):
            rep = f"{num_c}/{den_c}"
        else:
            rep = f"({num_c})/({den_c})"
        s = s[:m.start()] + rep + s[j2:]
    for _ in range(6):
        m = re.search(r"\\sqrt\s*(?:\[[^\]]*\])?\s*\{", s)
        if not m:
            break
        arg, j2 = read_braced(s, m.end() - 1)
        if arg is None:
            break
        arg_c = latex_inline_to_unicode(arg)
        rep = f"√{arg_c}" if re.fullmatch(r"[A-Za-z0-9\.]+", arg_c) else f"√({arg_c})"
        s = s[:m.start()] + rep + s[j2:]
    s = s.replace(r"\sqrt", "√")
    s = s.replace(r"\cdot", "·").replace(r"\times", "×").replace(r"\div", ":")
    s = s.replace(r"\angle", "∠").replace(r"\triangle", "△").replace(r"\Delta", "∆")
    s = s.replace(r"^\circ", "°").replace(r"\circ", "°")
    s = s.replace(r"\le", "≤").replace(r"\leq", "≤")
    s = s.replace(r"\ge", "≥").replace(r"\geq", "≥")
    s = s.replace(r"\ne", "≠").replace(r"\neq", "≠")
    s = s.replace(r"\approx", "≈").replace(r"\pm", "±")
    s = s.replace(r"\pi", "π").replace(r"\alpha", "α").replace(r"\beta", "β")
    s = s.replace(r"\gamma", "γ").replace(r"\varphi", "φ").replace(r"\phi", "φ")
    s = s.replace(r"\land", "∧").replace(r"\lor", "∨").replace(r"\to", "->")
    s = s.replace(r"\infty", "∞").replace(r"\int", "∫").replace(r"\,", " ")
    s = re.sub(r"\\lim_\{([^{}]+)\}", r"lim(\1)", s)
    s = re.sub(r"\\log_\{([^{}]+)\}", r"log_\1", s)
    s = re.sub(r"\\log_([0-9]+)", r"log_\1", s)

    def _sup(m):
        v = m.group(1)
        return "^" + v if len(v) == 1 and v.isdigit() else "^(" + v + ")"

    def _sub(m):
        v = m.group(1)
        return "_" + v if len(v) <= 2 else "_(" + v + ")"

    s = re.sub(r"\^\{([^{}]+)\}", _sup, s)
    s = re.sub(r"\^([0-9n])", r"^\1", s)
    s = re.sub(r"_\{([^{}]+)\}", _sub, s)
    s = re.sub(r"_([0-9n])", r"_\1", s)
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = s.replace(r"\;", " ").replace(r"\!", "")
    s = s.replace(r"\quad", " ").replace(r"\qquad", " ")
    s = re.sub(r"\\([a-zA-Z]+)", r"\1", s)
    s = s.replace("{", "").replace("}", "").replace("$", "")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    return s.strip()


def tokenize_math_line(line):
    s = sanitize_unicode(line.strip().strip("$").strip())
    tokens = []
    buf = []
    i = 0
    n = len(s)

    def flush():
        if buf:
            txt = "".join(buf)
            buf.clear()
            cleaned = latex_inline_to_unicode(txt)
            if cleaned:
                tokens.append(("text", cleaned))

    while i < n:
        if s.startswith("\\frac", i):
            j = i + 5
            while j < n and s[j].isspace():
                j += 1
            if j < n and s[j] == "{":
                num, j2 = read_braced(s, j)
                if num is not None:
                    while j2 < n and s[j2].isspace():
                        j2 += 1
                    if j2 < n and s[j2] == "{":
                        den, j3 = read_braced(s, j2)
                        if den is not None:
                            flush()
                            tokens.append(("frac", latex_inline_to_unicode(num), latex_inline_to_unicode(den)))
                            i = j3
                            continue
        if s.startswith("\\sqrt", i):
            j = i + 5
            if j < n and s[j] == "[":
                k = s.find("]", j)
                if k != -1:
                    j = k + 1
            while j < n and s[j].isspace():
                j += 1
            if j < n and s[j] == "{":
                arg, j2 = read_braced(s, j)
                if arg is not None:
                    flush()
                    tokens.append(("sqrt", latex_inline_to_unicode(arg)))
                    i = j2
                    continue
        buf.append(s[i])
        i += 1
    flush()
    return tokens


def is_formula_line(line):
    s = line.strip()
    if not s:
        return False
    has_russian = bool(re.search(r"[А-Яа-яЁё]{2,}", s))
    has_math_struct = ("\\frac" in s) or ("\\sqrt" in s)
    if has_math_struct and not has_russian:
        return True
    if s.startswith("$") and s.endswith("$") and "=" in s and has_math_struct:
        return True
    return False


def clean_variants(correct_text):
    text = latex_inline_to_unicode(correct_text)
    parts = re.split(r"[/,;]|\bили\b|\bor\b|\n", text)
    res = []
    for p in parts:
        p = p.strip()
        if "=" in p:
            p = p.split("=")[-1].strip()
        if p:
            res.append(p)
    return res


UNITS_RE = re.compile(
    r"(?:см|мм|дм|км|м|ед\.?|градус(?:ов|а)?|фигур(?:ы|а)?|штук(?:и|а)?|человек(?:а)?|"
    r"книг(?:и|а)?|деталей|очк(?:ов|а|и)?|балл(?:ов|а|ы)?|раза?|лет|год(?:а)?|"
    r"cm|mm|dm|km|m|units?|figures?|pieces?|pcs|people|persons?|books?|items?|points?|times?|deg(?:rees?)?|°)",
    re.IGNORECASE
)


def strip_units(s):
    s = s.lower().strip()
    s = UNITS_RE.sub("", s)
    s = s.replace("°", "")
    return s.strip()


def normalize_str(s):
    s = sanitize_unicode(s).lower().strip()
    s = s.replace("корень из", "sqrt").replace("√", "sqrt").replace("π", "pi")
    s = s.replace(",", ".")
    s = strip_units(s)
    s = re.sub(r"\s+", "", s)
    return s


def eval_number(s):
    s = normalize_str(s).replace("^", "**").replace("pi", str(math.pi))
    if not re.fullmatch(r"[0-9\.\+\-\*/\(\)sqrt]+", s):
        return None
    try:
        safe = {"sqrt": math.sqrt, "__builtins__": None}
        return float(eval(s, safe))
    except Exception:
        return None


def is_answer_correct(user_ans, correct_text):
    if not user_ans.strip() or not correct_text.strip():
        return False
    u = normalize_str(user_ans)
    variants = clean_variants(correct_text)
    norm_vars = [normalize_str(v) for v in variants]
    if u in norm_vars:
        return True

    def frac_val(x):
        m = re.fullmatch(r"\(?-?\d+(?:\.\d+)?\)?/\(?-?\d+(?:\.\d+)?\)?", x)
        if m:
            a, b = x.split("/")
            try:
                return float(a.strip("()")) / float(b.strip("()"))
            except Exception:
                return None
        return eval_number(x)

    u_num = frac_val(u)
    if u_num is not None:
        for v in variants:
            vn = normalize_str(v)
            v_num = frac_val(vn)
            if v_num is not None and abs(u_num - v_num) < 1e-6:
                return True
    return False


def measure_text(text, font_size_sp, font_name):
    if not text:
        return 0, dp(20)
    cl = CoreLabel(text=text, font_size=dp(font_size_sp), font_name=font_name)
    cl.refresh()
    w, h = cl.texture.size
    return w, h


class FractionWidget(Widget):
    def __init__(self, num, den, font_name, font_size_sp=15, color=(1, 1, 1, 1), **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        nw, nh = measure_text(num, font_size_sp, font_name)
        dw, dh = measure_text(den, font_size_sp, font_name)
        self.nh = nh; self.dh = dh
        self.pad_x = dp(6); self.gap = dp(3)
        self.width = max(nw, dw) + self.pad_x * 2
        self.height = nh + dh + self.gap * 2 + dp(4)
        self.num_label = Label(text=num, font_name=font_name, font_size=f'{font_size_sp}sp',
                               color=color, halign='center', valign='middle', size_hint=(None, None))
        self.den_label = Label(text=den, font_name=font_name, font_size=f'{font_size_sp}sp',
                               color=color, halign='center', valign='middle', size_hint=(None, None))
        self.add_widget(self.num_label); self.add_widget(self.den_label)
        with self.canvas.after:
            Color(*color)
            self.bar = Line(points=[0, 0, 0, 0], width=dp(1.3))
        self.bind(pos=self._layout, size=self._layout)
        self._layout()

    def _layout(self, *args):
        x, y = self.pos; w, h = self.size
        bar_y = y + self.dh + self.gap + dp(1)
        self.den_label.text_size = (w, self.dh + dp(2))
        self.den_label.size = (w, self.dh + dp(2))
        self.den_label.pos = (x, y + dp(1))
        self.num_label.text_size = (w, self.nh + dp(2))
        self.num_label.size = (w, self.nh + dp(2))
        self.num_label.pos = (x, bar_y + self.gap - dp(1))
        self.bar.points = [x + self.pad_x, bar_y, x + w - self.pad_x, bar_y]


class SqrtWidget(Widget):
    def __init__(self, content, font_name, font_size_sp=15, color=(1, 1, 1, 1), **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        cw, ch = measure_text(content, font_size_sp, font_name)
        sw, sh = measure_text("√", font_size_sp, font_name)
        self.cw, self.ch = cw, ch; self.sw, self.sh = sw, sh
        self.width = sw + cw + dp(6)
        self.height = max(ch, sh) + dp(8)
        self.sign_label = Label(text="√", font_name=font_name, font_size=f'{font_size_sp}sp',
                                color=color, halign='center', valign='middle', size_hint=(None, None))
        self.content_label = Label(text=content, font_name=font_name, font_size=f'{font_size_sp}sp',
                                   color=color, halign='left', valign='middle', size_hint=(None, None))
        self.add_widget(self.sign_label); self.add_widget(self.content_label)
        with self.canvas.after:
            Color(*color)
            self.top_bar = Line(points=[0, 0, 0, 0], width=dp(1.2))
        self.bind(pos=self._layout, size=self._layout)
        self._layout()

    def _layout(self, *args):
        x, y = self.pos; w, h = self.size
        self.sign_label.text_size = (self.sw + dp(6), self.sh + dp(2))
        self.sign_label.size = (self.sw + dp(6), self.sh + dp(2))
        self.sign_label.pos = (x, y + (h - self.sh) / 2 - dp(1))
        cx = x + self.sw + dp(2)
        self.content_label.text_size = (self.cw + dp(4), self.ch + dp(2))
        self.content_label.size = (self.cw + dp(4), self.ch + dp(2))
        self.content_label.pos = (cx, y + (h - self.ch) / 2 + dp(1))
        bar_y = self.content_label.pos[1] + self.ch + dp(1)
        self.top_bar.points = [cx - dp(1), bar_y, cx + self.cw + dp(3), bar_y]


class FormulaRow(Widget):
    def __init__(self, tokens, spacing=dp(4), **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.tokens = tokens; self.spacing = spacing
        total_w = sum(t.width for t in tokens) + spacing * max(0, len(tokens) - 1)
        max_h = max((t.height for t in tokens), default=dp(24))
        self.width = total_w + dp(12)
        self.height = max_h + dp(6)
        for t in tokens:
            self.add_widget(t)
        self.bind(pos=self._layout, size=self._layout)
        self._layout()

    def _layout(self, *args):
        x = self.pos[0] + dp(6)
        cy = self.pos[1] + self.height / 2.0
        for t in self.tokens:
            t.x = x
            t.y = cy - t.height / 2.0
            x += t.width + self.spacing


def build_formula_row(line_text, font_name=PAPER_FONT, font_size_sp=15, color=(1, 1, 1, 1)):
    raw_tokens = tokenize_math_line(line_text)
    widgets = []
    for tok in raw_tokens:
        kind = tok[0]
        if kind == "text":
            txt = tok[1]
            if not txt.strip():
                continue
            tw, th = measure_text(txt, font_size_sp, font_name)
            lbl = Label(text=txt, font_name=font_name, font_size=f'{font_size_sp}sp',
                        color=color, halign='left', valign='middle', size_hint=(None, None))
            lbl.text_size = (tw + dp(6), th + dp(4))
            lbl.size = (tw + dp(6), th + dp(4))
            widgets.append(lbl)
        elif kind == "frac":
            _, num, den = tok
            widgets.append(FractionWidget(num, den, font_name, font_size_sp, color))
        elif kind == "sqrt":
            _, arg = tok
            widgets.append(SqrtWidget(arg, font_name, font_size_sp, color))
    if not widgets:
        return None
    return FormulaRow(widgets)


class DrawingArea(Widget):
    def __init__(self, pal, strokes=None, **kwargs):
        super().__init__(**kwargs)
        self.pal = pal
        self.size_hint = (1, 1)
        self.PAPER_W = dp(820); self.PAPER_H = dp(1180)
        self.CELL = dp(25); self.MARGIN_X = dp(48)
        self.scale = 0.4; self.tx = 0; self.ty = 0
        self._view_initialized = False
        self._last_size = (0, 0)
        self.strokes = strokes if strokes is not None else []
        self.history = []
        self.mode = 'pen'
        self.ink_color = pal['text']
        self.brush_width = dp(1.8)
        self.eraser_radius = dp(18)
        self.current_stroke = None
        self.active_line = None
        self._last_world = None
        self._last_erase_redraw = 0.0
        self._erase_changed = False
        self._touches = {}
        self._last_pinch_dist = None
        self._last_pinch_center = None
        self.bind(pos=self._on_layout, size=self._on_layout)

    def _on_layout(self, *args):
        cur = (self.width, self.height)
        if self.width > dp(40) and self.height > dp(40):
            if cur != self._last_size or not self._view_initialized:
                self._last_size = cur
                self._view_initialized = True
                self.reset_view()
            else:
                self.redraw()

    def screen_to_world(self, sx, sy):
        return (sx - self.x - self.tx) / self.scale, (sy - self.y - self.ty) / self.scale

    def reset_view(self):
        if self.width < dp(40) or self.height < dp(40):
            self._view_initialized = False
            return
        margin = dp(10)
        avail_w = self.width - margin * 2
        avail_h = self.height - margin * 2
        if avail_w <= dp(10) or avail_h <= dp(10):
            return
        scale_w = avail_w / float(self.PAPER_W)
        scale_h = avail_h / float(self.PAPER_H)
        self.scale = max(0.16, min(1.15, min(scale_w, scale_h)))
        self.tx = (self.width - self.PAPER_W * self.scale) / 2.0
        self.ty = (self.height - self.PAPER_H * self.scale) / 2.0
        self.redraw()

    def zoom_by(self, factor):
        if self.width < dp(10) or self.height < dp(10):
            return
        cx, cy = self.width / 2.0, self.height / 2.0
        wx, wy = self.screen_to_world(self.x + cx, self.y + cy)
        new_scale = max(0.16, min(3.6, self.scale * factor))
        if abs(new_scale - self.scale) < 1e-6:
            return
        self.scale = new_scale
        self.tx = cx - wx * self.scale
        self.ty = cy - wy * self.scale
        self.redraw()

    def set_mode(self, mode):
        self.mode = mode

    def set_color(self, rgba):
        self.ink_color = rgba

    def set_brush_width(self, width_px):
        self.brush_width = max(dp(0.7), width_px)

    def _push_history(self):
        snap = [{'color': st['color'], 'width': st['width'], 'pts': list(st['pts']), 'bbox': list(st['bbox'])}
                for st in self.strokes]
        self.history.append(snap)
        if len(self.history) > 30:
            self.history.pop(0)

    def undo(self):
        if self.history:
            self.strokes = self.history.pop()
            self.active_line = None
            self.current_stroke = None
            self.redraw()

    def clear(self, save_history=True):
        if save_history and self.strokes:
            self._push_history()
        self.strokes = []
        self.active_line = None
        self.current_stroke = None
        self.redraw()

    def redraw(self):
        self.canvas.clear()
        p = self.pal
        with self.canvas:
            Color(*p['scratch_bg'])
            Rectangle(pos=self.pos, size=self.size)
        if self.width < dp(40) or self.height < dp(40):
            return
        px = self.x + self.tx; py = self.y + self.ty
        pw = self.PAPER_W * self.scale; ph = self.PAPER_H * self.scale
        wx0 = max(0.0, (self.x - px) / self.scale)
        wx1 = min(self.PAPER_W, (self.x + self.width - px) / self.scale)
        wy0 = max(0.0, (self.y - py) / self.scale)
        wy1 = min(self.PAPER_H, (self.y + self.height - py) / self.scale)
        with self.canvas:
            Color(0, 0, 0, 0.35)
            Rectangle(pos=(px + dp(5), py - dp(5)), size=(pw, ph))
            Color(*p['scratch_sheet'])
            Rectangle(pos=(px, py), size=(pw, ph))
            Color(*p['scratch_border'])
            Line(rectangle=(px, py, pw, ph), width=dp(1.2))
            if wx0 < wx1 and wy0 < wy1:
                y_bot = max(self.y, py + wy0 * self.scale)
                y_top = min(self.y + self.height, py + wy1 * self.scale)
                x_left = max(self.x, px + wx0 * self.scale)
                x_right = min(self.x + self.width, px + wx1 * self.scale)
                mx = px + self.MARGIN_X * self.scale
                if self.x <= mx <= self.x + self.width:
                    Color(*p['scratch_margin'])
                    Line(points=[mx, y_bot, mx, y_top], width=dp(1.0))
                Color(*p['scratch_grid'])
                gw = dp(0.7)
                start_x = math.ceil(wx0 / self.CELL) * self.CELL
                x = start_x
                while x <= wx1:
                    sx = px + x * self.scale
                    Line(points=[sx, y_bot, sx, y_top], width=gw)
                    x += self.CELL
                start_y = math.ceil(wy0 / self.CELL) * self.CELL
                y = start_y
                while y <= wy1:
                    sy = py + y * self.scale
                    Line(points=[x_left, sy, x_right, sy], width=gw)
                    y += self.CELL
                for st in self.strokes:
                    b = st['bbox']
                    if b[2] < wx0 or b[0] > wx1 or b[3] < wy0 or b[1] > wy1:
                        continue
                    pts = st['pts']
                    if len(pts) < 4:
                        continue
                    spts = []
                    for i in range(0, len(pts), 2):
                        spts.append(px + pts[i] * self.scale)
                        spts.append(py + pts[i + 1] * self.scale)
                    Color(*st['color'])
                    lw = max(1.2, st['width'] * self.scale)
                    Line(points=spts, width=lw, cap='round', joint='round')

    def _erase_at_world(self, wx, wy, redraw_now=True):
        r = self.eraser_radius; r2 = r * r
        new_strokes = []; changed = False
        for st in self.strokes:
            b = st['bbox']
            if wx + r < b[0] or wx - r > b[2] or wy + r < b[1] or wy - r > b[3]:
                new_strokes.append(st)
                continue
            pts = st['pts']; segments = []; cur = []
            for i in range(0, len(pts), 2):
                x0, y0 = pts[i], pts[i + 1]
                dx = x0 - wx; dy = y0 - wy
                if dx * dx + dy * dy <= r2:
                    changed = True
                    if len(cur) >= 4:
                        segments.append(cur)
                    cur = []
                else:
                    cur.extend([x0, y0])
            if len(cur) >= 4:
                segments.append(cur)
            for seg in segments:
                xs = seg[0::2]; ys = seg[1::2]
                new_strokes.append({'color': st['color'], 'width': st['width'], 'pts': seg,
                                    'bbox': [min(xs), min(ys), max(xs), max(ys)]})
        if changed:
            self.strokes = new_strokes
            if redraw_now:
                self.redraw()
        return changed

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return False
        sx, sy = touch.x, touch.y
        if self.mode == 'move':
            touch.grab(self)
            self._touches[id(touch)] = (sx, sy)
            touch.ud['last_pan'] = (sx, sy)
            if len(self._touches) < 2:
                self._last_pinch_dist = None
                self._last_pinch_center = None
            else:
                pts = list(self._touches.values())[:2]
                p1, p2 = pts[0], pts[1]
                self._last_pinch_dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                self._last_pinch_center = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)
            return True
        wx, wy = self.screen_to_world(sx, sy)
        if self.mode == 'pen':
            if not (0 <= wx <= self.PAPER_W and 0 <= wy <= self.PAPER_H):
                return False
            self._push_history()
            touch.grab(self)
            self.current_stroke = {'color': self.ink_color, 'width': self.brush_width,
                                   'pts': [wx, wy], 'bbox': [wx, wy, wx, wy]}
            self._last_world = (wx, wy)
            px = self.x + self.tx + wx * self.scale
            py = self.y + self.ty + wy * self.scale
            self.active_line = Line(points=[px, py, px + 0.5, py + 0.5],
                                    width=max(1.2, self.brush_width * self.scale),
                                    cap='round', joint='round')
            self.canvas.add(Color(*self.ink_color))
            self.canvas.add(self.active_line)
            return True
        elif self.mode == 'eraser':
            touch.grab(self)
            self._last_world = (wx, wy)
            self._erase_changed = self._erase_at_world(wx, wy, redraw_now=True)
            return True
        return False

    def on_touch_move(self, touch):
        if touch.grab_current is not self:
            return False
        sx, sy = touch.x, touch.y
        if self.mode == 'move':
            self._touches[id(touch)] = (sx, sy)
            if len(self._touches) >= 2:
                pts = list(self._touches.values())[:2]
                p1, p2 = pts[0], pts[1]
                cx = (p1[0] + p2[0]) / 2.0
                cy = (p1[1] + p2[1]) / 2.0
                dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                if self._last_pinch_dist and self._last_pinch_dist > 1e-3:
                    factor = dist / self._last_pinch_dist
                    new_scale = max(0.16, min(3.6, self.scale * factor))
                    wx, wy = self.screen_to_world(*self._last_pinch_center)
                    self.scale = new_scale
                    self.tx = (cx - self.x) - wx * self.scale
                    self.ty = (cy - self.y) - wy * self.scale
                    self.redraw()
                self._last_pinch_dist = dist
                self._last_pinch_center = (cx, cy)
            else:
                old = touch.ud.get('last_pan', (sx, sy))
                dx = sx - old[0]; dy = sy - old[1]
                if abs(dx) > 0.05 or abs(dy) > 0.05:
                    self.tx += dx; self.ty += dy
                    self.redraw()
                touch.ud['last_pan'] = (sx, sy)
            return True
        wx, wy = self.screen_to_world(sx, sy)
        if self.mode == 'pen' and self.current_stroke is not None:
            if not (0 <= wx <= self.PAPER_W and 0 <= wy <= self.PAPER_H):
                return True
            last_wx, last_wy = self._last_world
            dx = wx - last_wx; dy = wy - last_wy
            min_dist = dp(1.0) / max(0.25, self.scale)
            if dx * dx + dy * dy < min_dist * min_dist:
                return True
            self.current_stroke['pts'].extend([wx, wy])
            b = self.current_stroke['bbox']
            b[0] = min(b[0], wx); b[1] = min(b[1], wy)
            b[2] = max(b[2], wx); b[3] = max(b[3], wy)
            self._last_world = (wx, wy)
            if self.active_line is not None:
                px = self.x + self.tx + wx * self.scale
                py = self.y + self.ty + wy * self.scale
                pts = self.active_line.points
                pts.extend([px, py])
                if len(pts) > 8000:
                    pts[:] = pts[::2] + pts[-2:]
                self.active_line.points = pts
            return True
        elif self.mode == 'eraser':
            if self._last_world is not None:
                ex, ey = self._last_world
            else:
                ex, ey = wx, wy
            dist = math.hypot(wx - ex, wy - ey)
            step = max(dp(4.0), self.eraser_radius * 0.6)
            changed = False
            if dist > step:
                n = min(25, int(dist / step))
                for k in range(1, n + 1):
                    t = k / float(n)
                    if self._erase_at_world(ex + (wx - ex) * t, ey + (wy - ey) * t, redraw_now=False):
                        changed = True
            else:
                if self._erase_at_world(wx, wy, redraw_now=False):
                    changed = True
            self._last_world = (wx, wy)
            if changed:
                self._erase_changed = True
                now = time.time()
                if now - self._last_erase_redraw > 0.03:
                    self.redraw()
                    self._last_erase_redraw = now
            return True
        return False

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            if self.mode == 'move':
                self._touches.pop(id(touch), None)
                self._last_pinch_dist = None
                self._last_pinch_center = None
                return True
            if self.mode == 'pen' and self.current_stroke is not None:
                pts = self.current_stroke['pts']
                if len(pts) == 2:
                    pts.extend([pts[0] + 0.2, pts[1] + 0.2])
                self.strokes.append(self.current_stroke)
                self.current_stroke = None
                self.active_line = None
                self._last_world = None
                self.redraw()
                return True
            if self.mode == 'eraser':
                if self._erase_changed:
                    self.redraw()
                    self._erase_changed = False
                self._last_world = None
                return True
        return False


class ColorSwatch(Widget):
    def __init__(self, fill, ring, check=False, outer=(1, 1, 1, 0.25), **kwargs):
        super().__init__(**kwargs)
        self.fill = fill
        self.ring = ring
        self.check = check
        self.outer = outer
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *args):
        self.canvas.clear()
        w, h = self.size
        if w < 4 or h < 4:
            return
        cx, cy = self.pos[0] + w / 2.0, self.pos[1] + h / 2.0
        r = min(w, h) / 2.0
        with self.canvas:
            Color(*self.outer)
            Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r))
            Color(*self.ring)
            Ellipse(pos=(cx - r * 0.90, cy - r * 0.90), size=(1.8 * r, 1.8 * r))
            Color(*self.fill)
            Ellipse(pos=(cx - r * 0.74, cy - r * 0.74), size=(1.48 * r, 1.48 * r))
            if self.check:
                Color(1, 1, 1, 1)
                Line(points=[cx - r * 0.28, cy, cx - r * 0.08, cy - r * 0.22,
                             cx + r * 0.32, cy + r * 0.22],
                     width=dp(2.2), cap='round', joint='round')


class NavIcon(Widget):
    def __init__(self, kind='home', color=(1, 1, 1, 1), **kwargs):
        super().__init__(**kwargs)
        self.kind = kind
        self.color = color
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *args):
        self.canvas.clear()
        w, h = self.size
        if w < 6 or h < 6:
            return
        x, y = self.pos
        cx, cy = x + w / 2.0, y + h / 2.0
        s = min(w, h) * 0.34
        with self.canvas:
            Color(*self.color)
            if self.kind == 'home':
                Line(points=[cx, cy + s, cx + s, cy + s * 0.15, cx + s * 0.55, cy + s * 0.15,
                             cx + s * 0.55, cy - s * 0.65, cx - s * 0.55, cy - s * 0.65,
                             cx - s * 0.55, cy + s * 0.15, cx - s, cy + s * 0.15, cx, cy + s],
                     width=dp(1.8), close=True, joint='round', cap='round')
            elif self.kind == 'tests':
                Line(rectangle=(cx - s * 0.9, cy - s * 0.7, 1.8 * s, 1.4 * s), width=dp(1.6))
                Line(points=[cx - s * 0.4, cy + s * 0.2, cx - s * 0.05, cy - s * 0.15,
                             cx + s * 0.45, cy + s * 0.35], width=dp(1.8), joint='round', cap='round')
            elif self.kind == 'stats':
                bw = s * 0.34
                Line(rectangle=(cx - s * 0.9, cy - s * 0.7, bw, s * 0.8), width=dp(1.6))
                Line(rectangle=(cx - bw * 0.5, cy - s * 0.7, bw, s * 1.3), width=dp(1.6))
                Line(rectangle=(cx + s * 0.45, cy - s * 0.7, bw, s * 1.6), width=dp(1.6))
            elif self.kind == 'settings':
                Line(circle=(cx, cy, s * 0.55), width=dp(1.7))
                Line(circle=(cx, cy, s * 0.20), width=dp(1.7))
                for ang in range(0, 360, 45):
                    rad = math.radians(ang)
                    x1 = cx + math.cos(rad) * s * 0.62
                    y1 = cy + math.sin(rad) * s * 0.62
                    x2 = cx + math.cos(rad) * s * 0.95
                    y2 = cy + math.sin(rad) * s * 0.95
                    Line(points=[x1, y1, x2, y2], width=dp(1.8), cap='round')


class NavTab(ButtonBehavior, BoxLayout):
    def __init__(self, pal, active=False, **kwargs):
        kwargs.setdefault('orientation', 'vertical')
        kwargs.setdefault('spacing', dp(2))
        kwargs.setdefault('padding', [dp(2), dp(6), dp(2), dp(4)])
        super().__init__(**kwargs)
        self.pal = pal
        self.active = active
        self._pressed = False
        self.bind(pos=self._draw_bg, size=self._draw_bg, state=self._on_state)

    def _on_state(self, *args):
        self._pressed = (self.state == 'down')
        self._draw_bg()

    def _draw_bg(self, *args):
        self.canvas.before.clear()
        p = self.pal
        if self.active:
            with self.canvas.before:
                Color(*p['nav_active_bg'])
                RoundedRectangle(
                    pos=(self.x + dp(6), self.y + dp(4)),
                    size=(max(0, self.width - dp(12)), max(0, self.height - dp(8))),
                    radius=[dp(12)])


class SmallIcon(Widget):
    def __init__(self, kind='spark', color=(1, 1, 1, 1), **kwargs):
        super().__init__(**kwargs)
        self.kind = kind
        self.color = color
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *args):
        self.canvas.clear()
        w, h = self.size
        if w < 4 or h < 4:
            return
        x, y = self.pos
        cx, cy = x + w / 2.0, y + h / 2.0
        s = min(w, h) * 0.42
        with self.canvas:
            Color(*self.color)
            if self.kind == 'spark':
                Line(points=[cx, cy + s, cx + s * 0.25, cy + s * 0.25,
                             cx + s, cy, cx + s * 0.25, cy - s * 0.25,
                             cx, cy - s, cx - s * 0.25, cy - s * 0.25,
                             cx - s, cy, cx - s * 0.25, cy + s * 0.25,
                             cx, cy + s], width=dp(1.6), close=True, joint='round')


class MyApp(App):
    def build(self):
        self.store_path = os.path.join(self.user_data_dir, 'math_app_data.json')
        self.store = Store(self.store_path)
        self._apply_loaded_state()

        self.current_condition = ""
        self.current_answer = ""
        self.current_solution = ""
        self.revealed = False
        self.task_counted = False
        self.last_topic = self.t('default_topic')

        self.scratch_strokes = []
        self.active_screen = 'auth' if not self.store.data.get('current_user') else 'home'
        self.auth_mode = 'login'
        self.drawing_area = None
        self.scratch_cond_label = None
        self.topic_input = None
        self.user_input = None
        self.status_label = None
        self.content = None
        self.scroll = None

        self.catalog_dir = 'algebra'
        self.topic_idx = 0
        self.test_dir = 'algebra'
        self.test_topic_idx = 0
        self.test_questions = []
        self.test_index = 0
        self.test_score = 0
        self.test_answered = False
        self.test_finished = False

        self.root = BoxLayout(orientation='vertical')
        with self.root.canvas.before:
            Color(*self.pal['bg'])
            self._root_bg = Rectangle(pos=self.root.pos, size=self.root.size)
        self.root.bind(pos=self._update_root_bg, size=self._update_root_bg)

        self.container = BoxLayout(orientation='vertical')
        self.root.add_widget(self.container)
        self.rebuild_root()
        return self.root

    def _update_root_bg(self, inst, *args):
        self._root_bg.pos = self.root.pos
        self._root_bg.size = self.root.size

    def _apply_loaded_state(self):
        d = self.store.data
        self.theme = d.get('theme', 'dark')
        if self.theme not in THEMES:
            self.theme = 'dark'
        self.pal = THEMES[self.theme]
        self.lang = d.get('lang', 'ru')
        if self.lang not in TRANSLATIONS:
            self.lang = 'ru'

    def t(self, key):
        tr = TRANSLATIONS.get(self.lang, TRANSLATIONS['ru'])
        return tr.get(key, TRANSLATIONS['ru'].get(key, key))

    def stats(self):
        return self.store.get_stats()

    def rebuild_root(self):
        self.container.clear_widgets()
        builders = {
            'auth': self._build_auth_view,
            'home': self._build_home_view,
            'catalog': self._build_catalog_view,
            'topic': self._build_topic_view,
            'tests': self._build_tests_view,
            'solve': self._build_solve_view,
            'scratch': self._build_scratch_view,
            'stats': self._build_stats_view,
            'settings': self._build_settings_view,
        }
        builder = builders.get(self.active_screen, self._build_home_view)
        self.container.add_widget(builder())

    def make_btn(self, text, accent=False, height=dp(42), font_size='14sp'):
        return StyledButton(self.pal, accent=accent, text=text, height=height, font_size=font_size,
                            size_hint_y=None)

    def make_input(self, hint, password=False, height=dp(48)):
        return StyledInput(self.pal, hint=hint, password=password, height=height)

    def _wrap_sheet(self, inner):
        p = self.pal
        wrap = BoxLayout(orientation='vertical', size_hint=(1, 1))

        def update_bg(inst, *args):
            rounded_bg(inst, dp(12), p['sheet_bg'], p['sheet_border'], 1.0)

        wrap.bind(pos=update_bg, size=update_bg)
        update_bg(wrap)
        wrap.add_widget(inner)
        return wrap

    def _make_auto_label(self, text, color, font_name=UI_FONT, font_size='13.5sp',
                         halign='left', valign='top', padding=(0, dp(2))):
        lbl = Label(text=text, color=color, font_name=font_name, font_size=font_size,
                    halign=halign, valign=valign, size_hint=(1, None),
                    padding=padding, line_height=1.2)
        lbl.bind(
            width=lambda inst, val: setattr(inst, 'text_size', (val, None)),
            texture_size=lambda inst, val: setattr(inst, 'height', max(dp(18), val[1] + dp(4)))
        )
        return lbl

    def go_screen(self, screen):
        if not self.store.data.get('current_user') and screen != 'auth':
            self.active_screen = 'auth'
        else:
            self.active_screen = screen
        self.rebuild_root()
        if screen == 'scratch':
            def force_draw(dt):
                if self.drawing_area and self.drawing_area.width > dp(40) and self.drawing_area.height > dp(40):
                    self.drawing_area.reset_view()
            Clock.schedule_once(force_draw, 0.05)
            Clock.schedule_once(force_draw, 0.2)
            Clock.schedule_once(force_draw, 0.5)

    def _build_auth_view(self):
        p = self.pal
        root = BoxLayout(orientation='vertical')
        with root.canvas.before:
            Color(*p['bg'])
            Rectangle(pos=(root.x, root.y), size=root.size)

        anchor = AnchorLayout(anchor_x='center', anchor_y='center', padding=[dp(18), dp(24)])
        card = RoundedCard(p, radius=dp(22), bg_key='card', border_key='card_border')
        card.orientation = 'vertical'
        card.padding = [dp(20), dp(22)]
        card.spacing = dp(12)
        card.size_hint = (1, None)

        title = Label(text=self.t('app_title'), font_name=UI_FONT, font_size='25sp',
                      color=p['accent'], bold=True, size_hint_y=None, height=dp(36),
                      halign='center', valign='middle')
        title.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        card.add_widget(title)

        sub = Label(text=self.t('auth_sub'), font_name=UI_FONT, font_size='13sp',
                    color=p['muted'], size_hint_y=None, height=dp(22),
                    halign='center', valign='middle')
        sub.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        card.add_widget(sub)

        tabs = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(42), spacing=dp(8))
        b_reg = self.make_btn(self.t('register'), accent=(self.auth_mode == 'register'),
                              height=dp(42), font_size='13.5sp')
        b_reg.bind(on_press=lambda x: self._set_auth_mode('register'))
        tabs.add_widget(b_reg)
        b_log = self.make_btn(self.t('login'), accent=(self.auth_mode == 'login'),
                              height=dp(42), font_size='13.5sp')
        b_log.bind(on_press=lambda x: self._set_auth_mode('login'))
        tabs.add_widget(b_log)
        card.add_widget(tabs)

        login_inp = self.make_input(self.t('login_hint'), height=dp(48))
        pass_inp = self.make_input(self.t('password_hint'), password=True, height=dp(48))
        card.add_widget(login_inp)
        card.add_widget(pass_inp)

        err_lbl = Label(text='', font_name=UI_FONT, font_size='12.5sp', color=p['ink_red'],
                        size_hint_y=None, height=dp(24), halign='center', valign='middle')
        err_lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        card.add_widget(err_lbl)

        def submit(instance):
            login = login_inp.input.text.strip()
            pw = pass_inp.input.text
            if self.auth_mode == 'register':
                ok, err_key = self.store.register(login, pw)
            else:
                ok, err_key = self.store.login(login, pw)
            if not ok:
                err_lbl.text = self.t(err_key)
                return
            self.active_screen = 'home'
            self.last_topic = self.t('default_topic')
            self.rebuild_root()

        submit_btn = self.make_btn(
            self.t('register_btn') if self.auth_mode == 'register' else self.t('login_btn'),
            accent=True, height=dp(48), font_size='15sp')
        submit_btn.bind(on_press=submit)
        card.add_widget(submit_btn)

        card.height = dp(380)
        anchor.add_widget(card)
        root.add_widget(anchor)
        return root

    def _set_auth_mode(self, mode):
        self.auth_mode = mode
        self.rebuild_root()

    def _build_bottom_nav(self, active_key):
        p = self.pal
        nav = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(60), spacing=dp(4))
        nav.padding = [dp(6), dp(4), dp(6), dp(6)]

        def bg_upd(inst, *a):
            inst.canvas.before.clear()
            with inst.canvas.before:
                Color(*p['nav_bg'])
                Rectangle(pos=inst.pos, size=inst.size)
                Color(*p['card_border'])
                Line(points=[inst.x, inst.y + inst.height, inst.x + inst.width, inst.y + inst.height],
                     width=dp(1))

        nav.bind(pos=bg_upd, size=bg_upd)
        bg_upd(nav)

        items = [
            ('home', self.t('home'), 'home'),
            ('tests', self.t('tests'), 'tests'),
            ('stats', self.t('stats'), 'stats'),
            ('settings', self.t('settings'), 'settings'),
        ]
        for key, label, icon_kind in items:
            is_active = (key == active_key)
            tab = NavTab(pal=p, active=is_active, size_hint=(1, 1))
            icon = NavIcon(kind=icon_kind, color=(p['accent'] if is_active else p['muted']),
                           size_hint_y=None, height=dp(24))
            tab.add_widget(icon)
            lbl = Label(text=label, font_name=UI_FONT, font_size='11sp',
                        color=(p['accent'] if is_active else p['muted']),
                        size_hint_y=None, height=dp(16), halign='center', valign='middle')
            lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
            tab.add_widget(lbl)
            tab.bind(on_release=lambda inst, k=key: self.go_screen(k))
            nav.add_widget(tab)
        return nav

    def _build_home_view(self):
        p = self.pal
        root = BoxLayout(orientation='vertical')
        body = BoxLayout(orientation='vertical', padding=[dp(12), dp(12), dp(12), dp(8)], spacing=dp(10))

        header = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(42), spacing=dp(8))
        title = Label(text=self.t('app_title'), font_name=UI_FONT, font_size='21sp', bold=True,
                      color=p['text'], halign='left', valign='middle', size_hint=(1, 1))
        title.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        header.add_widget(title)

        goal_box = RoundedCard(p, radius=dp(12), bg_key='panel', border_key='card_border')
        goal_box.orientation = 'horizontal'
        goal_box.size_hint = (None, None)
        goal_box.size = (dp(108), dp(36))
        goal_box.padding = [dp(8), dp(4)]
        goal_box.spacing = dp(6)

        self.home_flame = FlameIcon(color=p['flame'], dim_color=p['flame_dim'],
                                    cutout_color=p['panel'], size_hint_x=None, width=dp(20))
        goal_box.add_widget(self.home_flame)
        self.home_goal_lbl = Label(text='', font_name=UI_FONT, font_size='13sp', color=p['text'],
                                   halign='center', valign='middle')
        goal_box.add_widget(self.home_goal_lbl)
        header.add_widget(goal_box)
        body.add_widget(header)
        self._update_goal_widgets()

        input_card = RoundedCard(p, radius=dp(16), bg_key='card', border_key='card_border')
        input_card.orientation = 'vertical'
        input_card.padding = [dp(10), dp(10)]
        input_card.spacing = dp(8)
        input_card.size_hint_y = None
        input_card.height = dp(104)

        top_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(46), spacing=dp(8))
        self.topic_input = self.make_input(self.t('topic_hint'), height=dp(46))
        self.topic_input.input.text = self.last_topic
        top_row.add_widget(self.topic_input)
        self.gen_btn = self.make_btn(self.t('create'), accent=True, height=dp(46), font_size='14sp')
        self.gen_btn.size_hint_x = None
        self.gen_btn.width = dp(94)
        self.gen_btn.bind(on_press=self.on_generate_from_home)
        top_row.add_widget(self.gen_btn)
        input_card.add_widget(top_row)

        sub_hint = Label(text=self.t('status_enter_topic'), font_name=UI_FONT, font_size='12sp',
                         color=p['muted'], halign='left', valign='middle',
                         size_hint_y=None, height=dp(20))
        sub_hint.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        input_card.add_widget(sub_hint)
        body.add_widget(input_card)

        dir_hdr = Label(text=self.t('directions'), font_name=UI_FONT, font_size='14sp', bold=True,
                        color=p['accent'], halign='left', valign='middle',
                        size_hint_y=None, height=dp(24))
        dir_hdr.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        body.add_widget(dir_hdr)

        scroll = ScrollView(size_hint=(1, 1), bar_width=dp(3))
        list_box = BoxLayout(orientation='vertical', size_hint=(1, None), spacing=dp(8))
        list_box.bind(minimum_height=list_box.setter('height'))

        for dkey, dinfo in TOPIC_CATALOG.items():
            card = ClickableCard(pal=p, radius=dp(16), bg_key='card', border_key='card_border')
            card.size_hint_y = None
            card.height = dp(74)
            card.padding = [dp(14), dp(12)]
            card.spacing = dp(4)
            card.bind(on_release=lambda inst, dk=dkey: self._open_direction(dk))

            name_lbl = Label(text=dinfo[self.lang], font_name=UI_FONT, font_size='15sp',
                             color=p['text'], halign='left', valign='middle',
                             size_hint_y=None, height=dp(24))
            name_lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
            card.add_widget(name_lbl)

            topics_n = len(dinfo['topics'])
            tasks_n = sum(len(tp.get('tasks', [])) for tp in dinfo['topics'])
            sub_lbl = Label(text=f"{topics_n} {self.t('topics_count')}  •  {tasks_n} {self.t('tasks_count')}",
                            font_name=UI_FONT, font_size='12sp', color=p['muted'],
                            halign='left', valign='middle', size_hint_y=None, height=dp(20))
            sub_lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
            card.add_widget(sub_lbl)

            list_box.add_widget(card)

        scroll.add_widget(list_box)
        body.add_widget(scroll)

        st = self.stats()
        st_card = RoundedCard(p, radius=dp(14), bg_key='panel', border_key='card_border')
        st_card.orientation = 'vertical'
        st_card.padding = [dp(12), dp(8)]
        st_card.spacing = dp(3)
        st_card.size_hint_y = None
        st_card.height = dp(68)

        line1 = (f"{self.t('solved_total')}: {st.get('total_solved', 0)}   |   "
                 f"{self.t('correct_total')}: {st.get('total_correct', 0)}")
        lbl1 = Label(text=line1, font_name=UI_FONT, font_size='12.5sp', color=p['text'],
                     halign='left', valign='middle', size_hint_y=None, height=dp(20))
        lbl1.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        st_card.add_widget(lbl1)

        mt = st.get('mastered_topics', {})
        mt_str = ', '.join([f"{k} ({v})" for k, v in list(mt.items())[:3]]) if mt else self.t('no_mastered')
        lbl2 = self._make_auto_label(f"{self.t('mastered_topics')}: {mt_str}", p['muted'],
                                     font_name=UI_FONT, font_size='11.5sp')
        st_card.add_widget(lbl2)
        body.add_widget(st_card)

        root.add_widget(body)
        root.add_widget(self._build_bottom_nav('home'))
        return root

    def _update_goal_widgets(self):
        d = self.store.data
        st = self.stats()
        goal = max(1, int(d.get('daily_goal', 5)))
        today = int(st.get('daily_solved', 0))
        progress = min(1.0, today / float(goal))
        if hasattr(self, 'home_flame') and self.home_flame:
            self.home_flame.set_progress(progress)
        if hasattr(self, 'home_goal_lbl') and self.home_goal_lbl:
            self.home_goal_lbl.text = f"{today}/{goal}"

    def on_generate_from_home(self, instance):
        topic = self.topic_input.input.text.strip() if self.topic_input else ''
        if not topic:
            topic = self.last_topic
        self.last_topic = topic
        self.active_screen = 'solve'
        self.rebuild_root()
        self._start_generation(topic)

    def _open_direction(self, dkey):
        self.catalog_dir = dkey
        self.active_screen = 'catalog'
        self.rebuild_root()

    def _build_catalog_view(self):
        p = self.pal
        root = BoxLayout(orientation='vertical')
        body = BoxLayout(orientation='vertical', padding=[dp(12), dp(12), dp(12), dp(8)], spacing=dp(10))

        dinfo = TOPIC_CATALOG.get(self.catalog_dir, TOPIC_CATALOG['algebra'])
        top_bar = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(8))
        back_btn = self.make_btn(self.t('back'), height=dp(40), font_size='13.5sp')
        back_btn.size_hint_x = None
        back_btn.width = dp(92)
        back_btn.bind(on_press=lambda x: self.go_screen('home'))
        top_bar.add_widget(back_btn)
        title = Label(text=dinfo[self.lang], font_name=UI_FONT, font_size='18sp', bold=True,
                      color=p['text'], halign='left', valign='middle')
        title.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        top_bar.add_widget(title)
        body.add_widget(top_bar)

        scroll = ScrollView(size_hint=(1, 1), bar_width=dp(3))
        content = BoxLayout(orientation='vertical', size_hint=(1, None), spacing=dp(10))
        content.bind(minimum_height=content.setter('height'))

        for idx, topic in enumerate(dinfo['topics']):
            tname = topic[self.lang]
            tasks_n = len(topic.get('tasks', []))
            card = ClickableCard(pal=p, radius=dp(16), bg_key='card', border_key='card_border')
            card.size_hint_y = None
            card.height = dp(70)
            card.padding = [dp(14), dp(12)]
            card.spacing = dp(4)
            card.bind(on_release=lambda inst, i=idx: self._open_topic(self.catalog_dir, i))

            lbl = Label(text=tname, font_name=UI_FONT, font_size='15sp', color=p['text'],
                        halign='left', valign='middle', size_hint_y=None, height=dp(24))
            lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
            card.add_widget(lbl)

            sub = Label(text=f"{tasks_n} {self.t('tasks_count')}  •  {self.t('ai_generate')}",
                        font_name=UI_FONT, font_size='12sp', color=p['muted'],
                        halign='left', valign='middle', size_hint_y=None, height=dp(20))
            sub.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
            card.add_widget(sub)

            content.add_widget(card)

        scroll.add_widget(content)
        body.add_widget(self._wrap_sheet(scroll))
        root.add_widget(body)
        root.add_widget(self._build_bottom_nav('home'))
        return root

    def _open_topic(self, dkey, idx):
        self.catalog_dir = dkey
        self.topic_idx = idx
        self.active_screen = 'topic'
        self.rebuild_root()

    def _build_topic_view(self):
        p = self.pal
        root = BoxLayout(orientation='vertical')
        body = BoxLayout(orientation='vertical', padding=[dp(12), dp(12), dp(12), dp(8)], spacing=dp(10))

        dinfo = TOPIC_CATALOG.get(self.catalog_dir, TOPIC_CATALOG['algebra'])
        topic = dinfo['topics'][self.topic_idx % len(dinfo['topics'])]
        tname = topic[self.lang]

        top_bar = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(8))
        back_btn = self.make_btn(self.t('back'), height=dp(40), font_size='13.5sp')
        back_btn.size_hint_x = None
        back_btn.width = dp(92)
        back_btn.bind(on_press=lambda x: self.go_screen('catalog'))
        top_bar.add_widget(back_btn)
        title = Label(text=tname, font_name=UI_FONT, font_size='17sp', bold=True,
                      color=p['text'], halign='left', valign='middle')
        title.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        top_bar.add_widget(title)
        body.add_widget(top_bar)

        ai_card = ClickableCard(pal=p, radius=dp(18), bg_key='accent', border_key='accent_light')
        ai_card.size_hint_y = None
        ai_card.height = dp(78)
        ai_card.padding = [dp(16), dp(14)]
        ai_card.spacing = dp(4)
        ai_card.bind(on_release=lambda inst, tn=tname: self._ai_generate_topic(tn))

        ai_lbl = Label(text=self.t('ai_generate'), font_name=UI_FONT, font_size='16sp', bold=True,
                       color=p['accent_text'], halign='left', valign='middle',
                       size_hint_y=None, height=dp(26))
        ai_lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        ai_card.add_widget(ai_lbl)
        ai_sub = Label(text=self.t('ai_generate_desc'), font_name=UI_FONT, font_size='12sp',
                       color=p['accent_text'], halign='left', valign='middle',
                       size_hint_y=None, height=dp(20))
        ai_sub.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        ai_card.add_widget(ai_sub)
        body.add_widget(ai_card)

        tasks = topic.get('tasks', [])
        hdr = Label(text=f"{self.t('builtin_tasks')} ({len(tasks)})", font_name=UI_FONT,
                    font_size='14sp', bold=True, color=p['accent'], halign='left', valign='middle',
                    size_hint_y=None, height=dp(24))
        hdr.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        body.add_widget(hdr)

        scroll = ScrollView(size_hint=(1, 1), bar_width=dp(3))
        content = BoxLayout(orientation='vertical', size_hint=(1, None), spacing=dp(8))
        content.bind(minimum_height=content.setter('height'))

        for ti, task in enumerate(tasks):
            q_plain = latex_inline_to_unicode(task['q'])
            card = ClickableCard(pal=p, radius=dp(14), bg_key='card', border_key='card_border')
            card.size_hint_y = None
            card.padding = [dp(12), dp(10)]
            card.bind(on_release=lambda inst, idx=ti, tn=tname: self._open_builtin_task(tn, idx))
            lbl = self._make_auto_label(q_plain, p['text'], font_name=PAPER_FONT, font_size='14sp')
            card.add_widget(lbl)
            card.height = max(dp(56), lbl.height + dp(20))
            content.add_widget(card)

        scroll.add_widget(content)
        body.add_widget(self._wrap_sheet(scroll))

        test_btn = self.make_btn(self.t('start_test'), accent=False, height=dp(42), font_size='14sp')
        test_btn.bind(on_press=lambda x: self._start_topic_test(self.catalog_dir, self.topic_idx))
        body.add_widget(test_btn)

        root.add_widget(body)
        root.add_widget(self._build_bottom_nav('tests'))
        return root

    def _ai_generate_topic(self, topic_name):
        self.last_topic = topic_name
        self.active_screen = 'solve'
        self.rebuild_root()
        self._start_generation(topic_name)

    def _open_builtin_task(self, topic_name, task_idx):
        dinfo = TOPIC_CATALOG.get(self.catalog_dir, TOPIC_CATALOG['algebra'])
        topic = dinfo['topics'][self.topic_idx % len(dinfo['topics'])]
        tasks = topic.get('tasks', [])
        if task_idx >= len(tasks):
            return
        task = tasks[task_idx]
        self.last_topic = topic_name
        self.current_condition = task['q']
        self.current_answer = task['a']
        self.current_solution = task.get('s', '')
        self.revealed = False
        self.task_counted = False
        self.active_screen = 'solve'
        self.rebuild_root()

    def _start_topic_test(self, dkey, t_idx):
        self.test_dir = dkey
        self.test_topic_idx = t_idx
        self.test_questions = self._build_test_questions(dkey, t_idx)
        self.test_index = 0
        self.test_score = 0
        self.test_answered = False
        self.test_finished = False
        dinfo = TOPIC_CATALOG.get(dkey, TOPIC_CATALOG['algebra'])
        self.last_topic = dinfo['topics'][t_idx % len(dinfo['topics'])][self.lang]
        self.active_screen = 'tests'
        self.rebuild_root()
        self._render_test_content()

    def _build_solve_view(self):
        p = self.pal
        view = BoxLayout(orientation='vertical', padding=[dp(8), dp(10), dp(8), dp(8)], spacing=dp(6))

        top_bar = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(38), spacing=dp(6))
        back_btn = self.make_btn(self.t('back'), height=dp(38), font_size='13sp')
        back_btn.size_hint_x = None
        back_btn.width = dp(90)
        back_btn.bind(on_press=lambda x: self.go_screen('home'))
        top_bar.add_widget(back_btn)

        topic_lbl = Label(text=self.last_topic, font_name=UI_FONT, font_size='12.5sp',
                          color=p['muted'], halign='left', valign='middle', shorten=True)
        topic_lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        top_bar.add_widget(topic_lbl)
        view.add_widget(top_bar)

        self.scroll = ScrollView(size_hint=(1, 1), bar_width=dp(3))
        self.content = BoxLayout(orientation='vertical', size_hint=(1, None),
                                 padding=[dp(22), dp(16), dp(14), dp(20)], spacing=dp(6))
        self.content.bind(minimum_height=self.content.setter('height'))
        self.scroll.add_widget(self.content)
        view.add_widget(self._wrap_sheet(self.scroll))

        self.status_label = Label(text=self.t('status_solve_hint'), size_hint=(1, None),
                                  halign='left', valign='top', color=p['muted'], font_name=UI_FONT,
                                  font_size='12.5sp', line_height=1.15, padding=(dp(4), 0))
        self.status_label.bind(
            width=lambda inst, val: setattr(inst, 'text_size', (val, None)),
            texture_size=lambda inst, val: setattr(inst, 'height', val[1] + dp(4))
        )
        view.add_widget(self.status_label)

        bottom_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(46), spacing=dp(6))
        self.user_input = self.make_input(self.t('answer_hint'), height=dp(46))
        bottom_row.add_widget(self.user_input)
        self.check_btn = self.make_btn(self.t('check'), accent=True, height=dp(46), font_size='14sp')
        self.check_btn.size_hint_x = None
        self.check_btn.width = dp(94)
        self.check_btn.bind(on_press=self.on_check)
        bottom_row.add_widget(self.check_btn)
        view.add_widget(bottom_row)

        action_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(6))
        self.scratch_btn = self.make_btn(self.t('scratch'), height=dp(40), font_size='12.5sp')
        self.scratch_btn.bind(on_press=lambda x: self.go_screen('scratch'))
        action_row.add_widget(self.scratch_btn)
        self.show_ans_btn = self.make_btn(self.t('show_answer'), height=dp(40), font_size='12.5sp')
        self.show_ans_btn.bind(on_press=self.on_show_answer)
        action_row.add_widget(self.show_ans_btn)
        self.next_btn = self.make_btn(self.t('skip'), height=dp(40), font_size='12.5sp')
        self.next_btn.bind(on_press=self.on_next_task)
        action_row.add_widget(self.next_btn)
        view.add_widget(action_row)

        if self.current_condition:
            self._render_current_solve_state()
        return view

    def _render_current_solve_state(self):
        if not self.content:
            return
        self.content.clear_widgets()
        self._add_section_header(self.content, self.t('condition'), self.pal['ink_title'])
        self._render_section(self.content, self.current_condition, color=self.pal['ink'], font_size_sp=15.5)
        self._add_divider(self.content)
        if self.revealed:
            self._add_revealed_blocks()

    def _add_revealed_blocks(self):
        p = self.pal
        self._add_section_header(self.content, self.t('answer_hdr'), p['ink_green'])
        self._render_section(self.content, self.current_answer, color=p['ink_green'], font_size_sp=16)
        if self.current_solution:
            self._add_divider(self.content)
            self._add_section_header(self.content, self.t('solution_hdr'), p['ink_blue'])
            self._render_section(self.content, self.current_solution, color=p['ink_blue'], font_size_sp=15)

    def _build_scratch_view(self):
        p = self.pal
        view = BoxLayout(orientation='vertical', padding=[dp(8), dp(10), dp(8), dp(8)], spacing=dp(5))
        row1 = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(6))
        back_btn = self.make_btn(self.t('back'), height=dp(40), font_size='13sp')
        back_btn.bind(on_press=lambda x: self.go_screen('solve'))
        row1.add_widget(back_btn)
        undo_btn = self.make_btn(self.t('undo'), height=dp(40), font_size='13sp')
        row1.add_widget(undo_btn)
        clear_btn = self.make_btn(self.t('clear'), height=dp(40), font_size='13sp')
        row1.add_widget(clear_btn)
        view.add_widget(row1)

        cond_scroll = ScrollView(size_hint=(1, 1), bar_width=dp(2))
        self.scratch_cond_label = Label(text='', size_hint=(1, None), halign='left', valign='top',
                                        color=p['ink'], font_name=PAPER_FONT, font_size='13sp',
                                        padding=(dp(14), dp(6)), line_height=1.18)
        self.scratch_cond_label.bind(
            width=lambda inst, val: setattr(inst, 'text_size', (val, None)),
            texture_size=lambda inst, val: setattr(inst, 'height', val[1] + dp(6))
        )
        cond_scroll.add_widget(self.scratch_cond_label)
        cond_wrap = self._wrap_sheet(cond_scroll)
        cond_wrap.size_hint = (1, None)
        cond_wrap.height = dp(60)
        view.add_widget(cond_wrap)

        if self.current_condition:
            self.scratch_cond_label.text = latex_inline_to_unicode(self.current_condition)
        else:
            self.scratch_cond_label.text = self.t('scratch_empty')

        self.canvas_holder = BoxLayout(size_hint=(1, 1))
        self.drawing_area = DrawingArea(p, strokes=self.scratch_strokes, size_hint=(1, 1))
        self.canvas_holder.add_widget(self.drawing_area)
        view.add_widget(self.canvas_holder)

        toolbar = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(82), spacing=dp(5), padding=[0, dp(2), 0, 0])
        row2 = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(38), spacing=dp(5))
        self.tool_btns = {}
        for mode_key, label in [('pen', self.t('pen')), ('eraser', self.t('eraser')), ('move', self.t('move'))]:
            b = self.make_btn(label, height=dp(38), font_size='12.5sp')
            b.bind(on_press=lambda inst, m=mode_key: self._set_tool(m))
            row2.add_widget(b)
            self.tool_btns[mode_key] = b
        minus_btn = self.make_btn('-', height=dp(38), font_size='16sp')
        minus_btn.size_hint_x = None
        minus_btn.width = dp(38)
        minus_btn.bind(on_press=lambda x: self.drawing_area.zoom_by(1 / 1.25))
        row2.add_widget(minus_btn)
        plus_btn = self.make_btn('+', height=dp(38), font_size='16sp')
        plus_btn.size_hint_x = None
        plus_btn.width = dp(38)
        plus_btn.bind(on_press=lambda x: self.drawing_area.zoom_by(1.25))
        row2.add_widget(plus_btn)
        reset_btn = self.make_btn(self.t('reset'), height=dp(38), font_size='12sp')
        reset_btn.size_hint_x = None
        reset_btn.width = dp(58)
        reset_btn.bind(on_press=lambda x: self.drawing_area.reset_view())
        row2.add_widget(reset_btn)
        toolbar.add_widget(row2)

        row3 = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(38), spacing=dp(5))
        self.color_btns = []
        colors = self.t('colors') if self.theme in ('dark', 'neon', 'forest') else self.t('colors_light')
        for title, rgba in colors:
            b = self.make_btn(title, height=dp(38), font_size='11sp')
            b.size_hint_x = None
            b.width = dp(48)
            b.bind(on_press=lambda inst, c=rgba: self._set_ink_color(c))
            row3.add_widget(b)
            self.color_btns.append((b, rgba))
        row3.add_widget(Label(text=self.t('thickness'), size_hint_x=None, width=dp(42),
                              font_name=UI_FONT, font_size='12sp', color=p['muted']))
        self.thick_slider = Slider(min=0.8, max=7.5, value=1.8, step=0.2, size_hint=(1, 1),
                                   cursor_size=(dp(18), dp(18)), value_track=True,
                                   value_track_color=p['accent'], background_width=dp(3))
        self.thick_slider.bind(value=self._on_thickness_change)
        row3.add_widget(self.thick_slider)
        self.thick_val_lbl = Label(text='1.8', size_hint_x=None, width=dp(32),
                                   font_name=UI_FONT, font_size='12sp', color=p['text'])
        row3.add_widget(self.thick_val_lbl)
        toolbar.add_widget(row3)
        view.add_widget(toolbar)

        undo_btn.bind(on_press=lambda x: self.drawing_area.undo())
        clear_btn.bind(on_press=lambda x: self.drawing_area.clear())
        self._set_tool('pen')
        default_color = colors[0][1] if colors else p['text']
        self._set_ink_color(default_color, switch_mode=False)
        self._on_thickness_change(self.thick_slider, self.thick_slider.value)
        return view

    def _on_thickness_change(self, slider, val):
        if hasattr(self, 'thick_val_lbl') and self.thick_val_lbl:
            self.thick_val_lbl.text = f'{val:.1f}'
        if hasattr(self, 'drawing_area') and self.drawing_area:
            self.drawing_area.set_brush_width(dp(val))

    def _set_tool(self, mode):
        for key, btn in self.tool_btns.items():
            btn.set_active(key == mode, active_bg=self.pal['accent'],
                           active_border=self.pal['accent_light'])
        if self.drawing_area:
            self.drawing_area.set_mode(mode)

    def _set_ink_color(self, rgba, switch_mode=True):
        if self.drawing_area:
            self.drawing_area.set_color(rgba)
        for btn, c in self.color_btns:
            is_act = (c == rgba)
            btn.set_active(is_act, active_bg=self.pal['btn_down'], active_border=c)
        if switch_mode and self.drawing_area and self.drawing_area.mode != 'pen':
            self._set_tool('pen')

    def _add_section_header(self, parent, title, color):
        lbl = Label(text=title, size_hint=(1, None), halign='left', valign='middle',
                    color=color, font_name=UI_FONT, font_size='13sp', bold=True, padding=(0, dp(4)))
        lbl.bind(
            width=lambda inst, val: setattr(inst, 'text_size', (val, None)),
            texture_size=lambda inst, val: setattr(inst, 'height', val[1] + dp(6))
        )
        parent.add_widget(lbl)

    def _add_divider(self, parent):
        div = Widget(size_hint_y=None, height=dp(10))
        with div.canvas:
            Color(*self.pal['sheet_border'])
            div._rect = Line(rectangle=(0, dp(5), 0, 0), width=dp(0.8))
        div.bind(pos=lambda inst, *a: setattr(inst._rect, 'rectangle', (inst.x, inst.y + dp(5), inst.width, 0)))
        parent.add_widget(div)

    def _render_prose_label(self, container, text, color=None, font_size_sp=15.5):
        if color is None:
            color = self.pal['ink']
        lbl = Label(text=text, size_hint=(1, None), halign='left', valign='top', color=color,
                    font_name=PAPER_FONT, font_size=f'{font_size_sp}sp', line_height=1.28,
                    padding=(0, dp(2)))
        lbl.bind(
            width=lambda inst, val: setattr(inst, 'text_size', (val, None)),
            texture_size=lambda inst, val: setattr(inst, 'height', val[1] + dp(6))
        )
        container.add_widget(lbl)

    def _add_formula_line(self, container, line, color=None, font_size_sp=15):
        if color is None:
            color = self.pal['ink']
        row = build_formula_row(line, font_name=PAPER_FONT, font_size_sp=font_size_sp, color=color)
        if row is None:
            return
        avail_w = Window.width - dp(54)
        if row.width > avail_w:
            sc = ScrollView(do_scroll_x=True, do_scroll_y=False, size_hint=(1, None),
                            height=row.height + dp(8), bar_width=dp(2))
            holder = BoxLayout(orientation='horizontal', size_hint=(None, None),
                               height=row.height, width=row.width)
            holder.add_widget(row)
            sc.add_widget(holder)
            container.add_widget(sc)
        else:
            anchor = AnchorLayout(anchor_x='center', anchor_y='center',
                                  size_hint=(1, None), height=row.height + dp(8))
            anchor.add_widget(row)
            container.add_widget(anchor)

    def _render_section(self, container, text, color=None, font_size_sp=15.5):
        if color is None:
            color = self.pal['ink']
        if not text:
            return
        lines = text.split("\n")
        prose_buf = []

        def flush_prose():
            if prose_buf:
                joined = "\n".join(prose_buf).strip()
                prose_buf.clear()
                if joined:
                    self._render_prose_label(container, joined, color=color, font_size_sp=font_size_sp)

        for raw_line in lines:
            s = raw_line.strip()
            if not s:
                flush_prose()
                container.add_widget(Widget(size_hint_y=None, height=dp(6)))
                continue
            if is_formula_line(s):
                flush_prose()
                self._add_formula_line(container, s, color=color, font_size_sp=font_size_sp - 0.5)
            else:
                prose_buf.append(latex_inline_to_unicode(raw_line))
        flush_prose()

    def _start_generation(self, topic):
        self.current_condition = ""
        self.current_answer = ""
        self.current_solution = ""
        self.revealed = False
        self.task_counted = False
        if self.user_input and hasattr(self.user_input, 'input'):
            self.user_input.input.text = ''
        if self.status_label:
            self.status_label.text = self.t('status_generating')
            self.status_label.color = self.pal['muted']
        if self.content:
            self.content.clear_widgets()
        if self.scratch_strokes:
            self.scratch_strokes.clear()
        threading.Thread(target=self.ask_ai_task, args=(topic,), daemon=True).start()

    def ask_ai_task(self, topic):
        lang_name = "Russian" if self.lang == 'ru' else "English"
        prompt = (
            f"Create one math problem on topic: {topic}.\n"
            f"Write condition, answer and solution in {lang_name}.\n"
            "Return ONLY valid JSON with keys: condition, answer, solution.\n"
            "Rules: formulas inside $...$; use \\frac{}{} and \\sqrt{}; "
            "for subscripts write b_n, a_1 (NO unicode subscripts like bₙ); "
            "no markdown fences, no extra text."
        )
        headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
        payload = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": "You are a math problem generator. Return strict JSON only."},
                {"role": "user", "content": prompt}
            ]
        }
        try:
            r = requests.post(API_URL, headers=headers, json=payload, timeout=30)
            data = r.json()
            content = data["choices"][0]["message"]["content"].strip()
            parsed = self._extract_json(content)
            if parsed and 'condition' in parsed and 'answer' in parsed:
                cond = parsed.get('condition', '').strip()
                ans = parsed.get('answer', '').strip()
                sol = parsed.get('solution', '').strip()
            else:
                cond, ans, sol = self._parse_task_fallback(content)
            self.current_condition = cond
            self.current_answer = ans
            self.current_solution = sol
            Clock.schedule_once(lambda dt: self._show_condition(cond))
        except Exception as e:
            err = f"{self.t('status_net_err')} ({e})"
            Clock.schedule_once(lambda dt: self._show_error(err))

    def _extract_json(self, text):
        t = text.strip()
        if t.startswith('```'):
            t = re.sub(r'^```[a-zA-Z]*\s*', '', t)
            t = re.sub(r'\s*```$', '', t)
        start = t.find('{')
        end = t.rfind('}')
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(t[start:end + 1])
            except Exception:
                pass
        return None

    def _parse_task_fallback(self, text):
        t = text.replace('```', '').strip()
        cond, ans, sol = t, '', ''
        m1 = re.search(r'(?:УСЛОВИЕ|CONDITION)\s*:\s*', t, re.IGNORECASE)
        m2 = re.search(r'(?:ОТВЕТ|ANSWER)\s*:\s*', t, re.IGNORECASE)
        m3 = re.search(r'(?:РЕШЕНИЕ|SOLUTION)\s*:\s*', t, re.IGNORECASE)
        if m1 and m2:
            cond = t[m1.end():m2.start()].strip()
            if m3 and m3.start() > m2.end():
                ans = t[m2.end():m3.start()].strip()
                sol = t[m3.end():].strip()
            else:
                ans = t[m2.end():].strip()
        return cond, ans, sol

    def _show_condition(self, cond):
        if not self.content:
            return
        p = self.pal
        self.content.clear_widgets()
        self._add_section_header(self.content, self.t('condition'), p['ink_title'])
        self._render_section(self.content, cond, color=p['ink'], font_size_sp=15.5)
        self._add_divider(self.content)
        if self.status_label:
            self.status_label.text = self.t('status_solve_hint')
            self.status_label.color = p['muted']
        if self.next_btn:
            self.next_btn.text = self.t('skip')
        Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 1) if self.scroll else None, 0)

    def _show_error(self, err):
        if not self.content:
            return
        self.content.clear_widgets()
        self._render_prose_label(self.content, err, color=self.pal['ink_red'], font_size_sp=14)
        if self.status_label:
            self.status_label.text = self.t('status_net_err')
            self.status_label.color = self.pal['ink_red']

    def _record_correct(self):
        if self.task_counted:
            return
        self.task_counted = True
        st = self.stats()
        today = datetime.date.today().isoformat()
        if st.get('daily_date') != today:
            st['daily_date'] = today
            st['daily_solved'] = 0
        st['daily_solved'] = int(st.get('daily_solved', 0)) + 1
        st['total_solved'] = int(st.get('total_solved', 0)) + 1
        st['total_correct'] = int(st.get('total_correct', 0)) + 1
        topic_key = (self.last_topic or 'topic')[:32]
        mt = st.setdefault('mastered_topics', {})
        mt[topic_key] = int(mt.get(topic_key, 0)) + 1
        self.store.save()
        self._update_goal_widgets()

    def on_check(self, instance):
        p = self.pal
        if not self.status_label:
            return
        if not self.current_answer:
            self.status_label.text = self.t('status_no_task')
            self.status_label.color = p['ink_red']
            return
        user_ans = self.user_input.input.text.strip() if self.user_input else ''
        if not user_ans:
            self.status_label.text = self.t('status_enter_answer')
            self.status_label.color = p['ink_red']
            return
        if is_answer_correct(user_ans, self.current_answer):
            self.status_label.text = self.t('status_correct')
            self.status_label.color = p['ink_green']
            if self.next_btn:
                self.next_btn.text = self.t('next')
            self._record_correct()
        else:
            self.status_label.text = self.t('status_wrong')
            self.status_label.color = p['ink_red']
            if not self.revealed and self.next_btn:
                self.next_btn.text = self.t('skip')

    def on_show_answer(self, instance):
        p = self.pal
        if not self.status_label:
            return
        if not self.current_answer:
            self.status_label.text = self.t('status_no_task')
            self.status_label.color = p['ink_red']
            return
        self.revealed = True
        if self.content:
            self.content.clear_widgets()
            self._add_section_header(self.content, self.t('condition'), p['ink_title'])
            self._render_section(self.content, self.current_condition, color=p['ink'], font_size_sp=15.5)
            self._add_divider(self.content)
            self._add_revealed_blocks()
        self.status_label.text = self.t('status_answer_open')
        self.status_label.color = p['ink_blue']
        if self.next_btn:
            self.next_btn.text = self.t('next')
        Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 1) if self.scroll else None, 0)

    def on_next_task(self, instance):
        topic = self.last_topic or self.t('default_topic')
        self._start_generation(topic)

    def _build_test_questions(self, dkey, t_idx):
        dinfo = TOPIC_CATALOG.get(dkey, TOPIC_CATALOG['algebra'])
        topic = dinfo['topics'][t_idx % len(dinfo['topics'])]
        qs = []
        for task in topic.get('tasks', []):
            qs.append({
                'condition': task['q'],
                'answer': task['a'],
                'solution': task.get('s', '')
            })
        return qs

    def _build_tests_view(self):
        p = self.pal
        root = BoxLayout(orientation='vertical')
        body = BoxLayout(orientation='vertical', padding=[dp(10), dp(12), dp(10), dp(8)], spacing=dp(8))

        title = Label(text=self.t('tests_title'), font_name=UI_FONT, font_size='19sp', bold=True,
                      color=p['text'], size_hint_y=None, height=dp(30), halign='left', valign='middle')
        title.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        body.add_widget(title)

        desc = self._make_auto_label(self.t('tests_desc'), p['muted'], font_name=UI_FONT, font_size='12.5sp')
        body.add_widget(desc)

        dir_hdr = Label(text=self.t('directions'), font_name=UI_FONT, font_size='12.5sp',
                        color=p['accent'], halign='left', valign='middle',
                        size_hint_y=None, height=dp(20))
        dir_hdr.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        body.add_widget(dir_hdr)

        dir_scroll = ScrollView(do_scroll_y=False, size_hint_y=None, height=dp(42), bar_width=0)
        dir_row = BoxLayout(orientation='horizontal', spacing=dp(6), size_hint_x=None)
        dir_row.bind(minimum_width=dir_row.setter('width'))
        self.test_dir_btns = {}
        for dkey, dinfo in TOPIC_CATALOG.items():
            lbl_text = dinfo[self.lang]
            b = self.make_btn(lbl_text, height=dp(40), font_size='12sp')
            b.shorten = True
            b.shorten_from = 'right'
            b.size_hint_x = None
            b.width = max(dp(120), len(lbl_text) * dp(8.5))
            b.bind(on_press=lambda inst, dk=dkey: self._select_test_dir(dk))
            dir_row.add_widget(b)
            self.test_dir_btns[dkey] = b
        dir_scroll.add_widget(dir_row)
        body.add_widget(dir_scroll)

        self.test_topic_scroll = ScrollView(do_scroll_y=False, size_hint_y=None, height=dp(40), bar_width=0)
        self.test_topic_row = BoxLayout(orientation='horizontal', spacing=dp(6), size_hint_x=None)
        self.test_topic_row.bind(minimum_width=self.test_topic_row.setter('width'))
        self.test_topic_scroll.add_widget(self.test_topic_row)
        body.add_widget(self.test_topic_scroll)

        btn_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(44), spacing=dp(8))
        start_btn = self.make_btn(self.t('start_test'), accent=True, height=dp(44), font_size='13.5sp')
        start_btn.bind(on_press=lambda x: self._start_test(self.test_dir, self.test_topic_idx))
        btn_row.add_widget(start_btn)
        ai_btn = self.make_btn(self.t('new_test_pack'), accent=False, height=dp(44), font_size='12.5sp')
        ai_btn.bind(on_press=lambda x: self._ai_generate_current_test_topic())
        btn_row.add_widget(ai_btn)
        body.add_widget(btn_row)

        self.test_sheet_scroll = ScrollView(size_hint=(1, 1), bar_width=dp(3))
        self.test_content = BoxLayout(orientation='vertical', size_hint=(1, None),
                                      padding=[dp(20), dp(16), dp(16), dp(20)], spacing=dp(10))
        self.test_content.bind(minimum_height=self.test_content.setter('height'))
        self.test_sheet_scroll.add_widget(self.test_content)
        body.add_widget(self._wrap_sheet(self.test_sheet_scroll))

        self._refresh_test_dir_buttons()
        self._rebuild_test_topic_buttons()
        self._render_test_content()

        root.add_widget(body)
        root.add_widget(self._build_bottom_nav('tests'))
        return root

    def _refresh_test_dir_buttons(self):
        if not hasattr(self, 'test_dir_btns'):
            return
        for k, btn in self.test_dir_btns.items():
            btn.set_active(k == self.test_dir, active_bg=self.pal['accent'],
                           active_border=self.pal['accent_light'])

    def _select_test_dir(self, dkey):
        self.test_dir = dkey
        self.test_topic_idx = 0
        self.test_questions = []
        self.test_index = 0
        self.test_score = 0
        self.test_finished = False
        self.test_answered = False
        self._refresh_test_dir_buttons()
        self._rebuild_test_topic_buttons()
        self._render_test_content()

    def _select_test_topic(self, dkey, idx):
        self.test_dir = dkey
        self.test_topic_idx = idx
        self.test_questions = []
        self.test_index = 0
        self.test_score = 0
        self.test_finished = False
        self.test_answered = False
        self._rebuild_test_topic_buttons()
        self._render_test_content()

    def _rebuild_test_topic_buttons(self):
        if not hasattr(self, 'test_topic_row'):
            return
        self.test_topic_row.clear_widgets()
        dinfo = TOPIC_CATALOG.get(self.test_dir, TOPIC_CATALOG['algebra'])
        for i, topic in enumerate(dinfo['topics']):
            name = topic[self.lang]
            b = self.make_btn(name, height=dp(38), font_size='12sp')
            b.shorten = True
            b.shorten_from = 'right'
            b.size_hint_x = None
            b.width = max(dp(120), len(name) * dp(8.5))
            if i == self.test_topic_idx:
                b.set_active(True, active_bg=self.pal['accent'], active_border=self.pal['accent_light'])
            b.bind(on_press=lambda inst, dk=self.test_dir, ti=i: self._select_test_topic(dk, ti))
            self.test_topic_row.add_widget(b)

    def _start_test(self, dkey, t_idx):
        qs = self._build_test_questions(dkey, t_idx)
        dinfo = TOPIC_CATALOG.get(dkey, TOPIC_CATALOG['algebra'])
        self.last_topic = dinfo['topics'][t_idx % len(dinfo['topics'])][self.lang]
        self.test_questions = qs
        self.test_index = 0
        self.test_score = 0
        self.test_answered = False
        self.test_finished = False
        self._render_test_content()

    def _ai_generate_current_test_topic(self):
        dinfo = TOPIC_CATALOG.get(self.test_dir, TOPIC_CATALOG['algebra'])
        topic_name = dinfo['topics'][self.test_topic_idx % len(dinfo['topics'])][self.lang]
        self.last_topic = topic_name
        self.active_screen = 'solve'
        self.rebuild_root()
        self._start_generation(topic_name)

    def _render_test_content(self):
        if not hasattr(self, 'test_content') or self.test_content is None:
            return
        p = self.pal
        self.test_content.clear_widgets()

        if not self.test_questions:
            lbl = self._make_auto_label(self.t('tests_desc'), p['ink'],
                                        font_name=PAPER_FONT, font_size='14.5sp')
            self.test_content.add_widget(lbl)
            return

        if self.test_finished:
            hdr = Label(
                text=f"{self.t('test_finish')} {self.t('test_score')}: {self.test_score}/{len(self.test_questions)}",
                font_name=UI_FONT, font_size='16sp', color=p['ink_green'],
                halign='left', valign='middle', size_hint_y=None, height=dp(32))
            hdr.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
            self.test_content.add_widget(hdr)
            btn = self.make_btn(self.t('test_restart'), accent=True, height=dp(42), font_size='14sp')
            btn.bind(on_press=lambda x: self._start_test(self.test_dir, self.test_topic_idx))
            self.test_content.add_widget(btn)
            return

        q = self.test_questions[self.test_index]
        q_lbl = self._make_auto_label(
            f"{self.t('test_q')} {self.test_index + 1}/{len(self.test_questions)}\n\n"
            + latex_inline_to_unicode(q.get('condition', '')),
            p['ink'], font_name=PAPER_FONT, font_size='15.5sp')
        self.test_content.add_widget(q_lbl)

        inp = self.make_input(self.t('answer_hint'), height=dp(46))
        self.test_content.add_widget(inp)

        if not self.test_answered:
            nb = self.make_btn(self.t('check'), accent=True, height=dp(42), font_size='14sp')
            nb.bind(on_press=lambda inst, i=inp, qq=q: self._on_test_answer(i.input.text, qq))
            self.test_content.add_widget(nb)
        else:
            is_last = (self.test_index + 1 >= len(self.test_questions))
            nxt_text = self.t('test_finish') if is_last else self.t('next')
            nb = self.make_btn(nxt_text, accent=True, height=dp(42), font_size='14sp')
            nb.bind(on_press=lambda x: self._next_test_question())
            self.test_content.add_widget(nb)

    def _on_test_answer(self, text, q):
        if self.test_answered:
            return
        correct = str(q.get('answer', '')).strip()
        is_ok = is_answer_correct(text, correct)
        if is_ok:
            self.test_score += 1
            self._record_correct()
        self.test_answered = True
        self._render_test_content()

    def _next_test_question(self):
        if not self.test_questions:
            return
        if self.test_index + 1 >= len(self.test_questions):
            self.test_finished = True
            self.test_answered = False
            self._render_test_content()
            return
        self.test_index += 1
        self.test_answered = False
        self._render_test_content()

    def _build_stats_view(self):
        p = self.pal
        root = BoxLayout(orientation='vertical')
        body = BoxLayout(orientation='vertical', padding=[dp(10), dp(12), dp(10), dp(8)], spacing=dp(8))

        title = Label(text=self.t('stats_title'), font_name=UI_FONT, font_size='19sp', bold=True,
                      color=p['text'], size_hint_y=None, height=dp(30), halign='left', valign='middle')
        title.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        body.add_widget(title)

        scroll = ScrollView(size_hint=(1, 1), bar_width=dp(3))
        content = BoxLayout(orientation='vertical', size_hint=(1, None),
                            padding=[dp(18), dp(16), dp(16), dp(20)], spacing=dp(12))
        content.bind(minimum_height=content.setter('height'))
        scroll.add_widget(content)
        body.add_widget(self._wrap_sheet(scroll))

        st = self.stats()
        d = self.store.data
        total = int(st.get('total_solved', 0))
        correct = int(st.get('total_correct', 0))
        acc = int(round(100.0 * correct / total)) if total > 0 else 0
        goal = max(1, int(d.get('daily_goal', 5)))
        today = int(st.get('daily_solved', 0))

        goal_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(54), spacing=dp(12))
        fl = FlameIcon(color=p['flame'], dim_color=p['flame_dim'],
                       cutout_color=p['sheet_bg'], size_hint_x=None, width=dp(40))
        fl.set_progress(min(1.0, today / float(goal)))
        goal_row.add_widget(fl)
        goal_lbl = Label(
            text=f"{self.t('daily_goal')}: {today}/{goal}\n{self.t('today_progress')}",
            font_name=UI_FONT, font_size='14.5sp', color=p['ink'], halign='left', valign='middle')
        goal_lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        goal_row.add_widget(goal_lbl)
        content.add_widget(goal_row)

        info = self._make_auto_label(
            f"{self.t('solved_total')}: {total}\n"
            f"{self.t('correct_total')}: {correct}\n"
            f"{self.t('accuracy')}: {acc}%",
            p['ink'], font_name=PAPER_FONT, font_size='16sp')
        content.add_widget(info)

        mt = st.get('mastered_topics', {})
        if mt:
            lines = [f"{self.t('mastered_topics')}:"]
            for k, v in sorted(mt.items(), key=lambda x: -x[1]):
                lines.append(f"• {k}: {v}")
            mt_text = "\n".join(lines)
        else:
            mt_text = self.t('no_mastered')

        mt_lbl = self._make_auto_label(mt_text, p['ink_title'], font_name=UI_FONT, font_size='14sp')
        content.add_widget(mt_lbl)

        root.add_widget(body)
        root.add_widget(self._build_bottom_nav('stats'))
        return root

    def _build_settings_view(self):
        p = self.pal
        root = BoxLayout(orientation='vertical')
        body = BoxLayout(orientation='vertical', padding=[dp(12), dp(14), dp(12), dp(8)], spacing=dp(10))

        title = Label(text=self.t('settings_title'), font_name=UI_FONT, font_size='20sp', bold=True,
                      color=p['text'], size_hint_y=None, height=dp(32), halign='left', valign='middle')
        title.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        body.add_widget(title)

        scroll = ScrollView(size_hint=(1, 1), bar_width=dp(3))
        content = BoxLayout(orientation='vertical', size_hint=(1, None),
                            padding=[dp(4), dp(4)], spacing=dp(14))
        content.bind(minimum_height=content.setter('height'))
        scroll.add_widget(content)

        content.add_widget(self._settings_section_title(self.t('theme_title')))
        theme_card = RoundedCard(p, radius=dp(18), bg_key='card', border_key='card_border')
        theme_card.orientation = 'horizontal'
        theme_card.padding = [dp(8), dp(10)]
        theme_card.spacing = dp(4)
        theme_card.size_hint_y = None
        theme_card.height = dp(98)

        theme_order = ['light', 'dark', 'neon', 'berry', 'forest']
        swatch_colors = {
            'light': ((0.38, 0.36, 0.95, 1), (1, 1, 1, 1)),
            'dark': ((0.62, 0.32, 0.95, 1), (0.18, 0.19, 0.26, 1)),
            'neon': ((0.95, 0.25, 0.65, 1), (0.14, 0.10, 0.28, 1)),
            'berry': ((0.86, 0.20, 0.42, 1), (1, 1, 1, 1)),
            'forest': ((0.30, 0.85, 0.62, 1), (0.10, 0.18, 0.13, 1)),
        }
        for tkey in theme_order:
            tinfo = THEMES[tkey]
            is_active = (tkey == self.theme)
            col = BoxLayout(orientation='vertical', size_hint=(1, 1), spacing=dp(4))
            fill, ring = swatch_colors[tkey]
            sw = ColorSwatch(fill=fill, ring=ring, check=is_active,
                             outer=(p['accent_light'] if is_active else p['card_border']),
                             size_hint=(None, None), size=(dp(44), dp(44)))
            sw.bind(on_touch_down=lambda inst, touch, k=tkey: self._swatch_touch(inst, touch, k))
            sw_anchor = AnchorLayout(anchor_x='center', anchor_y='center', size_hint_y=None, height=dp(48))
            sw_anchor.add_widget(sw)
            col.add_widget(sw_anchor)

            lbl = Label(text=tinfo['name_ru' if self.lang == 'ru' else 'name_en'],
                        font_name=UI_FONT, font_size='11sp',
                        color=(p['accent'] if is_active else p['muted']),
                        size_hint_y=None, height=dp(18), halign='center', valign='middle')
            lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
            col.add_widget(lbl)
            theme_card.add_widget(col)
        content.add_widget(theme_card)

        content.add_widget(self._settings_section_title(self.t('lang_title')))
        lang_card = RoundedCard(p, radius=dp(18), bg_key='card', border_key='card_border')
        lang_card.orientation = 'vertical'
        lang_card.padding = [dp(14), dp(12)]
        lang_card.spacing = dp(8)
        lang_card.size_hint_y = None
        lang_card.height = dp(98)

        l_lbl = Label(text=self.t('lang_label'), font_name=UI_FONT, font_size='13.5sp',
                      color=p['text'], halign='left', valign='middle',
                      size_hint_y=None, height=dp(22))
        l_lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        lang_card.add_widget(l_lbl)

        lrow = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(42), spacing=dp(8))
        b_ru = self.make_btn('Русский', accent=(self.lang == 'ru'), height=dp(42), font_size='13.5sp')
        b_ru.bind(on_press=lambda x: self._set_lang('ru'))
        lrow.add_widget(b_ru)
        b_en = self.make_btn('English', accent=(self.lang == 'en'), height=dp(42), font_size='13.5sp')
        b_en.bind(on_press=lambda x: self._set_lang('en'))
        lrow.add_widget(b_en)
        lang_card.add_widget(lrow)
        content.add_widget(lang_card)

        content.add_widget(self._settings_section_title(self.t('goal_title')))
        goal_card = RoundedCard(p, radius=dp(18), bg_key='card', border_key='card_border')
        goal_card.orientation = 'vertical'
        goal_card.padding = [dp(14), dp(12)]
        goal_card.spacing = dp(8)
        goal_card.size_hint_y = None
        goal_card.height = dp(118)

        st = self.stats()
        cur_goal = int(self.store.data.get('daily_goal', 5))
        cur_today = int(st.get('daily_solved', 0))

        g_hdr = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(36), spacing=dp(8))
        fl = FlameIcon(color=p['flame'], dim_color=p['flame_dim'],
                       cutout_color=p['card'], size_hint_x=None, width=dp(26))
        fl.set_progress(min(1.0, cur_today / float(max(1, cur_goal))))
        g_hdr.add_widget(fl)
        gtxt = Label(text=f"{self.t('daily_goal')}: {cur_today}/{cur_goal}",
                     font_name=UI_FONT, font_size='13.5sp', color=p['text'],
                     halign='left', valign='middle')
        gtxt.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        g_hdr.add_widget(gtxt)
        goal_card.add_widget(g_hdr)

        grow = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(42), spacing=dp(8))
        for g_val, g_key in [(3, 'goal_3'), (5, 'goal_5'), (10, 'goal_10')]:
            b = self.make_btn(self.t(g_key), accent=(cur_goal == g_val),
                              height=dp(42), font_size='13sp')
            b.bind(on_press=lambda inst, v=g_val: self._set_daily_goal(v))
            grow.add_widget(b)
        goal_card.add_widget(grow)
        content.add_widget(goal_card)

        content.add_widget(self._settings_section_title(self.t('account_title')))
        acc_card = RoundedCard(p, radius=dp(18), bg_key='card', border_key='card_border')
        acc_card.orientation = 'vertical'
        acc_card.padding = [dp(14), dp(12)]
        acc_card.spacing = dp(8)
        acc_card.size_hint_y = None
        acc_card.height = dp(162)

        user = self.store.data.get('current_user')
        accs = self.store.data.get('accounts', {})
        if user:
            reg = accs.get(user, {}).get('reg_date', '—')
            txt = self._make_auto_label(
                f"{self.t('logged_as')}: {user}\n{self.t('reg_date')}: {reg}",
                p['text'], font_name=UI_FONT, font_size='14sp')
            acc_card.add_widget(txt)
            row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(42), spacing=dp(8))
            sw = self.make_btn(self.t('switch_account'), height=dp(42), font_size='12.5sp')
            sw.bind(on_press=lambda x: self._do_logout())
            row.add_widget(sw)
            lo = self.make_btn(self.t('logout'), accent=True, height=dp(42), font_size='12.5sp')
            lo.bind(on_press=lambda x: self._do_logout())
            row.add_widget(lo)
            acc_card.add_widget(row)
        else:
            txt = self._make_auto_label(self.t('auth_sub'), p['text'],
                                        font_name=UI_FONT, font_size='13.5sp')
            acc_card.add_widget(txt)
            go_btn = self.make_btn(self.t('login_btn'), accent=True, height=dp(42), font_size='13.5sp')
            go_btn.bind(on_press=lambda x: self.go_screen('auth'))
            acc_card.add_widget(go_btn)
        content.add_widget(acc_card)

        body.add_widget(scroll)
        root.add_widget(body)
        root.add_widget(self._build_bottom_nav('settings'))
        return root

    def _settings_section_title(self, text):
        p = self.pal
        row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(24), spacing=dp(8))
        icon = SmallIcon(kind='spark', color=p['accent'], size_hint_x=None, width=dp(20))
        row.add_widget(icon)
        lbl = Label(text=text, font_name=UI_FONT, font_size='13sp',
                    color=p['accent'], halign='left', valign='middle', bold=True)
        lbl.bind(width=lambda inst, val: setattr(inst, 'text_size', (val, None)))
        row.add_widget(lbl)
        return row

    def _swatch_touch(self, swatch, touch, tkey):
        if swatch.collide_point(*touch.pos):
            self._set_theme(tkey)
            return True
        return False

    def _set_theme(self, theme):
        self.store.data['theme'] = theme
        self.store.save()
        self.theme = theme
        self.pal = THEMES[theme]
        self._root_bg_color()
        self.rebuild_root()

    def _root_bg_color(self):
        self.root.canvas.before.clear()
        with self.root.canvas.before:
            Color(*self.pal['bg'])
            self._root_bg = Rectangle(pos=self.root.pos, size=self.root.size)

    def _set_daily_goal(self, val):
        self.store.data['daily_goal'] = int(val)
        self.store.save()
        self.rebuild_root()

    def _set_lang(self, lang):
        old_default = TRANSLATIONS.get(self.lang, {}).get('default_topic', '')
        if self.last_topic.strip() == old_default:
            self.last_topic = TRANSLATIONS.get(lang, {}).get('default_topic', '')
        self.store.data['lang'] = lang
        self.store.save()
        self.lang = lang
        self.rebuild_root()

    def _do_logout(self):
        self.store.logout()
        self.active_screen = 'auth'
        self.auth_mode = 'login'
        self.rebuild_root()


MyApp().run()