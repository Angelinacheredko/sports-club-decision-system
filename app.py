
import streamlit as st
import pandas as pd
import numpy as np

# --------------------------------------------------
# НАЛАШТУВАННЯ СТОРІНКИ
# --------------------------------------------------
st.set_page_config(
    page_title="SportClub Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# СТИЛІ ІНТЕРФЕЙСУ
# --------------------------------------------------
st.markdown("""
<style>
.stApp {
    background: #F3F8FD;
    color: #203650;
}
[data-testid="stHeader"] {
    background: rgba(243,248,253,0.95);
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #123D70 0%, #1766A5 100%);
}
[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 8px 10px;
    border-radius: 8px;
}
h1, h2, h3 {
    color: #173F6B;
}
p, label, .stMarkdown {
    color: #304B67;
}
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DCEAF7;
    border-radius: 13px;
    padding: 17px 18px;
    box-shadow: 0 3px 12px rgba(30,85,130,0.05);
}
[data-testid="stMetricLabel"] {
    color: #66809A !important;
    font-size: 0.9rem;
}
[data-testid="stMetricValue"] {
    color: #174F83 !important;
    font-weight: 700;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #DCEAF7;
    border-radius: 10px;
}
.stButton button {
    background: #1766A5;
    color: white;
    border: 0;
    border-radius: 9px;
}
.stButton button:hover {
    background: #0E4F88;
    color: white;
}
hr {
    border-color: #DCEAF7;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# ДЕМОНСТРАЦІЙНІ ДАНІ
# --------------------------------------------------
@st.cache_data
def load_data():
    rng = np.random.default_rng(42)

    n = 120
    clients = pd.DataFrame({
        "ID клієнта": [f"C-{i:03d}" for i in range(1, n + 1)],
        "Відвідування за місяць": rng.integers(1, 25, n),
        "Днів після останнього візиту": rng.integers(0, 46, n),
        "Тип абонемента": rng.choice(
            ["Денний", "Вечірній", "Повний"],
            n,
            p=[0.30, 0.40, 0.30]
        )
    })

    clients["Рівень активності"] = np.select(
        [
            clients["Відвідування за місяць"] >= 15,
            clients["Відвідування за місяць"] >= 7
        ],
        ["Високий", "Середній"],
        default="Низький"
    )

    # Інтегральна оцінка ризику відтоку:
    # 60% — давність останнього візиту;
    # 40% — недостатня частота відвідувань.
    recency_score = np.clip(
        clients["Днів після останнього візиту"] / 45, 0, 1
    )
    frequency_score = 1 - np.clip(
        clients["Відвідування за місяць"] / 20, 0, 1
    )

    clients["Оцінка ризику"] = (
        0.60 * recency_score + 0.40 * frequency_score
    ).round(2)

    clients["Ризик відтоку"] = np.select(
        [
            clients["Оцінка ризику"] >= 0.65,
            clients["Оцінка ризику"] >= 0.35
        ],
        ["Високий", "Середній"],
        default="Низький"
    )

    # Завантаженість за часовими періодами
    occupancy = pd.DataFrame({
        "Період": ["Ранок", "День", "Вечір"],
        "Кількість відвідувачів": [34, 49, 87],
        "Місткість": [100, 100, 100]
    })
    occupancy["Завантаженість, %"] = (
        occupancy["Кількість відвідувачів"] /
        occupancy["Місткість"] * 100
    ).round(1)

    # Модельний часовий ряд для перевірки прогнозу
    dates = pd.date_range(end=pd.Timestamp.today().normalize(),
                          periods=28, freq="D")
    trend = np.linspace(55, 70, 28)
    noise = rng.normal(0, 7, 28)
    daily_visits = np.clip(trend + noise, 25, 95)

    history = pd.DataFrame({
        "Дата": dates,
        "Відвідуваність": np.round(daily_visits).astype(int)
    })

    return clients, occupancy, history


clients, occupancy, history = load_data()


# --------------------------------------------------
# ДОПОМІЖНІ ФУНКЦІЇ
# --------------------------------------------------
def section_header(title, subtitle):
    st.title(title)
    st.caption(subtitle)
    st.markdown("---")


def status_color(value):
    if value >= 80:
        return "Високе навантаження"
    if value >= 60:
        return "Помірне навантаження"
    return "Низьке навантаження"


# --------------------------------------------------
# БІЧНА НАВІГАЦІЯ
# --------------------------------------------------
st.sidebar.markdown("# SPORTCLUB")
st.sidebar.caption("INTELLIGENCE SYSTEM")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "НАВІГАЦІЯ",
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
st.sidebar.caption("Інтелектуальна система підтримки прийняття рішень")
st.sidebar.caption("Демонстраційна версія · 2026")


# --------------------------------------------------
# 1. ГОЛОВНА ПАНЕЛЬ
# --------------------------------------------------
if page == "Головна панель":
    section_header(
        "Панель управління спортивним клубом",
        "Загальний стан основних показників діяльності клубу"
    )

    total_clients = len(clients)
    avg_visits = clients["Відвідування за місяць"].mean()
    high_risk = (clients["Ризик відтоку"] == "Високий").sum()
    evening_load = float(
        occupancy.loc[occupancy["Період"] == "Вечір",
                       "Завантаженість, %"].iloc[0]
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Клієнтська база", f"{total_clients}")
    c2.metric("Середня частота візитів", f"{avg_visits:.1f}")
    c3.metric("Високий ризик відтоку", f"{high_risk}")
    c4.metric("Вечірня завантаженість", f"{evening_load:.0f}%")

    st.markdown("### Ключові показники діяльності")

    left, right = st.columns(2)

    with left:
        st.markdown("**Завантаженість за періодами**")
        chart_data = occupancy.set_index("Період")[
            ["Завантаженість, %"]
        ]
        st.bar_chart(chart_data, color="#2386C8", height=300)

    with right:
        st.markdown("**Розподіл клієнтів за активністю**")
        activity = clients["Рівень активності"].value_counts()
        st.bar_chart(activity, color="#43A6C6", height=300)

    st.markdown("### Поточні управлінські сигнали")

    if evening_load >= 80:
        st.warning(
            "Вечірній період має високе навантаження. "
            "Доцільно розглянути перерозподіл попиту."
        )
    else:
        st.info("Критичного перевищення вечірньої місткості не виявлено.")

    if high_risk > 0:
        st.warning(
            f"Для {high_risk} клієнтів визначено високий модельний "
            "ризик відтоку. Варто перевірити їхню активність."
        )

    st.info(
        "Показники сформовано на основі демонстраційного набору даних. "
        "Вони призначені для перевірки функціональності системи."
    )


# --------------------------------------------------
# 2. АНАЛІЗ КЛІЄНТІВ
# --------------------------------------------------
elif page == "Аналіз клієнтів":
    section_header(
        "Аналіз клієнтської активності",
        "Оцінювання частоти відвідувань та ризику припинення користування клубом"
    )

    c1, c2, c3 = st.columns(3)
    c1.metric(
        "Висока активність",
        int((clients["Рівень активності"] == "Високий").sum())
    )
    c2.metric(
        "Низька активність",
        int((clients["Рівень активності"] == "Низький").sum())
    )
    c3.metric(
        "Високий ризик відтоку",
        int((clients["Ризик відтоку"] == "Високий").sum())
    )

    st.markdown("### Структура клієнтської бази")
    left, right = st.columns(2)

    with left:
        st.markdown("**Рівень активності**")
        st.bar_chart(
            clients["Рівень активності"].value_counts(),
            color="#2386C8"
        )

    with right:
        st.markdown("**Рівень ризику відтоку**")
        st.bar_chart(
            clients["Ризик відтоку"].value_counts(),
            color="#55A9C9"
        )

    st.markdown("### Деталізація клієнтів")

    risk_filter = st.selectbox(
        "Фільтр за рівнем ризику",
        ["Усі", "Високий", "Середній", "Низький"]
    )

    filtered = clients.copy()
    if risk_filter != "Усі":
        filtered = filtered[
            filtered["Ризик відтоку"] == risk_filter
        ]

    st.dataframe(
        filtered.sort_values("Оцінка ризику", ascending=False),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Оцінка ризику є модельним індикатором, а не підтвердженою "
        "ймовірністю фактичного відтоку клієнта."
    )


# --------------------------------------------------
# 3. ЗАВАНТАЖЕНІСТЬ КЛУБУ
# --------------------------------------------------
elif page == "Завантаженість клубу":
    section_header(
        "Аналіз завантаженості спортивного клубу",
        "Порівняння попиту за часовими періодами та оцінювання майбутнього навантаження"
    )

    st.markdown("### Поточний розподіл відвідувань")

    st.dataframe(occupancy, use_container_width=True, hide_index=True)

    st.bar_chart(
        occupancy.set_index("Період")[["Завантаженість, %"]],
        color="#2386C8",
        height=300
    )

    st.markdown("### Динаміка відвідуваності")

    history_chart = history.set_index("Дата")
    st.line_chart(
        history_chart["Відвідуваність"],
        color="#2386C8",
        height=280
    )

    # Перевірка прогнозу на останніх 7 спостереженнях:
    # прогноз для кожного дня — середнє попередніх 7 днів.
    values = history["Відвідуваність"].to_numpy()
    actual = values[21:28]
    predicted = []

    for i in range(21, 28):
        predicted.append(np.mean(values[i-7:i]))

    mae = float(np.mean(np.abs(actual - predicted)))

    st.markdown("### Прогноз на наступні 7 днів")

    forecast_value = float(np.mean(values[-7:]))
    future_dates = pd.date_range(
        start=history["Дата"].iloc[-1] + pd.Timedelta(days=1),
        periods=7,
        freq="D"
    )

    forecast = pd.DataFrame({
        "Дата": future_dates,
        "Прогнозована кількість відвідувачів": [
            round(forecast_value)
        ] * 7
    })

    st.dataframe(forecast, use_container_width=True, hide_index=True)

    a, b = st.columns(2)
    a.metric("Середній прогноз на день", f"{forecast_value:.0f}")
    b.metric("MAE на тестовому відрізку", f"{mae:.2f}")

    st.caption(
        "Прогноз побудовано методом ковзного середнього за попередні 7 днів. "
        "MAE обчислено на останніх 7 спостереженнях модельного ряду."
    )


# --------------------------------------------------
# 4. ТАРИФНІ СЦЕНАРІЇ
# --------------------------------------------------
elif page == "Тарифні сценарії":
    section_header(
        "Моделювання тарифних сценаріїв",
        "Оцінювання можливого впливу зміни тарифів на попит, дохід та завантаженість"
    )

    st.markdown("### Вхідні параметри моделі")

    c1, c2 = st.columns(2)

    with c1:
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
            max_value=100,
            value=35
        )

    with c2:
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
            max_value=100,
            value=65
        )

    capacity = st.number_input(
        "Гранична місткість клубу за період",
        min_value=10,
        max_value=300,
        value=100
    )

    st.markdown("### Параметри сценарного моделювання")

    st.caption(
        "Для демонстраційного розрахунку використано умовні коефіцієнти "
        "цінової чутливості попиту. Їх можна буде уточнити за фактичними даними."
    )

    day_elasticity = st.slider(
        "Чутливість денного попиту до зміни ціни",
        0.0, 2.0, 1.2, 0.1
    )
    evening_elasticity = st.slider(
        "Чутливість вечірнього попиту до зміни ціни",
        0.0, 2.0, 1.0, 0.1
    )

    scenarios = [
        ("Базовий сценарій", 1.00, 1.00),
        ("Зниження денного тарифу", 0.90, 1.00),
        ("Зниження вечірнього тарифу", 1.00, 0.90),
        ("Підвищення вечірнього тарифу", 1.00, 1.10),
        ("Комплексна зміна тарифів", 0.95, 1.05)
    ]

    results = []

    for name, day_factor, evening_factor in scenarios:
        day_demand = day_clients * (
            1 + day_elasticity * (1 / day_factor - 1)
        )
        evening_demand = evening_clients * (
            1 + evening_elasticity * (1 / evening_factor - 1)
        )

        day_served = min(day_demand, capacity)
        evening_served = min(evening_demand, capacity)

        day_revenue = day_served * day_price * day_factor
        evening_revenue = evening_served * evening_price * evening_factor
        total_revenue = day_revenue + evening_revenue

        day_load = day_served / capacity
        evening_load = evening_served / capacity

        overload = max(0, day_load - 0.90) + max(0, evening_load - 0.90)
        balance = 1 - abs(day_load - evening_load)

        results.append({
            "Сценарій": name,
            "Денний тариф, грн": round(day_price * day_factor),
            "Вечірній тариф, грн": round(evening_price * evening_factor),
            "Денний попит": round(day_demand, 1),
            "Вечірній попит": round(evening_demand, 1),
            "Розрахунковий дохід, грн": round(total_revenue),
            "Баланс завантаження": round(balance, 3),
            "Перевантаження": round(overload, 3)
        })

    result_df = pd.DataFrame(results)

    # Нормалізація показників для порівняння сценаріїв.
    revenue_min = result_df["Розрахунковий дохід, грн"].min()
    revenue_max = result_df["Розрахунковий дохід, грн"].max()

    if revenue_max == revenue_min:
        result_df["Нормований дохід"] = 1.0
    else:
        result_df["Нормований дохід"] = (
            (result_df["Розрахунковий дохід, грн"] - revenue_min) /
            (revenue_max - revenue_min)
        )

    # Інтегральний критерій:
    # 50% — дохід, 30% — баланс, 20% — відсутність перевантаження.
    result_df["Інтегральна оцінка"] = (
        0.50 * result_df["Нормований дохід"] +
        0.30 * result_df["Баланс завантаження"] +
        0.20 * (1 - result_df["Перевантаження"]).clip(0, 1)
    ).round(3)

    st.markdown("### Порівняння результатів")

    st.dataframe(
        result_df.drop(columns=["Нормований дохід"]),
        use_container_width=True,
        hide_index=True
    )

    best = result_df.loc[result_df["Інтегральна оцінка"].idxmax()]

    st.success(
        f"Найкращий за інтегральною оцінкою сценарій: "
        f"**{best['Сценарій']}**. "
        f"Оцінка: **{best['Інтегральна оцінка']:.3f}**."
    )

    st.bar_chart(
        result_df.set_index("Сценарій")[["Розрахунковий дохід, грн"]],
        color="#2386C8"
    )

    st.caption(
        "Розрахунки є сценарною моделлю, а не фактичним прогнозом доходу. "
        "Вони залежать від заданих параметрів та умовних коефіцієнтів."
    )


# --------------------------------------------------
# 5. МОНІТОРИНГ РЕСУРСІВ
# --------------------------------------------------
elif page == "Моніторинг ресурсів":
    section_header(
        "Моніторинг ресурсного забезпечення",
        "Оцінювання доступності основних ресурсів та кадрового забезпечення клубу"
    )

    c1, c2 = st.columns(2)

    with c1:
        electricity = st.select_slider(
            "Рівень доступності електроенергії",
            options=["Критичний", "Низький", "Середній", "Високий"],
            value="Високий"
        )

        water = st.select_slider(
            "Рівень доступності водопостачання",
            options=["Критичний", "Низький", "Середній", "Високий"],
            value="Високий"
        )

    with c2:
        staff = st.slider(
            "Кількість доступних працівників зміни",
            min_value=1,
            max_value=20,
            value=5
        )

        required_staff = st.slider(
            "Мінімальна потреба у працівниках",
            min_value=1,
            max_value=20,
            value=4
        )

    resource_score = {
        "Критичний": 0,
        "Низький": 1,
        "Середній": 2,
        "Високий": 3
    }

    e_score = resource_score[electricity]
    w_score = resource_score[water]

    availability = (e_score + w_score) / 6 * 100
    staff_adequacy = min(staff / required_staff, 1) * 100

    c1, c2, c3 = st.columns(3)
    c1.metric("Доступність ресурсів", f"{availability:.0f}%")
    c2.metric("Забезпеченість персоналом", f"{staff_adequacy:.0f}%")
    c3.metric(
        "Кількість працівників",
        f"{staff}/{required_staff}"
    )

    st.markdown("### Стан ресурсів")

    if electricity in ["Критичний", "Низький"]:
        st.error(
            "Обмежена доступність електроенергії. "
            "Необхідно оцінити можливість роботи обладнання."
        )
    else:
        st.success("Рівень доступності електроенергії прийнятний.")

    if water in ["Критичний", "Низький"]:
        st.error(
            "Обмежена доступність водопостачання. "
            "Потрібно оцінити можливість надання послуг клубу."
        )
    else:
        st.success("Рівень доступності водопостачання прийнятний.")

    if staff < required_staff:
        st.warning(
            "Кількість працівників нижча за мінімальну потребу зміни."
        )
    else:
        st.success("Кадрове забезпечення відповідає заданій потребі.")

    st.caption(
        "Оцінки ресурсної доступності є умовними індикаторами "
        "для демонстрації роботи модуля."
    )


# --------------------------------------------------
# 6. ЕКСПЕРИМЕНТАЛЬНА ПЕРЕВІРКА
# --------------------------------------------------
elif page == "Експериментальна перевірка":
    section_header(
        "Експериментальна перевірка моделей",
        "Оцінювання роботи алгоритму прогнозування та механізму оцінювання клієнтського ризику"
    )

    st.markdown("### 1. Перевірка прогнозування відвідуваності")

    values = history["Відвідуваність"].to_numpy()
    actual = values[21:28]
    predicted = np.array([
        np.mean(values[i-7:i]) for i in range(21, 28)
    ])

    mae = np.mean(np.abs(actual - predicted))
    rmse = np.sqrt(np.mean((actual - predicted) ** 2))
    mape = np.mean(
        np.abs((actual - predicted) / np.maximum(actual, 1))
    ) * 100

    c1, c2, c3 = st.columns(3)
    c1.metric("MAE", f"{mae:.2f}")
    c2.metric("RMSE", f"{rmse:.2f}")
    c3.metric("MAPE", f"{mape:.1f}%")

    comparison = pd.DataFrame({
        "Фактичне значення": actual,
        "Прогноз": np.round(predicted, 1)
    }, index=[f"День {i}" for i in range(1, 8)])

    st.markdown("**Порівняння фактичних і прогнозованих значень**")
    st.dataframe(comparison, use_container_width=True)

    st.line_chart(comparison, height=280)

    st.markdown("---")
    st.markdown("### 2. Перевірка моделі оцінювання ризику клієнтів")

    risk_counts = clients["Ризик відтоку"].value_counts()
    risk_share = (
        clients["Оцінка ризику"] >= 0.65
    ).mean() * 100

    c1, c2, c3 = st.columns(3)
    c1.metric("Кількість клієнтів у тесті", len(clients))
    c2.metric("Середня оцінка ризику", f"{clients['Оцінка ризику'].mean():.2f}")
    c3.metric("Частка високого ризику", f"{risk_share:.1f}%")

    st.bar_chart(risk_counts, color="#2386C8")

    st.caption(
        "Експеримент проведено на синтетичних даних. "
        "Метрики характеризують похибку прогнозу на модельному ряді, "
        "але не підтверджують точність на реальних даних клубу. "
        "Оцінка ризику є правиловим індикатором, тому її якість "
        "потребує перевірки за фактичними випадками відтоку."
    )


# --------------------------------------------------
# ПІДВАЛ
# --------------------------------------------------
st.markdown("---")
st.caption(
    "SportClub Intelligence · Інтелектуальна система підтримки "
    "прийняття рішень в управлінні спортивним клубом"
)
