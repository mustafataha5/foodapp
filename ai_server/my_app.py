from flask import Flask, jsonify, make_response, request
import secrets
import tensorflow as tf
from tensorflow import keras
import numpy as np
from PIL import Image, ImageOps
import io
import linecache

import base64

import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
matplotlib.use('Agg')



print("Starting Flask server")
app = Flask(__name__)
app.config["SECRET_KEY"] = secrets.token_bytes()

# List of ingredient class labels (sorted alphabetically for consistent mapping)
INGREDIENTS = sorted([
    'egg', 'chicken', 'rice', 'tomato', 'cheese', 'potato', 'onion', 'garlic', 'butter', 'corn',
    'lemon', 'cucumber', 'fish', 'pasta', 'spinach', 'ginger', 'parsley', 'carrot', 'cinnamon', 'olives',
    'eggplant', 'mushroom', 'bread', 'beef', 'chocolate', 'apple', 'banana', 'orange', 'broccoli', 'peas'
])

# Load trained models
intgerdients_classifier = keras.models.load_model('saved_models/ingredients_classifier.keras')
meals_classifier = keras.models.load_model('saved_models/meals_classifier.keras')  # This is the MODEL
presonal_model = keras.models.load_model('saved_models/personal_recommender.keras')

# File paths for class label mappings
meals_classes_file = 'data/classes.txt'
meaks_classes_ingredients_file = r'data/ingredients.txt'  # Fixed backslash issue on Windows

@app.route('/')
def index():
    return make_response(jsonify({'message': 'Welcome to the Flask server!'}), 200)

@app.route('/hello', methods=['GET'])
def hello_world():
    return make_response(jsonify({'message': 'Hello, World!'}), 200)

# POST route to classify ingredients from uploaded images
@app.route('/ingredients-classifier', methods=['POST'])
def ingredients_classifier():
    images = request.files.getlist('images')
    if not images:
        return make_response(jsonify({'error': 'No images provided'}), 400)

    results = []
    for image in images:
        try:
            # Preprocess the image
            img = Image.open(io.BytesIO(image.read()))
            img = ImageOps.fit(img, (224, 224))
            img_array = np.array(img)
            img_array = np.expand_dims(img_array, axis=0)

            # Predict using the ingredient classifier
            predictions = intgerdients_classifier.predict(img_array)
            print(f">>>>>>>>>>>>> Predictions: {predictions}")
            
            # Get the class with the highest confidence
            predicted_ingredient_index = np.argmax(predictions, axis=1)
            predicted_ingredients = INGREDIENTS[predicted_ingredient_index[0]]
            print(f">>>>>>>>>>>>> Predicted Ingredient: {predicted_ingredients}")
            
            results.append(predicted_ingredients)
        except Exception as e:
            print(f"Error processing image: {e}")
            return make_response(jsonify({'error': str(e)}), 500)

    return make_response(jsonify({'ingredients': results}), 200)

# Helper function: get ingredients line for a meal class ID
def __get_meal_ingredients(class_id: int):
    try:
        ingredients = linecache.getline(meaks_classes_ingredients_file, class_id + 1).split(',')
        return ingredients
    except Exception as e:
        print(f"Error retrieving ingredients for class {class_id}: {e}")
        return []

# Helper function: get meal name for a class ID
def __get_meal_name(class_id: int):
    try:
        class_name = linecache.getline(meals_classes_file, class_id + 1).replace("_", " ")
        return class_name
    except Exception as e:
        print(f"Error retrieving meal name for class {class_id}: {e}")
        return "Unknown Meal"

# POST route to classify meal types from uploaded images
@app.route('/meals-classifier', methods=['POST'])
def classify_meals():  # Renamed from `meals_classifier` to avoid name conflict with model
    images = request.files.getlist('images')
    if not images:
        return make_response(jsonify({'error': 'No images provided'}), 400)

    results = []

    for image in images:
        try:
            # Preprocess image
            img = Image.open(io.BytesIO(image.read()))
            img = ImageOps.fit(img, (256, 256))
            img_array = np.array(img)
            img_array = np.expand_dims(img_array, axis=0)

            # Predict meal class using the model
            predictions = meals_classifier.predict(img_array)
            predicted_class_index = np.argmax(predictions, axis=1)[0]

            # Map predicted index to meal name and its ingredients
            meal_name = __get_meal_name(predicted_class_index).strip()
            ingredients = [i.strip() for i in __get_meal_ingredients(predicted_class_index) if i.strip()]

            results.append({
                'meal_name': meal_name,
                'ingredients': ingredients
            })
        except Exception as e:
            print(f"Error processing image: {e}")
            return make_response(jsonify({'error': str(e)}), 500)

    return make_response(jsonify({'meals': results}), 200)


@app.route('/personal-recommender', methods=['POST'])
def personal_recommender():
    user_data = request.json
    if not user_data or 'features' not in user_data:
        return make_response(jsonify({'error': 'Invalid input data'}), 400)

    user_features = user_data['features']
    print(f"User Preferences: {user_features}")

    socres = presonal_model.predict(np.array([user_features]))[0].tolist()

    soces = zip(socres, range(len(socres)))
    
    top30 = sorted(soces, key=lambda x: x[0], reverse=True)[:30]
    # New: Return meal ID and name
    recommended_meals = [{
        'meal_id': meal_id,
        'meal_name': __get_meal_name(meal_id).strip()
    } for _, meal_id in top30]

    return make_response(jsonify({'recommended_meals': recommended_meals}), 200)


