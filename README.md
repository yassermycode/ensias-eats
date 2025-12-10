# ENSIAS EATS

#### Video Demo:  https://youtu.be/Zj3TrEw6-Ms

#### Description:

This project is a full-stack web application designed to digitize and optimize the ordering process at the ENSIAS school cafeteria (buvette).

I built this application to solve a persistent logistical bottleneck that occurs during class breaks. Currently, the physical cafeteria suffers from several critical issues:
* **Overcrowding:** Immense queues form during short 15-minute breaks, making it impossible for everyone to get served.
* **Poor Queue Management:** The physical line often devolves into chaos (effectively LIFO instead of FIFO), leading to frustration.
* **Waste and Theft:** There is no accountability; students sometimes order food and never pick it up, or worse, consume food without paying in the confusion.

**The Solution:**
My application allows students to place orders remotely from their dorm rooms or lecture halls and pick them up only when the status is "Ready."

For the cafeteria manager, the system provides an admin dashboard to track incoming orders and ensure payments. Crucially, the system uses the student's unique ID ("Code Apogée") for authentication. This ensures that every order is linked to a specific student, enforcing accountability for payments and order collection.

### Features

* **Robust Role-based Access and Unique Identification:**
    * **Distinct Access Control:** The system implements separate login flows for students and kitchen staff.
    * **Student Login:** Requires the unique "Code Apogée" (University ID), ensuring data integrity and preventing unauthorized users from placing orders.
    * **Staff Login:** Kitchen staff log in using specific staff identifiers, granting them access to their unique management dashboard.

* **Two-Step Ordering Flow:**
    * **Cart Management:** Orders are processed in two clear steps: "Add to Cart" and "Final Checkout." The shopping cart is managed via a temporary Flask session, allowing students to modify quantities or remove items before committing to payment.
    * **Database Commitment:** The final checkout step converts the temporary session items into permanent transaction records in the SQL database.

* **Dynamic User Interface:**
    * **Flash Notifications:** Confirmation messages (success/error) appear directly below the navigation bar for immediate feedback.
    * **Auto-Dismissal:** These messages are automatically dismissed after 5 seconds using custom JavaScript, keeping the interface clean and preventing screen clutter.

### Project Structure

**1. `app.py`**
This is the main controller of the application built with Flask. It contains all the route definitions (`@app.route`) for the student interface (ordering) and the admin dashboard (management). It handles server-side logic, including:
* Checking user sessions and authentication (via Code Apogée).
* Querying the SQL database to insert new orders or update statuses.
* Rendering the appropriate HTML templates based on the user's role.

**2. `templates/`**
This folder contains the HTML files. I used Jinja2 templating to render dynamic data.
* `layout.html`: The base template containing the navbar and footer.
* `index.html`: The main ordering page for students.
* `login.html`: The authentication page requiring the unique Student ID.
* `admin.html`: The dashboard where the cafeteria manager views and updates order statuses.
* `cart.html`: Displays the summary of items the student intends to purchase. It calculates the total price and allows the user to modify quantities before confirming checkout.
* `dashboard.html`: The student's personal hub. Here, they can track the real-time status of their active orders (e.g., checking if their order is "Ready") and view transaction history.
* `register.html`: The account creation page. It collects student information and validates the "Code Apogée" to ensure only verified ENSIAS students can register.

**3. `static/`**
Contains the frontend assets.
* `styles.css`: Custom styling to override Bootstrap defaults and match the school's branding.
* `script.js`: Contains client-side logic, specifically the timer function to automatically hide flash messages after a few seconds.

**4. `buvette.db`**
The SQLite database file storing tables for `users`, `products`, `orders`, and `transactions`.

### Design Choices

#### Technology Stack
* **Backend (Python & Flask):** I chose Flask because it is lightweight and allows for rapid development of routing logic. It integrates seamlessly with SQL via the CS50 library.
* **Frontend (Bootstrap & JavaScript):** To ensure the app is usable on mobile phones (since students will order from their rooms or hallways), I used **Bootstrap** for a responsive mobile-first design. JavaScript is used to enhance the user experience, particularly for handling notifications.
* **Database (SQL):** Relational data storage was non-negotiable for this financial application. I needed to ensure ACID compliance (Atomicity, Consistency, Isolation, Durability) so that a student is never charged for an order that wasn't created.

#### Security & Authentication
Instead of a traditional email/password, I implemented a system based on the **"Code Apogée"**. This was a deliberate design choice to align with the existing university infrastructure. It simplifies the login process for students (who already know their code) while ensuring that the cafeteria manager can identify exactly who placed an order, effectively solving the issue of anonymous theft.

### How to Run

1.  Clone the repository.
2.  Navigate to the project directory: `cd project`
3.  Install dependencies: `pip install -r requirements.txt`
4.  Run the application: `flask run`



    ***Note***: While the project code is entirely my own, I used AI assistance to help check grammar and format this README documentation for clarity.
