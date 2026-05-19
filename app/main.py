from fastapi import FastAPI
import app.models
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1 import auth, books, cart, favorites, orders, admin, users, authors
from app.core.rate_limiter import init_rate_limiting, limiter

app = FastAPI(title="BookStore 2026", version="1.0")
init_rate_limiting(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем все роутеры
app.include_router(auth.router, prefix="/api/v1")
app.include_router(authors.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1") 
app.include_router(books.router, prefix="/api/v1")
app.include_router(cart.router, prefix="/api/v1")
app.include_router(favorites.router, prefix="/api/v1")
app.include_router(orders.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")

# Статические HTML-файлы (сайт)
app.mount("/static", StaticFiles(directory="static", html=True), name="static")

@app.get("/")
async def root():
    return {"message": "BookStore API + Frontend запущен. Откройте http://127.0.0.1:8004/static/index.html"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8004, reload=True)