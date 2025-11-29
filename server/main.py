from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from middlewares.exception_handlers import catch_exceptions_middleware
from routers.upload_pdfs import router as upload_router
from routers.chat import router as chat_router

app = FastAPI(title="Medical Assistant API", version="1.0.0", description="API for a medical assistant application.")

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# middleware exception handlers
app.middleware("http")(catch_exceptions_middleware)

# routers
app.include_router(upload_router, prefix="/api")
app.include_router(chat_router, prefix="/api")

