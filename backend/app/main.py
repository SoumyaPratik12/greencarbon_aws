from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum
from app.api.workloads import router as workloads_router

app = FastAPI(
    title="GreenShift API",
    description="Carbon-aware workload scheduling and energy optimization platform",
    version="0.2.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(workloads_router)

@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "service": "greenshift-api", "version": "0.2.0"}

@app.get("/api/v1/regions", tags=["Regions"])
async def get_regions():
    return {"regions": [
        {"region_id": "ap-south-1", "name": "Asia Pacific (Mumbai)", "enabled": True},
        {"region_id": "ap-southeast-1", "name": "Asia Pacific (Singapore)", "enabled": True},
    ]}

handler = Mangum(app)
