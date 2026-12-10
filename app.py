
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Sports Club DSS",
    page_icon="🏋️",
    layout="wide"
)

# -------------------------------
# DATA GENERATION
# -------------------------------

@st.cache_data
def load_data():
    np.random.seed(42)

    clients = pd.DataFrame({
        "Клієнт": [f"Клієнт {i}" for i in range(1, 101)],
        "Відвідування за місяць": np.random.randint(1, 25, 100),
        "Днів після останнього візиту": np.random.randint(0, 46, 100),
        "Тип абонемента": np.random.choice(
            ["Денний", "Вечірній", "Повний"],
            100
        )
    })

    clients["Рівень активності"] = np.where(
        clients["Відвідування за місяць"] >= 12,
        "Високий",
        np.where(
            clients["Відвідування за місяць"] >= 6,
            "Середній",
            "Низький"
        )
    )

    clients["Ризик втрати клієнта"] = np.where(
        clients["Днів після останнього візиту"] >= 30,
        "Високий",
        np.where(
            clients["Днів після останнього візиту"] >= 14,
            "Середній",
            "Низький"
        )
    )

    occupancy = pd.DataFrame({
        "Період": ["Ранок", "День", "Вечір"],
        "Відвідуваність": [35, 48, 88],
        "Місткість": [100, 100, 100]
    })

    return clients, occupancy


clients, occupancy = load_data()

# -------------------------------
# HEADER
# -------------------------------

st.title("Інтелектуальна система підтримки прийняття рішень")
st.subheader("Управління спортивним клубом")

st.caption(
    "Аналітика клієнтів, завантаженості, тарифів та ресурсів клубу"
)

# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("Панель керування")

section = st.sidebar.radio(
    "Оберіть розділ:",
    [
        "Загальний огляд",
        "Аналіз клієнтів",
        "Завантаженість клубу",
        "Тарифні сценарії",
        "Ресурси клубу"
    ]
)

# -------------------------------
# GENERAL OVERVIEW
# -------------------------------

if section == "Загальний огляд":

    st.header("Основні показники діяльності клубу")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Кількість клієнтів", "100")
    c2.metric("Середня відвідуваність", "11,8")
    c3.metric("Активні клієнти", "72")
    c4.metric("Завантаженість увечері", "88%")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Завантаженість за періодами")
        st.bar_chart(
            occupancy.set_index("Період")["Відвідуваність"]
        )

    with right:
        st.subheader("Розподіл клієнтів за активністю")
        activity = clients["Рівень активності"].value_counts()
        st.bar_chart(activity)

    st.info(
        "Попередній аналітичний висновок: вечірній період "
        "характеризується найвищим рівнем завантаженості. "
        "Доцільно оцінити можливість перерозподілу частини "
        "попиту на денні години."
    )

# -------------------------------
# CLIENT ANALYSIS
# -------------------------------

elif section == "Аналіз клієнтів":

    st.header("Аналіз активності клієнтів")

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
        "Високий ризик втрати",
        int((clients["Ризик втрати клієнта"] == "Високий").sum())
    )

    st.subheader("Інформація про клієнтів")

    risk_filter = st.selectbox(
        "Фільтр за ризиком:",
        ["Усі", "Високий", "Середній", "Низький"]
    )

    filtered = clients.copy()

    if risk_filter != "Усі":
        filtered = filtered[
            filtered["Ризик втрати клієнта"] == risk_filter
        ]

    st.dataframe(filtered, use_container_width=True)

    st.subheader("Розподіл клієнтів за ризиком")

    st.bar_chart(
        clients["Ризик втрати клієнта"].value_counts()
    )

# -------------------------------
# OCCUPANCY ANALYSIS
# -------------------------------

elif section == "Завантаженість клубу":

    st.header("Аналіз завантаженості спортивного клубу")

    st.dataframe(occupancy, use_container_width=True)

    st.bar_chart(
        occupancy.set_index("Період")[["Відвідуваність", "Місткість"]]
    )

    st.subheader("Оцінка завантаженості")

    for _, row in occupancy.iterrows():
        value = row["Відвідуваність"] / row["Місткість"]

        st.write(f'{row["Період"]}: {value:.0%}')
        st.progress(float(value))

    st.warning(
        "Вечірній період має найвище завантаження. "
        "Потрібно оцінити можливість оптимізації розподілу клієнтів."
    )

# -------------------------------
# TARIFF SCENARIOS
# -------------------------------

