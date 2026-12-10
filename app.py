
import streamlit as st
import pandas as pd
import numpy as np


# =========================================================
# 1. НАЛАШТУВАННЯ СТОРІНКИ
# =========================================================

st.set_page_config(
    page_title="Інтелектуальна система спортивного клубу",
    page_icon="🏋️",
    layout="wide"
)


# =========================================================
# 2. ЄДИНИЙ СТИЛЬ ІНТЕРФЕЙСУ
# =========================================================


st.markdown("""
<style>

/* ОСНОВНИЙ ФОН */

.stApp {
    background-color: #F3F7FC !important;
    color: #20364D !important;
}

[data-testid="stAppViewContainer"] {
    background-color: #F3F7FC !important;
}

/* БІЧНЕ МЕНЮ */

[data-testid="stSidebar"] {
    background-color: #E5EFFA !important;
}

[data-testid="stSidebar"] * {
    color: #20364D !important;
}

/* ЗАГОЛОВКИ ТА ТЕКСТ */

h1, h2, h3, h4 {
    color: #173F68 !important;
}

p, label {
    color: #263E56;
}

/* КАРТКИ ПОКАЗНИКІВ */

[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D9E6F2 !important;
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stMetricLabel"] {
    color: #526B84 !important;
}

[data-testid="stMetricValue"] {
    color: #174A78 !important;
}

/* ТАБЛИЦІ */

[data-testid="stDataFrame"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D9E6F2 !important;
    border-radius: 10px !important;
    overflow: hidden;
}

[data-testid="stDataFrame"] iframe {
    background-color: #FFFFFF !important;
}

[data-testid="stTable"] {
    background-color: #FFFFFF !important;
    color: #20364D !important;
}

[data-testid="stDataFrame"] [data-testid="glideDataEditor"] {
    background-color: #FFFFFF !important;
}

/* ГРАФІКИ */

[data-testid="stArrowVegaLiteChart"],
[data-testid="stVegaLiteChart"],
[data-testid="stPyplot"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D9E6F2 !important;
    border-radius: 10px !important;
    padding: 10px;
}

[data-testid="stVegaLiteChart"] canvas {
    background-color: #FFFFFF !important;
}

/* ВКЛАДКИ */

.stTabs [data-baseweb="tab"] {
    color: #174A78 !important;
}

/* РОЗДІЛЮВАЧІ */

hr {
    border-color: #D9E6F2 !important;
}

/* ЄДИНИЙ СТИЛЬ УПРАВЛІНСЬКИХ СИГНАЛІВ */

.management-signal {
    background-color: #174A78 !important;
    color: #FFFFFF !important;
    padding: 15px 19px;
    border-radius: 10px;
    border-left: 5px solid #6CA6D9;
    margin: 12px 0 16px 0;
    line-height: 1.6;
}

.management-signal strong {
    color: #FFFFFF !important;
    font-size: 16px;
}

.management-signal span {
    color: #FFFFFF !important;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)



# =========================================================
# 3. ФУНКЦІЯ ЄДИНОГО ОФОРМЛЕННЯ ПОВІДОМЛЕНЬ
# =========================================================

def show_signal(message, title="Управлінський сигнал"):
    st.markdown(
        f"""
        <div class="management-signal">
            <strong>{title}</strong><br>
            <span>{message}</span>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_section_title(title, description=None):
    st.subheader(title)
    if description:
        st.caption(description)


# =========================================================
# 4. ФОРМУВАННЯ ДЕМОНСТРАЦІЙНИХ ДАНИХ
# =========================================================

rng = np.random.default_rng(42)

number_of_clients = 120

clients = pd.DataFrame({
    "ID клієнта": range(1, number_of_clients + 1),
    "Кількість відвідувань": rng.integers(
        1, 25, number_of_clients
    ),
    "Днів від останнього візиту": rng.integers(
        0, 46, number_of_clients
    ),
    "Тип абонемента": rng.choice(
        ["Денний", "Вечірній", "Повний"],
        number_of_clients,
        p=[0.35, 0.40, 0.25]
    )
})


# Розрахунок індикатора активності

def activity_level(visits):
    if visits >= 15:
        return "Висока"
    elif visits >= 7:
        return "Середня"
    return "Низька"


clients["Рівень активності"] = clients[
    "Кількість відвідувань"
].apply(activity_level)


# Розрахунок індикатора ризику зниження активності

recency_score = (
    clients["Днів від останнього візиту"] / 45
).clip(0, 1)

frequency_score = (
    1 - clients["Кількість відвідувань"] / 20
).clip(0, 1)

clients["Індикатор ризику"] = (
    0.60 * recency_score +
    0.40 * frequency_score
).clip(0, 1)


def risk_level(score):
    if score >= 0.65:
        return "Високий"
    elif score >= 0.35:
        return "Середній"
    return "Низький"


clients["Рівень ризику"] = clients[
    "Індикатор ризику"
].apply(risk_level)


high_risk = int(
    (clients["Рівень ризику"] == "Високий").sum()
)

medium_risk = int(
    (clients["Рівень ризику"] == "Середній").sum()
)

low_risk = int(
    (clients["Рівень ризику"] == "Низький").sum()
)


# Дані завантаженості за періодами

occupancy = pd.DataFrame({
    "Період": ["Ранок", "День", "Вечір"],
    "Кількість відвідувачів": [34, 49, 87],
    "Місткість": [100, 100, 100]
})

occupancy["Завантаженість, %"] = (
    occupancy["Кількість відвідувачів"] /
    occupancy["Місткість"] * 100
)


# Історичні дані для аналізу та прогнозування

dates = pd.date_range(
    end=pd.Timestamp.today().normalize(),
    periods=28,
    freq="D"
)

historical_values = (
    np.linspace(55, 70, 28) +
    rng.normal(0, 7, 28)
).clip(25, 95)

history = pd.DataFrame({
    "Дата": dates,
    "Фактична завантаженість, %": historical_values
})


# =========================================================
# 5. БІЧНЕ МЕНЮ
# =========================================================

st.sidebar.title("Система управління клубом")

page = st.sidebar.radio(
    "Оберіть функціональний модуль:",
    [
        "Головна панель",
        "Аналіз клієнтів",
        "Завантаженість клубу",
        "Тарифні сценарії",
        "Моніторинг ресурсів",
        "Експериментальна перевірка"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Інтелектуальна система підтримки прийняття рішень"
)

st.sidebar.caption(
    "Демонстраційна версія на основі модельованих даних"
)


# =========================================================
# 6. ГОЛОВНА ПАНЕЛЬ
# =========================================================

if page == "Головна панель":

    st.title("Інтелектуальна система управління спортивним клубом")

    st.write(
        "Інформаційна панель для аналізу діяльності спортивного клубу "
        "та підтримки прийняття управлінських рішень."
    )

    st.divider()

    show_section_title("Ключові показники діяльності")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Кількість клієнтів",
        f"{len(clients)}"
    )

    col2.metric(
        "Високий ризик зниження активності",
        f"{high_risk}"
    )

    col3.metric(
        "Середня завантаженість",
        f"{occupancy['Завантаженість, %'].mean():.1f}%"
    )

    col4.metric(
        "Найбільша завантаженість",
        f"{occupancy['Завантаженість, %'].max():.0f}%"
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        show_section_title("Завантаженість за періодами")

        chart_occupancy = occupancy.set_index("Період")[
            ["Завантаженість, %"]
        ]

        st.bar_chart(chart_occupancy)

    with col2:
        show_section_title("Структура клієнтів за активністю")

        activity_data = clients[
            "Рівень активності"
        ].value_counts()

        st.bar_chart(activity_data)

    st.divider()

    show_section_title("Управлінські сигнали")

    evening_load = float(
        occupancy.loc[
            occupancy["Період"] == "Вечір",
            "Завантаженість, %"
        ].iloc[0]
    )

    if evening_load >= 80:
        show_signal(
            "Вечірній період характеризується високою "
            "завантаженістю. Доцільно розглянути можливість "
            "перерозподілу відвідувань."
        )

    if high_risk > 0:
        show_signal(
            f"Виявлено {high_risk} клієнтів із високим "
            "розрахунковим індикатором ризику зниження активності."
        )

    show_signal(
        "Для комплексного оцінювання діяльності клубу "
        "рекомендується використовувати аналітичні модулі "
        "системи спільно."
    )


# =========================================================
# 7. АНАЛІЗ КЛІЄНТІВ
# =========================================================

elif page == "Аналіз клієнтів":

    st.title("Аналіз активності клієнтів")

    st.write(
        "Модуль призначений для оцінювання відвідуваності "
        "та визначення клієнтів із підвищеним ризиком "
        "зниження активності."
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric("Високий ризик", high_risk)
    col2.metric("Середній ризик", medium_risk)
    col3.metric("Низький ризик", low_risk)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        show_section_title("Розподіл клієнтів за активністю")

        activity_counts = clients[
            "Рівень активності"
        ].value_counts()

        st.bar_chart(activity_counts)

    with col2:
        show_section_title("Розподіл клієнтів за рівнем ризику")

        risk_counts = clients[
            "Рівень ризику"
        ].value_counts()

        st.bar_chart(risk_counts)

    st.divider()

    show_section_title("Фільтрація клієнтів")

    selected_risk = st.selectbox(
        "Оберіть рівень ризику:",
        ["Усі", "Високий", "Середній", "Низький"]
    )

    filtered_clients = clients.copy()

    if selected_risk != "Усі":
        filtered_clients = filtered_clients[
            filtered_clients["Рівень ризику"] == selected_risk
        ]

    st.dataframe(
        filtered_clients[
            [
                "ID клієнта",
                "Кількість відвідувань",
                "Днів від останнього візиту",
                "Тип абонемента",
                "Рівень активності",
                "Індикатор ризику",
                "Рівень ризику"
            ]
        ].round(2),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    show_section_title("Управлінські сигнали")

    if high_risk > 0:
        show_signal(
            f"Виявлено {high_risk} клієнтів із високим "
            "розрахунковим індикатором ризику зниження активності. "
            "Доцільно розглянути персональну комунікацію "
            "з такими клієнтами."
        )

    if medium_risk > 0:
        show_signal(
            f"{medium_risk} клієнтів мають середній рівень ризику. "
            "Доцільно продовжити спостереження за змінами "
            "їхньої відвідуваності."
        )


# =========================================================
# 8. АНАЛІЗ ЗАВАНТАЖЕНОСТІ ТА ПРОГНОЗУВАННЯ
# =========================================================

elif page == "Завантаженість клубу":

    st.title("Аналіз завантаженості спортивного клубу")

    st.write(
        "Модуль забезпечує оцінювання завантаженості "
        "за часовими періодами та аналіз динаміки "
        "відвідуваності."
    )

    st.divider()

    show_section_title("Завантаженість за часовими періодами")

    st.bar_chart(
        occupancy.set_index("Період")[
            ["Завантаженість, %"]
        ]
    )

    st.dataframe(
        occupancy.round(1),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    show_section_title("Динаміка завантаженості за останні 28 днів")

    st.line_chart(
        history.set_index("Дата")[
            ["Фактична завантаженість, %"]
        ]
    )

    # Прогноз на наступні 7 днів
    forecast_values = []

    current_values = list(
        history["Фактична завантаженість, %"].values
    )

    for i in range(7):
        next_value = float(
            np.mean(current_values[-7:])
        )

        next_value = float(
            np.clip(next_value, 0, 100)
        )

        forecast_values.append(next_value)
        current_values.append(next_value)

    forecast_dates = pd.date_range(
        start=history["Дата"].iloc[-1] + pd.Timedelta(days=1),
        periods=7,
        freq="D"
    )

    forecast = pd.DataFrame({
        "Дата": forecast_dates,
        "Прогнозована завантаженість, %": forecast_values
    })

    st.divider()

    show_section_title("Прогноз завантаженості на наступні 7 днів")

    st.line_chart(
        forecast.set_index("Дата")[
            ["Прогнозована завантаженість, %"]
        ]
    )

    st.dataframe(
        forecast.round(1),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    show_section_title("Управлінські сигнали")

    evening_load = float(
        occupancy.loc[
            occupancy["Період"] == "Вечір",
            "Завантаженість, %"
        ].iloc[0]
    )

    if evening_load >= 80:
        show_signal(
            "Вечірній період має високу завантаженість. "
            "Доцільно оцінити можливість перерозподілу "
            "відвідувань на менш завантажені години."
        )

    if max(forecast_values) >= 80:
        show_signal(
            "Прогноз вказує на можливе зростання завантаженості. "
            "Доцільно заздалегідь оцінити потребу "
            "в персоналі та ресурсах."
        )


# =========================================================
# 9. МОДУЛЬ ТАРИФНИХ СЦЕНАРІЇВ
# =========================================================

elif page == "Тарифні сценарії":

    st.title("Моделювання тарифних сценаріїв")

    st.write(
        "Модуль дає змогу оцінити можливі зміни доходу "
        "та завантаженості клубу залежно від коригування "
        "вартості абонементів."
    )

    st.divider()

    show_section_title("Вхідні параметри моделі")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Денний період**")

        day_tariff = st.number_input(
            "Денний тариф, грн",
            min_value=1,
            max_value=10000,
            value=800,
            step=50
        )

        day_clients = st.number_input(
            "Кількість денних клієнтів",
            min_value=1,
            max_value=500,
            value=35
        )

        day_elasticity = st.slider(
            "Чутливість денного попиту",
            min_value=0.1,
            max_value=1.0,
            value=0.4,
            step=0.1
        )

    with col2:
        st.markdown("**Вечірній період**")

        evening_tariff = st.number_input(
            "Вечірній тариф, грн",
            min_value=1,
            max_value=10000,
            value=1200,
            step=50
        )

        evening_clients = st.number_input(
            "Кількість вечірніх клієнтів",
            min_value=1,
            max_value=500,
            value=65
        )

        evening_elasticity = st.slider(
            "Чутливість вечірнього попиту",
            min_value=0.1,
            max_value=1.0,
            value=0.3,
            step=0.1
        )

    capacity = st.number_input(
        "Місткість клубу для одного періоду, осіб",
        min_value=10,
        max_value=1000,
        value=100
    )

    st.divider()

    # Формування тарифних сценаріїв

    scenarios = [
        {
            "Назва сценарію": "Базовий сценарій",
            "Денний коефіцієнт": 1.0,
            "Вечірній коефіцієнт": 1.0
        },
        {
            "Назва сценарію": "Зниження денного тарифу",
            "Денний коефіцієнт": 0.9,
            "Вечірній коефіцієнт": 1.0
        },
        {
            "Назва сценарію": "Зниження вечірнього тарифу",
            "Денний коефіцієнт": 1.0,
            "Вечірній коефіцієнт": 0.9
        },
        {
            "Назва сценарію": "Підвищення вечірнього тарифу",
            "Денний коефіцієнт": 1.0,
            "Вечірній коефіцієнт": 1.1
        },
        {
            "Назва сценарію": "Комплексна зміна тарифів",
            "Денний коефіцієнт": 0.9,
            "Вечірній коефіцієнт": 1.1
        }
    ]

    scenario_results = []

    for scenario in scenarios:

        day_factor = scenario["Денний коефіцієнт"]
        evening_factor = scenario["Вечірній коефіцієнт"]

        # Моделювання зміни попиту

        predicted_day_clients = day_clients * (
            1 + day_elasticity * (1 - day_factor)
        )

        predicted_evening_clients = evening_clients * (
            1 + evening_elasticity * (1 - evening_factor)
        )

        served_day_clients = min(
            predicted_day_clients,
            capacity
        )

        served_evening_clients = min(
            predicted_evening_clients,
            capacity
        )

        # Розрахунок доходу

        day_revenue = (
            served_day_clients * day_tariff * day_factor
        )

        evening_revenue = (
            served_evening_clients *
            evening_tariff *
            evening_factor
        )

        total_revenue = day_revenue + evening_revenue

        # Розрахунок завантаженості

        day_load = served_day_clients / capacity
        evening_load = served_evening_clients / capacity

        balance = 1 - abs(day_load - evening_load)

        overload = (
            max(day_load - 0.9, 0) +
            max(evening_load - 0.9, 0)
        )

        overload_score = 1 - min(overload / 0.2, 1)

        scenario_results.append({
            "Сценарій": scenario["Назва сценарію"],
            "Денний тариф, грн": day_tariff * day_factor,
            "Вечірній тариф, грн": evening_tariff * evening_factor,
            "Денна завантаженість, %": day_load * 100,
            "Вечірня завантаженість, %": evening_load * 100,
            "Розрахунковий дохід, грн": total_revenue,
            "Баланс завантаженості": balance,
            "Оцінка перевантаження": overload_score
        })

    results = pd.DataFrame(scenario_results)

    # Інтегральна оцінка сценаріїв

    max_revenue = results[
        "Розрахунковий дохід, грн"
    ].max()

    if max_revenue > 0:
        results["Нормований дохід"] = (
            results["Розрахунковий дохід, грн"] /
            max_revenue
        )
    else:
        results["Нормований дохід"] = 0

    results["Інтегральна оцінка"] = (
        0.50 * results["Нормований дохід"] +
        0.30 * results["Баланс завантаженості"] +
        0.20 * results["Оцінка перевантаження"]
    )

    results["Інтегральна оцінка"] = (
        results["Інтегральна оцінка"].clip(0, 1)
    )

    st.divider()

    show_section_title("Порівняння тарифних сценаріїв")

    st.dataframe(
        results[
            [
                "Сценарій",
                "Денний тариф, грн",
                "Вечірній тариф, грн",
                "Денна завантаженість, %",
                "Вечірня завантаженість, %",
                "Розрахунковий дохід, грн",
                "Інтегральна оцінка"
            ]
        ].round(2),
        use_container_width=True,
        hide_index=True
    )

    st.bar_chart(
        results.set_index("Сценарій")[
            ["Розрахунковий дохід, грн"]
        ]
    )

    st.bar_chart(
        results.set_index("Сценарій")[
            ["Інтегральна оцінка"]
        ]
    )

    best_scenario = results.loc[
        results["Інтегральна оцінка"].idxmax()
    ]

    st.divider()

    show_section_title("Результат моделювання")

    show_signal(
        f"Найвищу інтегральну оцінку отримав сценарій "
        f"«{best_scenario['Сценарій']}». "
        f"Значення оцінки становить "
        f"{best_scenario['Інтегральна оцінка']:.3f}. "
        "Результат визначено з урахуванням доходу, "
        "балансу завантаженості та ризику перевантаження."
    )


# =========================================================
# 10. МОНІТОРИНГ РЕСУРСІВ
# =========================================================

elif page == "Моніторинг ресурсів":

    st.title("Моніторинг ресурсного забезпечення")

    st.write(
        "Модуль призначений для оцінювання доступності "
        "основних ресурсів спортивного клубу та достатності "
        "персоналу для забезпечення його роботи."
    )

    st.divider()

    show_section_title("Оцінювання доступності ресурсів")

    col1, col2 = st.columns(2)

    with col1:
        electricity = st.selectbox(
            "Забезпечення електроенергією",
            ["Достатнє", "Обмежене", "Критичне"]
        )

    with col2:
        water = st.selectbox(
            "Забезпечення водою",
            ["Достатнє", "Обмежене", "Критичне"]
        )

    st.divider()

    show_section_title("Оцінювання кадрового забезпечення")

    required_staff = st.number_input(
        "Необхідна кількість працівників",
        min_value=1,
        max_value=100,
        value=10
    )

    available_staff = st.slider(
        "Фактично доступна кількість працівників",
        min_value=0,
        max_value=100,
        value=9
    )

    resource_scores = {
        "Достатнє": 3,
        "Обмежене": 2,
        "Критичне": 1
    }

    electricity_score = resource_scores[electricity]
    water_score = resource_scores[water]

    resource_availability = (
        (electricity_score + water_score) / 6
    ) * 100

    staff_adequacy = min(
        available_staff / required_staff,
        1
    ) * 100

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Доступність ресурсів",
        f"{resource_availability:.1f}%"
    )

    col2.metric(
        "Кадрове забезпечення",
        f"{staff_adequacy:.1f}%"
    )

    col3.metric(
        "Доступний персонал",
        f"{available_staff} / {required_staff}"
    )

    st.divider()

    show_section_title("Управлінські сигнали")

    if electricity == "Критичне":
        show_signal(
            "Зафіксовано критичний рівень забезпечення "
            "електроенергією. Доцільно оцінити можливість "
            "коригування режиму роботи клубу."
        )
    elif electricity == "Обмежене":
        show_signal(
            "Забезпечення електроенергією обмежене. "
            "Рекомендується контролювати споживання "
            "та планувати роботу обладнання."
        )

    if water == "Критичне":
        show_signal(
            "Зафіксовано критичний рівень забезпечення водою. "
            "Необхідно врахувати це під час планування "
            "роботи клубу."
        )
    elif water == "Обмежене":
        show_signal(
            "Забезпечення водою обмежене. "
            "Доцільно посилити контроль використання ресурсу."
        )

    if staff_adequacy < 100:
        show_signal(
            "Кількість доступних працівників є меншою "
            "за розрахункову потребу. Доцільно переглянути "
            "графік роботи персоналу."
        )
    else:
        show_signal(
            "Кадрове забезпечення відповідає заданій потребі."
        )


# =========================================================
# 11. ЕКСПЕРИМЕНТАЛЬНА ПЕРЕВІРКА
# =========================================================

elif page == "Експериментальна перевірка":

    st.title("Експериментальна перевірка системи")

    st.write(
        "Модуль призначений для оцінювання точності "
        "прогнозування завантаженості та аналізу результатів "
        "розрахунку індикаторів ризику зниження активності."
    )

    st.divider()

    # Оцінювання прогнозу на останніх семи спостереженнях

    actual_values = history[
        "Фактична завантаженість, %"
    ].values[-7:]

    predicted_values = []

    for i in range(7):
        previous_values = history[
            "Фактична завантаженість, %"
        ].values[:21 + i]

        predicted_values.append(
            float(np.mean(previous_values[-7:]))
        )

    predicted_values = np.array(predicted_values)

    errors = actual_values - predicted_values

    mae = float(np.mean(np.abs(errors)))

    rmse = float(
        np.sqrt(np.mean(errors ** 2))
    )

    nonzero_actual = np.where(
        actual_values != 0,
        actual_values,
        np.nan
    )

    mape = float(
        np.nanmean(
            np.abs(errors / nonzero_actual)
        ) * 100
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "MAE",
        f"{mae:.2f}"
    )

    col2.metric(
        "RMSE",
        f"{rmse:.2f}"
    )

    col3.metric(
        "MAPE",
        f"{mape:.2f}%"
    )

    st.caption(
        "MAE — середня абсолютна похибка; "
        "RMSE — корінь із середньої квадратичної похибки; "
        "MAPE — середня абсолютна відсоткова похибка."
    )

    st.divider()

    show_section_title(
        "Порівняння фактичних і прогнозованих значень"
    )

    comparison = pd.DataFrame({
        "Фактична завантаженість, %": actual_values,
        "Прогнозована завантаженість, %": predicted_values
    })

    st.line_chart(comparison)

    st.dataframe(
        comparison.round(2),
        use_container_width=True
    )

    st.divider()

    show_section_title("Результати аналізу клієнтської активності")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Усього клієнтів",
        len(clients)
    )

    col2.metric(
        "Високий індикатор ризику",
        high_risk
    )

    col3.metric(
        "Частка високого ризику",
        f"{high_risk / len(clients) * 100:.1f}%"
    )

    st.divider()

    show_section_title("Управлінські сигнали")

    show_signal(
        f"За результатами оцінювання прогнозу отримано "
        f"MAE = {mae:.2f}, RMSE = {rmse:.2f} та "
        f"MAPE = {mape:.2f}%. Ці показники характеризують "
        "відхилення прогнозованих значень від фактичних "
        "у межах обраної тестової вибірки."
    )

    show_signal(
        f"У модельованому наборі даних виявлено {high_risk} "
        "клієнтів із високим розрахунковим індикатором "
        "ризику зниження активності."
    )

    show_signal(
        "Експеримент проводиться на демонстраційних "
        "модельованих даних. Отримані результати "
        "характеризують роботу програмної реалізації "
        "і не є підтвердженням точності на реальних "
        "даних конкретного спортивного клубу."
    )


# =========================================================
# 12. ПІДВАЛ СИСТЕМИ
# =========================================================

st.divider()

st.caption(
    "Інтелектуальна система підтримки прийняття рішень "
    "в управлінні спортивним клубом на основі аналізу даних"
)

st.caption(
    "Демонстраційна програмна реалізація. "
    "Дані для розрахунків є модельованими."
)
