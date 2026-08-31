# Flash Dish 🍳

#### Description: 
Flash Dish is a smart web application designed to help users minimize food waste and answer the eternal question: "What should I cook today?". By keeping track of the ingredients currently available in your pantry, Flash Dish connects to a powerful culinary database to suggest recipes you can make right now.

## 🛠 Tech Stack
* **Backend:** Python, Flask
* **Database:** SQLite (with `flask_session`)
* **Frontend:** HTML5, CSS3 (Bootstrap 5), Vanilla JavaScript
* **External APIs:** Spoonacular API
* **Security:** Werkzeug (Password Hashing), Python-dotenv (Environment Variables)

## ✨ Core Features
1. **Secure Authentication:** Users can register and log in securely. Passwords are hashed before being stored in the database.
2. **Virtual Pantry:** Users can add or remove ingredients they currently own. The database tracks each user's unique pantry.
3. **Smart Recipe Finder:** Using the Spoonacular API, the app cross-references the user's pantry with thousands of recipes, returning the best matches (showing both owned and missing ingredients).
4. **Real-time Filtering:** A client-side JavaScript search bar allows users to instantly filter their saved ingredients without reloading the page.

## 📂 File Structure
* `app.py`: The core of the application. It contains all the Flask routes (`/login`, `/register`, `/items`, `/cook`, etc.) and the backend logic.
* `flash.db`: The SQLite database containing `users` and `items` tables.
* `templates/`: Contains all the Jinja2 HTML templates.
  * `layout.html`: The base template containing the navigation bar and Bootstrap setup.
  * `cook.html`, `items.html`, `index.html`: Dynamic pages for user interaction.
* `static/`: Contains local CSS, images, and JavaScript files for DOM manipulation.
* `.env`: (Ignored by Git) Stores the secret API key.

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/VincenzoIannuzzo/FLASH-DISH-](https://github.com/VincenzoIannuzzo/FLASH-DISH-)
   cd FLASH-DISH-
   ```

2. **Install dependencies:**
   Ensure you have Python installed, then run:
   ```bash
   pip install Flask Flask-Session requests python-dotenv werkzeug
   ```
   *(Note: You can also create a requirements.txt file for easier installation).*

3. **Set up environment variables:**
   Create a `.env` file in the root directory and add your Spoonacular API key:
   ```env
   API_KEY=your_actual_api_key_here
   ```

4. **Run the application:**
   ```bash
   flask run
   ```

## Some views from the web app: 

#### Register page 
![Register page](static/images/Register.png)

#### Login page
![Login page](static/images/Login.png)

#### Homepage 
![Homepage](static/images/Homepage.png)

#### Add page
You can add into the pantry or get from it 
![Add page](static/images/Add.png)

#### Generate page 
![Generate page](static/images/Generate.png)

#### Recipe list page 
![Recipe list page](static/images/recipe_list.png)

#### Recipe view
![Recipe view page](static/images/recipe.png)
