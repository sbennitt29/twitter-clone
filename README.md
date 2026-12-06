# Premier League Hub

**Live website:** [https://premier-league-hub-b6tj.onrender.com](https://premier-league-hub-b6tj.onrender.com)

Premier League Hub is an online community for football supporters to follow clubs and interact with other fans. Members can create accounts, publish posts, reply to other users, and build their profiles. The website also features a club directory with 20 Premier League club accounts.

The application is built using FastAPI, SQLite, Jinja2, HTML, and CSS.

## Features for Grading

### Required Features (25 points)

- [ ] **Home Feed (5 points):** Displays posts in reverse chronological order, including the author's name, message, and creation time.
- [ ] **Create Account (5 points):** Allows visitors to register with a unique username and matching passwords.
- [ ] **Login (5 points):** Authenticates users and creates a session cookie upon successful login.
- [ ] **Create Post (5 points):** Allows authenticated members to publish messages.
- [ ] **Logout (5 points):** Ends the current session and removes the session cookie.

### Optional Features

- [ ] **Edit and Delete Posts (5 points):** Members can edit and delete their own posts. Edited posts are marked with an edit timestamp. Ownership is verified on the server.
- [ ] **Profiles (5 points):** Each author's name links to a profile displaying their description and recent posts. Only the owner can edit their description.
- [ ] **Search (5 points):** Visitors can search posts using SQL LIKE and optionally filter results by author. A message is displayed when no results are found.
- [ ] **Pagination (5 points):** The feed displays up to 50 posts per page using SQL LIMIT and OFFSET. Previous and Next controls allow visitors to navigate between pages.
- [ ] **Replies (5 points):** Authenticated members can reply to individual posts. Replies are displayed underneath their corresponding posts.
- [ ] **Markdown (5 points):** Posts and replies support headings, emphasis, links, and code using the markdown-it-py library. Raw HTML is displayed as text rather than executed.

These six optional features are implemented.

### Tests (5 points)

- [ ] **Sign Up, Log In, and Post (1 point):** Verifies that a new member can create an account, log in, and publish a message that appears alongside the correct author.
- [ ] **Rejected Requests (1 point):** Verifies that incorrect passwords are rejected and logged-out visitors cannot publish posts.
- [ ] **SQL Injection (1 point):** Verifies that an attempted SQL injection fails and that legitimate credentials still work.
- [ ] **Repeatable Tests (1 point):** Run pytest twice and verify that both runs pass without modifying the demonstration database.
- [ ] **Catch a Bug (1 point):** Temporarily introduce a bug into the local login route, demonstrate that the tests fail, restore the correct code, and demonstrate that the tests pass.

### Hosting (3 points)

- [ ] Demonstrate the publicly accessible Render website.
- [ ] Verify that the hosted application works independently of the local server.
- [ ] Demonstrate account creation, login, and posting on the hosted website.

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/sbennitt29/twitter-clone.git
cd twitter-clone
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Initialize the database

```bash
python db_create.py
```

This creates `social.db` if it does not already exist. social.db is the actual database that the application reads from and writes to. Database initialization uses the following files:

- `schema.sql` — creates the database tables and initial sample data
- `clubs.sql` — creates the 20 club accounts and their profile descriptions
- `sample_posts.sql` — generates sample football posts for the club accounts

An existing database is preserved rather than replaced.

### 5. Run the server

```bash
python -m uvicorn app:app --reload
```

Open the local website at:

http://127.0.0.1:8000

The application also initializes a missing database automatically when the server starts.

## Running the Tests

Run the automated tests using:

```bash
python -m pytest
```

Each test uses FastAPI's TestClient and a separate temporary SQLite database created using:

```python
app = create_app(tmp_path / "test.db")
```

This ensures that tests are independent and do not modify the actual `social.db` database.

To demonstrate repeatability, run:

```bash
python -m pytest
python -m pytest
```

Both runs should pass all four tests.

To run only the three functionality and security tests:

```bash
python -m pytest test_app.py
```

### Catching a Bug

To demonstrate that the tests detect incorrect behavior, temporarily change the following condition in the login route in `app.py`:

```python
if row[0] == 0:
```

Change it to:

```python
if row[0] == 1:
```

Run:

```bash
python -m pytest test_app.py
```

The tests should fail because the login logic incorrectly accepts invalid credentials and rejects valid credentials.

Restore the original condition and run the tests again to verify that they pass.

This temporary change will remain local and will not be pushed to GitHub or deployed to Render.

## Sample Accounts and Posts

The application automatically creates 20 fictional demonstration club accounts and 124 initial posts when a new database is initialized.

The sample posts include welcome messages, matchday discussions, transfer discussions, and questions for supporters. These posts provide enough content to demonstrate search, profiles, Markdown, replies, and three pages of pagination.

### Demonstration Accounts

The following club accounts can be used during the demonstration:

| Username | Password |
|---|---|
| TottenhamHotspur | tottenham |
| Arsenal | arsenal |
| LiverpoolFC | liverpool |
| ChelseaFC | chelsea |
| ManCity | mancity |

These are demonstration accounts with sample posts.

Visitors can create their own fan accounts through the Join the Community page.

### Recreating Data After a Render Reset

The application is hosted using Render's free hosting service. Because its filesystem is not persistent, locally stored SQLite data may be lost after a restart or redeployment.

If the database is missing, the application automatically recreates it at startup by executing `schema.sql`, `clubs.sql`, and `sample_posts.sql`.

This restores the original club accounts, profile descriptions, and 124 initial posts without requiring manual database setup.

Any fan accounts, additional posts, replies, or profile changes created after initialization may need to be recreated manually.

To recreate a fan account for the demonstration:

1. Select Join the Community
2. Create a new username and password
3. Log in using those credentials
4. Create a post or reply to an existing club post
5. Edit the account's profile description if needed

### Creating a Fresh Local Sample Database

To recreate the original sample data locally without deleting or modifying the existing `social.db` database, run:

```bash
python -c 'from db_create import initialize_database; initialize_database("preview.db")'
```

To run the application using this separate sample database:

```bash
python -c 'import uvicorn; from app import create_app; uvicorn.run(create_app("preview.db"), port=8001)'
```

Open:

http://127.0.0.1:8001

Use a new database filename if `preview.db` already exists and a fresh copy of the sample data is needed.

## Security

- SQL queries use parameterized placeholders to prevent SQL injection
- Session cookies identify authenticated users
- Server-side authentication and ownership checks prevent unauthorized posting, editing, and deletion
- Markdown rendering disables raw HTML interpretation
- Foreign keys maintain relationships between users, posts, and replies

## Technologies Used

- Python
- FastAPI
- SQLite
- Jinja2
- HTML and CSS
- markdown