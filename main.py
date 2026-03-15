"""
FastAPI - Contoh Lengkap dari Scratch
======================================
Struktur nyata: CRUD + filtering + validasi + error handling

Install dulu:
    pip install fastapi uvicorn

Jalankan:
    uvicorn main:app --reload

Buka docs:
    http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# ─── 1. Inisialisasi App ──────────────────────────────────────────────────────

app = FastAPI(
    title="Produk API",
    description="Contoh CRUD API dengan FastAPI",
    version="1.0.0",
)

# ─── 2. "Database" sementara (pakai dict, nanti bisa ganti SQLAlchemy) ────────

db: dict[int, dict] = {
    1: {"id": 1, "nama": "Laptop",  "harga": 15000000, "stok": 10, "kategori": "elektronik"},
    2: {"id": 2, "nama": "Mouse",   "harga":   250000, "stok": 50, "kategori": "elektronik"},
    3: {"id": 3, "nama": "Meja",    "harga":  2000000, "stok":  5, "kategori": "furnitur"},
}
next_id = 4   # counter ID sederhana

# ─── 3. Schema (Pydantic) ─────────────────────────────────────────────────────
#
# FastAPI pakai Pydantic untuk:
#   - Validasi input otomatis
#   - Dokumentasi otomatis di /docs
#   - Serialisasi response

class ProdukBase(BaseModel):
    nama:      str             = Field(..., min_length=1, max_length=100, example="Keyboard")
    harga:     float           = Field(..., gt=0, example=500000)
    stok:      int             = Field(..., ge=0, example=20)
    kategori:  str             = Field(..., example="elektronik")

class ProdukCreate(ProdukBase):
    """Schema untuk membuat produk baru — sama persis dengan Base."""
    pass

class ProdukUpdate(BaseModel):
    """Schema untuk update — semua field opsional (partial update)."""
    nama:     Optional[str]   = Field(None, min_length=1)
    harga:    Optional[float] = Field(None, gt=0)
    stok:     Optional[int]   = Field(None, ge=0)
    kategori: Optional[str]   = None

class ProdukResponse(ProdukBase):
    """Schema untuk response — tambah field id."""
    id: int

class ResponseList(BaseModel):
    """Wrapper response list."""
    total:  int
    data:   list[ProdukResponse]

# ─── 4. Endpoints ─────────────────────────────────────────────────────────────

# GET /produk — list semua, dengan optional filtering
@app.get("/produk", response_model=ResponseList, tags=["Produk"])
def list_produk(
    kategori: Optional[str]   = Query(None,  description="Filter berdasarkan kategori"),
    harga_min: Optional[float] = Query(None,  description="Harga minimum"),
    harga_max: Optional[float] = Query(None,  description="Harga maksimum"),
    q:         Optional[str]   = Query(None,  description="Cari berdasarkan nama"),
):
    """
    Ambil semua produk. Bisa difilter dengan query parameters:
    - **kategori**: filter by kategori
    - **harga_min / harga_max**: filter range harga
    - **q**: search nama produk
    """
    hasil = list(db.values())

    # Filtering
    if kategori:
        hasil = [p for p in hasil if p["kategori"] == kategori]
    if harga_min is not None:
        hasil = [p for p in hasil if p["harga"] >= harga_min]
    if harga_max is not None:
        hasil = [p for p in hasil if p["harga"] <= harga_max]
    if q:
        hasil = [p for p in hasil if q.lower() in p["nama"].lower()]

    return {"total": len(hasil), "data": hasil}


# GET /produk/{id} — ambil satu produk
@app.get("/produk/{produk_id}", response_model=ProdukResponse, tags=["Produk"])
def get_produk(produk_id: int):
    """Ambil detail satu produk berdasarkan ID."""
    if produk_id not in db:
        raise HTTPException(status_code=404, detail=f"Produk ID {produk_id} tidak ditemukan")
    return db[produk_id]


# POST /produk — buat produk baru
@app.post("/produk", response_model=ProdukResponse, status_code=201, tags=["Produk"])
def create_produk(body: ProdukCreate):
    """
    Buat produk baru.
    FastAPI otomatis validasi body sesuai schema ProdukCreate.
    """
    global next_id
    produk = {"id": next_id, **body.model_dump()}
    db[next_id] = produk
    next_id += 1
    return produk


# PUT /produk/{id} — update produk (partial)
@app.put("/produk/{produk_id}", response_model=ProdukResponse, tags=["Produk"])
def update_produk(produk_id: int, body: ProdukUpdate):
    """
    Update sebagian field produk.
    Field yang tidak dikirim tidak akan berubah.
    """
    if produk_id not in db:
        raise HTTPException(status_code=404, detail=f"Produk ID {produk_id} tidak ditemukan")

    produk = db[produk_id]
    # Hanya update field yang dikirim (exclude_unset=True)
    for field, value in body.model_dump(exclude_unset=True).items():
        produk[field] = value

    return produk


# DELETE /produk/{id} — hapus produk
@app.delete("/produk/{produk_id}", tags=["Produk"])
def delete_produk(produk_id: int):
    """Hapus produk berdasarkan ID."""
    if produk_id not in db:
        raise HTTPException(status_code=404, detail=f"Produk ID {produk_id} tidak ditemukan")
    del db[produk_id]
    return {"message": f"Produk ID {produk_id} berhasil dihapus"}


# ─── 5. Bonus: endpoint non-CRUD yang lebih kompleks ─────────────────────────

@app.get("/produk/kategori/ringkasan", tags=["Analitik"])
def ringkasan_per_kategori():
    """
    Contoh endpoint analitik — groupby kategori.
    Berguna kalau mau bikin screener/dashboard.
    """
    ringkasan: dict[str, dict] = {}
    for p in db.values():
        kat = p["kategori"]
        if kat not in ringkasan:
            ringkasan[kat] = {"kategori": kat, "jumlah": 0, "total_stok": 0, "harga_rata": 0, "_harga_sum": 0}
        ringkasan[kat]["jumlah"]     += 1
        ringkasan[kat]["total_stok"] += p["stok"]
        ringkasan[kat]["_harga_sum"] += p["harga"]

    for kat in ringkasan:
        n = ringkasan[kat]["jumlah"]
        ringkasan[kat]["harga_rata"] = ringkasan[kat]["_harga_sum"] / n
        del ringkasan[kat]["_harga_sum"]

    return {"data": list(ringkasan.values())}


# ─── 6. Root endpoint ─────────────────────────────────────────────────────────

@app.get("/", tags=["Info"])
def root():
    return {
        "api":     "Produk API",
        "versi":   "1.0.0",
        "docs":    "/docs",
        "waktu":   datetime.now().isoformat(),
    }