elif section == "Тарифні сценарії":

    st.header("Моделювання тарифних сценаріїв")

    st.write(
        "Порівняння варіантів зміни вартості денного "
        "та вечірнього абонементів."
    )

    st.subheader("Вхідні параметри")

    col1, col2 = st.columns(2)

    with col1:
        day_price = st.number_input(
            "Ціна денного абонемента, грн",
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

    with col2:
        evening_price = st.number_input(
            "Ціна вечірнього абонемента, грн",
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

    capacity = st.number_input(
        "Гранична місткість клубу за період",
        min_value=20,
        max_value=300,
        value=100
    )

    st.divider()

    # Scenario calculations

    scenarios = [
        ("Базовий", 1.00, 1.00),
        ("Стимулювання денного попиту", 0.90, 1.00),
        ("Перерозподіл навантаження", 0.90, 0.95),
        ("Підвищення вечірнього тарифу", 1.00, 1.10)
    ]

    results = []

    for name, day_factor, evening_factor in scenarios:

        new_day_clients = min(
            capacity,
            day_clients * (1 + (1 - day_factor) * 1.5)
        )

        new_evening_clients = min(
            capacity,
            evening_clients * (1 - (evening_factor - 1) * 1.5)
        )

        revenue = (
            new_day_clients * day_price * day_factor
            + new_evening_clients * evening_price * evening_factor
        )

        day_load = new_day_clients / capacity
        evening_load = new_evening_clients / capacity

        balance = (
            1 - abs(day_load - evening_load)
        )

        resource_penalty = max(
            0, day_load - 0.90
        ) + max(
            0, evening_load - 0.90
        )

        results.append({
            "Сценарій": name,
            "Денна ціна": day_price * day_factor,
            "Вечірня ціна": evening_price * evening_factor,
            "Розрахунковий дохід": round(revenue, 2),
            "Денне завантаження": round(day_load * 100, 1),
            "Вечірнє завантаження": round(evening_load * 100, 1),
            "Баланс": round(balance * 100, 1),
            "Перевантаження": round(resource_penalty * 100, 1)
        })

    results_df = pd.DataFrame(results)

    # Normalized multi-criteria evaluation

    revenue_min = results_df["Розрахунковий дохід"].min()
    revenue_max = results_df["Розрахунковий дохід"].max()

    revenue_range = max(revenue_max - revenue_min, 1)

    results_df["Оцінка доходу"] = (
        results_df["Розрахунковий дохід"] - revenue_min
    ) / revenue_range

    results_df["Комплексна оцінка"] = (
        0.50 * results_df["Оцінка доходу"]
        + 0.30 * results_df["Баланс"] / 100
        + 0.20 * (1 - results_df["Перевантаження"] / 100)
    )

    results_df["Комплексна оцінка"] = (
        results_df["Комплексна оцінка"] * 100
    ).round(2)

    st.subheader("Порівняння сценаріїв")

    st.dataframe(
        results_df,
        use_container_width=True,
        hide_index=True
    )

    best = results_df.loc[
        results_df["Комплексна оцінка"].idxmax()
    ]

    st.success(
        f'Найкращий за комплексною оцінкою сценарій: '
        f'{best["Сценарій"]}'
    )

    st.metric(
        "Комплексна оцінка",
        f'{best["Комплексна оцінка"]:.2f} зі 100'
    )

    st.bar_chart(
        results_df.set_index("Сценарій")["Комплексна оцінка"]
    )

    st.caption(
        "Результати є модельними розрахунками на основі "
        "заданих параметрів, а не фактичними фінансовими "
        "результатами спортивного клубу."
    )

# -------------------------------
# RESOURCE MONITORING
# -------------------------------

elif section == "Ресурси клубу":

    st.header("Моніторинг ресурсів спортивного клубу")

    st.subheader("Параметри ресурсного забезпечення")

    electricity = st.select_slider(
        "Забезпеченість електроенергією",
        options=["Критична", "Низька", "Середня", "Висока"],
        value="Висока"
    )

    water = st.select_slider(
        "Забезпеченість водою",
        options=["Критична", "Низька", "Середня", "Висока"],
        value="Висока"
    )

    staff = st.slider(
        "Кількість працівників у зміні",
        min_value=1,
        max_value=20,
        value=5
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Електроенергія", electricity)
    col2.metric("Водопостачання", water)
    col3.metric("Працівники", staff)

    if electricity == "Критична" or water == "Критична":
        st.error(
            "Критичний рівень забезпечення ресурсами. "
            "Необхідно переглянути режим роботи клубу."
        )

    elif electricity == "Низька" or water == "Низька":
        st.warning(
            "Низький рівень забезпечення ресурсами. "
            "Рекомендується оптимізувати навантаження."
        )

    else:
        st.success(
            "Поточний рівень ресурсного забезпечення "
            "не має критичних обмежень."
        )

    if staff < 3:
        st.warning(
            "Недостатня кількість працівників для "
            "забезпечення стабільної роботи клубу."
        )

# -------------------------------
# FOOTER
# -------------------------------

st.divider()

st.caption(
    "Інтелектуальна система підтримки прийняття рішень "
    "в управлінні спортивним клубом"
)
