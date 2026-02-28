from app.api import discovery

app = FastAPI(
    title="Event Lead Sourcing & Outreach API",
    description="Backend for AI-powered event lead sourcing and personalized outreach.",
    version="0.1.0"
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(discovery.router, prefix="/api")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "0.1.0"}

@app.get("/")
async def root():
    return {"message": "Welcome to the Event Lead Sourcing & Outreach API"}
