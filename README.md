# Healthy Eating and Diet Project

## What it does
1. **ML model:** predicts a food's group (9 classes) from nutrients per 100 g.
2. **Diet planner:** calorie target from the Mifflin-St Jeor formula, then a day of Pakistani-style meals scaled to it. This part uses rules, not ML.

## Data
USDA FoodData Central, SR Legacy, April 2018. https://fdc.nal.usda.gov/download-datasets
Licence: CC0 1.0 (public domain).
It is American data. Recipes were written for this project and are not from USDA.

## Run
1. Put the SR Legacy CSV ZIP in this folder.
2. `pip install -r requirements.txt jupyter`
3. Run all cells of `diet_ml.ipynb` (this creates `model.joblib` and `foods.csv`).
4. `streamlit run app.py`

If you train in Colab but run the app on your laptop, rerun the notebook on the laptop, because saved models may not load across library versions.

## Limitations
- Planner gives general estimates for healthy adults, not medical advice. No allergy or vegetarian filter.
- Recipes mix raw and cooked ingredient weights as named; spices are not counted.
- Small recipe set.
- Model groups are our own merge of USDA categories; some USDA categories are excluded.

## AI use disclosure (edit so that it is true)
Claude (Anthropic) wrote the first version of the notebook, app, this README.

## Deployed Live URL
https://diet-planner-ml.streamlit.app/
