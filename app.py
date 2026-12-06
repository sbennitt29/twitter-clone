"""Server setup is supplied. Add your routes inside create_app."""
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
import sqlite3
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from db_create import initialize_database
import secrets
from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent


@contextmanager
def connect(request):
    """Use with connect(request) as db to save changes and close the connection."""
    connection = sqlite3.connect(request.app.state.database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def create_app(database_path="social.db"):
    # Initialization waits until the server or TestClient starts this app.
    # Importing this module does not open the normal database.
    @asynccontextmanager
    async def lifespan(app):
        initialize_database(app.state.database_path)
        yield

    app = FastAPI(lifespan=lifespan)
    sessions = {}
    app.state.database_path = Path(database_path).resolve()
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

    def get_current_user(request):
        token = request.cookies.get('session')
        return sessions.get(token)

    def user_context(request):
        return {"current_user": get_current_user(request)}

    templates = Jinja2Templates(
        directory=HERE / "templates",
        context_processors=[user_context]
    )
    markdown = MarkdownIt("commonmark", {"html": False})
    templates.env.filters["markdown"] = markdown.render

    @app.get("/health")
    def health():
        return {"status": "ready"}

    @app.get("/")
    def home(request: Request, search: str = '', author: str = '', page: int = 1):
        page = max(1, page)
        per_page = 50
        offset = (page - 1) * per_page
        with connect(request) as db:
            messages = db.execute("""
                SELECT messages.id, messages.message, users.username,
                    messages.created_at, messages.edited_at,
                    users.is_club, users.display_name
                FROM messages
                JOIN users ON messages.sender_id = users.id
                WHERE messages.message LIKE ? AND users.username LIKE ?
                ORDER BY messages.created_at DESC, messages.id DESC
                LIMIT ? OFFSET ?
            """, [f'%{search}%', f'%{author}%', per_page, offset]).fetchall()
            total = db.execute("""
                SELECT count(*)
                FROM messages
                JOIN users ON messages.sender_id = users.id
                WHERE messages.message LIKE ? AND users.username LIKE ?
            """, [f'%{search}%', f'%{author}%']).fetchone()[0]
            replies = db.execute("""
                SELECT replies.id, replies.message_id, replies.message,
                    replies.created_at, users.username,
                    users.is_club, users.display_name
                FROM replies
                JOIN users ON replies.sender_id = users.id
                ORDER BY replies.created_at ASC, replies.id ASC
            """).fetchall()
        has_previous = page > 1
        has_next = page * per_page < total
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "messages": messages,
                "replies": replies,
                "search": search,
                "author": author,
                "page": page,
                "has_previous": has_previous,
                "has_next": has_next
            }
        )

    @app.get("/login")
    def login(request: Request):
        return templates.TemplateResponse(
            request=request,
            name="login.html"
        )

    @app.post('/login', response_class=HTMLResponse)
    def login_post(request: Request, username: str = Form(''),
                   password: str = Form('')):
        with connect(request) as db:
            row = db.execute(
                'SELECT count(*) FROM users WHERE username = ? AND password = ?',
                [username, password]
            ).fetchone()
        if row[0] == 0:
            return templates.TemplateResponse(
                request=request,
                name='login.html',
                context={'bad_credentials': True}
            )
        response = RedirectResponse('/', status_code=303)
        token = secrets.token_hex(32)
        sessions[token] = username
        response.set_cookie('session', token, httponly=True)
        return response

    @app.get("/logout")
    def logout(request: Request):
        token = request.cookies.get('session')
        sessions.pop(token, None)
        response = RedirectResponse('/', status_code=303)
        response.delete_cookie('session')
        return response

    @app.get("/create_message")
    def create_message(request: Request):
        current_user = get_current_user(request)
        if not current_user:
            return RedirectResponse('/login', status_code=303)
        return templates.TemplateResponse(
            request=request,
            name="create_message.html"
        )

    @app.post('/create_message', response_class=HTMLResponse)
    def create_message_post(request: Request, message: str = Form('')):
        current_user = get_current_user(request)
        if not current_user:
            return RedirectResponse('/login', status_code=303)
        if not message.strip():
            return templates.TemplateResponse(
                request=request,
                name='create_message.html',
                context={'empty_message': True}
            )
        with connect(request) as db:
            row = db.execute(
                'SELECT id FROM users WHERE username = ?',
                [current_user]
            ).fetchone()
            if row is None:
                return RedirectResponse('/login', status_code=303)
            sender_id = row[0]
            db.execute(
                'INSERT INTO messages (sender_id, message) VALUES (?, ?)',
                [sender_id, message]
            )
        return RedirectResponse('/', status_code=303)

    @app.get("/edit_message/{message_id}")
    def edit_message(request: Request, message_id: int):
        current_user = get_current_user(request)
        if not current_user:
            return RedirectResponse('/login', status_code=303)
        with connect(request) as db:
            message = db.execute("""
                SELECT messages.id, messages.message, users.username
                FROM messages
                JOIN users ON messages.sender_id = users.id
                WHERE messages.id = ?
            """, [message_id]).fetchone()
        if message is None:
            return HTMLResponse("Post not found.", status_code=404)
        if current_user != message['username']:
            return HTMLResponse("You cannot edit another user's post.", status_code=403)
        return templates.TemplateResponse(
            request=request,
            name="edit_message.html",
            context={"message": message}
        )

    @app.post("/edit_message/{message_id}", response_class=HTMLResponse)
    def edit_message_post(request: Request, message_id: int, message: str = Form('')):
        current_user = get_current_user(request)
        if not current_user:
            return RedirectResponse('/login', status_code=303)
        with connect(request) as db:
            original = db.execute("""
                SELECT messages.id, messages.message, users.username
                FROM messages
                JOIN users ON messages.sender_id = users.id
                WHERE messages.id = ?
            """, [message_id]).fetchone()
            if original is None:
                return HTMLResponse("Post not found.", status_code=404)
            if current_user != original['username']:
                return HTMLResponse("You cannot edit another user's post.", status_code=403)
            if not message.strip():
                return templates.TemplateResponse(
                    request=request,
                    name="edit_message.html",
                    context={"message": original, "empty_message": True}
                )
            db.execute("""
                UPDATE messages
                SET message = ?, edited_at = current_timestamp
                WHERE id = ?
            """, [message, message_id])
        return RedirectResponse('/', status_code=303)

    @app.post("/delete_message/{message_id}")
    def delete_message(request: Request, message_id: int):
        current_user = get_current_user(request)
        if not current_user:
            return RedirectResponse('/login', status_code=303)
        with connect(request) as db:
            original = db.execute("""
                SELECT messages.id, users.username
                FROM messages
                JOIN users ON messages.sender_id = users.id
                WHERE messages.id = ?
            """, [message_id]).fetchone()
            if original is None:
                return HTMLResponse("Post not found.", status_code=404)
            if current_user != original['username']:
                return HTMLResponse("You cannot delete another user's post.", status_code=403)
            db.execute(
                'DELETE FROM messages WHERE id = ?',
                [message_id]
            )
        return RedirectResponse('/', status_code=303)

    @app.get("/profile/{username}")
    def profile(request: Request, username: str):
        with connect(request) as db:
            user = db.execute("""
                SELECT id, username, description, is_club, display_name
                FROM users
                WHERE username = ?
            """, [username]).fetchone()
            if not user:
                return HTMLResponse("User not found.", status_code=404)
            messages = db.execute("""
                SELECT id, message, created_at, edited_at
                FROM messages
                WHERE sender_id = ?
                ORDER BY created_at DESC, id DESC
                LIMIT 20
                """, [user['id']]).fetchall()
            post_count = db.execute(
                'SELECT count(*) FROM messages WHERE sender_id = ?',
                [user['id']]
            ).fetchone()[0]
            replies = db.execute("""
                SELECT replies.id, replies.message_id, replies.message,
                    replies.created_at, users.username,
                    users.is_club, users.display_name
                FROM replies
                JOIN users ON replies.sender_id = users.id
                ORDER BY replies.created_at ASC, replies.id ASC
            """).fetchall()
        return templates.TemplateResponse(
            request=request,
            name="profile.html",
            context={
                "user": user,
                "messages": messages,
                "replies": replies,
                "post_count": post_count
            }
        )

    @app.get("/clubs")
    def clubs(request: Request):
        with connect(request) as db:
            clubs = db.execute("""
                SELECT username, display_name, description
                FROM users
                WHERE is_club = 1
                ORDER BY display_name
            """).fetchall()
        return templates.TemplateResponse(
            request=request,
            name="clubs.html",
            context={"clubs": clubs}
        )

    @app.get("/edit_profile")
    def edit_profile(request: Request):
        current_user = get_current_user(request)
        if not current_user:
            return RedirectResponse('/login', status_code=303)
        with connect(request) as db:
            user = db.execute(
                'SELECT username, description FROM users WHERE username = ?',
                [current_user]
            ).fetchone()
        return templates.TemplateResponse(
            request=request,
            name="edit_profile.html",
            context={"user": user}
        )

    @app.post("/edit_profile")
    def edit_profile_post(request: Request, description: str = Form('')):
        current_user = get_current_user(request)
        if not current_user:
            return RedirectResponse('/login', status_code=303)
        with connect(request) as db:
            db.execute(
                'UPDATE users SET description = ? WHERE username = ?',
                [description, current_user]
            )
        return RedirectResponse(
            request.url_for('profile', username=current_user),
            status_code=303
        )

    @app.post("/reply/{message_id}")
    def reply_post(request: Request, message_id: int, message: str = Form('')):
        current_user = get_current_user(request)
        if not current_user:
            return RedirectResponse('/login', status_code=303)
        if not message.strip():
            return RedirectResponse('/', status_code=303)
        with connect(request) as db:
            original = db.execute(
                'SELECT id FROM messages WHERE id = ?',
                [message_id]
            ).fetchone()
            if original is None:
                return HTMLResponse("Post not found.", status_code=404)
            row = db.execute(
                'SELECT id FROM users WHERE username = ?',
                [current_user]
            ).fetchone()
            if row is None:
                return RedirectResponse('/login', status_code=303)
            sender_id = row['id']
            db.execute(
                'INSERT INTO replies (message_id, sender_id, message) VALUES (?, ?, ?)',
                [message_id, sender_id, message]
            )
        return RedirectResponse('/', status_code=303)

    @app.get("/create_user")
    def create_user(request: Request):
        return templates.TemplateResponse(
            request=request,
            name="create_user.html"
        )

    @app.post('/create_user', response_class=HTMLResponse)
    def create_user_post(request: Request, username: str = Form(''),
                         password: str = Form(''), confirm: str = Form('')):
        if not username.strip() or not password or not confirm:
            return templates.TemplateResponse(
                request=request,
                name='create_user.html',
                context={'missing_fields': True}
            )
        if password != confirm:
            return templates.TemplateResponse(
                request=request,
                name='create_user.html',
                context={'password_mismatch': True}
            )
        with connect(request) as db:
            row = db.execute(
                'SELECT count(*) FROM users WHERE username = ?',
                [username]
            ).fetchone()
            if row[0] > 0:
                return templates.TemplateResponse(
                    request=request,
                    name='create_user.html',
                    context={'username_taken': True}
                )
            db.execute(
                'INSERT INTO users (username, password) VALUES (?, ?)',
                [username, password]
            )
        return templates.TemplateResponse(
            request=request,
            name='create_user.html',
            context={'user_created': True}
        )

    return app


app = create_app()
