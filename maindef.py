# ---------------------------
# IMPORTS
# ---------------------------
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Session

# ---------------------------
# BASE DE DATOS
# ---------------------------
DATABASE_URL = "sqlite:///./academico.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass

# ---------------------------
# MODELOS SQLALCHEMY
# ---------------------------
class EstudianteDB(Base):
    __tablename__ = "estudiantes"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    edad = Column(Integer)
    carrera = Column(String)


class CursoDB(Base):
    __tablename__ = "cursos"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    creditos = Column(Integer)
    docente = Column(String)


class DocenteDB(Base):
    __tablename__ = "docentes"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    profesion = Column(String)
    experiencia = Column(Integer)


Base.metadata.create_all(bind=engine)

# ---------------------------
# DEPENDENCIA BD
# ---------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------
# Pydantic MODELS
# ---------------------------
# ---- ESTUDIANTE ----
class EstudianteBase(BaseModel):
    nombre: str
    edad: int
    carrera: str

class EstudianteCreate(EstudianteBase):
    pass

class EstudianteUpdate(EstudianteBase):
    pass

class Estudiante(EstudianteBase):
    id: int
    class Config:
        orm_mode = True


# ---- CURSO ----
class CursoBase(BaseModel):
    nombre: str
    creditos: int
    docente: str

class CursoCreate(CursoBase):
    pass

class CursoUpdate(CursoBase):
    pass

class Curso(CursoBase):
    id: int
    class Config:
        orm_mode = True


# ---- DOCENTE ----
class DocenteBase(BaseModel):
    nombre: str
    profesion: str
    experiencia: int

class DocenteCreate(DocenteBase):
    pass

class DocenteUpdate(DocenteBase):
    pass

class Docente(DocenteBase):
    id: int
    class Config:
        orm_mode = True


# ---------------------------
# FASTAPI CONFIG
# ---------------------------
app = FastAPI(title="API Académica", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------
# CRUD ESTUDIANTES
# ---------------------------
@app.post("/estudiantes", response_model=Estudiante)
def crear_estudiante(est: EstudianteCreate, db: Session = Depends(get_db)):
    nuevo = EstudianteDB(**est.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@app.get("/estudiantes", response_model=List[Estudiante])
def obtener_estudiantes(db: Session = Depends(get_db)):
    return db.query(EstudianteDB).all()

@app.put("/estudiantes/{id}", response_model=Estudiante)
def actualizar_estudiante(id: int, est: EstudianteUpdate, db: Session = Depends(get_db)):
    estudiante = db.query(EstudianteDB).filter(EstudianteDB.id == id).first()
    if not estudiante:
        raise HTTPException(404, "Estudiante no encontrado")
    for key, value in est.dict().items():
        setattr(estudiante, key, value)
    db.commit()
    db.refresh(estudiante)
    return estudiante

@app.delete("/estudiantes/{id}")
def eliminar_estudiante(id: int, db: Session = Depends(get_db)):
    estudiante = db.query(EstudianteDB).filter(EstudianteDB.id == id).first()
    if not estudiante:
        raise HTTPException(404, "Estudiante no encontrado")
    db.delete(estudiante)
    db.commit()
    return {"mensaje": "Estudiante eliminado"}


# ---------------------------
# CRUD CURSOS
# ---------------------------
@app.post("/cursos", response_model=Curso)
def crear_curso(cur: CursoCreate, db: Session = Depends(get_db)):
    nuevo = CursoDB(**cur.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@app.get("/cursos", response_model=List[Curso])
def obtener_cursos(db: Session = Depends(get_db)):
    return db.query(CursoDB).all()

@app.put("/cursos/{id}", response_model=Curso)
def actualizar_curso(id: int, cur: CursoUpdate, db: Session = Depends(get_db)):
    curso = db.query(CursoDB).filter(CursoDB.id == id).first()
    if not curso:
        raise HTTPException(404, "Curso no encontrado")
    for key, value in cur.dict().items():
        setattr(curso, key, value)
    db.commit()
    db.refresh(curso)
    return curso

@app.delete("/cursos/{id}")
def eliminar_curso(id: int, db: Session = Depends(get_db)):
    curso = db.query(CursoDB).filter(CursoDB.id == id).first()
    if not curso:
        raise HTTPException(404, "Curso no encontrado")
    db.delete(curso)
    db.commit()
    return {"mensaje": "Curso eliminado"}


# ---------------------------
# CRUD DOCENTES
# ---------------------------
@app.post("/docentes", response_model=Docente)
def crear_docente(doc: DocenteCreate, db: Session = Depends(get_db)):
    nuevo = DocenteDB(**doc.dict())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@app.get("/docentes", response_model=List[Docente])
def obtener_docentes(db: Session = Depends(get_db)):
    return db.query(DocenteDB).all()

@app.put("/docentes/{id}", response_model=Docente)
def actualizar_docente(id: int, doc: DocenteUpdate, db: Session = Depends(get_db)):
    docente = db.query(DocenteDB).filter(DocenteDB.id == id).first()
    if not docente:
        raise HTTPException(404, "Docente no encontrado")
    for key, value in doc.dict().items():
        setattr(docente, key, value)
    db.commit()
    db.refresh(docente)
    return docente

@app.delete("/docentes/{id}")
def eliminar_docente(id: int, db: Session = Depends(get_db)):
    docente = db.query(DocenteDB).filter(DocenteDB.id == id).first()
    if not docente:
        raise HTTPException(404, "Docente no encontrado")
    db.delete(docente)
    db.commit()
    return {"mensaje": "Docente eliminado"}