def cleanup():
    """
    Cleanup function to close any resources if needed.
    Currently, it does nothing but can be extended in the future.
    """
    print("Cleanup function called. No resources to close.")
    sns.reset_orig()  # Reset seaborn settings if used
    plt.clf()  # Clear the current figure
    plt.close()  # Close the current figure to free memory


@app.route('/data-analysis', methods=['POST']) 
def data_analysis():
    """
    An endpoint for performing basic data visualizations from user input.
    Accepts JSON with 'age', 'gender', and 'orders' keys and returns base64-encoded plots.
    """
    def encode_plot(plot):
        """
        Encode a matplotlib/seaborn plot to a base64 string.
        """
        buf = io.BytesIO()
        plot.get_figure().savefig(buf, format='png', bbox_inches='tight')
        buf.seek(0)
        plt.close(plot.get_figure())  # Free up memory
        return base64.b64encode(buf.read()).decode('utf-8')

    def cleanup():
        """
        Clear the current figure.
        """
        plt.clf()
        plt.cla()
        plt.close()

    def get_hist_plot(data, x, label):
        """
        Generate a histogram plot for the given data.
        """
        plot = sns.histplot(data=data, x=x)
        for item in plot.get_xticklabels():
            item.set_rotation(70)
        plt.xlabel(label)
        return plot

    # Get the input JSON
    data = request.json

    age_data = data.get('age', [])
    gender_data = data.get('gender', [])
    orders = data.get('orders', [])

    # Validate input
    if not age_data or not gender_data or not orders:
        return make_response(jsonify({'error': 'Missing age, gender, or orders data'}), 400)

    # Parse orders list: [ [ingredient, age, gender], ... ]
    orders_data = {
        "ingredients": [order[0] for order in orders],
        "age": [order[1] for order in orders],
        "gender": [order[2] for order in orders],
        "male_orders": [order[0] for order in orders if order[2] == 'male'],
        "female_orders": [order[0] for order in orders if order[2] == 'female']
    }

    plots = {}

    # Age distribution histogram
    plot = sns.histplot(age_data, color='blue')
    plots['age_distribution'] = encode_plot(plot)

    # Age distribution pie
    labels = ['young', 'middle-aged', 'old']
    sizes = [
        len([1 for age in age_data if age < 30]) / len(age_data),
        len([1 for age in age_data if 30 <= age < 50]) / len(age_data),
        len([1 for age in age_data if age >= 50]) / len(age_data)
    ]
    fig, ax = plt.subplots()
    ax.pie(sizes, labels=labels, autopct='%1.1f%%')
    plots['age_distribution_pie'] = encode_plot(ax)

    # Gender count plot
    plot = sns.countplot(x=gender_data, palette="pastel")
    plots['gender_distribution'] = encode_plot(plot)

    # Gender pie chart
    labels = ['male', 'female']
    sizes = [
        gender_data.count('male') / len(gender_data),
        gender_data.count('female') / len(gender_data)
    ]
    fig, ax = plt.subplots()
    ax.pie(sizes, labels=labels, autopct='%1.1f%%')
    plots['gender_distribution_pie'] = encode_plot(ax)

    # Gender-Age scatter plot
    fig, ax = plt.subplots()
    ax.scatter(gender_data, age_data)
    ax.set_xlabel('Gender')
    ax.set_ylabel('Age')
    plots['gender_age_scatter'] = encode_plot(ax)

    # Ingredient histogram
    plot = get_hist_plot(orders_data, 'ingredients', 'Ingredients')
    plots['ingredients_hist'] = encode_plot(plot)

    # Ingredients vs Age scatter
    fig, ax = plt.subplots()
    ax.scatter(orders_data['ingredients'], orders_data['age'])
    plt.xticks(rotation=75)
    ax.set_xlabel('Ingredients')
    ax.set_ylabel('Age')
    plots['ingredients_age_scatter'] = encode_plot(ax)

    # Ingredients vs Gender scatter
    fig, ax = plt.subplots()
    ax.scatter(orders_data['ingredients'], orders_data['gender'])
    plt.xticks(rotation=75)
    ax.set_xlabel('Ingredients')
    ax.set_ylabel('Gender')
    plots['ingredients_gender_scatter'] = encode_plot(ax)

    # Male-specific ingredient histogram
    male_data = {'male_orders': orders_data['male_orders']}
    plot = get_hist_plot(male_data, 'male_orders', 'Male Ingredients')
    plots['ingredients_male_hist'] = encode_plot(plot)

    # Female-specific ingredient histogram
    female_data = {'female_orders': orders_data['female_orders']}
    plot = get_hist_plot(female_data, 'female_orders', 'Female Ingredients')
    plots['ingredients_female_hist'] = encode_plot(plot)

    return make_response(jsonify(plots), 200)

# Run the server
if __name__ == '__main__':
    app.run(debug=True)
