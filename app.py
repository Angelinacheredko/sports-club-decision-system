
import streamlit as st
import pandas as pd
import numpy as np

# ==========================================================
# НАЛАШТУВАННЯ СТОРІНКИ
# ==========================================================

st.set_page_config(
    page_title="Інтелектуальна система спортивного клубу",
    page_icon="📊",
    layout="wide"
)

# ==========================================================
# ОФОРМЛЕННЯ ІНТЕРФЕЙСУ
# ==========================================================

st.markdown("""
<style>

/* Загальний фон і текст */
.stApp {
    background-color: #EFF6FC;
    color: #263B50;
}

[data-testid="stAppViewContainer"] {
    background-color: #EFF6FC;
}

[data-testid="stHeader"] {
    background-color: #EFF6FC;
}

/* Основний текст */
.stMarkdown,
.stMarkdown p,
.stMarkdown li,
.stMarkdown span {
    color: #263B50;
}

/* Заголовки */
h1, h2, h3, h4 {
    color: #174A78 !important;
    font-weight: 650 !important;
}

/* Бічна панель */
[data-testid="stSidebar"] {
    background-color: #DCEBFA !important;
    border-right: 1px solid #C4D9EC;
}

[data-testid="stSidebar"] * {
    color: #174A78 !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #174A78 !important;
}

/* Показники */
[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D1E1EF;
    border-radius: 12px;
    padding: 16px;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #526C83 !important;
}

[data-testid="stMetricValue"] {
    color: #174A78 !important;
}

[data-testid="stMetricDelta"] {
    color: #237FC1 !important;
}

/* Поля введення */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTimeInput input {
    background-color: #FFFFFF !important;
    color: #263B50 !important;
    border: 1px solid #B9D0E4 !important;
}

/* Підписи полів */
.stSelectbox label,
.stNumberInput label,
.stSlider label,
.stRadio label,
.stCheckbox label,
.stTextInput label {
    color: #263B50 !important;
}

/* Випадаючі списки */
[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #263B50 !important;
    border-color: #B9D0E4 !important;
}

[data-baseweb="select"] span {
    color: #263B50 !important;
}

/* Таблиці */
[data-testid="stDataFrame"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D1E1EF;
    border-radius: 10px;
    overflow: hidden;
}

/* Контейнери */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-color: #D1E1EF !important;
    border-radius: 12px;
}

/* Кнопки */
.stButton button {
    background-color: #237FC1 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px;
    font-weight: 600;
}

.stButton button:hover {
    background-color: #174A78 !important;
    color: #FFFFFF !important;
}

/* Інформаційні повідомлення */
[data-testid="stAlert"] {
    background-color: #DCEEFF !important;
    border: 1px solid #B9D5EC !important;
    border-radius: 10px;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div,
[data-testid="stAlert"] svg {
    color: #174A78 !important;
}

[data-testid="stAlert"] {
    color: #174A78 !important;
}

/* Повзунки */
.stSlider [role="slider"] {
    background-color: #237FC1 !important;
}

/* Розділювачі */
hr {
    border-color: #D1E1EF !important;
}

/* Підписи */
.stCaption,
.stCaption p {
    color: #60788D !important;
}

/* Графіки */
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"] {
    background-color: #FFFFFF;
    border-radius: 10px;
    padding: 8px;
}

/* Посилання */
a {
    color: #237FC1 !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# СТВОРЕННЯ ДАНИХ
# ==========================================================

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


# ==========================================================
# ФУНКЦІЇ
# ==========================================================

def calculate_forecast(data):

    values = data["Завантаженість"].to_numpy()
    predictions = []

    for _ in range(7):
        prediction = float(np.mean(values[-7:]))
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


def calculate_test_predictions(data):

    actual = data["Завантаженість"].tail(7).to_numpy()
    predictions = []

    for i in range(7):
        train = data["Завантаженість"].iloc[:-(7 - i)]
        predictions.append(float(train.tail(7).mean()))

    return actual, np.array(predictions)


forecast = calculate_forecast(history)


# ==========================================================
# БІЧНЕ МЕНЮ
# ==========================================================

st.sidebar.title("Система управління клубом")
st.sidebar.markdown("---")

section = st.sidebar.radio(
    "Функціональні модулі:",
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


# ==========================================================
# 1. ГОЛОВНА ПАНЕЛЬ
# ==========================================================

if section == "Головна панель":

    st.title("Головна інформаційна панель")

    st.write(
        "Загальна характеристика діяльності спортивного клубу "
        "за основними показниками."
    )

    total_clients = len(clients)

    avg_occupancy = occupancy[
        "Завантаженість, %"
    ].mean()

    high_risk = (
        clients["Рівень ризику"] == "Високий"
    ).sum()

    active_clients = (
        clients["Активність"].isin(["Висока", "Середня"])
    ).sum()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Кількість клієнтів", total_clients)

    with c2:
        st.metric("Середня завантаженість", f"{avg_occupancy:.1f}%")

    with c3:
        st.metric("Активні клієнти", active_clients)

    with c4:
        st.metric("Високий індикатор ризику", high_risk)

    st.markdown("---")

    left, right = st.columns(2)

    with left:

        st.subheader("Завантаженість за періодами")

        st.bar_chart(
            occupancy.set_index("Період")["Завантаженість, %"],
            color="#328BC8"
        )

    with right:

        st.subheader("Розподіл клієнтів за активністю")

        activity_counts = (
            clients["Активність"]
            .value_counts()
            .reindex(["Висока", "Середня", "Низька"])
            .fillna(0)
        )

        st.bar_chart(
            activity_counts,
            color="#5A9DCE"
        )

    st.markdown("---")

    st.subheader("Управлінські сигнали")

    evening_load = occupancy.loc[
        occupancy["Період"] == "Вечір",
        "Завантаженість, %"
    ].iloc[0]

    if evening_load >= 85:

     st.markdown("""
<div style="
    background-color: #174A78;
    color: #FFFFFF;
    padding: 14px 18px;
    border-radius: 10px;
    border-left: 5px solid #6CA6D9;
    margin: 10px 0;
">
    <strong style="color: #FFFFFF;">Управлінський сигнал</strong><br>
    <span style="color: #FFFFFF;">
    Вечірній період характеризується високою завантаженістю.
    Доцільно розглянути можливість перерозподілу відвідувань.
    </span>
</div>
""", unsafe_allow_html=True)

    if high_risk > 0:

    st.markdown(f"""
<div style="
    background-color: #174A78;
    color: #FFFFFF;
    padding: 14px 18px;
    border-radius: 10px;
    border-left: 5px solid #6CA6D9;
    margin: 10px 0;
">
    <strong style="color: #FFFFFF;">Управлінський сигнал</strong><br>
    <span style="color: #FFFFFF;">
    Виявлено {high_risk} клієнтів із високим розрахунковим
    індикатором ризику зниження активності.
    </span>
</div>
""", unsafe_allow_html=True)
    st.caption(
        "Демонстраційна версія використовує синтетичні дані."
    )


# ==========================================================
# 2. АНАЛІЗ КЛІЄНТІВ
# ==========================================================

elif section == "Аналіз клієнтів":

    st.title("Аналіз активності клієнтів")

    st.write(
        "Модуль забезпечує оцінювання відвідуваності клієнтів "
        "та визначення рівня ризику зниження їхньої активності."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Висока активність",
            int((clients["Активність"] == "Висока").sum())
        )

    with c2:
        st.metric(
            "Середня активність",
            int((clients["Активність"] == "Середня").sum())
        )

    with c3:
        st.metric(
            "Низька активність",
            int((clients["Активність"] == "Низька").sum())
        )

    st.markdown("---")

    left, right = st.columns(2)

    with left:

        st.subheader("Розподіл за активністю")

        activity_counts = (
            clients["Активність"]
            .value_counts()
            .reindex(["Висока", "Середня", "Низька"])
            .fillna(0)
        )

        st.bar_chart(
            activity_counts,
            color="#328BC8"
        )

    with right:

        st.subheader("Розподіл за рівнем ризику")

        risk_counts = (
            clients["Рівень ризику"]
            .value_counts()
            .reindex(["Низький", "Середній", "Високий"])
            .fillna(0)
        )

        st.bar_chart(
            risk_counts,
            color="#5A9DCE"
        )

    st.markdown("---")

    st.subheader("Перегляд даних клієнтів")

    selected_risk = st.selectbox(
        "Фільтр за рівнем ризику:",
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
        "що враховує частоту відвідувань та кількість днів "
        "після останнього візиту. Він не є підтвердженою "
        "статистичною ймовірністю відтоку."
    )


# ==========================================================
# 3. ЗАВАНТАЖЕНІСТЬ КЛУБУ
# ==========================================================

elif section == "Завантаженість клубу":

    st.title("Аналіз та прогнозування завантаженості")

    st.write(
        "Модуль призначений для оцінювання поточного "
        "розподілу відвідувачів за часовими періодами "
        "та прогнозування короткострокової динаміки."
    )

    st.subheader("Завантаженість за періодами")

    st.bar_chart(
        occupancy.set_index("Період")["Завантаженість, %"],
        color="#328BC8"
    )

    st.dataframe(
        occupancy,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.subheader("Динаміка за останні 28 днів")

    st.line_chart(
        history.set_index("Дата")[["Завантаженість"]],
        color="#328BC8"
    )

    st.markdown("---")

    st.subheader("Прогноз на наступні 7 днів")

    st.line_chart(
        forecast.set_index("Дата")[
            ["Прогноз завантаженості, %"]
        ],
        color="#237FC1"
    )

    st.dataframe(
        forecast,
        use_container_width=True,
        hide_index=True
    )

    actual, predicted = calculate_test_predictions(history)

    mae = float(np.mean(np.abs(actual - predicted)))

    st.metric(
        "MAE на контрольному періоді",
        f"{mae:.2f} відсоткового пункту"
    )

    st.caption(
        "Для прогнозування використовується метод ковзного "
        "середнього за попередні сім спостережень. "
        "Оцінювання здійснюється на синтетичних даних."
    )


# ==========================================================
# 4. ТАРИФНІ СЦЕНАРІЇ
# ==========================================================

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
        evening_revenue = (
            served_evening * evening_price * evening_factor
        )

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
            "Вечірній тариф, грн": round(
                evening_price * evening_factor, 2
            ),
            "Денне завантаження, %": round(day_load * 100, 1),
            "Вечірнє завантаження, %": round(
                evening_load * 100, 1
            ),
            "Розрахунковий дохід, грн": round(revenue, 2),
            "Баланс завантаженості": round(balance, 3),
            "Перевантаження": round(overload, 3)
        })

    result_df = pd.DataFrame(results)

    revenue_min = result_df["Розрахунковий дохід, грн"].min()
    revenue_max = result_df["Розрахунковий дохід, грн"].max()

    if revenue_max == revenue_min:

        normalized_revenue = pd.Series(
            1.0,
            index=result_df.index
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
        ],
        color="#328BC8"
    )

    st.subheader("Порівняння інтегральних оцінок")

    st.bar_chart(
        result_df.set_index("Сценарій")[
            "Інтегральна оцінка"
        ],
        color="#5A9DCE"
    )

    st.markdown(
        f"""
        <div style="
            background-color: #DCEEFF;
            color: #174A78;
            padding: 18px;
            border-radius: 10px;
            border: 1px solid #B9D5EC;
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


# ==========================================================
# 5. МОНІТОРИНГ РЕСУРСІВ
# ==========================================================

elif section == "Моніторинг ресурсів":

    st.title("Моніторинг ресурсного забезпечення")

    st.write(
        "Модуль призначений для оцінювання доступності "
        "основних ресурсів та кадрового забезпечення клубу."
    )

    st.subheader("Поточний стан ресурсів")

    col1, col2 = st.columns(2)

    with col1:

        electricity = st.selectbox(
            "Електропостачання",
            ["Доступне", "Обмежене", "Відсутнє"]
        )

        water = st.selectbox(
            "Водопостачання",
            ["Доступне", "Обмежене", "Відсутнє"]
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
        st.metric(
            "Доступність ресурсів",
            f"{resource_availability:.1f}%"
        )

    with c2:
        st.metric(
            "Кадрова забезпеченість",
            f"{staff_adequacy:.1f}%"
        )

    with c3:
        st.metric(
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

        st.success(
            "Кадрове забезпечення відповідає заданій потребі."
        )

    st.caption(
        "Показники є розрахунковими індикаторами "
        "для демонстрації механізму моніторингу ресурсів."
    )


# ==========================================================
# 6. ЕКСПЕРИМЕНТАЛЬНА ПЕРЕВІРКА
# ==========================================================

elif section == "Експериментальна перевірка":

    st.title("Експериментальна перевірка системи")

    st.write(
        "У розділі наведено результати перевірки моделі "
        "прогнозування завантаженості та розрахункового "
        "оцінювання ризику зниження активності клієнтів."
    )

    st.subheader("1. Оцінювання точності прогнозування")

    actual, predicted = calculate_test_predictions(history)

    errors = actual - predicted

    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors ** 2)))

    mape = float(
        np.mean(np.abs(errors / actual)) * 100
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("MAE", f"{mae:.2f}")

    with c2:
        st.metric("RMSE", f"{rmse:.2f}")

    with c3:
        st.metric("MAPE", f"{mape:.2f}%")

    comparison = pd.DataFrame({
        "Фактична завантаженість, %": actual,
        "Прогнозована завантаженість, %": predicted
    })

    st.subheader("Порівняння фактичних і прогнозованих значень")

    st.line_chart(
        comparison,
        color=["#237FC1", "#8CBCE0"]
    )

    st.dataframe(
        comparison.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.subheader(
        "2. Оцінювання ризику зниження активності клієнтів"
    )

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
        st.metric(
            "Кількість клієнтів із високим ризиком",
            high_risk_count
        )

    with c2:
        st.metric(
            "Частка клієнтів із високим ризиком",
            f"{high_risk_share:.1f}%"
        )

    st.bar_chart(
        risk_counts,
        color="#328BC8"
    )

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
        "Результати характеризують роботу алгоритмів "
        "на синтетичних даних і не є підтвердженням "
        "ефективності системи на реальних даних клубу."
    )


# ==========================================================
# ПІДВАЛ
# ==========================================================

st.markdown("---")

st.caption(
    "Інтелектуальна система підтримки прийняття рішень "
    "в управлінні спортивним клубом на основі аналізу даних"
)
