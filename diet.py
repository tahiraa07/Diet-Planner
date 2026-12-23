"""Diet logic. Calorie targets and meal plans are rules and formulas, not machine learning."""
import random

ACTIVITY = {'Mostly sitting':1.2, 'Light (1-3 days a week)':1.375, 'Moderate (3-5 days)':1.55, 'Very active (6-7 days)':1.725}
GOALS = {'Lose weight':-500, 'Maintain weight':0, 'Bulk up':300}
SHARE = {'Breakfast':0.25, 'Lunch':0.35, 'Dinner':0.30, 'Snack':0.10}

# name: fdc_id
ING = {'egg':171287, 'onion':170000, 'tomato':170457, 'oil':172336, 'atta (whole wheat flour)':168893, 'yogurt':170886,
 'oats':173904, 'milk (1%)':170872, 'banana':173944, 'almonds':170567, 'chicken breast':171478, 'cooked rice':169757,
 'cooked chickpeas':173757, 'cooked lentils':172421, 'cooked mung dal':174257, 'spinach':168462, 'okra':169260,
 'cucumber':168409, 'potato':170026, 'peas':170419, 'cooked fish':174185, 'cooked beef mince':171794,
 'apple':171688, 'guava':173044, 'dates':171726, 'peanuts':173806, 'garlic':169230, 'ginger':169231}

# meal: [(recipe name, {ingredient: grams for one base serving}, steps)]
RECIPES = {
'Breakfast':[
 ('Anda roti', {'egg':100,'atta (whole wheat flour)':60,'onion':30,'tomato':40,'oil':5},
  ['Knead the atta with water and cook the roti on a dry tawa.','Fry onion and tomato in the oil.','Add beaten eggs and cook until set.']),
 ('Banana oat porridge', {'oats':50,'milk (1%)':250,'banana':100,'almonds':12},
  ['Simmer oats in milk for 5 minutes.','Top with sliced banana and chopped almonds.']),
 ('Chana chaat breakfast bowl', {'cooked chickpeas':180,'yogurt':120,'onion':30,'tomato':60,'cucumber':60},
  ['Chop the vegetables.','Mix with chickpeas and yogurt; add chaat masala to taste.'])],
'Lunch':[
 ('Chicken salan with roti', {'chicken breast':120,'onion':60,'tomato':80,'oil':10,'garlic':5,'ginger':5,'atta (whole wheat flour)':80},
  ['Brown the onion in oil; add garlic and ginger.','Add tomato and spices and cook until soft.','Add chicken and water; simmer until cooked through.','Serve with roti made from the atta.']),
 ('Daal chawal', {'cooked lentils':200,'cooked rice':200,'onion':40,'tomato':40,'oil':8,'cucumber':80},
  ['Heat the lentils with tomato and spices.','Fry the onion in oil and pour over the daal.','Serve with rice and cucumber.']),
 ('Chicken chana pulao', {'chicken breast':100,'cooked rice':180,'cooked chickpeas':80,'onion':50,'oil':8,'yogurt':80},
  ['Brown the onion in oil and add whole spices.','Add chicken and cook through.','Fold in chickpeas and rice; steam on low for 10 minutes.','Serve with yogurt.'])],
'Dinner':[
 ('Palak chicken with roti', {'spinach':150,'chicken breast':100,'onion':50,'oil':8,'atta (whole wheat flour)':60},
  ['Cook onion in oil, then add chicken and spices.','Add chopped spinach and cook until the chicken is done.','Serve with roti.']),
 ('Bhindi with daal and roti', {'okra':150,'onion':50,'oil':8,'cooked mung dal':150,'atta (whole wheat flour)':60},
  ['Fry onion and sliced okra until tender.','Warm the daal with spices.','Serve both with roti.']),
 ('Keema matar with roti', {'cooked beef mince':100,'peas':80,'onion':50,'tomato':70,'oil':5,'atta (whole wheat flour)':60},
  ['Cook onion and tomato in oil with spices.','Add the mince and peas; cover until the peas are soft.','Serve with roti.']),
 ('Fish with aloo and salad', {'cooked fish':130,'potato':200,'oil':10,'cucumber':80,'tomato':80},
  ['Roast or boil the potato.','Cook the fish with lemon and spices until it flakes.','Serve with salad.'])],
'Snack':[
 ('Fruit and yogurt', {'yogurt':150,'apple':100}, ['Chop the apple into the yogurt.']),
 ('Dates and almonds', {'dates':30,'almonds':15}, ['Serve together.']),
 ('Guava and peanuts', {'guava':150,'peanuts':20}, ['Slice the guava; serve with peanuts.'])]}

def calorie_target(age, sex, height_cm, weight_kg, activity, goal):
    """Mifflin-St Jeor. Returns (target, bmi, message). target is None if the app should not give a plan."""
    bmi = weight_kg / (height_cm / 100) ** 2
    if age < 18:
        return None, bmi, 'This app is for adults. Please ask a doctor or dietitian.'
    if goal == 'Lose weight' and bmi < 18.5:
        return None, bmi, 'Your BMI is below 18.5, so this app will not make a weight-loss plan. Please see a doctor.'
    bmr = 10*weight_kg + 6.25*height_cm - 5*age + (5 if sex == 'Male' else -161)
    target = max(bmr*ACTIVITY[activity] + GOALS[goal], 1500 if sex == 'Male' else 1200)
    return round(target), bmi, ''

def nutrition(ingredients, foods):
    """Totals for a recipe. foods is indexed by fdc_id with values per 100 g."""
    cols = ['energy_kcal','protein_g','carbs_g','fat_g']
    return sum(foods.loc[ING[i], cols] * g / 100 for i, g in ingredients.items())

def day_plan(target, foods, seed=0):
    rng, plan = random.Random(seed), []
    for meal, share in SHARE.items():
        name, ingredients, steps = rng.choice(RECIPES[meal])
        scale = min(max(target*share / nutrition(ingredients, foods)['energy_kcal'], 0.5), 2.5)
        scaled = {i: round(g*scale) for i, g in ingredients.items()}
        plan.append((meal, name, scaled, steps, nutrition(scaled, foods)))
    return plan
