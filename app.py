import joblib, pandas as pd, streamlit as st
from pathlib import Path
from diet import ACTIVITY, GOALS, calorie_target, day_plan

st.set_page_config(page_title='Desi Diet Helper', page_icon='🥗', layout='wide')

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;800&family=Nunito+Sans:wght@400;700&display=swap');
.stApp p, .stApp li, .stApp label {font-family:'Nunito Sans',sans-serif}
.stApp h1, .stApp h2, .stApp h3, .big {font-family:'Baloo 2',sans-serif!important}
.hero {background:linear-gradient(120deg,#0F3D30,#1F7A55);border-radius:24px;padding:28px 32px;border-bottom:8px solid #FFB627}
.hero .big {font-size:2.8rem;font-weight:800;color:#fff;line-height:1.1}
.hero p {color:#D9F2E3;margin:6px 0 0;font-size:1.1rem}
.stats {display:flex;flex-wrap:wrap;gap:14px;align-items:stretch;margin:12px 0}
.card {flex:1;min-width:140px;background:#fff;color:#14322A;border-radius:18px;padding:16px 20px;border:1px solid #D5E8DC}
.card .big {font-size:2rem;font-weight:800;display:block}
.thali {width:150px;height:150px;border-radius:50%;border:8px solid #fff;outline:2px solid #C9DDD0;margin:auto}
.dot {display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:6px}
[data-testid="stExpander"] details {background:#fff;border-radius:16px;border-left:6px solid #FFB627}
button[data-baseweb="tab"] p {font-size:1.05rem;font-weight:700}
</style>"""
st.markdown(CSS, unsafe_allow_html=True)

@st.cache_resource
def load():
    return joblib.load('model.joblib'), pd.read_csv('foods.csv').set_index('fdc_id')
saved, foods = load()

def card(label, value, note=''):
    return f'<div class="card">{label}<span class="big">{value}</span>{note}</div>'

def html(text):
    st.markdown(text, unsafe_allow_html=True)

with st.sidebar:
    st.header('Your details')
    age = st.number_input('Age', 10, 90, 21)
    sex = st.radio('Sex (used by the calorie formula)', ['Male','Female'], horizontal=True)
    height = st.slider('Height (cm)', 120, 220, 170)
    weight = st.slider('Weight (kg)', 30, 200, 65)
    activity = st.selectbox('Activity', list(ACTIVITY))
    goal = st.selectbox('Goal', list(GOALS))
    seed = st.number_input('Plan number (change for different meals)', 0, 999, 0)

html('<div class="hero"><div class="big">🥗 Desi Diet Helper</div><p>Pakistani-style meals for your day, and a food group classifier.</p></div>')
st.caption('General information, not medical advice. If you are pregnant, breastfeeding or have a health condition, ask a doctor. Recipes are our own; nutrient values are from USDA.')
plan_tab, food_tab, about_tab = st.tabs(['🍽️ My diet plan', '🔍 Classify a food', '📊 About the model'])

with plan_tab:
    target, bmi, message = calorie_target(age, sex, height, weight, activity, goal)
    band = 'Underweight' if bmi < 18.5 else 'Healthy range' if bmi < 25 else 'Overweight' if bmi < 30 else 'Obese range'
    if target is None:
        html('<div class="stats">' + card('BMI', f'{bmi:.1f}', band if age >= 18 else '') + '</div>')
        st.warning(message)
    else:
        plan = day_plan(target, foods, seed)
        total = sum(p[4] for p in plan)
        html('<div class="stats">' + card('BMI', f'{bmi:.1f}', band) + card('Daily target', f'{target}', 'kcal') + card("Today's plan", f"{total['energy_kcal']:.0f}", 'kcal') + '</div>')

        macros = [('Protein', total['protein_g'], 4, '#1F7A55'), ('Carbs', total['carbs_g'], 4, '#FFB627'), ('Fat', total['fat_g'], 9, '#D6456A')]
        energy = sum(g * k for _, g, k, _ in macros)
        start, stops, legend = 0, [], ''
        for name, g, k, colour in macros:
            end = start + g * k / energy * 100
            stops.append(f'{colour} {start:.1f}% {end:.1f}%')
            legend += f'<div><span class="dot" style="background:{colour}"></span>{name}: <b>{g:.0f} g</b> ({end-start:.0f}%)</div>'
            start = end
        html(f'<div class="stats"><div class="card"><div class="thali" style="background:conic-gradient({",".join(stops)})"></div></div><div class="card"><span class="big">Your macro thali</span>{legend}</div></div>')

        st.subheader('Your meals')
        icons = {'Breakfast':'🍳', 'Lunch':'🍛', 'Dinner':'🌙', 'Snack':'🍎'}
        cols = st.columns(2)
        for n_meal, (meal, name, ingredients, steps, n) in enumerate(plan):
            with cols[n_meal % 2].expander(f"{icons[meal]} {meal}: {name} ({n['energy_kcal']:.0f} kcal)", expanded=True):
                st.markdown('**Ingredients**\n' + ''.join(f'\n- {i}: {g} g' for i, g in ingredients.items()))
                st.markdown('**Method**\n' + ''.join(f'\n{k}. {s}' for k, s in enumerate(steps, 1)))

with food_tab:
    st.write(f"Enter values per 100 g from a food label. Model: {saved['name']}. Leave unknown values empty.")
    cols = st.columns(3)
    values = {f: cols[i % 3].number_input(f, min_value=0.0, value=None) for i, f in enumerate(saved['features'])}
    if st.button('Predict food group', type='primary'):
        if sum(v is not None for v in values.values()) < 4:
            st.warning('Enter at least four values.')
        else:
            x = pd.DataFrame([values], dtype=float)
            probs = pd.Series(saved['model'].predict_proba(x)[0], index=saved['model'].classes_).sort_values(ascending=False)
            st.success(f'Predicted group: {probs.index[0]}')
            st.bar_chart(probs.head(3), color='#1F7A55', horizontal=True)

with about_tab:
    st.subheader('Model comparison')
    if Path('results.csv').exists():
        st.dataframe(pd.read_csv('results.csv'), hide_index=True)
    cols = st.columns(2)
    for i, fig in enumerate(sorted(Path('figures').glob('*.png'))):
        cols[i % 2].image(str(fig), caption=fig.stem.split('_', 1)[1].replace('_', ' ').capitalize())
