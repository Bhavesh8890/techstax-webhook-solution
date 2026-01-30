# TechStax Webhook Listener

This is the solution for the TechStax Developer Assessment Task. It is a Flask application that receives GitHub status events and displays them in a modern, real-time UI.

## Technology Stack

* **Python**: Core programming language.
* **Flask**: Lightweight WSGI web application framework.
* **MongoDB**: NoSQL database for storing event data.
* **PyMongo**: Python driver for MongoDB.
* **HTML5 & CSS3**: Frontend structure and styling.
* **JavaScript (ES6+)**: Frontend logic for polling and dynamic updates.
* **Google Fonts**: "Outfit" font for modern typography.
* **FontAwesome**: Icons for visual representation of events.
* **ngrok**: Secure tunneling to expose local server to GitHub webhooks.

## Setup & Running

1. **Install Dependencies**:

    ```bash
    pip install -r requirements.txt
    ```

2. **Ensure MongoDB is Running**:

    ```bash
    brew services start mongodb-community
    ```

3. **Run the Application**:

    ```bash
    python app.py
    ```

4. **Expose to Internet**:

    ```bash
    ngrok http 5000
    ```
