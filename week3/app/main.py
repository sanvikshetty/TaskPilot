import logging
import os
import time
from collections import defaultdict, deque
from math import ceil
from fastapi import Depends, FastAPI, HTTPException, Query, Response, WebSocket, WebSocketDisconnect
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, or_, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db
from .security import create_access_token, hash_password, read_access_token, verify_password

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO").upper(),
                    format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("taskpilot")

Base.metadata.create_all(bind=engine)
app = FastAPI(title="TaskPilot SaaS API", version="2.0.0",
              description="TaskPilot full-stack publishing app with JWT authentication, REST endpoints, live WebSocket updates and monitoring.")
app.mount("/app", StaticFiles(directory="week4/web", html=True), name="web")
bearer = HTTPBearer(auto_error=False)
_rate_buckets = defaultdict(deque)
_request_count = 0
_error_count = 0


class LiveUpdates:
    """Small in-process WebSocket broadcaster for live activity updates."""

    def __init__(self):
        self.connections = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.connections.discard(websocket)

    async def publish(self, event: dict):
        disconnected = []
        for connection in self.connections:
            try:
                await connection.send_json(event)
            except Exception:
                disconnected.append(connection)
        for connection in disconnected:
            self.disconnect(connection)


live_updates = LiveUpdates()
RATE_LIMIT = int(os.getenv("RATE_LIMIT", "60"))
RATE_WINDOW = 60


@app.middleware("http")
async def rate_limit(request, call_next):
    now = time.monotonic()
    client = request.client.host if request.client else "unknown"
    bucket = _rate_buckets[client]
    while bucket and now - bucket[0] > RATE_WINDOW:
        bucket.popleft()
    if len(bucket) >= RATE_LIMIT:
        return Response(content='{"detail":"Rate limit exceeded"}', status_code=429,
                        media_type="application/json", headers={"Retry-After": str(RATE_WINDOW)})
    bucket.append(now)
    started = time.perf_counter()
    response = await call_next(request)
    elapsed = (time.perf_counter() - started) * 1000
    global _request_count, _error_count
    _request_count += 1
    if response.status_code >= 500:
        _error_count += 1
    logger.info("%s %s status=%s duration_ms=%.2f",
                request.method, request.url.path, response.status_code, elapsed)
    return response


def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                 db: Session = Depends(get_db)):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Bearer token required")
    user_id = read_access_token(credentials.credentials)
    user = db.query(models.User).filter(models.User.id == user_id).first() if user_id else None
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user


def find_post(db: Session, post_id: int):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


@app.get("/", tags=["health"])
def root():
    return {"service": "TaskPilot Blog API", "docs": "/docs", "status": "running"}


@app.get("/health/live", tags=["health"])
def liveness():
    return {"status": "alive"}


