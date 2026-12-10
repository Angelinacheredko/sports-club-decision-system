
import streamlit as st
import pandas as pd
import numpy as np

# ==================================================
# 1. НАЛАШТУВАННЯ
# ==================================================
st.set_page_config(
    page_title="SportClub Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# 2. ДИЗАЙН ІНТЕРФЕЙСУ
# ==================================================
st.markdown("""
<style>
.stApp {
    background: #F2F7FC;
    color: #25415F;
}

[data-testid="stHeader"] {
    background: #F2F7FC;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #174B80, #237DB5);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.25);
}

h1, h2, h3 {
    color: #174B80 !important;
}

p, label {
    color: #385572;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #D8E8F6 !important;
    border-radius: 14px !important;
    padding: 18px !important;
    box-shadow: 0 3px 12px rgba(32,91,140,0.06);
}

[data-testid="stMetricLabel"] {
    color: #64809B !important;
}

[data-testid="stMetricValue"] {
    color: #1766A5 !important;
    font-weight: 700;
}

[data-testid="stAlert"] {
    background: #EAF4FC !important;
    border: 1px solid #C9E1F5 !important;
    border-radius: 12px !important;
    color: #20496D !important;
}

[data-testid="stAlert"] p {
    color: #20496D !important;
}

[data-testid="stDataFrame"] {
    background: #FFFFFF !important;
    border: 1px solid #D8E8F6 !important;
    border-radius: 12px !important;
}

[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"] {
    background: #FFFFFF !important;
    border: 1px solid #D8E8F6 !important;
    border-radius: 12px !important;
    padding: 10px !important;
}

.stButton button {
    background: #1766A5;
    color: white;
    border: none;
    border-radius: 9px;
}

.stButton button:hover {
    background: #104D83;
    color: white;
}

hr {
    border-color: #D8E8F6;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. ФОРМУВАННЯ ДЕМОНСТРАЦІЙНИХ ДАНИХ
# ==================================================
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

    occupancy = pd.DataFrame({
        "Період": ["Ранок", "День", "Вечір"],
        "Кількість відвідувачів": [34, 49, 87],
        "Місткість": [100, 100, 100]
    })

    occupancy["Завантаженість, %"] = (
        occupancy["Кількість відвідувачів"] /
        occupancy["Місткість"] * 100
    ).round(1)

    dates = pd.date_range(
        end=pd.Timestamp.today().normalize(),
        periods=28,
        freq="D"
    )

    trend = np.linspace(55, 70, 28)
    noise = rng.normal(0, 7, 28)
    daily_visits = np.clip(trend + noise, 25, 95)

    history = pd.DataFrame({
        "Дата": dates,
        "Відвідуваність": np.round(daily_visits).astype(int)
    })

    return clients, occupancy, history


clients, occupancy, history = load_data()


# ==================================================
# 4. ДОПОМІЖНІ ФУНКЦІЇ
# ==================================================
def section_header(title, subtitle):
    st.title(title)
    st.caption(subtitle)
    st.markdown("---")


# ==================================================
# 5. НАВІГАЦІЯ
# ==================================================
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
st.sidebar.caption("Система підтримки прийняття рішень")
st.sidebar.caption("Демонстраційна версія · 2026")


# ==================================================
# 6. ГОЛОВНА ПАНЕЛЬ
# ==================================================
if page == "Головна панель":

    section_header(
        "Панель управління спортивним клубом",
        "Загальний стан основних показників діяльності клубу"
    )

    total_clients = len(clients)
    avg_visits = clients["Відвідування за місяць"].mean()
    high_risk = (clients["Ризик відтоку"] == "Високий").sum()
    evening_load = float(
        occupancy.loc[
            occupancy["Період"] == "Вечір",
            "Завантаженість, %"
        ].iloc[0]
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Клієнтська база", total_clients)
    c2.metric("Середня частота візитів", f"{avg_visits:.1f}")
    c3.metric("Високий ризик відтоку", high_risk)
    c4.metric("Вечірня завантаженість", f"{evening_load:.0f}%")

    st.markdown("### Ключові показники діяльності")

    left, right = st.columns(2)

    with left:
        st.markdown("**Завантаженість за періодами**")
        st.bar_chart(
            occupancy.set_index("Період")["Завантаженість, %"],
            color="#2386C8",
            height=300,
            theme="none"
        )

    with right:
        st.markdown("**Розподіл клієнтів за активністю**")
        st.bar_chart(
            clients["Рівень активності"].value_counts(),
            color="#48A6CE",
            height=300,
            theme="none"
        )

    st.markdown("### Управлінські сигнали")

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
        "Показники сформовано на основі демонстраційного набору даних."
    )


# ==================================================
# 7. АНАЛІЗ КЛІЄНТІВ
# ==================================================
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

    left, right = st.columns(2)

    with left:
        st.markdown("**Рівень активності**")
        st.bar_chart(
            clients["Рівень активності"].value_counts(),
            color="#2386C8",
            theme="none"
        )

    with right:
        st.markdown("**Рівень ризику відтоку**")
        st.bar_chart(
            clients["Ризик відтоку"].value_counts(),
            color="#48A6CE",
            theme="none"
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


# ==================================================
# 8. ЗАВАНТАЖЕНІСТЬ КЛУБУ
# ==================================================
elif page == "Завантаженість клубу":

    section_header(
        "Аналіз завантаженості спортивного клубу",
        "Порівняння попиту за часовими періодами та оцінювання майбутнього навантаження"
    )

    st.markdown("### Поточний розподіл відвідувань")

    st.dataframe(
        occupancy,
        use_container_width=True,
        hide_index=True
    )

    st.bar_chart(
        occupancy.set_index("Період")["Завантаженість, %"],
        color="#2386C8",
        height=300,
        theme="none"
    )

    st.markdown("### Динаміка відвідуваності")

    st.line_chart(
        history.set_index("Дата")["Відвідуваність"],
        color="#2386C8",
        height=280,
        theme="none"
    )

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
        "Прогнозована кількість відвідувачів":
            [round(forecast_value)] * 7
    })

    st.dataframe(
        forecast,
        use_container_width=True,
        hide_index=True
    )

    a, b = st.columns(2)

    a.metric("Середній прогноз на день", f"{forecast_value:.0f}")
    b.metric("MAE на тестовому відрізку", f"{mae:.2f}")

    st.caption(
        "Прогноз побудовано методом ковзного середнього за попередні 7 днів."
    )


# ==================================================
# 9. ТАРИФНІ СЦЕНАРІЇ
# ==================================================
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

        overload = (
            max(0, day_load - 0.90) +
            max(0, evening_load - 0.90)
        )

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

    revenue_min = result_df["Розрахунковий дохід, грн"].min()
    revenue_max = result_df["Розрахунковий дохід, грн"].max()

    if revenue_max == revenue_min:
        result_df["Нормований дохід"] = 1.0
    else:
        result_df["Нормований дохід"] = (
            (result_df["Розрахунковий дохід, грн"] - revenue_min) /
            (revenue_max - revenue_min)
        )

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

    best = result_df.loc[
        result_df["Інтегральна оцінка"].idxmax()
    ]

    st.success(
        f"Найкращий за інтегральною оцінкою сценарій: "
        f"{best['Сценарій']}. "
        f"Оцінка: {best['Інтегральна оцінка']:.3f}."
    )

    st.bar_chart(
        result_df.set_index("Сценарій")["Розрахунковий дохід, грн"],
        color="#2386C8",
        theme="none"
    )

    st.caption(
        "Результати є сценарними розрахунками на основі заданих "
        "параметрів і умовних коефіцієнтів цінової чутливості."
    )


# ==================================================
# 10. МОНІТОРИНГ РЕСУРСІВ
# ==================================================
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
    c3.metric("Працівники зміни", f"{staff}/{required_staff}")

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


# ==================================================
# 11. ЕКСПЕРИМЕНТАЛЬНА ПЕРЕВІРКА
# ==================================================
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

    rmse = np.sqrt(
        np.mean((actual - predicted) ** 2)
    )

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

    st.dataframe(
        comparison,
        use_container_width=True
    )

    st.line_chart(
        comparison,
        height=280,
        theme="none"
    )

    st.markdown("---")
    st.markdown("### 2. Перевірка моделі оцінювання ризику клієнтів")

    risk_counts = clients["Ризик відтоку"].value_counts()

    risk_share = (
        clients["Оцінка ризику"] >= 0.65
    ).mean() * 100

    c1, c2, c3 = st.columns(3)

    c1.metric("Кількість клієнтів", len(clients))

    c2.metric(
        "Середня оцінка ризику",
        f"{clients['Оцінка ризику'].mean():.2f}"
    )

    c3.metric(
        "Частка високого ризику",
        f"{risk_share:.1f}%"
    )

    st.bar_chart(
        risk_counts,
        color="#2386C8",
        theme="none"
    )

    st.caption(
        "Експеримент проведено на синтетичних даних. "
        "Метрики характеризують похибку прогнозу на модельному ряді, "
        "але не підтверджують точність на реальних даних клубу. "
        "Оцінка ризику є правиловим індикатором, тому її якість "
        "потребує перевірки за фактичними випадками відтоку."
    )


# ==================================================
# 12. ПІДВАЛ
# ==================================================
st.markdown("---")

st.caption(
    "SportClub Intelligence | Інтелектуальна система підтримки "
    "прийняття рішень в управлінні спортивним клубом"
)
