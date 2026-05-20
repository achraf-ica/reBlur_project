from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from analysis.routers import analyze

app = FastAPI(title="reBlur Analysis API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register the router from the routers folder
app.include_router(analyze.router)

@app.get("/")
def root():
    return {"status": "reBlur backend running"}