@app.get("/health/ready", tags=["health"])
def readiness(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception:
        logger.exception("Readiness check failed")
        raise HTTPException(status_code=503, detail="Database unavailable")


@app.get("/metrics", tags=["monitoring"])
def metrics():
    body = (
        "# HELP taskpilot_http_requests_total Total HTTP requests handled.\n"
        "# TYPE taskpilot_http_requests_total counter\n"
        f"taskpilot_http_requests_total {_request_count}\n"
        "# HELP taskpilot_http_server_errors_total Total HTTP 5xx responses.\n"
        "# TYPE taskpilot_http_server_errors_total counter\n"
        f"taskpilot_http_server_errors_total {_error_count}\n"
    )
    return Response(content=body, media_type="text/plain; version=0.0.4")


@app.websocket("/ws/updates")
async def websocket_updates(websocket: WebSocket):
    await live_updates.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        live_updates.disconnect(websocket)


@app.post("/auth/register", response_model=schemas.UserOut, status_code=201, tags=["authentication"])
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    user = models.User(username=payload.username, email=payload.email.lower(),
                       password_hash=hash_password(payload.password))
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Username or email is already registered")
    return user


@app.post("/auth/login", response_model=schemas.Token, tags=["authentication"])
def login(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(
        or_(models.User.username == payload.username, models.User.email == payload.email.lower())
    ).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect username/email or password")
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}


@app.get("/users/me", response_model=schemas.UserOut, tags=["users"])
def get_me(user: models.User = Depends(current_user)):
    return user


@app.post("/posts", response_model=schemas.PostOut, status_code=201, tags=["posts"])
async def create_post(payload: schemas.PostCreate, db: Session = Depends(get_db), user=Depends(current_user)):
    post = models.Post(title=payload.title.strip(), content=payload.content.strip(), author_id=user.id)
    db.add(post)
    db.commit()
    db.refresh(post)
    await live_updates.publish({"type": "post.created", "post_id": post.id, "title": post.title})
    return post


@app.get("/posts", response_model=schemas.PageOfPosts, tags=["posts"])
def list_posts(page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
               search: str | None = Query(None, max_length=100), db: Session = Depends(get_db)):
    query = db.query(models.Post)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(models.Post.title.ilike(term), models.Post.content.ilike(term)))
    total = query.count()
    posts = query.order_by(models.Post.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {"items": posts, "page": page, "page_size": page_size, "total": total,
            "pages": ceil(total / page_size) if total else 0}


@app.get("/posts/{post_id}", response_model=schemas.PostOut, tags=["posts"])
def get_post(post_id: int, db: Session = Depends(get_db)):
    return find_post(db, post_id)


@app.patch("/posts/{post_id}", response_model=schemas.PostOut, tags=["posts"])
def update_post(post_id: int, payload: schemas.PostUpdate, db: Session = Depends(get_db),
                user=Depends(current_user)):
    post = find_post(db, post_id)
    if post.author_id != user.id:
        raise HTTPException(status_code=403, detail="You can only edit your own posts")
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(post, field, value.strip())
    db.commit()
    db.refresh(post)
    return post


@app.delete("/posts/{post_id}", status_code=204, tags=["posts"])
def delete_post(post_id: int, db: Session = Depends(get_db), user=Depends(current_user)):
    post = find_post(db, post_id)
    if post.author_id != user.id:
        raise HTTPException(status_code=403, detail="You can only delete your own posts")
    db.delete(post)
    db.commit()
    return Response(status_code=204)


@app.post("/posts/{post_id}/comments", response_model=schemas.CommentOut, status_code=201, tags=["comments"])
def add_comment(post_id: int, payload: schemas.CommentCreate, db: Session = Depends(get_db),
                user=Depends(current_user)):
    find_post(db, post_id)
    comment = models.Comment(content=payload.content.strip(), post_id=post_id, author_id=user.id)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@app.get("/posts/{post_id}/comments", response_model=list[schemas.CommentOut], tags=["comments"])
def list_comments(post_id: int, db: Session = Depends(get_db)):
    find_post(db, post_id)
    return db.query(models.Comment).filter(models.Comment.post_id == post_id).order_by(models.Comment.created_at).all()


@app.post("/posts/{post_id}/like", status_code=201, tags=["likes"])
def like_post(post_id: int, db: Session = Depends(get_db), user=Depends(current_user)):
    find_post(db, post_id)
    if db.query(models.Like).filter_by(post_id=post_id, user_id=user.id).first():
        raise HTTPException(status_code=409, detail="You have already liked this post")
    db.add(models.Like(post_id=post_id, user_id=user.id))
    db.commit()
    return {"message": "Post liked"}


@app.delete("/posts/{post_id}/like", status_code=204, tags=["likes"])
def unlike_post(post_id: int, db: Session = Depends(get_db), user=Depends(current_user)):
    like = db.query(models.Like).filter_by(post_id=post_id, user_id=user.id).first()
    if like is None:
        raise HTTPException(status_code=404, detail="Like not found")
    db.delete(like)
    db.commit()
    return Response(status_code=204)


@app.get("/posts/{post_id}/likes", tags=["likes"])
def count_likes(post_id: int, db: Session = Depends(get_db)):
    find_post(db, post_id)
    total = db.query(func.count(models.Like.id)).filter(models.Like.post_id == post_id).scalar()
    return {"post_id": post_id, "likes": total}
