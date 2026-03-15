# FastAPI — Contoh dari Scratch

## Setup
```bash
pip install fastapi uvicorn
uvicorn main:app --reload
```

## Buka di browser
- **Docs interaktif** : http://localhost:8000/docs  ← bisa langsung test dari sini!
- **ReDoc**           : http://localhost:8000/redoc

---

## Endpoints

| Method | URL                          | Fungsi                        |
|--------|------------------------------|-------------------------------|
| GET    | /produk                      | List semua produk + filter    |
| GET    | /produk/{id}                 | Detail satu produk            |
| POST   | /produk                      | Buat produk baru              |
| PUT    | /produk/{id}                 | Update produk (partial)       |
| DELETE | /produk/{id}                 | Hapus produk                  |
| GET    | /produk/kategori/ringkasan   | Analitik per kategori         |

---

## Contoh Request

### GET — filter produk
```
GET /produk?kategori=elektronik&harga_max=1000000
```

### POST — buat produk baru
```json
POST /produk
{
  "nama": "Keyboard",
  "harga": 450000,
  "stok": 30,
  "kategori": "elektronik"
}
```

### PUT — partial update (hanya kirim field yang berubah)
```json
PUT /produk/1
{
  "harga": 14500000
}
```

---

## Konsep Penting FastAPI

### 1. Path parameter
```python
@app.get("/produk/{produk_id}")
def get_produk(produk_id: int):  # otomatis dikonversi ke int
    ...
```

### 2. Query parameter
```python
@app.get("/produk")
def list_produk(kategori: Optional[str] = None):  # /produk?kategori=elektronik
    ...
```

### 3. Request body (Pydantic)
```python
class ProdukCreate(BaseModel):
    nama: str = Field(..., min_length=1)  # ... = required
    harga: float = Field(..., gt=0)       # gt = greater than

@app.post("/produk")
def create(body: ProdukCreate):  # otomatis validasi + parse JSON
    ...
```

### 4. HTTP error
```python
raise HTTPException(status_code=404, detail="Tidak ditemukan")
```

### 5. Status code custom
```python
@app.post("/produk", status_code=201)  # 201 Created
```

---

## Langkah Selanjutnya
1. Ganti `db` dict dengan **SQLAlchemy** (database sungguhan)
2. Tambah **autentikasi** dengan JWT (`python-jose`)
3. Deploy ke **Railway / Render** (sama seperti bot Telegram)
