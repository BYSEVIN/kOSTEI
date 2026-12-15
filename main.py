from fastapi import FastAPI
from fastapi.responses import FileResponse
from interfaces.api import router as api_router

app = FastAPI(title="Kostey API")

app.include_router(api_router)

@app.get("/")
def read_root():
    return {"message": "API is running"}

@app.get("/create_product")
def get_create_product_form():
    return FileResponse("templates/create_product.html")

@app.get("/update_product")
def get_update_product_form():
    return FileResponse("templates/update_product.html")