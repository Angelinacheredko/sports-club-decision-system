
import streamlit as st
import pandas as pd
import numpy as np

# --------------------------------------------------
# НАЛАШТУВАННЯ СТОРІНКИ
# --------------------------------------------------

st.set_page_config(
    page_title="Інтелектуальна система спортивного клубу",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# СТИЛІ
# --------------------------------------------------


# --------------------------------------------------
# СТИЛІ ІНТЕРФЕЙСУ
# --------------------------------------------------

st.markdown("""
<style>

/* Основний фон */
.stApp {
    background-color: #EDF5FC;
    color: #243B53;
}

/* Основний текст */
html, body, [class*="css"] {
    color: #243B53;
}

/* Заголовки */
h1, h2, h3, h4 {
    color: #174A78 !important;
}

/* Звичайні текстові блоки */
p, label, span, li, .stMarkdown {
    color: #243B53;
}

/* Бічне меню */
[data-testid="stSidebar"] {
    background-color: #DCEBFA;
}

[data-testid="stSidebar"] * {
    color: #174A78 !important;
}

/* Картки показників */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #C7DDF1;
    border-radius: 12px;
    padding: 16px;
}

[data-testid="stMetricLabel"] {
    color: #476581 !important;
}

[data-testid="stMetricValue"] {
    color: #174A78 !important;
}

/* Поля введення */
.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"] {
    background-color: #FFFFFF !important;
    color: #243B53 !important;
    border-color: #A9C8E5 !important;
}

/* Повзунки */
.stSlider {
    color: #237FC1;
}

/* Таблиці */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
    border: 1px solid #C7DDF1;
    border-radius: 10px;
}

/* Повідомлення */
[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Розділювачі */
hr {
    border-color: #C7DDF1;
}

/* Кнопки */
.stButton button {
    background-color: #237FC1;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
}

.stButton button:hover {
    background-color: #174A78;
    color: #FFFFFF !important;
}

/* Підписи */
.stCaption {
    color: #58738C !important;
}

</style>
""", unsafe_allow_html=True)



# --------------------------------------------------
# ФОРМУВАННЯ СИНТЕТИЧНИХ ДАНИХ
# --------------------------------------------------

@st.cache_data
def load_data():
    rng = np.random.default_rng(42)

    n = 120

    clients = pd.DataFrame({
        "ID клієнта": range(1, n + 1),
        "Відвідування за місяць": rng.integers(1, 25, n),
        "Днів після останнього візиту": rng.integers(0, 46, n),
        "Тип абонемента": rng.choice(
            ["Денний", "Вечірній", "Повний"],
            n,
            p=[0.3, 0.35, 0.35]
        )
    })

    clients["Активність"] = np.select(
        [
            clients["Відвідування за місяць"] >= 15,
            clients["Відвідування за місяць"] >= 7
        ],
        ["Висока", "Середня"],
        default="Низька"
    )

    recency_score = (
        clients["Днів після останнього візиту"] / 45
    ).clip(0, 1)

    frequency_score = (
        1 - clients["Відвідування за місяць"] / 20
    ).clip(0, 1)

    clients["Індекс ризику"] = (
        0.60 * recency_score +
        0.40 * frequency_score
    ).round(3)

    clients["Рівень ризику"] = np.select(
        [
            clients["Індекс ризику"] >= 0.65,
            clients["Індекс ризику"] >= 0.35
        ],
        ["Високий", "Середній"],
        default="Низький"
    )

    occupancy = pd.DataFrame({
        "Період": ["Ранок", "День", "Вечір"],
        "Завантаженість, %": [34, 49, 87]
    })

    dates = pd.date_range(
        end=pd.Timestamp.today().normalize(),
        periods=28,
        freq="D"
    )

    trend = np.linspace(55, 70, 28)
    noise = rng.normal(0, 5, 28)

    history = pd.DataFrame({
        "Дата": dates,
        "Завантаженість": np.clip(
            trend + noise, 25, 95
        ).round(1)
    })

    return clients, occupancy, history


clients, occupancy, history = load_data()


# --------------------------------------------------
# ДОПОМІЖНІ ФУНКЦІЇ
# --------------------------------------------------

def show_metric(label, value, help_text=None):
    st.metric(label, value, help=help_text)


def calculate_forecast(data):
    values = data["Завантаженість"].to_numpy()

    predictions = []

    for i in range(7):
        last_values = values[-7:]
        prediction = float(np.mean(last_values))
        predictions.append(round(prediction, 1))
        values = np.append(values, prediction)

    future_dates = pd.date_range(
        start=data["Дата"].iloc[-1] + pd.Timedelta(days=1),
        periods=7,
        freq="D"
    )

    return pd.DataFrame({
        "Дата": future_dates,
        "Прогноз завантаженості, %": predictions
    })


forecast = calculate_forecast(history)


# --------------------------------------------------
# БІЧНЕ МЕНЮ
# --------------------------------------------------

st.sidebar.title("Система управління клубом")
st.sidebar.markdown("---")

section = st.sidebar.radio(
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

st.sidebar.markdown("---")
st.sidebar.caption(
    "Інтелектуальна система підтримки прийняття рішень"
)


# ==================================================
# 1. ГОЛОВНА ПАНЕЛЬ
# ==================================================

if section == "Головна панель":

    st.title("Інтелектуальна система підтримки прийняття рішень")
    st.subheader("Головна інформаційна панель спортивного клубу")

    total_clients = len(clients)
    avg_occupancy = occupancy["Завантаженість, %"].mean()
    high_risk = (clients["Рівень ризику"] == "Високий").sum()
    active_clients = (
        clients["Активність"].isin(["Висока", "Середня"])
    ).sum()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        show_metric("Кількість клієнтів", total_clients)

    with c2:
        show_metric("Середня завантаженість", f"{avg_occupancy:.1f}%")

    with c3:
        show_metric("Активні клієнти", active_clients)

    with c4:
        show_metric("Високий ризик відтоку", high_risk)

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        st.subheader("Завантаженість за періодами")

        st.bar_chart(
            occupancy.set_index("Період")["Завантаженість, %"]
        )

    with right:
        st.subheader("Розподіл клієнтів за активністю")

        activity_counts = (
            clients["Активність"]
            .value_counts()
            .reindex(["Висока", "Середня", "Низька"])
            .fillna(0)
        )

        st.bar_chart(activity_counts)

    st.markdown("---")
    st.subheader("Основні управлінські сигнали")

    evening_load = occupancy.loc[
        occupancy["Період"] == "Вечір",
        "Завантаженість, %"
    ].iloc[0]

    if evening_load >= 85:
        st.warning(
            "Вечірній період має високу завантаженість. "
            "Доцільно розглянути перерозподіл відвідувань "
            "або зміну тарифних умов."
        )

    if high_risk > 0:
        st.info(
            f"Система виявила {high_risk} клієнтів із високим "
            "індикатором ризику зниження активності. "
            "Доцільно перевірити їхню відвідуваність."
        )

    st.caption(
        "Дані в демонстраційній версії є синтетичними "
        "та використовуються для перевірки функціональності системи."
    )


# ==================================================
# 2. АНАЛІЗ КЛІЄНТІВ
# ==================================================

elif section == "Аналіз клієнтів":

    st.title("Аналіз активності клієнтів")
    st.write(
        "Модуль призначений для оцінювання відвідуваності "
        "та виявлення клієнтів із потенційним ризиком зниження активності."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        show_metric(
            "Висока активність",
            int((clients["Активність"] == "Висока").sum())
        )

    with c2:
        show_metric(
            "Середня активність",
            int((clients["Активність"] == "Середня").sum())
        )

    with c3:
        show_metric(
            "Низька активність",
            int((clients["Активність"] == "Низька").sum())
        )

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        st.subheader("Розподіл клієнтів за активністю")

        activity_counts = (
            clients["Активність"]
            .value_counts()
            .reindex(["Висока", "Середня", "Низька"])
            .fillna(0)
        )

        st.bar_chart(activity_counts)

    with right:
        st.subheader("Розподіл за рівнем ризику")

        risk_counts = (
            clients["Рівень ризику"]
            .value_counts()
            .reindex(["Низький", "Середній", "Високий"])
            .fillna(0)
        )

        st.bar_chart(risk_counts)

    st.markdown("---")
    st.subheader("Фільтрація клієнтів")

    selected_risk = st.selectbox(
        "Оберіть рівень ризику:",
        ["Усі", "Низький", "Середній", "Високий"]
    )

    filtered_clients = clients.copy()

    if selected_risk != "Усі":
        filtered_clients = filtered_clients[
            filtered_clients["Рівень ризику"] == selected_risk
        ]

    st.dataframe(
        filtered_clients,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Індекс ризику є розрахунковим показником, "
        "сформованим на основі частоти відвідувань "
        "та кількості днів після останнього візиту. "
        "Він не є статистично підтвердженою ймовірністю відтоку."
    )


# ==================================================
# 3. ЗАВАНТАЖЕНІСТЬ КЛУБУ
# ==================================================

elif section == "Завантаженість клубу":

    st.title("Аналіз та прогнозування завантаженості клубу")

    st.write(
        "Модуль забезпечує оцінювання поточного розподілу "
        "відвідувачів за часовими періодами та прогнозування "
        "короткострокової динаміки завантаженості."
    )

    st.subheader("Завантаженість за періодами")

    st.bar_chart(
        occupancy.set_index("Період")["Завантаженість, %"]
    )

    st.dataframe(
        occupancy,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")
    st.subheader("Динаміка завантаженості за останні 28 днів")

    history_chart = history.set_index("Дата")[
        ["Завантаженість"]
    ]

    st.line_chart(history_chart)

    st.markdown("---")
    st.subheader("Прогноз завантаженості на наступні 7 днів")

    st.line_chart(
        forecast.set_index("Дата")[
            ["Прогноз завантаженості, %"]
        ]
    )

    st.dataframe(
        forecast,
        use_container_width=True,
        hide_index=True
    )

    actual = history["Завантаженість"].tail(7).to_numpy()

    # Перевірка прогнозного підходу на останніх 7 спостереженнях
    test_predictions = []

    for i in range(7):
        train = history["Завантаженість"].iloc[:-(7-i)]
        test_predictions.append(float(train.tail(7).mean()))

    test_predictions = np.array(test_predictions)

    mae = float(np.mean(np.abs(actual - test_predictions)))

    st.metric(
        "MAE для контрольного періоду",
        f"{mae:.2f} відсоткового пункту"
    )

    st.caption(
        "Прогноз сформовано методом ковзного середнього "
        "на основі попередніх семи значень. "
        "Оцінка MAE розрахована на контрольному періоді "
        "за історичними синтетичними даними."
    )


# ==================================================
# 4. ТАРИФНІ СЦЕНАРІЇ
# ==================================================

elif section == "Тарифні сценарії":

    st.title("Моделювання тарифних сценаріїв")

    st.write(
        "Модуль дає змогу порівнювати альтернативні тарифні "
        "умови, оцінювати розрахунковий дохід і баланс "
        "завантаженості денного та вечірнього періодів."
    )

    st.subheader("Вхідні параметри")

    col1, col2 = st.columns(2)

    with col1:
        day_price = st.number_input(
            "Денний тариф, грн",
            min_value=100,
            max_value=5000,
            value=800,
            step=50
        )

        day_clients = st.number_input(
            "Кількість денних клієнтів",
            min_value=1,
            max_value=200,
            value=35
        )

        day_elasticity = st.slider(
            "Еластичність денного попиту",
            min_value=0.0,
            max_value=1.5,
            value=0.5,
            step=0.1
        )

    with col2:
        evening_price = st.number_input(
            "Вечірній тариф, грн",
            min_value=100,
            max_value=5000,
            value=1200,
            step=50
        )

        evening_clients = st.number_input(
            "Кількість вечірніх клієнтів",
            min_value=1,
            max_value=200,
            value=65
        )

        evening_elasticity = st.slider(
            "Еластичність вечірнього попиту",
            min_value=0.0,
            max_value=1.5,
            value=0.3,
            step=0.1
        )

    capacity = st.number_input(
        "Місткість клубу для одного періоду",
        min_value=10,
        max_value=500,
        value=100
    )

    scenarios = [
        ("Базовий сценарій", 1.0, 1.0),
        ("Зниження денного тарифу", 0.9, 1.0),
        ("Зниження вечірнього тарифу", 1.0, 0.9),
        ("Підвищення вечірнього тарифу", 1.0, 1.1),
        ("Комплексна зміна тарифів", 0.9, 1.1)
    ]

    results = []

    for name, day_factor, evening_factor in scenarios:

        predicted_day = day_clients * (
            1 + day_elasticity * (1 / day_factor - 1)
        )

        predicted_evening = evening_clients * (
            1 + evening_elasticity * (1 / evening_factor - 1)
        )

        served_day = min(predicted_day, capacity)
        served_evening = min(predicted_evening, capacity)

        day_revenue = served_day * day_price * day_factor
        evening_revenue = served_evening * evening_price * evening_factor

        revenue = day_revenue + evening_revenue

        day_load = served_day / capacity
        evening_load = served_evening / capacity

        balance = 1 - abs(day_load - evening_load)

        overload = (
            max(0, day_load - 0.9) +
            max(0, evening_load - 0.9)
        )

        results.append({
            "Сценарій": name,
            "Денний тариф, грн": round(day_price * day_factor, 2),
            "Вечірній тариф, грн": round(evening_price * evening_factor, 2),
            "Денне завантаження, %": round(day_load * 100, 1),
            "Вечірнє завантаження, %": round(evening_load * 100, 1),
            "Розрахунковий дохід, грн": round(revenue, 2),
            "Баланс завантаженості": round(balance, 3),
            "Перевантаження": round(overload, 3)
        })

    result_df = pd.DataFrame(results)

    revenue_min = result_df["Розрахунковий дохід, грн"].min()
    revenue_max = result_df["Розрахунковий дохід, грн"].max()

    if revenue_max == revenue_min:
        normalized_revenue = pd.Series(
            1.0, index=result_df.index
        )
    else:
        normalized_revenue = (
            (result_df["Розрахунковий дохід, грн"] - revenue_min) /
            (revenue_max - revenue_min)
        )

    result_df["Інтегральна оцінка"] = (
        0.50 * normalized_revenue +
        0.30 * result_df["Баланс завантаженості"] +
        0.20 * (1 - result_df["Перевантаження"])
    ).round(3)

    best_index = result_df["Інтегральна оцінка"].idxmax()
    best_scenario = result_df.loc[best_index]

    st.markdown("---")
    st.subheader("Результати порівняння сценаріїв")

    st.dataframe(
        result_df,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")
    st.subheader("Порівняння розрахункового доходу")

    st.bar_chart(
        result_df.set_index("Сценарій")[
            "Розрахунковий дохід, грн"
        ]
    )

    st.subheader("Порівняння інтегральних оцінок")

    st.bar_chart(
        result_df.set_index("Сценарій")[
            "Інтегральна оцінка"
        ]
    )

   st.markdown(
    f"""
    <div style="
        background-color: #DCEEFF;
        color: #174A78;
        padding: 18px;
        border-radius: 10px;
        border-left: 5px solid #237FC1;
        font-size: 17px;
        font-weight: 600;
    ">
        Найкращий за інтегральною оцінкою сценарій:
        {best_scenario['Сценарій']}.
        Оцінка: {best_scenario['Інтегральна оцінка']:.3f}.
    </div>
    """,
    unsafe_allow_html=True
)

    st.caption(
        "Інтегральна оцінка враховує розрахунковий дохід, "
        "баланс завантаженості та перевантаження. "
        "Результат є модельним сценарним розрахунком, "
        "а не фактичним фінансовим прогнозом клубу."
    )


# ==================================================
# 5. МОНІТОРИНГ РЕСУРСІВ
# ==================================================

elif section == "Моніторинг ресурсів":

    st.title("Моніторинг ресурсного забезпечення")

    st.write(
        "Модуль призначений для оцінювання доступності "
        "основних ресурсів та кадрового забезпечення "
        "спортивного клубу."
    )

    st.subheader("Поточний стан ресурсів")

    col1, col2 = st.columns(2)

    with col1:
        electricity = st.selectbox(
            "Електропостачання",
            [
                "Доступне",
                "Обмежене",
                "Відсутнє"
            ]
        )

        water = st.selectbox(
            "Водопостачання",
            [
                "Доступне",
                "Обмежене",
                "Відсутнє"
            ]
        )

    with col2:
        required_staff = st.number_input(
            "Необхідна кількість працівників",
            min_value=1,
            max_value=50,
            value=5
        )

        available_staff = st.slider(
            "Фактична кількість працівників",
            min_value=0,
            max_value=50,
            value=5
        )

    resource_scores = {
        "Доступне": 3,
        "Обмежене": 2,
        "Відсутнє": 0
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

    st.markdown("---")
    st.subheader("Результати оцінювання")

    c1, c2, c3 = st.columns(3)

    with c1:
        show_metric(
            "Доступність ресурсів",
            f"{resource_availability:.1f}%"
        )

    with c2:
        show_metric(
            "Кадрова забезпеченість",
            f"{staff_adequacy:.1f}%"
        )

    with c3:
        show_metric(
            "Доступний персонал",
            f"{available_staff} осіб"
        )

    st.markdown("---")

    if resource_availability < 50:
        st.error(
            "Критичний рівень доступності ресурсів. "
            "Необхідно переглянути режим роботи клубу."
        )
    elif resource_availability < 100:
        st.warning(
            "Наявні обмеження ресурсного забезпечення. "
            "Рекомендується врахувати їх під час планування роботи."
        )
    else:
        st.success("Основні ресурси доступні.")

    if staff_adequacy < 100:
        st.warning(
            "Кількість працівників є недостатньою "
            "відповідно до заданої потреби."
        )
    else:
        st.success("Кадрове забезпечення відповідає заданій потребі.")

    st.caption(
        "Оцінки доступності ресурсів і кадрової забезпеченості "
        "є розрахунковими індикаторами для демонстрації "
        "механізму моніторингу."
    )


# ==================================================
# 6. ЕКСПЕРИМЕНТАЛЬНА ПЕРЕВІРКА
# ==================================================

elif section == "Експериментальна перевірка":

    st.title("Експериментальна перевірка системи")

    st.write(
        "У цьому розділі наведено результати перевірки "
        "моделі прогнозування завантаженості та розрахункового "
        "оцінювання ризику зниження активності клієнтів."
    )

    st.subheader("1. Оцінювання точності прогнозування")

    actual = history["Завантаженість"].tail(7).to_numpy()

    test_predictions = []

    for i in range(7):
        train = history["Завантаженість"].iloc[:-(7-i)]
        test_predictions.append(float(train.tail(7).mean()))

    predicted = np.array(test_predictions)

    errors = actual - predicted

    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors ** 2)))

    nonzero_actual = np.where(actual == 0, np.nan, actual)

    mape = float(
        np.nanmean(
            np.abs(errors / nonzero_actual)
        ) * 100
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        show_metric("MAE", f"{mae:.2f}")

    with c2:
        show_metric("RMSE", f"{rmse:.2f}")

    with c3:
        show_metric("MAPE", f"{mape:.2f}%")

    comparison = pd.DataFrame({
        "Фактична завантаженість, %": actual,
        "Прогнозована завантаженість, %": predicted
    })

    st.markdown("**Порівняння фактичних і прогнозованих значень**")

    st.line_chart(comparison)

    st.dataframe(
        comparison.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")
    st.subheader("2. Оцінювання ризику зниження активності клієнтів")

    risk_counts = (
        clients["Рівень ризику"]
        .value_counts()
        .reindex(["Низький", "Середній", "Високий"])
        .fillna(0)
    )

    high_risk_count = int(
        (clients["Рівень ризику"] == "Високий").sum()
    )

    high_risk_share = high_risk_count / len(clients) * 100

    c1, c2 = st.columns(2)

    with c1:
        show_metric(
            "Кількість клієнтів із високим ризиком",
            high_risk_count
        )

    with c2:
        show_metric(
            "Частка клієнтів із високим ризиком",
            f"{high_risk_share:.1f}%"
        )

    st.bar_chart(risk_counts)

    st.markdown("---")
    st.subheader("3. Загальна характеристика експерименту")

    st.write(
        "Для перевірки функціональності системи використано "
        "синтетичний набір даних, який імітує показники "
        "діяльності спортивного клубу."
    )

    st.write(
        "Точність прогнозування оцінюється за допомогою "
        "середньої абсолютної похибки (MAE), "
        "середньоквадратичної похибки (RMSE) "
        "та середньої абсолютної відсоткової похибки (MAPE)."
    )

    st.write(
        "Оцінювання ризику клієнтів здійснюється за допомогою "
        "розрахункового індексу, який враховує частоту "
        "відвідувань і час після останнього візиту."
    )

    st.info(
        "Наведені результати характеризують роботу алгоритмів "
        "на синтетичних даних. Вони не є підтвердженням "
        "ефективності системи на реальних даних спортивного клубу."
    )


# --------------------------------------------------
# ПІДВАЛ
# --------------------------------------------------

st.markdown("---")

st.caption(
    "Інтелектуальна система підтримки прийняття рішень "
    "в управлінні спортивним клубом на основі аналізу даних"
)
