""" 
Versión 12/11/2026 con modificación de precio
/*Versión 4/11/2026 trabaja local con expo y permite que relación NaN entre Trabajadores y Servicios
versión con expo qr y base de datos local
Terminado borra fotos cuando se elimina aviso individual y las opiniones se juntan del mismo trabajador*/

https://github.com/ben519/fastapi-many-to-many/blob/master/without-extra-data-1.py
Se creó la mase de datos mydb.db para que no de el error que daba originalmente
Para ejecutar hay que borrar primero la base mydb.db. 

La version posterior debe preservar la base e incorporar las altas y bajas.

FastAPI app called 'Laburing' that serves information about Servicios y Trabajadores. A simple example of a
"many-to-many" relationship *without* extra data.
27 de marzo 2025 ultima versión

"""
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy import create_engine, Column, Integer, Float, String, ForeignKey, select, Select, DateTime
from sqlalchemy import Boolean, UniqueConstraint  # FASE 1 (comercios)
from sqlalchemy import Date  # PROMOCIONES
from datetime import date  # PROMOCIONES
import re, unicodedata  # FASE 1 (búsqueda de rubros)
import hashlib, hmac, secrets  # FASE 1 (panel del comercio)
from decimal import Decimal  # FASE 2 (pedidos)
from sqlalchemy import Numeric  # FASE 2 (pedidos)
from datetime import timedelta  # FASE 1 (panel del comercio)
from fastapi import Header  # FASE 1 (panel del comercio)
from sqlalchemy.orm import declarative_base, relationship, joinedload
from sqlalchemy.schema import PrimaryKeyConstraint
from typing import Annotated, Optional
from sqlmodel import SQLModel, Field
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import func # Recuerda tener esta importación arriba
import cloudinary
import cloudinary.uploader

origins = [
    "http://localhost.tiangolo.com",
    "https://localhost.tiangolo.com",
    "http://localhost",
    "http://localhost:8080",
]
###import models
#from sqlalchemy.pool import SingletonThreadPool
#engine = create_engine('sqlite:///mydb.db',
                #poolclass=SingletonThreadPool)
# Make the DeclarativeMeta

#  REEMPLAZO CORRECTO CON LA BASE DECLARADA:
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:VAMOSlobo2013@localhost:5432/laburantes_db"
)
engine = create_engine(DATABASE_URL)
Base = declarative_base()

# Declare Classes / Tables
#nuevos############### 28 / 3
#class Usuarios_Servicios_Trabajadores(Base):
   # __tablename__ = 'usuarios_servicios_trabajadores'
    ##id = Column(Integer, primary_key=True)
    ## clave compuesta por el servicio + el trabajador
    ##SQLite does not support autoincrement for composite primary keys
    ##usuario_id = Column ('usuario_id', ForeignKey('usuarios.id'), primary_key=True)
    ##servicio_trabajador_id = Column('servicio_trabajador_id', ForeignKey('servicios_trabajadores.id'), primary_key=True)

############## oct 2026
# Modelo SQLAlchemy para la tabla tracking
class Tracking(Base):
    __tablename__ = 'tracking'
    id = Column(Integer, primary_key=True, autoincrement=True)
    fecha_hora = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    latitud = Column(Float, nullable=False)
    longitud = Column(Float, nullable=False)
    id_android = Column(String, nullable=False)
    comercio_id = Column(Integer, ForeignKey('comercios.id'), nullable=True)  # FASE 1
    pedido_id = Column(Integer, ForeignKey('pedidos.id'), nullable=True)  # FASE 2

# Modelo Pydantic para recibir datos desde el frontend
class TrackingCreate(BaseModel):
    latitud: float
    longitud: float
    id_android: str
    comercio_id: Optional[int] = None  # FASE 1 (opcional: no rompe a los clientes actuales)
###############  
###############  
class Servicios_Trabajadores(Base):
    __tablename__ = 'servicios_trabajadores'
    id = Column(Integer, primary_key=True)
    # clave compuesta por el servicio + el trabajador
    #SQLite does not support autoincrement for composite primary keys
    servicio_id = Column ('servicio_id', ForeignKey('servicios.id'), primary_key=True)
    trabajador_id = Column('trabajador_id', ForeignKey('trabajadores.id'), primary_key=True)
    foto = Column(String, nullable=True)
    penales = Column(String, nullable=True)
    precio = Column(String, nullable=True)
    
     #nuevos############### 28 / 3
    ##usuarios = relationship("Usuario", secondary="usuarios_servicios_trabajadores", back_populates='servicios_trabajadores')  
    #trabajadores = relationship("Trabajador", secondary="servicios", back_populates='servicios_trabajadores')  

    ###############       
class Servicios_TrabajadoresUpdate(SQLModel):
    preciohora: int | None = None
      

class Servicio(Base):
    __tablename__ = 'servicios'
    id = Column(Integer, primary_key=True)
    titulo = Column(String, nullable=False)
    trabajadores = relationship("Trabajador", secondary="servicios_trabajadores", back_populates='servicios')

#oct 21 class Trabajador(Base):
 #   __tablename__ = 'trabajadores'
 #   id = Column(Integer, primary_key=True)
 #   nombre = Column(String, nullable=False)
 #   dni = Column(String, nullable=False)
 #   correoElec = Column(String, nullable=False)
 #   direccion = Column(String, nullable=False)
 #   localidad = Column(String, nullable=False)
 #   latitud = Column(Float)
 #   longitud = Column(Float)
 #   wsapp = Column(String, nullable=False)
 #   foto = Column(String, nullable=False)
 #   penales = Column(String, nullable=False)
 #   servicios = relationship("Servicio", secondary="servicios_trabajadores", back_populates='trabajadores')
class Trabajador(Base):
    __tablename__ = 'trabajadores'
    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)
    dni = Column(String, nullable=False)
    #correoElec = Column(String, nullable=False)
    correoElec = Column("correoElec", String, nullable=False)
    direccion = Column(String, nullable=False)
    localidad = Column(String, nullable=False)
    latitud = Column(Float)
    longitud = Column(Float)
    wsapp = Column(String, nullable=False)
    foto = Column(String, nullable=False)
    penales = Column(String, nullable=False)
    token = Column(String, unique=True, index=True)
    # 👇 clave_unica se autocompleta con fecha/hora actual
    clave_unica = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    servicios = relationship("Servicio", secondary="servicios_trabajadores", back_populates='trabajadores')
    #nuevos############### 19 / 6
class Opinion(Base):
    __tablename__ = 'opiniones'
    id = Column(Integer, primary_key=True, index=True)
    #trabajador_id = Column(Integer, ForeignKey("trabajadores.id"), nullable=False)
    trabajador_id = Column(Integer)

    comentario = Column(String, nullable=False)
    calificacion = Column(Integer, nullable=False)  # Valor de 1 a 5, por ejemplo
    fecha = Column(DateTime, default=datetime.now(timezone.utc))
    comercio_id = Column(Integer, ForeignKey('comercios.id'), nullable=True)  # FASE 2: opinión sobre el comercio
    #### para ver opiniones es lo que sigue



class Usuario(Base):
    __tablename__ = 'usuarios'
    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False)
    dni = Column(String, nullable=False)
    correoElec = Column(String, nullable=False)
    direccion = Column(String, nullable=False)
    localidad = Column(String, nullable=False)
    wsapp = Column(String, nullable=False)
    ##servicios_trabajadores = relationship("Servicios_Trabajadores", secondary="usuarios_servicios_trabajadores", back_populates='usuarios')

#nuevos############### 28 / 3

############## FASE 1 - COMERCIOS ##############
class Comercio(Base):
    __tablename__ = 'comercios'
    id = Column(Integer, primary_key=True)
    nombre = Column(String, nullable=False, unique=True)
    whatsapp = Column(String)
    direccion = Column(String)
    localidad = Column(String)
    latitud = Column(Float)
    longitud = Column(Float)
    activo = Column(Boolean, nullable=False, default=True)
    creado = Column(DateTime(timezone=True), server_default=func.now())
    # Panel del comercio: solo se guarda el hash de la clave, nunca la clave
    clave_hash = Column(String)
    clave_sal = Column(String)
    intentos_fallidos = Column(Integer, nullable=False, default=0)
    bloqueado_hasta = Column(DateTime(timezone=True))


class Comercio_Producto(Base):
    """Qué producto (Trabajador) vende cada comercio y a qué precio (texto, como en servicios_trabajadores)."""
    __tablename__ = 'comercios_productos'
    id = Column(Integer, primary_key=True)
    comercio_id = Column(Integer, ForeignKey('comercios.id'), nullable=False)
    trabajador_id = Column(Integer, ForeignKey('trabajadores.id'), nullable=False)
    precio = Column(String, nullable=True)
    activo = Column(Boolean, nullable=False, default=True)
    actualizado = Column(DateTime(timezone=True), server_default=func.now())
    # Si están vacías se usa la descripción/foto compartida de servicios_trabajadores
    descripcion = Column(String)
    foto = Column(String)
    __table_args__ = (
        UniqueConstraint('comercio_id', 'trabajador_id', name='uq_comercio_producto'),
    )
class Comercio_Sesion(Base):
    """Sesión del panel del comercio (se guarda solo el hash del token)."""
    __tablename__ = 'comercios_sesiones'
    id = Column(Integer, primary_key=True)
    comercio_id = Column(Integer, ForeignKey('comercios.id'), nullable=False)
    token_hash = Column(String, nullable=False, unique=True)
    creada = Column(DateTime(timezone=True), server_default=func.now())
    expira = Column(DateTime(timezone=True), nullable=False)
class Pedido(Base):
    __tablename__ = 'pedidos'
    id = Column(Integer, primary_key=True)
    comercio_id = Column(Integer, ForeignKey('comercios.id'), nullable=False)
    fecha_hora = Column(DateTime(timezone=True), server_default=func.now())
    id_android = Column(String, nullable=False)
    latitud = Column(Float)
    longitud = Column(Float)
    total = Column(Numeric(14, 2), nullable=False)
    estado = Column(String, nullable=False, default='INICIADO')


class Pedido_Item(Base):
    """Detalle del pedido: guarda nombre y precio del momento, para que no cambien si luego se editan."""
    __tablename__ = 'pedido_items'
    id = Column(Integer, primary_key=True)
    pedido_id = Column(Integer, ForeignKey('pedidos.id'), nullable=False)
    trabajador_id = Column(Integer)
    servicio_id = Column(Integer)
    rubro = Column(String)
    nombre = Column(String)
    descripcion = Column(String)
    precio_unitario = Column(Numeric(12, 2), nullable=False)
    cantidad = Column(Integer, nullable=False)
    subtotal = Column(Numeric(14, 2), nullable=False)
class Promocion(Base):
    """Promociones que cada comercio carga desde su panel y se muestran en la portada."""
    __tablename__ = 'promociones'
    id = Column(Integer, primary_key=True)
    comercio_id = Column(Integer, ForeignKey('comercios.id'), nullable=False)
    titulo = Column(String, nullable=False)
    texto = Column(String)
    foto = Column(String)
    activa = Column(Boolean, nullable=False, default=True)
    hasta = Column(Date)
    creada = Column(DateTime(timezone=True), server_default=func.now())
############## FIN FASE 1 - COMERCIOS ##############

class TrabajadorUpdate(SQLModel):
    #id: int | None = None
    #nombre: str | None = None
    #dni: str | None = None
    # los campos anteriores no se pueden actualizar
    correoElec: str | None = None
    direccion: str | None = None
    localidad: str | None = None
    latitud: float | None = None
    longitud: float | None = None
    wsapp: str | None = None
    penales: str | None = None

###

class UsuarioBase(SQLModel):
    nombre: str = Field(index=True)

class TrabajadorBase(SQLModel):
    nombre: str = Field(index=True)

#nuevo
#class ServicioTrabajadorBase(SQLModel):
    # precioxhora: int = Field(index=True)
##### nuevo 28 / 3
#class ServicioTrabajadorBase(SQLModel):
    #precioxhora: int = Field(index=True)


class TrabajadorPublic(TrabajadorBase):
    id: int
##### nuevo
#class ServicioTrabajadorPublic(ServicioTrabajadorBase):
  #  id: int

##############################  
    
# Create the tables in the database
Base.metadata.create_all(engine)

# Insert data, en la práctica estos valores deberían pasarse como parámetros
from sqlalchemy.orm import Session
#aqui estaba la inicializacion
import json
from typing import List
from pydantic import BaseModel, constr
from fastapi.encoders import jsonable_encoder

class OpinionCreate(BaseModel):
    comentario: str
    calificacion: int
    
class OpinionOut(BaseModel):
    comentario: str
    calificacion: int

    class Config:
        orm_mode = True


class UsuarioServicioTrabajadorBase(BaseModel):
    usuario_id: int
    servicio_trabajador_id: int
    
class ServicioTrabajadorBase(BaseModel):
    servicio_id: int
    trabajador_id: int
    #precioxhora: int
    foto: Optional[str] = None
    penales: Optional[str] = None
    precio: Optional[str] = None

class TrabajadorBase(BaseModel):
    nombre: str
    dni: str
    correoElec: str
    direccion: str
    localidad: str
    latitud: float
    longitud: float
    wsapp: str
    foto: str
    penales: str

class UsuarioBase(BaseModel):
    nombre: str
    dni: str
    correoElec: str
    direccion: str
    localidad: str
    wsapp: str
  
class Config:
        orm_mode = True

class ServicioBase(BaseModel):
    #id: int
    titulo: str
    
class Config:
        orm_mode = True

class ServicioSchema(ServicioBase):
    trabajadores: List[TrabajadorBase]

class TrabajadorSchema(TrabajadorBase):
    servicios: List[ServicioBase]
#####################################

class ServicioTrabajadorSchema(ServicioTrabajadorBase):
    serviciostrabajadores: List[ServicioTrabajadorBase]
#####################################
def get_session():
    with Session(engine) as session:
        yield session
#####################################
from fastapi import FastAPI, Depends
from fastapi.responses import JSONResponse
SessionDep = Annotated[Session, Depends(get_session)]
app = FastAPI()
# Ruta absoluta a la carpeta de fotos
os.makedirs("fotos", exist_ok=True)
app.mount("/static", StaticFiles(directory="fotos"), name="static")
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = Session(bind=engine)
    try:
        yield db
    finally:
        db.close()

# Esta variable queda declarada fuera de las funciones:
db_dependency = Annotated[Session, Depends(get_db)]


@app.post("/cargar_oficios/")
def cargar_oficios(db: Session = Depends(get_db)):
    oficios = [
        'Albañil','Informático','Programador Web','Programador Front End','Programador Back End','Vendedor' ,'Vendedor Ambulante' ,'Ayudante de Cocina' ,'Chapista' ,'Membranas', 'Zinguero','Empleada Doméstica' ,'Enfermera / Enfermero', 'Perforaciones','Taxista','Electricista','Electricista del Automotor' ,'Plomero', 'Gasista matriculado', 'Carpintero', 'Pintor',
        'Cerrajero', 'Techista', 'Colocador de cerámicos', 'Colocador de durlock', 'Soldador',
        'Mecánico automotor','Delyvery','Remisse', 'Mecánico de motos', 'Reparador de electrodomésticos', 'Herrero',
        'Jardinero', 'Podador', 'Cuidadores de adultos mayores', 'Niñera', 'Maestra particular',
        'Cocinero a domicilio', 'Delivery con moto', 'Mudanzas y fletes', 'Peluquero/a',
        'Manicuría y pedicuría', 'Estética y depilación', 'Masajista', 'Personal trainer',
        'Entrenador deportivo', 'Profesor de música', 'Profesor de inglés','Profesor de Matemáticas' ,' Profesor de Gimnasia','Profesor de Danzas' ,'Profesor de Música' ,'Clases de apoyo escolar',
        'Diseñador gráfico', 'Diseñador web', 'Fotógrafo', 'Videógrafo', 'Community manager',
        'Desarrollador de software', 'Técnico en computación', 'Armado y reparación de PC',
        'Instalador de cámaras de seguridad', 'Instalador de redes', 'Servicio de limpieza',
        'Limpieza de vidrios', 'Limpieza final de obra', 'Cuidado de mascotas', 'Paseador de perros',
        'Adiestrador canino', 'Yesero', 'Parquero', 'Servicio de catering', 'DJ para eventos',
        'Animador de fiestas infantiles', 'Mozo para eventos', 'Bartender', 'Diseño de interiores',
        'Montador de muebles', 'Costurera', 'Modista', 'Sastre', 'Tapicero', 'Tornero',
        'Gomería móvil', 'Lavado de autos a domicilio', 'Reparación de bicicletas',
        'Maquinista rural', 'Peón rural', 'Cuidador de campo', 'Apicultor', 'Viverista',
        'Cortador de leña', 'Operario de maquinaria pesada', 'Zanellero', 'Herrador',
        'Pintura artística', 'Diseño de tatuajes', 'Tatuador', 'Estilista canino'
    ]

    for titulo in oficios:
        db.add(Servicio(titulo=titulo))
    db.commit()
    return {"mensaje": f"Se insertaron {len(oficios)} oficios"}


@app.post("/registro Usuarios/", status_code=status.HTTP_201_CREATED)
async def crear_registro_Usuario(registro:UsuarioBase, db:db_dependency):
    db_registro = Usuario(**registro.dict())
    db.add(db_registro)
    db.commit()
    return "El Alta del Usuario se realizó exitosamente"

from fastapi import Body
import base64
import os
from fastapi import FastAPI, UploadFile, File

##@app.post("/subir")
##async def subir_imagen(file: UploadFile = File(...)):
   ## carpeta = "static/fotos"
   ## os.makedirs(carpeta, exist_ok=True)

    ##ruta_archivo = os.path.join(carpeta, file.filename)
    ##ruta_archivo = os.path.join("static", "fotos", file.filename)
    ##with open(ruta_archivo, "wb") as f:
        ##contenido = await file.read()
        ##f.write(contenido)

    ##return {
       # "mensaje": "Imagen subida",
        #"url": f"https://trabajolibre.onrender.com/static/fotos/{file.filename}"

   # }
# 🛠️ AGREGA ESTE BLOQUE EXACTO DEBAJO DE TU CÓDIGO COMENTADO

class FotoUpdateSchema(BaseModel):
    nueva_foto_url: str
    vieja_foto_url: Optional[str] = None

# Solución al Punto 3) Reemplazar en la tabla trabajadores la nueva ruta
@app.put("/trabajadores/{trabajador_id}/foto")
async def actualizar_foto_trabajador(trabajador_id: int, datos: FotoUpdateSchema, db: Session = Depends(get_db)):
    # Buscamos el trabajador en PostgreSQL
    db_trabajador = db.query(Trabajador).filter(Trabajador.id == trabajador_id).first()
    if not db_trabajador:
        raise HTTPException(status_code=404, detail="Trabajador no encontrado")
    
    # Guardamos la nueva URL de Cloudinary en la columna 'foto' de la BD
    db_trabajador.foto = datos.nueva_foto_url
    db.commit() # 💾 Guarda físicamente en PostgreSQL
    db.refresh(db_trabajador)
    
    return {"status": "success", "foto": db_trabajador.foto}

# 🛠️ TRAMO CORREGIDO PARA BORRAR EN CLOUDINARY SIN ERRORES DE CREDENCIALES

@app.delete("/trabajadores/foto")
async def eliminar_foto_vieja(datos: dict):
    foto_url = datos.get("foto_url")
    if foto_url and "cloudinary.com" in foto_url:
        try:
            cloudinary.config(
                cloud_name='dnlios4ua',
                api_key='747777351831491',
                api_secret='mvqCvHtSJYQHgKhtEwAfsHw93FI',
                secure=True
            )

            # 1. Extraer correctamente el public_id soportando carpetas
            # Separamos la URL por '/' y nos quedamos con todo lo que va después de /upload/
            partes_url = foto_url.split("/upload/")
            if len(partes_url) < 2:
                raise ValueError("URL de Cloudinary con formato inesperado")
                
            ruta_con_version = partes_url[1] # Ej: 'v1714567/carpeta/subcarpeta/foto.jpg'
            
            # Removemos el componente de la versión (si existe, empieza con 'v' seguido de números)
            partes_ruta = ruta_con_version.split("/")
            if partes_ruta[0].startswith("v") and partes_ruta[0][1:].isdigit():
                partes_ruta.pop(0) # Quitamos 'v1714567'
                
            # Volvemos a armar la ruta y le removemos la extensión (.jpg, .png, etc.)
            public_id_completo = "/".join(partes_ruta).split(".")[0]

            # 2. Borramos físicamente usando el public_id real e invalidamos la caché
            resultado = cloudinary.uploader.destroy(
                public_id_completo, 
                invalidate=True # Clave para que desaparezca de inmediato en el Frontend
            )
            
            print(f"🗑️ Intento de borrado para: {public_id_completo} -> Resultado: {resultado}")
            
            # Verificación real: Si devuelve 'not_found', el ID extraído seguía estando mal
            if resultado.get("result") == "not_found":
                print(f"⚠️ Cloudinary no encontró el archivo con el ID: {public_id_completo}")

            return {"status": "success", "resultado": resultado}
            
        except Exception as e:
            print(f"⚠️ Error al borrar en Cloudinary: {str(e)}")
            raise HTTPException(status_code=500, detail=f"No se pudo borrar en Cloudinary: {str(e)}")
            
    return {"status": "success", "message": "No había foto vieja válida para borrar"}


#


@app.post("/subir")
async def subir_imagen(file: UploadFile = File(...)):
    carpeta = "static/fotos"
    os.makedirs(carpeta, exist_ok=True)

    #ruta_archivo = os.path.join(carpeta, file.filename)
    ruta_archivo = os.path.join("static", "fotos", file.filename)
    with open(ruta_archivo, "wb") as f:
        contenido = await file.read()
        f.write(contenido)

    return {
        "mensaje": "Imagen subida",
        # 👇 Esta es la URL limpia y directa de la foto de la montaña rusa (sin botones)
        "url": "https://unsplash.com"
    }


### ahora opiniones
@app.post("/opiniones/{param}")
def crear_opinion(param: int, opinion: OpinionCreate, db: Session = Depends(get_db)):
    nueva_opinion = Opinion(
        trabajador_id=param,
        comentario=opinion.comentario,
        calificacion=opinion.calificacion,
    )
    db.add(nueva_opinion)
    db.commit()
    db.refresh(nueva_opinion)
    return {"mensaje": "Opinión registrada con éxito", "id": nueva_opinion.id}

### ahora la tabla asociativa con Usuarios
#@app.post("/Relacionar Usuarios con Trabajador - Servicio /", status_code=status.HTTP_201_CREATED)
#async def crear_Relacion_Usuario_Trabajador_Servicio(registro:UsuarioServicioTrabajadorBase, db:db_dependency):
    ##db_registro = Usuarios_Servicios_Trabajadores(**registro.dict())
    
    ##db.add(db_registro)
    ##db.commit()
    ##return "El Alta del Usuario / Trabajador - Servicio / Relacionado se realizó exitosamente"

##17 / 6
@app.post("/registroOld/", status_code=status.HTTP_201_CREATED)
async def crear_registro_TrabajadorOld(registro:TrabajadorBase, db:db_dependency):
    db_registro = Trabajador(**registro.dict())
    db.add(db_registro)
    db.commit()
    return "El Alta del Trabajador se realizó exitosamente"
## octubre 2026 @app.post("/registro/", status_code=status.HTTP_201_CREATED)
############### podificado por gpt
## octubre 2026async def crear_registro_Trabajador(registro: TrabajadorBase, db: db_dependency):
## octubre 2026    db_registro = Trabajador(**registro.dict())
## octubre 2026    db.add(db_registro)
## octubre 2026## octubre 2026    db.commit()
## octubre 2026    db.refresh(db_registro)
## octubre 2026    return {"mensaje": "Registro exitoso", "id": db_registro.id}

####################################################
####################################################
@app.post("/registro1aN/")
def crear_trabajador(trabajador: TrabajadorBase, db: Session = Depends(get_db)):
    # Verificar si ya existe un trabajador con el mismo DNI
    existente = db.query(Trabajador).filter(Trabajador.dni == trabajador.dni).first()
    if existente:
        raise HTTPException(
           status_code=400,
            detail="Ya existe un trabajador con este DNI"
        )

    # Usar el DNI como token
    token = trabajador.dni

    # Crear el registro usando el token como DNI
    nuevo = Trabajador(**trabajador.dict(), token=token)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return {"id": nuevo.id, "token": token}

# 28 octubre 2026 modificado para permitir que un trabajador tenga 2 servicios
# por cada registro en tabla Trabajadores se pueden registrar 2 servicios o más en tabla ServiciosTrabajadores
# al eliminar un trabajador en tabla Trabajadores se eliminan esos trabajadores en tabla Servicios_Trabajadores
# al modificar descripción o foto en tabla Trabajador se visualiza esa modificación en todos los registros
@app.post("/registrol/")
def crear_trabajador(trabajador: TrabajadorBase, db: Session = Depends(get_db)):
    # 🔍 Buscamos si ya existe el trabajador por su DNI
    existente = db.query(Trabajador).filter(Trabajador.dni == trabajador.dni).first()
    
    if existente:
        # 🔄 CAMBIO: En lugar de dar error, actualizamos sus datos (por si cambió foto o descripción)
        # y dejamos que el flujo siga adelante sin trabar el Frontend
        trabajador_data = trabajador.dict(exclude_unset=True)
        for key, value in trabajador_data.items():
            setattr(existente, key, value)
        
        db.commit()
        db.refresh(existente)
        return {"id": existente.id, "token": existente.token}

    # Si es un DNI totalmente nuevo, se registra de la forma tradicional
    token = trabajador.dni
    nuevo = Trabajador(**trabajador.dict(), token=token)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return {"id": nuevo.id, "token": token}



####################################################
@app.post("/registro/")
def crear_trabajador(trabajador: TrabajadorBase, db: Session = Depends(get_db)):
    # 🔍 1. Buscar si ya existe el trabajador por su DNI en PostgreSQL
    existente = db.query(Trabajador).filter(Trabajador.dni == trabajador.dni).first()
    
    if existente:
        # 🛡️ PROTECCIÓN CONTRA SOBREESCRITURAS DEL FRONTEND:
        # Solo actualizamos los datos si el celular envía campos con texto real.
        # Si envía cadenas vacías o espacios, preservamos los datos del primer oficio.
        if trabajador.nombre and trabajador.nombre.strip() != "":
            existente.nombre = trabajador.nombre
        if trabajador.wsapp and trabajador.wsapp.strip() != "":
            existente.wsapp = trabajador.wsapp
        if trabajador.latitud and trabajador.latitud != 0.0:
            existente.latitud = trabajador.latitud
        if trabajador.longitud and trabajador.longitud != 0.0:
            existente.longitud = trabajador.longitud
            
        # 📸 Protección crítica para la foto: si viene vacía no pisa la foto del oficio anterior
        if trabajador.foto and trabajador.foto.strip() != "":
            existente.foto = trabajador.foto
            
        # 📝 Protección crítica para la descripción (penales):
        if trabajador.penales and trabajador.penales.strip() != "":
            existente.penales = trabajador.penales

        db.commit()
        db.refresh(existente)
        
        print(f"🔄 Datos preservados y actualizados para el DNI existente: {trabajador.dni}")
        return {"id": existente.id, "token": existente.token}

    # 🆕 Si es un DNI totalmente nuevo, se registra de manera tradicional
    token = trabajador.dni
    nuevo = Trabajador(**trabajador.dict(), token=token)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)

    return {"id": nuevo.id, "token": token}

####################################################

@app.post("/registro Servicio/", status_code=status.HTTP_201_CREATED)
async def crear_registro_Servicio(registro:ServicioBase, db:db_dependency):
    db_registro = Servicio(**registro.dict())
    db.add(db_registro)
    db.commit()
    return "El Alta del Servicio se realizó exitosamente"

### 18 de junio ahora la tabla asociativa
#@app.post("/Relacionar_Trabajador_Servicio/", status_code=status.HTTP_201_CREATED)
#async def crear_Relacion_Trabajador_Servicio(registro:ServicioTrabajadorBase, db:db_dependency):
 #   db_registro = Servicios_Trabajadores(**registro.dict())
 #   db_registro.id = int(str(db_registro.servicio_id) + str(db_registro.trabajador_id))
 #   db.add(db_registro)
 #   db.commit()
 #   return "El Alta del Trabajador - Servicio / Relacionado se realizó exitosamente"
##################################################
##################################################
@app.post("/Relacionar_Trabajador_Servicio1aN/", status_code=201)
async def crear_Relacion_Trabajador_Servicio(registro: ServicioTrabajadorBase, db: db_dependency):
    db_registro = Servicios_Trabajadores(**registro.dict())
    db_registro.id = int(str(db_registro.servicio_id) + str(db_registro.trabajador_id))
    db.add(db_registro)
    db.commit()
    return {"mensaje": "Relación creada correctamente"}

########
@app.post("/Relacionar_Trabajador_Servicio/", status_code=201)
async def crear_Relacion_Trabajador_Servicio(registro: ServicioTrabajadorBase, db: db_dependency):
    # 🧮 Generamos el id compuesto respetando tu fórmula original
    id_compuesto = int(str(registro.servicio_id) + str(registro.trabajador_id))
    
    # 🔍 Verificamos si esta relación EXACTA ya existía en la tabla asociativa
    relacion_existente = db.query(Servicios_Trabajadores).filter(
        Servicios_Trabajadores.id == id_compuesto
    ).first()
    
    if relacion_existente:
        # 📝 Si ya existe, actualizamos foto y penales si el celular envía información real
        if registro.foto and registro.foto.strip() != "":
            relacion_existente.foto = registro.foto
        if registro.penales and registro.penales.strip() != "":
            relacion_existente.penales = registro.penales
# agregado precio
        if registro.penales and registro.penales.strip() != "":
            relacion_existente.precio = registro.precio
            
        db.commit() # Guardamos los datos actualizados
        return {"mensaje": "Los datos de foto, precio y penales de la relación han sido actualizados con éxito"}

    # Si el ID compuesto es libre, se guarda la nueva relación completa
    db_registro = Servicios_Trabajadores(**registro.dict())
    db_registro.id = id_compuesto
    
    db.add(db_registro)
    db.commit()
    return {"mensaje": "Relación creada correctamente"}

########
# 28 octubre 2026 modificado para permitir que un trabajador tenga 2 servicios
# por cada registro en tabla Trabajadores se pueden registrar 2 servicios o más en tabla ServiciosTrabajadores
# al eliminar un trabajador en tabla Trabajadores se eliminan esos trabajadores en tabla Servicios_Trabajadores
# al modificar descripción o foto en tabla Trabajador se visualiza esa modificación en todos los registros
@app.post("/Relacionar_Trabajador_Serviciole/", status_code=201)
async def crear_Relacion_Trabajador_Servicio(registro: ServicioTrabajadorBase, db: db_dependency):
    # 🧮 Generamos el id compuesto respetando tu fórmula original
    id_compuesto = int(str(registro.servicio_id) + str(registro.trabajador_id))
    
    # 🔍 Verificamos si esta relación EXACTA ya existía en la tabla asociativa
    relacion_existente = db.query(Servicios_Trabajadores).filter(
        Servicios_Trabajadores.id == id_compuesto
    ).first()
    
    if relacion_existente:
        # Si ya estaba anotado en este oficio, respondemos con éxito simulado para limpiar la pantalla del celular
        return {"mensaje": "El trabajador ya se encontraba relacionado con este oficio anteriormente"}

    # Si el ID compuesto es libre, se guarda la nueva relación (permitiendo el N a N)
    db_registro = Servicios_Trabajadores(**registro.dict())
    db_registro.id = id_compuesto
    db.add(db_registro)
    db.commit()
    return {"mensaje": "Relación creada correctamente"}



########
### borro registro Servicio

from fastapi import HTTPException, Depends, FastAPI
from sqlalchemy.orm import Session
from sqlalchemy import text  # 👈 Asegura que 'text' esté importado para SQL crudo
import cloudinary
import cloudinary.uploader

# Supongamos que tu app está declarada arriba: app = FastAPI()
@app.delete("/Borro_Aviso_Individual")
async def delete_aviso_por_tupla(trabajador_id: int, nombre_servicio: str, db: Session = Depends(get_db)):
    # 🔍 1. DECODIFICACIÓN Y BÚSQUEDA DEL AVISO ESPECÍFICO:
    # Traemos también la columna 'foto' de la tabla intermedia (servicios_trabajadores)
    aviso = db.execute(
        text("""
            SELECT st.id, st.trabajador_id, st.foto 
            FROM servicios_trabajadores st
            JOIN servicios s ON st.servicio_id = s.id
            WHERE st.trabajador_id = :t_id AND s.titulo = :s_titulo
            LIMIT 1
        """),
        {"t_id": trabajador_id, "s_titulo": nombre_servicio}
    ).fetchone()
    
    if not aviso:
        raise HTTPException(status_code=404, detail="El aviso solicitado no existe")
        
    id_asociativo = aviso.id
    id_del_trabajador = aviso.trabajador_id
    foto_aviso = aviso.foto  # 📸 Esta es la foto específica del aviso en servicios_trabajadores

    # 🗑️ 2. ELIMINACIÓN DE LA FOTO DEL AVISO EN CLOUDINARY (Siempre se ejecuta)
    if foto_aviso and "cloudinary.com" in foto_aviso:
        try:
            cloudinary.config(
                cloud_name='dnlios4ua', 
                api_key='747777351831491', 
                api_secret='mvqCvHtSJYQHgKhtEwAfsHw93FI', 
                secure=True
            )
            
            # Extracción limpia del public_id contemplando carpetas y versiones
            partes_url = foto_aviso.split("/upload/")
            if len(partes_url) >= 2:
                ruta_con_version = partes_url[1]
                partes_ruta = ruta_con_version.split("/")
                
                # Quitamos el prefijo de versión 'v12345...' si existe
                if partes_ruta[0].startswith("v") and partes_ruta[0][1:].isdigit():
                    partes_ruta.pop(0)
                    
                public_id_completo = "/".join(partes_ruta).split(".")[0]
                
                # Borrado físico e invalidación inmediata de caché de este aviso individual
                resultado = cloudinary.uploader.destroy(public_id_completo, invalidate=True)
                print(f"🗑️ Foto del aviso '{nombre_servicio}' eliminada en Cloudinary: {resultado}")
        except Exception as e:
            print(f"⚠️ Alerta Cloudinary al borrar la foto del aviso: {e}")

    # 🛡️ 3. ELIMINACIÓN EN BASE DE DATOS: Borramos el aviso de la tabla intermedia
    db.execute(
        text("DELETE FROM servicios_trabajadores WHERE id = :id_asociativo"),
        {"id_asociativo": id_asociativo}
    )
    db.commit() # 💾 Guardamos cambios físicos de la eliminación del aviso
    
    # 🔍 4. CONTADOR REPRODUCTIVO: Contamos cuántos oficios le quedan vigentes
    servicios_restantes = db.execute(
        text("SELECT COUNT(*) FROM servicios_trabajadores WHERE trabajador_id = :t_id"),
        {"t_id": id_del_trabajador}
    ).scalar()
    
    # 🛑 5. LIMPIEZA DE PERFIL COMPLETO (Si era su último aviso activo)
    if servicios_restantes == 0:
        trabajador_base = db.query(Trabajador).filter(Trabajador.id == id_del_trabajador).first()
        if trabajador_base:
            # Si la tabla 'trabajadores' tiene otra foto de perfil general, puedes borrarla aquí de forma idéntica
            
            # Borrado definitivo de opiniones asociadas y del registro del Trabajador
            db.query(Opinion).filter(Opinion.trabajador_id == id_del_trabajador).delete()
            db.execute(
                text("DELETE FROM trabajadores WHERE id = :t_id"),
                {"t_id": id_del_trabajador}
            )
            db.commit()
            return {"status": "success", "detail": "Se eliminó el aviso y su foto. Al ser el último, se dio de baja el perfil por completo."}
            
    return {"status": "success", "detail": "Aviso y su foto individual eliminados correctamente. Conservas tus otros servicios activos."}



#

##############################################
### ahora borro registro Trabajador

@app.delete("/Borro registro Trabajador")
async def delete_trabajador(trabajadorid: int, db: Session = Depends(get_db)):
    usertr = db.query(Trabajador).get({"id": trabajadorid})
    #elimino la fila que es unica. Con el get solucioné el problema de selección multiple filas con datos: 10,3, 10,4
    if not usertr:  
        return("No existe ese Trabajador")
    db.delete(usertr)
    db.commit()
    return(usertr)
 
##############################################
### ahora borro registro de la tabla asociativa
# Mucho laburo
@app.delete("/Borro registro Relación Trabajador Servicio1aN")
async def delete_Relacion_trabajador_servicio(servicioid: int, trabajadorid: int, db: Session = Depends(get_db)):
    usersi = db.query(Servicios_Trabajadores).get({"id":int(str(servicioid)+str(trabajadorid)),"servicio_id": servicioid, "trabajador_id": trabajadorid})
    #falta eliminarlo por método Manu
    #elimino la fila que es unica. Con el get solucioné el problema de selección multiple filas con datos: 10,3, 10,4
    if not usersi:  
        return("No existe ese Servicio con ese Trabajador")
    db.delete(usersi)
    db.commit()
    return(usersi)
 
#############################################
# 28 octubre 2026 modificado para permitir que un trabajador tenga 2 servicios
# por cada registro en tabla Trabajadores se pueden registrar 2 servicios o más en tabla ServiciosTrabajadores
# al eliminar un trabajador en tabla Trabajadores se eliminan esos trabajadores en tabla Servicios_Trabajadores
# al modificar descripción o foto en tabla Trabajador se visualiza esa modificación en todos los registros
from sqlalchemy import text

@app.delete("/Borro registro Relación Trabajador Servicio")
async def delete_Relacion_trabajador_servicio(servicioid: int, trabajadorid: int, db: Session = Depends(get_db)):
    # 🧮 1. Calculamos el ID compuesto exacto bajo tu fórmula original
    id_compuesto = int(str(servicioid) + str(trabajadorid))
    
    # 🔍 2. Verificamos la existencia previa del aviso de forma limpia
    existe_aviso = db.query(Servicios_Trabajadores).filter(
        Servicios_Trabajadores.id == id_compuesto
    ).first()
    
    if not existe_aviso:
        raise HTTPException(status_code=404, detail="No existe ese Servicio asociado a ese Trabajador")
    
    # 🛡️ 3. OPERACIÓN CONEXIÓN CRUDA (Aislamiento Total del ORM):
    # Abrimos una conexión directa desde el motor físico de Postgres. Esto anula por completo 
    # cualquier cascade de SQLAlchemy en memoria y congela las relaciones ocultas.
    with engine.begin() as conexion_directa:
        # A. Borramos única y exclusivamente la fila de la tabla asociativa servicios_trabajadores
        conexion_directa.execute(
            text("DELETE FROM servicios_trabajadores WHERE id = :id_compuesto"),
            {"id_compuesto": id_compuesto}
        )
        
        # B. Conteo físico real directo a las tablas de PostgreSQL
        resultado_conteo = conexion_directa.execute(
            text("SELECT COUNT(*) FROM servicios_trabajadores WHERE trabajador_id = :trabajador_id"),
            {"trabajador_id": trabajadorid}
        ).scalar()
        
    # Sincronizamos y limpiamos la sesión principal del endpoint para informarle del borrado físico
    db.commit()
    db.close()
    
    # Volvemos a abrir la sesión limpia para evaluar el remanente real
    db = Session(bind=engine)
    servicios_restantes = resultado_conteo if resultado_conteo is not None else 0
    
    # 🛑 4. Si de verdad ya NO le queda ningún otro servicio en la app, limpiamos el perfil base
    if servicios_restantes == 0:
        trabajador_base = db.query(Trabajador).filter(Trabajador.id == trabajadorid).first()
        if trabajador_base:
            # Borramos la foto de Cloudinary para no dejar archivos huérfanos
            if trabajador_base.foto and "cloudinary.com" in trabajador_base.foto:
                try:
                    cloudinary.config(
                        cloud_name='dnlios4ua', 
                        api_key='747777351831491', 
                        api_secret='mvqCvHtSJYQHgKhtEwAfsHw93FI', 
                        secure=True
                    )
                    public_id = trabajador_base.foto.split("/")[-1].split(".")[0]
                    cloudinary.uploader.destroy(public_id)
                except Exception as e:
                    print(f"⚠️ Error al limpiar Cloudinary: {e}")
            
            # Limpieza final absoluta por fuera del ORM
            with engine.begin() as conexion_limpieza:
                conexion_limpieza.execute(
                    text("DELETE FROM opiniones WHERE trabajador_id = :trabajador_id"),
                    {"trabajador_id": trabajadorid}
                )
                conexion_limpieza.execute(
                    text("DELETE FROM trabajadores WHERE id = :trabajador_id"),
                    {"trabajador_id": trabajadorid}
                )
            db.commit()
            return {"status": "success", "msg": "Se eliminó el servicio. Al ser el último, se dio de baja la cuenta de la plataforma."}
            
    # El trabajador conserva otros oficios fijos en la base de datos física de Postgres
    return {"status": "success", "msg": f"Aviso del servicio {servicioid} eliminado correctamente. El trabajador conserva sus otros oficios activos."}


from fastapi import Depends
from sqlalchemy.orm import Session
# from models import Opinion

#@app.get("/opiniones_por_trabajador/{trabajador_id}", response_model=list[OpinionOut])
#def opiniones_por_trabajador(trabajador_id: int, db: Session = Depends(get_db)):
 #   opiniones = db.query(Opinion).filter(Opinion.trabajador_id == trabajador_id).order_by(Opinion.fecha.desc()).all()
  #  return opiniones

@app.get("/opiniones_por_trabajador/{trabajador_id}")
def opiniones_por_trabajador(trabajador_id: int, db: Session = Depends(get_db)):
    opiniones = db.query(Opinion).filter(Opinion.trabajador_id == trabajador_id).order_by(Opinion.id.desc()).all()
    return opiniones

#@app.get("/opiniones_por_trabajador/{trabajador_id}")
#def opiniones_por_trabajador(trabajador_id: int):
#    return OPINIONES.get(trabajador_id, [])
  


@app.get("/Obtengo_registro_Relación_Trabajador_Servicio")
async def Busco_Relacion_trabajador_servicio(servicioid: int, trabajadorid: int, db: Session = Depends(get_db)):
    usersi = db.query(Servicios_Trabajadores).get({"id":int(str(servicioid)+str(trabajadorid)),"servicio_id": servicioid, "trabajador_id": trabajadorid})
    #falta eliminarlo por método Manu
    #elimino la fila que es unica. Con el get solucioné el problema de selección multiple filas con datos: 10,3, 10,4
    if not usersi:  
        return("No existe ese Servicio con ese Trabajador")
    db_serviciostrabajadoresId = db.query(Servicios_Trabajadores.id).all() 
    db_serviciostrabajadores = db.query(Servicios_Trabajadores.servicio_id).all() 
    db_serviciostrabajadores1 = db.query(Servicios_Trabajadores.trabajador_id).all() 
    #db_serviciostrabajadores2 = db.query(Servicios_Trabajadores.precioxhora).all() 
    db_serviciostrabajadores3 = db.query(Servicio.titulo).all() 
    tit = [row[0] for row in db_serviciostrabajadores3] 

   
    db_servicios =  db.query(Servicio.id).all() 
    tas = [row[0] for row in db_servicios]  

    db_trabajadores = db.query(Trabajador.id).all()
    db_trabajadoresname = db.query(Trabajador.nombre).all()
    tat = [row[0] for row in db_trabajadoresname]

    tags = [row[0] for row in db_serviciostrabajadores]  
    tags1 = [row[0] for row in db_serviciostrabajadores1]  
    #pxh =   [row[0] for row in db_serviciostrabajadores2] 
    clave =  [row[0] for row in db_serviciostrabajadoresId] 


#+ Recorro la tabla servicios_trabajadores y listo sus contenidos en users. Esto lo hago de 1 sola vez en lugar de hacer multiples querys

    users=''
    for i in range(0, len(tags1)):
        #Manu
        users = users +  str(clave[i]) + ' '+str(db.query(Servicio).get({"id": tags[i]}).id) + '-' + db.query(Servicio).get({"id": tags[i]}).titulo +' ============> '+str(db.query(Trabajador).get({"id": tags1[i]}).id) + '-' + db.query(Trabajador).get({"id": tags1[i]}).nombre  
        ##users = users +  str(clave[i]) + ' '+str([ s.id for s in db_servicios if s.id == tags[i]]) + '-' + str([ tit[s.id-1] for s in db_servicios if s.id == tags[i]])  +' ============> '+str([ s.id for s in db_trabajadores if s.id == tags1[i]]) + '-' + str([ tat[s.id-1] for s in db_trabajadores if s.id == tags1[i]])  + " Precio por Hora $ " + str(pxh[i]) + '---'
    users = users.split(sep='---', maxsplit=-1)
    #return {'Servicios': tags, 'Trabajadores': tags1,  'Nombres de Servicios': tangarr, 'Nombres de Trabajadores': cgtarr,'Clave - Nombre de Trabajador y Clave - Servicio': users}
    #return {'Claves - Nombre de Trabajador y Servicio Ofrecido por él': users}
    return usersi
#############################################


##########

@app.get("/Listo_registros_Profesion_Trabajador_Servicio/{param}")
async def Listo_Profesion_trabajador_servicio(param: str, db: Session = Depends(get_db)):

    # Cuento los registros de servicios_trabajadores existentes
    db_profes = db.query(Servicios_Trabajadores).join(Servicio).join(Trabajador).filter(Servicio.titulo == param).count() 
    # Selecciono las columnas a listar: Joint de las 3 tablas de 
    db_stmt = select(Servicios_Trabajadores.id, Servicio.titulo, Trabajador.nombre,Trabajador.wsapp,Trabajador.foto, Trabajador.penales, Trabajador.id).select_from (Servicios_Trabajadores).join (Servicio).join(Trabajador).where(Servicio.titulo == param and Servicio.id == Servicios_Trabajadores.servicio_id and Servicios_Trabajadores.trabajador_id == Trabajador.id) 
    
    # ejecuto la consulta
    result = db.execute(db_stmt)
    # asigno los valores a los 4 campos seleccionados
    id =  [row[0] for row in result]

    result = db.execute(db_stmt)
    servicio =  [row[1] for row in result]

    result = db.execute(db_stmt)
    nombre =  [row[2] for row in result]

    result = db.execute(db_stmt)
    wsapp =  [row[3] for row in result]
    #wsapp =  [row[5] for row in result]

# agregado foto y penales
    result = db.execute(db_stmt)
    foto =  [row[4] for row in result]
    #foto =  [row[6] for row in result]

    result = db.execute(db_stmt)
    penales =  [row[5] for row in result]
    #penales =  [row[7] for row in result]
# agregue clave del trabajador para opiniones
    result = db.execute(db_stmt)
    tid =  [row[6] for row in result]
    #tid =  [row[8] for row in result]

    
    a=[]
    #b=''
    #genero tantos strings al front como registros existen de servicios_trabajadores
    for i in range(0, db_profes):
        a = a +[servicio[i]]+[nombre[i]]+['---']+[wsapp[i]]+[foto[i]]+[penales[i]]+[id[i]]+[tid[i]]
        #a = a +[servicio[i]]+[nombre[i]]+['---']+['*****']+['./'+foto[i]]

        #a = a +str(id[i])+' '+str(servicio[i])+' '+str(nombre[i])+' ' + ' $'+str(costo[i])+' ' +str(foto[i])+'---'
        #### jul 02 
        # w = wsapp[i]
        #b= b +str(foto[i])
    #a = a.split(sep='---', maxsplit=-1)
    #b = b.split(sep='---', maxsplit=-1)

    #a.pop() 
    #'./claudio.jpeg'
    
    # jul 02
    # return {'RegLog': a, 'Ws':w }
    return {'RegLog': a }

#############################################

@app.get("/Trabajador_Servicios_Relacionados")
async def get_Relacion_Trabajador_Servicios(db: Session = Depends(get_db)):
    db_serviciostrabajadoresId = db.query(Servicios_Trabajadores.id).all() 
    db_serviciostrabajadores = db.query(Servicios_Trabajadores.servicio_id).all() 
    db_serviciostrabajadores1 = db.query(Servicios_Trabajadores.trabajador_id).all() 
    #db_serviciostrabajadores2 = db.query(Servicios_Trabajadores.precioxhora).all() 
    db_serviciostrabajadores3 = db.query(Servicio.titulo).all() 
    tit = [row[0] for row in db_serviciostrabajadores3] 

   
    db_servicios =  db.query(Servicio.id).all() 
    tas = [row[0] for row in db_servicios]  

    db_trabajadores = db.query(Trabajador.id).all()
    db_trabajadoresname = db.query(Trabajador.nombre).all()
    tat = [row[0] for row in db_trabajadoresname]

    tags = [row[0] for row in db_serviciostrabajadores]  
    tags1 = [row[0] for row in db_serviciostrabajadores1]  
    #pxh =   [row[0] for row in db_serviciostrabajadores2] 
    clave =  [row[0] for row in db_serviciostrabajadoresId] 

    
#+ Recorro la tabla servicios_trabajadores y listo sus contenidos en users. Esto lo hago de 1 sola vez en lugar de hacer multiples querys

    users=''
    for i in range(0, len(tags1)):
        #Manu
        #users = users +  "Iden: " + str(clave[i]) + ' '+str(db.query(Servicio).get({"id": tags[i]}).id) + '-' + db.query(Servicio).get({"id": tags[i]}).titulo +' ============> '+str(db.query(Trabajador).get({"id": tags1[i]}).id) + '-' + db.query(Trabajador).get({"id": tags1[i]}).nombre  + " Precio por Hora $ " + str(pxh[i]) + '---'
        users = users +  str(clave[i]) + ' '+str([ s.id for s in db_servicios if s.id == tags[i]]) + '-' + str([ tit[s.id-1] for s in db_servicios if s.id == tags[i]])  +' ============> '+str([ s.id for s in db_trabajadores if s.id == tags1[i]]) + '-' + str([ tat[s.id-1] for s in db_trabajadores if s.id == tags1[i]])  + '---'
    users = users.split(sep='---', maxsplit=-1)
    #return {'Servicios': tags, 'Trabajadores': tags1,  'Nombres de Servicios': tangarr, 'Nombres de Trabajadores': cgtarr,'Clave - Nombre de Trabajador y Clave - Servicio': users}
    #return {'Claves - Nombre de Trabajador y Servicio Ofrecido por él': users}
    return users
#############################################
@app.get("/Usuarios_Trabajadores_Servicios_Relacionados")
async def get_Relacion_Usuario_Trabajador_Servicios(db: Session = Depends(get_db)):
    db_servicios =  db.query(Servicio.id).all() 
    db_serviciostrabajadores = db.query(Servicios_Trabajadores).all()
    db_servtrab = db.query(Servicios_Trabajadores.servicio_id).all() 
    ##db_usuarisserviciostrabajadores = db.query(Usuarios_Servicios_Trabajadores.servicio_trabajador_id).all() 
    ##db_ususertra = db.query(Usuarios_Servicios_Trabajadores.usuario_id).all() 
    ##cla  = [row[0] for row in db_ususertra]
    ##db_ust = db.query(Usuarios_Servicios_Trabajadores.servicio_trabajador_id).all() 
    ##clo  = [row[0] for row in db_ust]
    ##db_usuarios = db.query(Usuarios_Servicios_Trabajadores.usuario_id).all() 
    #determino los contratos
    ##claves = [row[0] for row in db_usuarisserviciostrabajadores]
    
    # determino los usuarios con contrato
    ##usus = [row[0] for row in db_usuarios]
    ##tags = [row[0] for row in db_servtrab] 
    ##db_serviciostrabajadores3 = db.query(Servicio.titulo).all() 
    ##tit = [row[0] for row in db_serviciostrabajadores3] 
    ##db_trabajadoresname = db.query(Trabajador.nombre).all()
    
    ##tat = [row[0] for row in db_trabajadoresname]
    ##db_serviciostrabajadores2 = db.query(Servicios_Trabajadores.precioxhora).all() 
    ##pxh =   [row[0] for row in db_serviciostrabajadores2]
    ##db_usuarioname = db.query(Usuario.nombre).all()
    ##nom = [row[0] for row in db_usuarioname] 
    # Manu userst=list(range(len(usus)))
    ##userst=list(range(len(usus)))
    ##users=''
    
    ##for i in range(0, len(usus)):
        ##users = users +str(set([s.usuario_id  for s in db_ususertra if cla[i] == s.usuario_id])) + str(set([nom[s.usuario_id-1]  for s in db_ususertra if cla[i] == s.usuario_id]))  + '----------->' + str(set([s.servicio_trabajador_id  for s in db_ust if clo[i] == s.servicio_trabajador_id])) + str([ tit[s.servicio_id-1]  for s in db_serviciostrabajadores if claves[i] == s.id]) + str([ tat[s.trabajador_id-1]  for s in db_serviciostrabajadores if claves[i] == s.id])  + " Precio por Hora $ " + str([ pxh[s.trabajador_id-1]  for s in db_serviciostrabajadores if claves[i] == s.id]) + '///'
    ##users = users.split(sep='///', maxsplit=-1)
        #users = users + str([ tit[t.id-1] for t in db_servicios if t.id == tags[j]]) 
           
           # Manu
           # Manu userst[i] = [ s for s in db_serviciostrabajadores if s.id == claves[i]]
           # Mejoro lo de Manu
           
  
           #userst[i] = db_serviciostrabajadores.filter(id == claves[i])
           #userst[i] = db.query(Servicios_Trabajadores).where (Servicios_Trabajadores.id == claves[i]).all()  
           #cadena=cadena + str(userst[i].values())
    # Manu return {'Usuarios': usus,  'Contratos': userst}
    #return {'Usuarios': usus,  'Contratos': users}
    ##return {'Usuario contrató a: -----------> ':users}
    ###return users

    #return {'Usuarios': usus,  'Contratos': cadena}
    #return {'Claves': len(claves)}
  
####################################################
@app.get("/ServiciosPesado/")
async def Servicios(db: Session = Depends(get_db)):

    # Cuento los registros de servicios_trabajadores existentes
    db_servicios = db.query(Servicio.id).all()
    tags = [row[0] for row in db_servicios] 
    # Selecciono las columnas a listar: Joint de las 3 tablas de 
    # ordenado alfabeticamente 
    db_stmt = select(Servicio.titulo).select_from(Servicio).order_by(Servicio.titulo.asc())
    # ejecuto la consulta
    result = db.execute(db_stmt)
    # asigno los valores a los 4 campos seleccionados
    servicio =  [row[0] for row in result]

    a=''
    #genero tantos strings al front como registros existen de servicios_trabajadores
    for i in range(0, len(tags)):
        a = a +str(servicio[i])+'---'
    a = a.split(sep='---', maxsplit=-1)
    a.pop()
    return {'RegLog': a }
####################################################
from typing import Optional
from fastapi import Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

@app.get("/ServiciosA/")
async def Servicios(
    q: Optional[str] = Query(default=None, min_length=1),
    db: Session = Depends(get_db)
):
    # 1. Si no llega texto de búsqueda, devolvemos lista vacía al instante
    if not q or not q.strip():
        return {"RegLog": []}

    texto_busqueda = q.strip()

    # 2. Filtramos directamente en la base de datos por los que empiezan con 'q' (insensible a mayúsculas)
    # y limitamos a 50 resultados para que viaje en milisegundos al celular
    stmt = (
        select(Servicio.titulo)
        .where(Servicio.titulo.ilike(f"{texto_busqueda}%"))
        .order_by(Servicio.titulo.asc())
        .limit(50)
    )

    resultados = db.execute(stmt).scalars().all()

    return {"RegLog": resultados}

####################################################
from sqlalchemy import case, func, select

@app.get("/Servicios/")
async def Servicios(
    q: Optional[str] = Query(default=None, min_length=1),
    db: Session = Depends(get_db)
):
    if not q or not q.strip():
        return {"RegLog": []}

    texto_busqueda = q.strip()

    prioridad = case(
        (func.unaccent(Servicio.titulo).ilike(func.unaccent(f"{texto_busqueda}%")), 0),
        else_=1
    )

    stmt = (
        select(Servicio.titulo)
        .where(func.unaccent(Servicio.titulo).ilike(func.unaccent(f"%{texto_busqueda}%")))
        .order_by(prioridad, Servicio.titulo.asc())
        .limit(50)
    )

    resultados = db.execute(stmt).scalars().all()

    return {"RegLog": resultados}

####################################################

@app.get("/Servicios_React/")
async def Servicios(db: Session = Depends(get_db)):

    # Cuento los registros de servicios_trabajadores existentes
    db_servicios = db.query(Servicio.id).all()
    tags = [row[0] for row in db_servicios] 
    # Selecciono las columnas a listar: Joint de las 3 tablas de 
    db_stmt = select(Servicio.titulo).select_from (Servicio) 
    
    # ejecuto la consulta
    result = db.execute(db_stmt)
    # asigno los valores a los 4 campos seleccionados
    servicio =  [row[0] for row in result]

    a=''
    #genero tantos strings al front como registros existen de servicios_trabajadores
    for i in range(0, len(tags)):
        a = a +str(tags[i])+' '+str(servicio[i])+'---'
    a = a.split(sep='---', maxsplit=-1)
    a.pop()
    a = [
    #{int(linea.split(' ', 1)[0]), linea.split(' ', 1)[1]}
    {"id": int(linea.split(' ', 1)[0]), "nombre": linea.split(' ', 1)[1]}
    
    for linea in a]
    return {'RegLog': a }
####################################################

@app.get("/Servicios/{id}", response_model=ServicioSchema)
async def get_servicio(id: int, db: Session = Depends(get_db)):
    db_servicio = db.query(Servicio).options(joinedload(Servicio.trabajadores)).\
        where(Servicio.id == id).one()
    return db_servicio


@app.get("/Trabajadores/{id}", response_model=TrabajadorSchema)
async def get_trabajador(id: int, db: Session = Depends(get_db)):
    db_trabajador = db.query(Trabajador).options(joinedload(Trabajador.servicios)).\
        where(Trabajador.id == id).one()
    return db_trabajador


@app.get("/TrabajadoresOld")
async def get_trabajadores(db: Session = Depends(get_db)):
    db_trabajadores = db.query(Trabajador.id).all()
    #db_authors = db.query(Author).options(joinedload(Author.books)).all()
    tags1 = [row[0] for row in db_trabajadores] 
    db_trabajadoresname = db.query(Trabajador.nombre).all()
    tat = [row[0] for row in db_trabajadoresname]
    #Ahora busco los trabajadores
    mi_lista = []
    users=''
    for i in range(0, len(tags1)):
       
       #users = users + str(db.query(Trabajador).get({"id": tags[i]}).id) + ' ' + db.query(Trabajador).get({"id": tags[i]}).nombre + '---'
       users = users +str([ s.id for s in db_trabajadores if s.id == tags1[i]]) + '-' + str([ tat[s.id-1] for s in db_trabajadores if s.id == tags1[i]]) + '---'
    users = users.split(sep='---', maxsplit=-1)
    #return {'Clave y Nombrs de Trabajador': users}
    return users
## 30 de octubre de 2026
## 18 de junio
## 18 de junio
@app.get("/Listo_trabajadoresPorServicio/{titulo_servicio}")
def listar_trabajadores_por_servicio(titulo_servicio: str, db: Session = Depends(get_db)):
    consulta = (
        db.query(
            Servicio.titulo,                # row[0]
            Trabajador.id,                 # row[1]
            Trabajador.nombre,             # row[2]
            Servicios_Trabajadores.penales,# row[3]
            Servicios_Trabajadores.foto,   # row[4]
            Trabajador.wsapp,              # row[5]
            Trabajador.latitud,            # row[6]
            Trabajador.longitud,           # row[7]
            Trabajador.token,              # row[8]
            Servicios_Trabajadores.precio  # 🌟 row[9] REQUERIDO: Extrae el precio de la base de datos
        )
        .join(Servicios_Trabajadores, Servicio.id == Servicios_Trabajadores.servicio_id)
        .join(Trabajador, Trabajador.id == Servicios_Trabajadores.trabajador_id)
        .filter(Servicio.titulo == titulo_servicio)
        .all()
    )

    resultado = [
        {
            "servicio": row[0],
            "id": row[1],
            "nombre": row[2],
            "penales": row[3],
            "foto": row[4],
            "wsapp": row[5],
            "Latitud": row[6],
            "Longitud": row[7],
            "token": row[8],
            "precio": str(row[9]) if row[9] is not None else "0"  # 🌟 Envía el precio limpio como texto
        }
        for row in consulta
    ]

    return {"trabajadores": resultado}


###########F I N BackEnd #########################################



## 18 de junio
@app.get("/Listo_trabajadoresPorServicioV/{titulo_servicio}")
def listar_trabajadores_por_servicio(titulo_servicio: str, db: Session = Depends(get_db)):
    consulta = (
        db.query(Servicio.titulo, Trabajador.id, Trabajador.nombre, Trabajador.penales, Trabajador.foto, Trabajador.wsapp, Trabajador.latitud, Trabajador.longitud, Trabajador.token)
        .join(Servicios_Trabajadores, Servicio.id == Servicios_Trabajadores.servicio_id)
        .join(Trabajador, Trabajador.id == Servicios_Trabajadores.trabajador_id)
        .filter(Servicio.titulo == titulo_servicio)
        .all()
    )

    resultado = [
        {
            "servicio": row[0],
            "id": row[1],
            "nombre": row[2],
            "penales": row[3],
            "foto": row[4],
            "wsapp": row[5],
            "Latitud": row[6],
            "Longitud": row[7],
                        # 🌟 LA SOLUCIÓN: Agrega esta línea para que viaje el token en el listado
            "token": row[8] 
        }
        for row in consulta
    ]

    return {"trabajadores": resultado}

###########F I N BackEnd #########################################
@app.post("/tracking/", status_code=status.HTTP_201_CREATED)
async def crear_tracking(tracking: TrackingCreate, db: Session = Depends(get_db)):
    nuevo_tracking = Tracking(
        latitud=tracking.latitud,
        longitud=tracking.longitud,
        id_android=tracking.id_android,
        comercio_id=tracking.comercio_id,  # FASE 1
        fecha_hora=datetime.now(timezone.utc)  # Fecha calculada en backend
    )
    db.add(nuevo_tracking)
    db.commit()
    db.refresh(nuevo_tracking)
    return {"mensaje": "Tracking registrado", "id": nuevo_tracking.id}


############## FASE 1 - ENDPOINTS NUEVOS (los anteriores no se tocaron) ##############

# Comercios activos (para SelectorComercios)
@app.get("/comercios/")
def listar_comercios(db: Session = Depends(get_db)):
    filas = (
        db.query(Comercio.id, Comercio.nombre, Comercio.whatsapp, Comercio.direccion, Comercio.localidad)
        .filter(Comercio.activo.is_(True))
        .order_by(Comercio.nombre)
        .all()
    )
    # tiene_whatsapp: la web avisa antes de intentar un pedido a un comercio sin número.
    # whatsapp, direccion y localidad se muestran junto al nombre del comercio elegido.
    comercios = []
    for f in filas:
        wa = _whatsapp_internacional(f[2])
        comercios.append({
            "id": f[0],
            "nombre": f[1],
            "tiene_whatsapp": wa is not None,
            "whatsapp": wa or "",
            "direccion": f[3] or "",
            "localidad": f[4] or "",
        })
    return {"comercios": comercios}


# Rubros que vende un comercio, buscados por: palabras del rubro, y (desde la 1.ª letra)
# nombre o descripción de sus productos. Devuelve "RegLog" (como /Servicios/) y,
# cuando el rubro apareció por un producto, "detalle" con el producto que coincidió.
_CONECTORES = {"y", "e", "o", "u", "de", "del", "la", "las", "el", "los", "con", "para", "en", "a", "al", "por", "sin"}


def _norm(texto) -> str:
    t = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in t if unicodedata.category(c) != "Mn").lower()


def _palabras(texto):
    return [p for p in re.split(r"[^a-z0-9]+", _norm(texto)) if p and p not in _CONECTORES]


def _coincide(texto, buscado: str) -> bool:
    """El texto buscado es el comienzo de alguna palabra (sin contar conectores)."""
    if " " in buscado:
        return re.search(r"(^|[^a-z0-9])" + re.escape(buscado), _norm(texto)) is not None
    return any(p.startswith(buscado) for p in _palabras(texto))


_RELLENO = _CONECTORES | {
    "quiero", "busco", "buscando", "necesito", "dame", "hay", "tenes", "tienen", "comprar",
    "pedir", "favor", "me", "un", "una", "unos", "unas", "lo", "mi", "algo", "queria", "quisiera",
}


def _tokens(buscado: str):
    """Palabras de la búsqueda. En frases se descarta el relleno ("quiero", "busco", "de"...)."""
    partes = buscado.split()
    if len(partes) > 1:
        utiles = [p for p in partes if p not in _RELLENO]
        return utiles or partes
    return partes


def _todas(textos, tokens) -> bool:
    """Cada palabra buscada es el comienzo de alguna palabra de los textos (en cualquier orden)."""
    palabras = [p for t in textos for p in re.split(r"[^a-z0-9]+", _norm(t)) if p]
    return all(any(w.startswith(tok) for w in palabras) for tok in tokens)


@app.get("/comercios/{comercio_id}/servicios/")
def servicios_de_comercio(
    comercio_id: int,
    q: Optional[str] = Query(default=None, min_length=1),
    db: Session = Depends(get_db)
):
    buscado = re.sub(r"[^a-z0-9 ]+", " ", _norm(q)) if q else ""
    buscado = re.sub(r"\s+", " ", buscado).strip()
    if not buscado:
        return {"RegLog": [], "detalle": {}}
    tokens = _tokens(buscado)
    if len(tokens) == 1:
        buscado = tokens[0]   # "quiero yerba" -> "yerba"
    varias = len(tokens) > 1

    filas = (
        db.query(Servicio.titulo, Trabajador.nombre,
                 func.coalesce(Comercio_Producto.descripcion, Servicios_Trabajadores.penales))
        .join(Servicios_Trabajadores, Servicio.id == Servicios_Trabajadores.servicio_id)
        .join(Trabajador, Trabajador.id == Servicios_Trabajadores.trabajador_id)
        .join(Comercio_Producto, Comercio_Producto.trabajador_id == Trabajador.id)
        .filter(
            Comercio_Producto.comercio_id == comercio_id,
            Comercio_Producto.activo.is_(True),
        )
        .all()
    )

    prioridad = {}   # rubro -> 0 empieza igual, 1 palabra del rubro, 2 por un producto
    detalle = {}     # rubro -> producto que coincidió (solo si apareció por un producto)
    por_nombre = set()  # rubros cuyo detalle ya es un producto que coincide por su NOMBRE

    for titulo, nombre, descripcion in filas:
        if _norm(titulo).startswith(buscado):
            prioridad[titulo] = 0
        elif (_todas([titulo], tokens) if varias else _coincide(titulo, buscado)):
            prioridad[titulo] = min(prioridad.get(titulo, 1), 1)
        else:
            en_nombre = _todas([nombre], tokens) if varias else _coincide(nombre, buscado)
            en_algo = en_nombre or (
                _todas([titulo, nombre, descripcion], tokens) if varias else _coincide(descripcion, buscado)
            )
            # Se muestra de ejemplo un producto que coincida por el nombre antes que por la descripción
            if en_algo and titulo not in por_nombre and (en_nombre or titulo not in detalle):
                prioridad.setdefault(titulo, 2)
                if prioridad[titulo] == 2:
                    texto = re.sub(r"\s*\([^()]*\)\s*$", "", descripcion or "")
                    detalle[titulo] = f"{nombre} · {texto}" if texto else nombre
                    if en_nombre:
                        por_nombre.add(titulo)

    rubros = sorted(prioridad, key=lambda t: (prioridad[t], t))[:50]
    return {
        "RegLog": rubros,
        "detalle": {t: detalle[t] for t in rubros if prioridad[t] == 2 and t in detalle},
    }


# Búsqueda directa de PRODUCTOS de un comercio (la tienda muestra las tarjetas sin pasar por el rubro).
# Orden de prioridad (se devuelve el primer grupo que tenga resultados):
#   1) coinciden por el NOMBRE del producto, y también los que tienen en la DESCRIPCIÓN
#      la PALABRA EXACTA buscada (ej. "sal" -> "Sal fina…" y "Manteca con sal")
#   2) coinciden por el comienzo de una palabra de la DESCRIPCIÓN
#   3) coinciden por el RUBRO (ej. "beb" -> todos los de Bebidas)
# "rubros" trae los rubros relacionados, para ofrecer "ver todo el rubro".
@app.get("/comercios/{comercio_id}/buscar")
def buscar_productos_de_comercio(
    comercio_id: int,
    q: Optional[str] = Query(default=None, min_length=1),
    db: Session = Depends(get_db),
):
    buscado = re.sub(r"[^a-z0-9 ]+", " ", _norm(q)) if q else ""
    buscado = re.sub(r"\s+", " ", buscado).strip()
    if not buscado:
        return {"productos": [], "rubros": []}
    tokens = _tokens(buscado)
    if len(tokens) == 1:
        buscado = tokens[0]
    varias = len(tokens) > 1

    filas = (
        db.query(
            Servicio.titulo,                                                               # 0
            Trabajador.id,                                                                 # 1
            Trabajador.nombre,                                                             # 2
            func.coalesce(Comercio_Producto.descripcion, Servicios_Trabajadores.penales),  # 3
            func.coalesce(Comercio_Producto.foto, Servicios_Trabajadores.foto),            # 4
            Comercio.whatsapp,                                                             # 5
            func.coalesce(Comercio.latitud, Trabajador.latitud),                           # 6
            func.coalesce(Comercio.longitud, Trabajador.longitud),                         # 7
            Trabajador.token,                                                              # 8
            Comercio_Producto.precio,                                                      # 9
        )
        .join(Servicios_Trabajadores, Servicio.id == Servicios_Trabajadores.servicio_id)
        .join(Trabajador, Trabajador.id == Servicios_Trabajadores.trabajador_id)
        .join(Comercio_Producto, Comercio_Producto.trabajador_id == Trabajador.id)
        .join(Comercio, Comercio.id == Comercio_Producto.comercio_id)
        .filter(
            Comercio.id == comercio_id,
            Comercio.activo.is_(True),
            Comercio_Producto.activo.is_(True),
        )
        .all()
    )

    def por_rubro(titulo):
        if varias:
            return _todas([titulo], tokens)
        return _norm(titulo).startswith(buscado) or _coincide(titulo, buscado)

    def palabra_exacta(texto):
        palabras = set(re.split(r"[^a-z0-9]+", _norm(texto)))
        return all(tok in palabras for tok in tokens)

    por_nombre, por_exacta, por_descripcion, del_rubro = [], [], [], []
    for f in filas:
        titulo, nombre, descripcion = f[0], f[2], f[3]
        if (_todas([nombre], tokens) if varias else _coincide(nombre, buscado)):
            por_nombre.append(f)
        elif palabra_exacta(f"{nombre} {descripcion}"):
            por_exacta.append(f)
        elif (_todas([nombre, descripcion], tokens) if varias else _coincide(descripcion, buscado)):
            por_descripcion.append(f)
        elif por_rubro(titulo) or (varias and _todas([titulo, nombre, descripcion], tokens)):
            del_rubro.append(f)

    def ordenar(grupo):
        return sorted(grupo, key=lambda f: (_norm(f[0]), _norm(f[2])))

    # Primer grupo: primero los que tienen la PALABRA EXACTA (en nombre o descripción),
    # después los que solo empiezan igual en el nombre (ej. "sal": Celusal antes que La Salteña)
    primer_grupo = sorted(
        por_nombre + por_exacta,
        key=lambda f: (0 if palabra_exacta(f"{f[2]} {f[3]}") else 1, _norm(f[0]), _norm(f[2])),
    )
    elegidos = primer_grupo or ordenar(por_descripcion) or ordenar(del_rubro)
    elegidos = elegidos[:60]

    # Rubros para "ver todo": primero los que coinciden por su nombre, después los de los resultados
    rubros = []
    for t in sorted({f[0] for f in filas if por_rubro(f[0])}, key=_norm) + [f[0] for f in elegidos]:
        if t not in rubros:
            rubros.append(t)

    return {
        "productos": [
            {
                "servicio": f[0], "id": f[1], "nombre": f[2], "penales": f[3], "foto": f[4],
                "wsapp": f[5], "Latitud": f[6], "Longitud": f[7], "token": f[8],
                "precio": str(f[9]) if f[9] is not None else "0",
            }
            for f in elegidos
        ],
        "rubros": rubros[:8],
    }


# Igual que /Listo_trabajadoresPorServicio/ pero con el precio y el WhatsApp del comercio
@app.get("/comercios/{comercio_id}/productos/{titulo_servicio}")
def listar_productos_de_comercio(
    comercio_id: int, titulo_servicio: str, db: Session = Depends(get_db)
):
    consulta = (
        db.query(
            Servicio.titulo,                                        # row[0]
            Trabajador.id,                                          # row[1]
            Trabajador.nombre,                                      # row[2]
            func.coalesce(Comercio_Producto.descripcion, Servicios_Trabajadores.penales),  # row[3]
            func.coalesce(Comercio_Producto.foto, Servicios_Trabajadores.foto),            # row[4]
            Comercio.whatsapp,                                      # row[5] WhatsApp del comercio
            func.coalesce(Comercio.latitud, Trabajador.latitud),    # row[6]
            func.coalesce(Comercio.longitud, Trabajador.longitud),  # row[7]
            Trabajador.token,                                       # row[8]
            Comercio_Producto.precio,                               # row[9] precio del comercio
        )
        .join(Servicios_Trabajadores, Servicio.id == Servicios_Trabajadores.servicio_id)
        .join(Trabajador, Trabajador.id == Servicios_Trabajadores.trabajador_id)
        .join(Comercio_Producto, Comercio_Producto.trabajador_id == Trabajador.id)
        .join(Comercio, Comercio.id == Comercio_Producto.comercio_id)
        .filter(
            Servicio.titulo == titulo_servicio,
            Comercio.id == comercio_id,
            Comercio.activo.is_(True),
            Comercio_Producto.activo.is_(True),
        )
        .all()
    )

    resultado = [
        {
            "servicio": row[0],
            "id": row[1],
            "nombre": row[2],
            "penales": row[3],
            "foto": row[4],
            "wsapp": row[5],
            "Latitud": row[6],
            "Longitud": row[7],
            "token": row[8],
            "precio": str(row[9]) if row[9] is not None else "0"
        }
        for row in consulta
    ]

    return {"trabajadores": resultado}

############## FASE 1 - PANEL DEL COMERCIO (propietario) ##############
_CLAVE_ITER = 200_000
_MAX_FOTO_BYTES = 6 * 1024 * 1024


def _normalizar_clave(clave: str) -> str:
    return re.sub(r"[\s-]", "", clave or "").upper()


def _hash_clave(clave: str, sal_hex: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256", _normalizar_clave(clave).encode("utf-8"), bytes.fromhex(sal_hex), _CLAVE_ITER
    ).hex()


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class PropietarioLogin(BaseModel):
    comercio_id: int
    clave: str


class PropietarioProductoUpdate(BaseModel):
    descripcion: Optional[str] = None
    precio: Optional[str] = None


def comercio_actual(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> Comercio:
    """Identifica al comercio por el token de su sesión (encabezado Authorization: Bearer ...)."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Sesión no válida")
    token = authorization[7:].strip()
    ahora = datetime.now(timezone.utc)
    sesion = (
        db.query(Comercio_Sesion)
        .filter(Comercio_Sesion.token_hash == _hash_token(token), Comercio_Sesion.expira > ahora)
        .first()
    )
    if not sesion:
        raise HTTPException(status_code=401, detail="Sesión vencida")
    comercio = (
        db.query(Comercio)
        .filter(Comercio.id == sesion.comercio_id, Comercio.activo.is_(True))
        .first()
    )
    if not comercio:
        raise HTTPException(status_code=401, detail="Sesión no válida")
    return comercio


@app.post("/propietario/login")
def propietario_login(datos: PropietarioLogin, db: Session = Depends(get_db)):
    ahora = datetime.now(timezone.utc)
    comercio = (
        db.query(Comercio)
        .filter(Comercio.id == datos.comercio_id, Comercio.activo.is_(True))
        .first()
    )
    if not comercio or not comercio.clave_hash or not comercio.clave_sal:
        raise HTTPException(status_code=401, detail="Comercio o clave incorrectos")

    if comercio.bloqueado_hasta and comercio.bloqueado_hasta > ahora:
        raise HTTPException(status_code=429, detail="Demasiados intentos. Probá de nuevo en unos minutos.")

    calculado = _hash_clave(datos.clave, comercio.clave_sal)
    if not hmac.compare_digest(calculado, comercio.clave_hash):
        comercio.intentos_fallidos = (comercio.intentos_fallidos or 0) + 1
        if comercio.intentos_fallidos >= 5:
            comercio.bloqueado_hasta = ahora + timedelta(minutes=15)
            comercio.intentos_fallidos = 0
        db.commit()
        raise HTTPException(status_code=401, detail="Comercio o clave incorrectos")

    comercio.intentos_fallidos = 0
    comercio.bloqueado_hasta = None
    db.query(Comercio_Sesion).filter(Comercio_Sesion.expira < ahora).delete()
    token = secrets.token_urlsafe(32)
    db.add(Comercio_Sesion(
        comercio_id=comercio.id,
        token_hash=_hash_token(token),
        expira=ahora + timedelta(hours=12),
    ))
    db.commit()
    return {"token": token, "comercio": {"id": comercio.id, "nombre": comercio.nombre}}


@app.post("/propietario/logout")
def propietario_logout(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
):
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
        db.query(Comercio_Sesion).filter(Comercio_Sesion.token_hash == _hash_token(token)).delete()
        db.commit()
    return {"ok": True}


@app.get("/propietario/productos")
def propietario_productos(
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    filas = (
        db.query(
            Trabajador.id,                                                                   # 0
            Trabajador.nombre,                                                               # 1
            Servicio.titulo,                                                                 # 2
            func.coalesce(Comercio_Producto.descripcion, Servicios_Trabajadores.penales),    # 3
            Comercio_Producto.precio,                                                        # 4
            func.coalesce(Comercio_Producto.foto, Servicios_Trabajadores.foto),              # 5
            Comercio_Producto.foto,                                                          # 6 foto propia
        )
        .select_from(Comercio_Producto)
        .join(Trabajador, Trabajador.id == Comercio_Producto.trabajador_id)
        .join(Servicios_Trabajadores, Servicios_Trabajadores.trabajador_id == Trabajador.id)
        .join(Servicio, Servicio.id == Servicios_Trabajadores.servicio_id)
        .filter(Comercio_Producto.comercio_id == comercio.id, Comercio_Producto.activo.is_(True))
        .order_by(Servicio.titulo, Trabajador.nombre)
        .all()
    )
    return {
        "comercio": {"id": comercio.id, "nombre": comercio.nombre},
        "productos": [
            {
                "id": f[0],
                "nombre": f[1],
                "rubro": f[2],
                "descripcion": f[3] or "",
                "precio": f[4] or "",
                "foto": f[5] or "",
                "foto_propia": bool(f[6]),
            }
            for f in filas
        ],
    }


def _producto_del_comercio(db: Session, comercio: Comercio, trabajador_id: int) -> Comercio_Producto:
    cp = (
        db.query(Comercio_Producto)
        .filter(
            Comercio_Producto.comercio_id == comercio.id,
            Comercio_Producto.trabajador_id == trabajador_id,
            Comercio_Producto.activo.is_(True),
        )
        .first()
    )
    if not cp:
        raise HTTPException(status_code=404, detail="Producto no encontrado en tu comercio")
    return cp


@app.put("/propietario/productos/{trabajador_id}")
def propietario_actualizar_producto(
    trabajador_id: int,
    datos: PropietarioProductoUpdate,
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    cp = _producto_del_comercio(db, comercio, trabajador_id)

    if datos.precio is not None:
        precio = datos.precio.strip().replace(",", ".")
        if not re.fullmatch(r"\d{1,9}(\.\d{1,2})?", precio):
            raise HTTPException(status_code=422, detail="El precio debe ser un número, por ejemplo 1500 o 1500,50")
        cp.precio = precio

    if datos.descripcion is not None:
        descripcion = re.sub(r"\s+", " ", datos.descripcion).strip()
        if not descripcion:
            raise HTTPException(status_code=422, detail="La descripción no puede estar vacía")
        if len(descripcion) > 300:
            raise HTTPException(status_code=422, detail="La descripción puede tener hasta 300 caracteres")
        cp.descripcion = descripcion

    cp.actualizado = datetime.now(timezone.utc)
    db.commit()
    return {"ok": True, "precio": cp.precio or "", "descripcion": cp.descripcion or ""}


def _configurar_cloudinary():
    nombre = os.getenv("CLOUDINARY_CLOUD_NAME")
    clave = os.getenv("CLOUDINARY_API_KEY")
    secreto = os.getenv("CLOUDINARY_API_SECRET")
    if not (nombre and clave and secreto):
        raise HTTPException(status_code=503, detail="El servicio de fotos no está configurado")
    cloudinary.config(cloud_name=nombre, api_key=clave, api_secret=secreto, secure=True)


def _public_id_desde_url(url: str) -> Optional[str]:
    m = re.search(r"/upload/(?:v\d+/)?(.+?)(?:\.[A-Za-z0-9]+)?$", url or "")
    return m.group(1) if m else None


@app.post("/propietario/productos/{trabajador_id}/foto")
def propietario_subir_foto(
    trabajador_id: int,
    file: UploadFile = File(...),
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    cp = _producto_del_comercio(db, comercio, trabajador_id)

    if file.content_type not in ("image/jpeg", "image/png", "image/webp"):
        raise HTTPException(status_code=415, detail="La foto debe ser JPG, PNG o WEBP")
    contenido = file.file.read(_MAX_FOTO_BYTES + 1)
    if len(contenido) > _MAX_FOTO_BYTES:
        raise HTTPException(status_code=413, detail="La foto es demasiado grande (máximo 6 MB)")

    _configurar_cloudinary()
    try:
        resultado = cloudinary.uploader.upload(
            contenido,
            folder=f"comercios/{comercio.id}",
            resource_type="image",
            transformation=[{"width": 1000, "height": 1000, "crop": "limit", "quality": "auto"}],
        )
    except Exception as e:
        print("Error subiendo foto a Cloudinary:", e)
        raise HTTPException(status_code=502, detail="No se pudo subir la foto. Probá de nuevo.")

    url = resultado.get("secure_url")
    if not url:
        raise HTTPException(status_code=502, detail="No se pudo subir la foto. Probá de nuevo.")

    anterior = cp.foto
    cp.foto = url
    cp.actualizado = datetime.now(timezone.utc)
    db.commit()

    # La foto reemplazada se borra de Cloudinary, salvo que otro registro todavía la use
    foto_borrada = False
    if anterior and anterior != url and not _foto_en_uso(db, anterior):
        foto_borrada = _borrar_foto_cloudinary(anterior)

    return {"foto": url, "foto_anterior_borrada": foto_borrada}


def _foto_en_uso(db: Session, url: str) -> bool:
    """True si la foto todavía figura en algún registro (de cualquier comercio o del catálogo compartido)."""
    if not url:
        return False
    return bool(
        db.query(Comercio_Producto.id).filter(Comercio_Producto.foto == url).first()
        or db.query(Servicios_Trabajadores.id).filter(Servicios_Trabajadores.foto == url).first()
        or db.query(Trabajador.id).filter(Trabajador.foto == url).first()
        or db.query(Promocion.id).filter(Promocion.foto == url).first()
    )


def _borrar_foto_cloudinary(url: str) -> bool:
    """Borra la foto en Cloudinary. Si falla no corta nada: queda anotado en los Logs de Render."""
    if not url or "cloudinary.com" not in url:
        return False
    public_id = _public_id_desde_url(url)
    if not public_id:
        print("No se pudo obtener el public_id de la foto:", url)
        return False
    try:
        _configurar_cloudinary()
        resultado = cloudinary.uploader.destroy(public_id, invalidate=True)
        print(f"🗑️ Cloudinary destroy {public_id} -> {resultado}")
        return resultado.get("result") == "ok"
    except Exception as e:
        print("No se pudo borrar la foto en Cloudinary:", e)
        return False


# ETAPA 2: el comercio deja de vender un producto.
# Solo se borra la fila de ESTE comercio en comercios_productos y su foto propia.
# No se tocan servicios, trabajadores ni servicios_trabajadores (son compartidas),
# ni los pedidos ya hechos (guardan nombre y precio del momento).
@app.delete("/propietario/productos/{trabajador_id}")
def propietario_borrar_producto(
    trabajador_id: int,
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    cp = (
        db.query(Comercio_Producto)
        .filter(
            Comercio_Producto.comercio_id == comercio.id,
            Comercio_Producto.trabajador_id == trabajador_id,
        )
        .first()
    )
    if not cp:
        raise HTTPException(status_code=404, detail="Producto no encontrado en tu comercio")

    foto_propia = cp.foto
    db.delete(cp)
    db.flush()

    # Si el producto fue creado desde el panel (dni vacío) y ningún comercio lo vende,
    # se borra también del catálogo. Los 112 originales (dni 20.000.000+) no se tocan.
    quedan = db.query(Comercio_Producto.id).filter(Comercio_Producto.trabajador_id == trabajador_id).first()
    trabajador = db.query(Trabajador).filter(Trabajador.id == trabajador_id).first()
    fotos_catalogo = []
    if not quedan and trabajador and (trabajador.dni or "").strip() == "":
        relaciones = db.query(Servicios_Trabajadores).filter(Servicios_Trabajadores.trabajador_id == trabajador_id).all()
        fotos_catalogo = [r.foto for r in relaciones if r.foto] + ([trabajador.foto] if trabajador.foto else [])
        for r in relaciones:
            db.delete(r)
        db.flush()
        db.delete(trabajador)
    db.commit()

    for url in fotos_catalogo:
        if url != foto_propia and not _foto_en_uso(db, url):
            _borrar_foto_cloudinary(url)

    # La foto del comercio se borra de Cloudinary, salvo que otro registro todavía la use
    # (por ejemplo, la foto compartida del catálogo). Si falla, el producto igual queda dado de baja.
    foto_borrada = False
    if foto_propia and not _foto_en_uso(db, foto_propia):
        foto_borrada = _borrar_foto_cloudinary(foto_propia)

    return {"ok": True, "foto_borrada": foto_borrada}


# ETAPA 2: alta de productos desde el panel del comercio.
# - Producto que ya existe en el catálogo (trabajadores + servicios_trabajadores):
#   solo se agrega (o se reactiva) la fila del comercio en comercios_productos.
# - Producto nuevo: se crea en el catálogo con el rubro elegido y después se agrega al comercio.
class PropietarioProductoAlta(BaseModel):
    servicio_id: Optional[int] = None     # rubro existente
    rubro_nuevo: Optional[str] = None     # o rubro nuevo (se crea si no existe)
    trabajador_id: Optional[int] = None   # producto del catálogo
    nombre: Optional[str] = None          # producto nuevo
    descripcion: str
    precio: str


def _validar_precio(texto: str) -> str:
    precio = (texto or "").strip().replace(",", ".")
    if not re.fullmatch(r"\d{1,9}(\.\d{1,2})?", precio):
        raise HTTPException(status_code=422, detail="El precio debe ser un número, por ejemplo 1500 o 1500,50")
    return precio


def _validar_descripcion(texto: str) -> str:
    descripcion = re.sub(r"\s+", " ", texto or "").strip()
    if not descripcion:
        raise HTTPException(status_code=422, detail="La descripción no puede estar vacía")
    if len(descripcion) > 300:
        raise HTTPException(status_code=422, detail="La descripción puede tener hasta 300 caracteres")
    return descripcion


@app.get("/propietario/catalogo/rubros")
def propietario_rubros(
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    # Cada comercio es independiente: solo ve los rubros en los que ya tiene productos
    filas = (
        db.query(Servicio.id, Servicio.titulo)
        .join(Servicios_Trabajadores, Servicios_Trabajadores.servicio_id == Servicio.id)
        .join(Comercio_Producto, Comercio_Producto.trabajador_id == Servicios_Trabajadores.trabajador_id)
        .filter(Comercio_Producto.comercio_id == comercio.id, Comercio_Producto.activo.is_(True))
        .distinct()
        .order_by(Servicio.titulo)
        .all()
    )
    return {"rubros": [{"id": f[0], "titulo": f[1]} for f in filas]}


@app.get("/propietario/catalogo/{servicio_id}")
def propietario_catalogo(
    servicio_id: int,
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    vendidos = {
        f[0]
        for f in db.query(Comercio_Producto.trabajador_id)
        .filter(Comercio_Producto.comercio_id == comercio.id, Comercio_Producto.activo.is_(True))
        .all()
    }
    # Solo los productos de ESTE comercio en ese rubro (los demás comercios no se ven)
    filas = (
        db.query(
            Trabajador.id, Trabajador.nombre,
            func.coalesce(Comercio_Producto.descripcion, Servicios_Trabajadores.penales),
            func.coalesce(Comercio_Producto.foto, Servicios_Trabajadores.foto),
        )
        .join(Servicios_Trabajadores, Servicios_Trabajadores.trabajador_id == Trabajador.id)
        .join(Comercio_Producto, Comercio_Producto.trabajador_id == Trabajador.id)
        .filter(Servicios_Trabajadores.servicio_id == servicio_id, Comercio_Producto.comercio_id == comercio.id)
        .order_by(Trabajador.nombre)
        .all()
    )
    return {
        "productos": [
            {
                "id": f[0],
                "nombre": f[1],
                "descripcion": f[2] or "",
                "foto": f[3] or "",
                "ya_lo_vendo": f[0] in vendidos,
            }
            for f in filas
        ]
    }


@app.post("/propietario/productos", status_code=status.HTTP_201_CREATED)
def propietario_alta_producto(
    datos: PropietarioProductoAlta,
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    precio = _validar_precio(datos.precio)
    descripcion = _validar_descripcion(datos.descripcion)
    trabajador_id = datos.trabajador_id

    if datos.servicio_id is not None:
        servicio = db.query(Servicio).filter(Servicio.id == datos.servicio_id).first()
        if not servicio:
            raise HTTPException(status_code=404, detail="Rubro no encontrado")
    else:
        # ---- Rubro nuevo ----
        titulo = re.sub(r"\s+", " ", datos.rubro_nuevo or "").strip()
        if not titulo or len(titulo) > 60:
            raise HTTPException(status_code=422, detail="El nombre del rubro debe tener entre 1 y 60 caracteres")
        # Si ya existe un rubro con ese nombre (sin importar mayúsculas ni tildes), se usa ese
        servicio = next(
            (s for s in db.query(Servicio).all() if _norm(s.titulo).strip() == _norm(titulo)),
            None,
        )
        if servicio is None:
            if trabajador_id is not None:
                raise HTTPException(status_code=422, detail="En un rubro nuevo solo se pueden crear productos nuevos")
            db.execute(text("LOCK TABLE servicios IN SHARE ROW EXCLUSIVE MODE"))
            nuevo_sid = (db.query(func.max(Servicio.id)).scalar() or 0) + 1
            servicio = Servicio(id=nuevo_sid, titulo=titulo)
            db.add(servicio)
            db.flush()
            db.execute(text(
                "SELECT setval(pg_get_serial_sequence('servicios', 'id'), (SELECT MAX(id) FROM servicios))"
            ))

    if trabajador_id is None:
        # ---- Producto nuevo ----
        nombre = re.sub(r"\s+", " ", datos.nombre or "").strip()
        if not nombre or len(nombre) > 80:
            raise HTTPException(status_code=422, detail="El nombre debe tener entre 1 y 80 caracteres")

        # Cada comercio es independiente: el producto siempre se crea propio.
        # Solo se avisa si ESTE comercio ya tiene uno con el mismo nombre en ese rubro.
        mios = (
            db.query(Trabajador.id, Trabajador.nombre)
            .join(Servicios_Trabajadores, Servicios_Trabajadores.trabajador_id == Trabajador.id)
            .join(Comercio_Producto, Comercio_Producto.trabajador_id == Trabajador.id)
            .filter(
                Servicios_Trabajadores.servicio_id == servicio.id,
                Comercio_Producto.comercio_id == comercio.id,
                Comercio_Producto.activo.is_(True),
            )
            .all()
        )
        if any(_norm(n).strip() == _norm(nombre) for _, n in mios):
            raise HTTPException(status_code=409, detail="Ya tenés un producto con ese nombre en este rubro")

        if True:
            # Se bloquea la tabla un instante para calcular el próximo id sin choques
            db.execute(text("LOCK TABLE trabajadores IN SHARE ROW EXCLUSIVE MODE"))
            nuevo_id = (db.query(func.max(Trabajador.id)).scalar() or 0) + 1
            # dni, wsapp y token ya no se usan: van vacíos (dni y wsapp no admiten nulo en la tabla)
            db.add(Trabajador(
                id=nuevo_id, nombre=nombre, dni="", correoElec="",
                direccion=comercio.direccion or "", localidad=comercio.localidad or "",
                latitud=comercio.latitud, longitud=comercio.longitud,
                wsapp="", foto="", penales=descripcion, token=None,
            ))
            db.flush()
            db.add(Servicios_Trabajadores(
                id=servicio.id * 1000 + nuevo_id, servicio_id=servicio.id, trabajador_id=nuevo_id,
                foto="", penales=descripcion, precio=precio,
            ))
            db.flush()
            # Si la tabla tiene secuencia, se adelanta para que AppPropietario no choque con este id
            db.execute(text(
                "SELECT setval(pg_get_serial_sequence('trabajadores', 'id'), (SELECT MAX(id) FROM trabajadores))"
            ))
            trabajador_id = nuevo_id
    else:
        # ---- Producto del catálogo ----
        relacion = (
            db.query(Servicios_Trabajadores)
            .filter(
                Servicios_Trabajadores.servicio_id == servicio.id,
                Servicios_Trabajadores.trabajador_id == trabajador_id,
            )
            .first()
        )
        if not relacion:
            raise HTTPException(status_code=404, detail="Ese producto no pertenece al rubro elegido")
        propio = (
            db.query(Comercio_Producto.id)
            .filter(Comercio_Producto.comercio_id == comercio.id, Comercio_Producto.trabajador_id == trabajador_id)
            .first()
        )
        if not propio:
            raise HTTPException(status_code=403, detail="Ese producto no es de tu comercio")

    cp = (
        db.query(Comercio_Producto)
        .filter(Comercio_Producto.comercio_id == comercio.id, Comercio_Producto.trabajador_id == trabajador_id)
        .first()
    )
    if cp and cp.activo:
        db.rollback()
        raise HTTPException(status_code=409, detail="Ese producto ya está en tu comercio")
    if cp:
        cp.activo = True
        cp.precio = precio
        cp.descripcion = descripcion
        cp.actualizado = datetime.now(timezone.utc)
    else:
        db.add(Comercio_Producto(
            comercio_id=comercio.id, trabajador_id=trabajador_id,
            precio=precio, descripcion=descripcion, activo=True,
        ))
    db.commit()
    return {"ok": True, "id": trabajador_id}

# ---------- Mi comercio: WhatsApp, dirección y clave del panel ----------
class PropietarioComercioUpdate(BaseModel):
    whatsapp: Optional[str] = None
    direccion: Optional[str] = None
    localidad: Optional[str] = None


class PropietarioCambioClave(BaseModel):
    actual: str
    nueva: str


def _comercio_a_dict(c: Comercio) -> dict:
    return {
        "id": c.id,
        "nombre": c.nombre,
        "whatsapp": c.whatsapp or "",
        "tiene_whatsapp": _whatsapp_internacional(c.whatsapp) is not None,
        "direccion": c.direccion or "",
        "localidad": c.localidad or "",
    }


@app.get("/propietario/comercio")
def propietario_ver_comercio(comercio: Comercio = Depends(comercio_actual)):
    return _comercio_a_dict(comercio)


@app.put("/propietario/comercio")
def propietario_editar_comercio(
    datos: PropietarioComercioUpdate,
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    c = db.query(Comercio).filter(Comercio.id == comercio.id).first()

    if datos.whatsapp is not None:
        if datos.whatsapp.strip() == "":
            c.whatsapp = None   # sin número: el comercio deja de recibir pedidos
        else:
            numero = _whatsapp_internacional(datos.whatsapp)
            if not numero:
                raise HTTPException(
                    status_code=422,
                    detail="El WhatsApp no es válido. Escribilo con código de área, por ejemplo 221 592-9729",
                )
            c.whatsapp = numero

    if datos.direccion is not None:
        direccion = re.sub(r"\s+", " ", datos.direccion).strip()
        if len(direccion) > 120:
            raise HTTPException(status_code=422, detail="La dirección puede tener hasta 120 caracteres")
        c.direccion = direccion or None

    if datos.localidad is not None:
        localidad = re.sub(r"\s+", " ", datos.localidad).strip()
        if len(localidad) > 80:
            raise HTTPException(status_code=422, detail="La localidad puede tener hasta 80 caracteres")
        c.localidad = localidad or None

    db.commit()
    db.refresh(c)
    return _comercio_a_dict(c)


@app.post("/propietario/clave")
def propietario_cambiar_clave(
    datos: PropietarioCambioClave,
    authorization: Optional[str] = Header(default=None),
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    c = db.query(Comercio).filter(Comercio.id == comercio.id).first()
    if not c.clave_hash or not c.clave_sal or not hmac.compare_digest(_hash_clave(datos.actual, c.clave_sal), c.clave_hash):
        raise HTTPException(status_code=403, detail="La clave actual no es correcta")

    nueva = _normalizar_clave(datos.nueva)
    if len(nueva) < 6:
        raise HTTPException(status_code=422, detail="La clave nueva debe tener al menos 6 caracteres (sin contar espacios ni guiones)")
    if len(nueva) > 64:
        raise HTTPException(status_code=422, detail="La clave nueva puede tener hasta 64 caracteres")

    sal = secrets.token_hex(16)
    c.clave_sal = sal
    c.clave_hash = _hash_clave(nueva, sal)
    c.intentos_fallidos = 0
    c.bloqueado_hasta = None

    # Se cierran las otras sesiones abiertas de este comercio (la actual sigue)
    token_actual = authorization[7:].strip() if authorization else ""
    db.query(Comercio_Sesion).filter(
        Comercio_Sesion.comercio_id == c.id,
        Comercio_Sesion.token_hash != _hash_token(token_actual),
    ).delete(synchronize_session=False)
    db.commit()
    return {"ok": True}

############## FIN FASE 1 - PANEL DEL COMERCIO ##############

############## ADMINISTRADOR: alta y gestión de comercios ##############
# La clave del administrador NO está en el código: se carga en Render como variable
# de entorno ADMIN_CLAVE. El token de sesión es firmado (no se guarda en la base).
_ADMIN_HORAS = 8
_admin_intentos = {"fallidos": 0, "bloqueado_hasta": None}


def _admin_clave() -> str:
    clave = os.getenv("ADMIN_CLAVE", "")
    if len(_normalizar_clave(clave)) < 8:
        raise HTTPException(status_code=503, detail="El acceso de administrador no está configurado en el servidor")
    return clave


def _admin_firma(texto: str) -> str:
    return hmac.new(_admin_clave().encode("utf-8"), texto.encode("utf-8"), hashlib.sha256).hexdigest()


def admin_actual(authorization: Optional[str] = Header(default=None)) -> bool:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Sesión no válida")
    token = authorization[7:].strip()
    try:
        vence_txt, firma = token.split(".", 1)
        vence = int(vence_txt)
    except ValueError:
        raise HTTPException(status_code=401, detail="Sesión no válida")
    if not hmac.compare_digest(_admin_firma("admin:" + vence_txt), firma):
        raise HTTPException(status_code=401, detail="Sesión no válida")
    if vence < int(datetime.now(timezone.utc).timestamp()):
        raise HTTPException(status_code=401, detail="Sesión vencida")
    return True


class AdminLogin(BaseModel):
    clave: str


class AdminComercioIn(BaseModel):
    nombre: str
    clave: str
    whatsapp: Optional[str] = None
    direccion: Optional[str] = None
    localidad: Optional[str] = None


class AdminComercioUpdate(BaseModel):
    activo: Optional[bool] = None
    clave: Optional[str] = None   # nueva clave del panel (por si el comerciante la olvidó)


def _validar_clave_nueva(clave: str) -> str:
    nueva = _normalizar_clave(clave)
    if len(nueva) < 6 or len(nueva) > 64:
        raise HTTPException(status_code=422, detail="La clave debe tener entre 6 y 64 caracteres (sin contar espacios ni guiones)")
    return nueva


def _admin_comercio_dict(c: Comercio, productos: int) -> dict:
    return {
        "id": c.id,
        "nombre": c.nombre,
        "activo": bool(c.activo),
        "whatsapp": c.whatsapp or "",
        "tiene_whatsapp": _whatsapp_internacional(c.whatsapp) is not None,
        "direccion": c.direccion or "",
        "localidad": c.localidad or "",
        "productos": productos,
    }


@app.post("/admin/login")
def admin_login(datos: AdminLogin):
    ahora = datetime.now(timezone.utc)
    bloqueo = _admin_intentos["bloqueado_hasta"]
    if bloqueo and bloqueo > ahora:
        raise HTTPException(status_code=429, detail="Demasiados intentos. Probá de nuevo en unos minutos.")
    correcta = _normalizar_clave(_admin_clave())
    if not hmac.compare_digest(_normalizar_clave(datos.clave), correcta):
        _admin_intentos["fallidos"] += 1
        if _admin_intentos["fallidos"] >= 5:
            _admin_intentos["bloqueado_hasta"] = ahora + timedelta(minutes=15)
            _admin_intentos["fallidos"] = 0
        raise HTTPException(status_code=401, detail="Clave de administrador incorrecta")
    _admin_intentos["fallidos"] = 0
    _admin_intentos["bloqueado_hasta"] = None
    vence = str(int((ahora + timedelta(hours=_ADMIN_HORAS)).timestamp()))
    return {"token": vence + "." + _admin_firma("admin:" + vence)}


@app.get("/admin/comercios")
def admin_listar_comercios(_: bool = Depends(admin_actual), db: Session = Depends(get_db)):
    conteo = dict(
        db.query(Comercio_Producto.comercio_id, func.count(Comercio_Producto.id))
        .group_by(Comercio_Producto.comercio_id)
        .all()
    )
    filas = db.query(Comercio).order_by(Comercio.nombre).all()
    return {"comercios": [_admin_comercio_dict(c, conteo.get(c.id, 0)) for c in filas]}


@app.post("/admin/comercios", status_code=status.HTTP_201_CREATED)
def admin_crear_comercio(datos: AdminComercioIn, _: bool = Depends(admin_actual), db: Session = Depends(get_db)):
    nombre = re.sub(r"\s+", " ", datos.nombre or "").strip()
    if not nombre or len(nombre) > 60:
        raise HTTPException(status_code=422, detail="El nombre debe tener entre 1 y 60 caracteres")
    if any(_norm(n).strip() == _norm(nombre) for (n,) in db.query(Comercio.nombre).all()):
        raise HTTPException(status_code=409, detail="Ya existe un comercio con ese nombre")

    clave = _validar_clave_nueva(datos.clave)

    whatsapp = None
    if datos.whatsapp and datos.whatsapp.strip():
        whatsapp = _whatsapp_internacional(datos.whatsapp)
        if not whatsapp:
            raise HTTPException(status_code=422, detail="El WhatsApp no es válido. Escribilo con código de área, por ejemplo 221 592-9729")

    direccion = re.sub(r"\s+", " ", datos.direccion or "").strip()[:120] or None
    localidad = re.sub(r"\s+", " ", datos.localidad or "").strip()[:80] or None

    sal = secrets.token_hex(16)
    c = Comercio(
        nombre=nombre, whatsapp=whatsapp, direccion=direccion, localidad=localidad,
        activo=True, clave_sal=sal, clave_hash=_hash_clave(clave, sal), intentos_fallidos=0,
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    return _admin_comercio_dict(c, 0)


@app.put("/admin/comercios/{comercio_id}")
def admin_editar_comercio(
    comercio_id: int, datos: AdminComercioUpdate,
    _: bool = Depends(admin_actual), db: Session = Depends(get_db),
):
    c = db.query(Comercio).filter(Comercio.id == comercio_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Comercio no encontrado")
    if datos.activo is not None:
        c.activo = datos.activo
    if datos.clave is not None:
        clave = _validar_clave_nueva(datos.clave)
        c.clave_sal = secrets.token_hex(16)
        c.clave_hash = _hash_clave(clave, c.clave_sal)
        c.intentos_fallidos = 0
        c.bloqueado_hasta = None
        # Con la clave nueva se cierran todas las sesiones abiertas de ese comercio
        db.query(Comercio_Sesion).filter(Comercio_Sesion.comercio_id == c.id).delete(synchronize_session=False)
    db.commit()
    db.refresh(c)
    productos = db.query(func.count(Comercio_Producto.id)).filter(Comercio_Producto.comercio_id == c.id).scalar() or 0
    return _admin_comercio_dict(c, productos)

############## FIN ADMINISTRADOR ##############

############## FASE 2 - PEDIDOS Y OPINIONES DEL COMERCIO ##############
def _whatsapp_internacional(numero) -> Optional[str]:
    """Formato que pide wa.me para Argentina: 549 + código de área + número (13 dígitos)."""
    d = re.sub(r"\D", "", str(numero or ""))
    if d.startswith("00"):
        d = d[2:]
    if len(d) == 13 and d.startswith("549"):
        return d
    if len(d) == 12 and d.startswith("54") and not d.startswith("549"):
        return "549" + d[2:]
    if len(d) == 10:
        return "549" + d
    if len(d) == 11 and d.startswith("0"):
        return "549" + d[1:]
    return None


def _precio_a_decimal(texto) -> Decimal:
    """Misma regla que usa la web: se quitan los caracteres que no son número, punto o signo."""
    limpio = re.sub(r"[^0-9.\-]+", "", str(texto or ""))
    try:
        return Decimal(limpio)
    except Exception:
        return Decimal(0)


class PedidoItemIn(BaseModel):
    trabajador_id: int
    cantidad: int


class PedidoIn(BaseModel):
    comercio_id: int
    id_android: str
    latitud: Optional[float] = None
    longitud: Optional[float] = None
    items: List[PedidoItemIn]


@app.post("/pedidos/", status_code=status.HTTP_201_CREATED)
def crear_pedido(datos: PedidoIn, db: Session = Depends(get_db)):
    """Registra el pedido (con precios tomados del servidor) y devuelve el número y el WhatsApp del comercio."""
    if not datos.items or len(datos.items) > 100:
        raise HTTPException(status_code=422, detail="El pedido debe tener entre 1 y 100 productos")

    comercio = (
        db.query(Comercio)
        .filter(Comercio.id == datos.comercio_id, Comercio.activo.is_(True))
        .first()
    )
    if not comercio:
        raise HTTPException(status_code=404, detail="Comercio no encontrado")

    whatsapp = _whatsapp_internacional(comercio.whatsapp)
    if not whatsapp:
        raise HTTPException(status_code=409, detail="Este comercio todavía no tiene un WhatsApp válido cargado")

    cantidades = {}
    for it in datos.items:
        if it.cantidad < 1 or it.cantidad > 99:
            raise HTTPException(status_code=422, detail="La cantidad de cada producto debe estar entre 1 y 99")
        cantidades[it.trabajador_id] = min(99, cantidades.get(it.trabajador_id, 0) + it.cantidad)

    filas = (
        db.query(
            Trabajador.id,                                                                  # 0
            Trabajador.nombre,                                                              # 1
            Servicio.id,                                                                    # 2
            Servicio.titulo,                                                                # 3
            func.coalesce(Comercio_Producto.descripcion, Servicios_Trabajadores.penales),   # 4
            Comercio_Producto.precio,                                                       # 5
        )
        .select_from(Comercio_Producto)
        .join(Trabajador, Trabajador.id == Comercio_Producto.trabajador_id)
        .join(Servicios_Trabajadores, Servicios_Trabajadores.trabajador_id == Trabajador.id)
        .join(Servicio, Servicio.id == Servicios_Trabajadores.servicio_id)
        .filter(
            Comercio_Producto.comercio_id == comercio.id,
            Comercio_Producto.activo.is_(True),
            Comercio_Producto.trabajador_id.in_(list(cantidades.keys())),
        )
        .all()
    )
    por_id = {f[0]: f for f in filas}
    if any(tid not in por_id for tid in cantidades):
        raise HTTPException(status_code=409, detail="Algunos productos ya no están disponibles en este comercio")

    total = Decimal(0)
    detalle = []
    for tid, cantidad in cantidades.items():
        f = por_id[tid]
        precio = _precio_a_decimal(f[5])
        subtotal = precio * cantidad
        total += subtotal
        detalle.append((f, precio, cantidad, subtotal))

    pedido = Pedido(
        comercio_id=comercio.id,
        id_android=(datos.id_android or "")[:200],
        latitud=datos.latitud,
        longitud=datos.longitud,
        total=total,
        estado="INICIADO",
    )
    db.add(pedido)
    db.flush()  # para conocer el número de pedido

    for f, precio, cantidad, subtotal in detalle:
        db.add(Pedido_Item(
            pedido_id=pedido.id, trabajador_id=f[0], servicio_id=f[2], rubro=f[3],
            nombre=f[1], descripcion=f[4], precio_unitario=precio, cantidad=cantidad, subtotal=subtotal,
        ))

    # Registro de tracking, como antes, ahora vinculado al pedido
    db.add(Tracking(
        latitud=datos.latitud or 0.0,
        longitud=datos.longitud or 0.0,
        id_android=(datos.id_android or "")[:200],
        comercio_id=comercio.id,
        pedido_id=pedido.id,
        fecha_hora=datetime.now(timezone.utc),
    ))
    db.commit()

    return {
        "numero": pedido.id,
        "comercio": comercio.nombre,
        "whatsapp": whatsapp,
        "total": float(total),
        "items": [
            {
                "id": f[0],
                "nombre": f[1],
                "cantidad": cantidad,
                "precio_unitario": float(precio),
                "subtotal": float(subtotal),
            }
            for f, precio, cantidad, subtotal in detalle
        ],
    }


class OpinionComercioIn(BaseModel):
    comentario: str
    calificacion: int


@app.get("/comercios/{comercio_id}/opiniones")
def opiniones_del_comercio(comercio_id: int, db: Session = Depends(get_db)):
    filas = (
        db.query(Opinion.id, Opinion.comentario, Opinion.calificacion, Opinion.fecha)
        .filter(Opinion.comercio_id == comercio_id)
        .order_by(Opinion.id.desc())
        .limit(200)
        .all()
    )
    return [
        {"id": f[0], "comentario": f[1], "calificacion": f[2],
         "fecha": f[3].isoformat() if f[3] else None}
        for f in filas
    ]


@app.post("/comercios/{comercio_id}/opiniones", status_code=status.HTTP_201_CREATED)
def crear_opinion_del_comercio(
    comercio_id: int, datos: OpinionComercioIn, db: Session = Depends(get_db)
):
    comentario = re.sub(r"\s+", " ", datos.comentario or "").strip()
    if not comentario or len(comentario) > 500:
        raise HTTPException(status_code=422, detail="El comentario debe tener entre 1 y 500 caracteres")
    if not (0 <= datos.calificacion <= 10):
        raise HTTPException(status_code=422, detail="La calificación debe estar entre 0 y 10")

    comercio = (
        db.query(Comercio.id)
        .filter(Comercio.id == comercio_id, Comercio.activo.is_(True))
        .first()
    )
    if not comercio:
        raise HTTPException(status_code=404, detail="Comercio no encontrado")

    nueva = Opinion(
        comercio_id=comercio_id,
        trabajador_id=None,
        comentario=comentario,
        calificacion=datos.calificacion,
        fecha=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    db.add(nueva)
    db.commit()
    return {"mensaje": "Opinión registrada con éxito", "id": nueva.id}

############## FIN FASE 2 - PEDIDOS Y OPINIONES DEL COMERCIO ##############

############## PROMOCIONES (las carga cada comercio desde su panel) ##############
_MAX_PROMOS = 6


def _promo_a_dict(p: "Promocion", comercio_nombre: Optional[str] = None, comercio_whatsapp=None) -> dict:
    d = {
        "id": p.id,
        "titulo": p.titulo,
        "texto": p.texto or "",
        "foto": p.foto or "",
        "activa": bool(p.activa),
        "hasta": p.hasta.isoformat() if p.hasta else "",
    }
    if comercio_nombre is not None:
        d["comercio_id"] = p.comercio_id
        d["comercio"] = comercio_nombre
        d["tiene_whatsapp"] = _whatsapp_internacional(comercio_whatsapp) is not None
    return d


# Tienda: promociones vigentes de UN comercio (cada comercio es independiente)
@app.get("/promociones/")
def promociones_vigentes(comercio_id: int, db: Session = Depends(get_db)):
    hoy = date.today()
    consulta = (
        db.query(Promocion, Comercio.nombre, Comercio.whatsapp)
        .join(Comercio, Comercio.id == Promocion.comercio_id)
        .filter(
            Comercio.activo.is_(True),
            Promocion.activa.is_(True),
            (Promocion.hasta.is_(None)) | (Promocion.hasta >= hoy),
        )
    )
    consulta = consulta.filter(Promocion.comercio_id == comercio_id)
    filas = consulta.order_by(Promocion.creada.desc()).limit(30).all()
    return {"promociones": [_promo_a_dict(p, nombre, wa) for p, nombre, wa in filas]}


class PromocionIn(BaseModel):
    titulo: Optional[str] = None
    texto: Optional[str] = None
    activa: Optional[bool] = None
    hasta: Optional[str] = None   # "AAAA-MM-DD" o "" para sin vencimiento


def _aplicar_promo(p: "Promocion", datos: PromocionIn):
    if datos.titulo is not None:
        titulo = re.sub(r"\s+", " ", datos.titulo).strip()
        if not titulo or len(titulo) > 60:
            raise HTTPException(status_code=422, detail="El título debe tener entre 1 y 60 caracteres")
        p.titulo = titulo
    if datos.texto is not None:
        texto = re.sub(r"\s+", " ", datos.texto).strip()
        if len(texto) > 200:
            raise HTTPException(status_code=422, detail="El texto puede tener hasta 200 caracteres")
        p.texto = texto
    if datos.activa is not None:
        p.activa = datos.activa
    if datos.hasta is not None:
        if datos.hasta.strip() == "":
            p.hasta = None
        else:
            try:
                p.hasta = date.fromisoformat(datos.hasta.strip())
            except ValueError:
                raise HTTPException(status_code=422, detail="La fecha de vencimiento no es válida")


def _promo_del_comercio(db: Session, comercio: Comercio, promo_id: int) -> "Promocion":
    p = db.query(Promocion).filter(Promocion.id == promo_id, Promocion.comercio_id == comercio.id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Promoción no encontrada en tu comercio")
    return p


@app.get("/propietario/promociones")
def propietario_promociones(comercio: Comercio = Depends(comercio_actual), db: Session = Depends(get_db)):
    filas = (
        db.query(Promocion)
        .filter(Promocion.comercio_id == comercio.id)
        .order_by(Promocion.creada.desc())
        .all()
    )
    return {"promociones": [_promo_a_dict(p) for p in filas]}


@app.post("/propietario/promociones", status_code=status.HTTP_201_CREATED)
def propietario_crear_promocion(
    datos: PromocionIn, comercio: Comercio = Depends(comercio_actual), db: Session = Depends(get_db)
):
    cantidad = db.query(func.count(Promocion.id)).filter(Promocion.comercio_id == comercio.id).scalar() or 0
    if cantidad >= _MAX_PROMOS:
        raise HTTPException(status_code=409, detail=f"Podés tener hasta {_MAX_PROMOS} promociones. Quitá alguna para agregar otra.")
    if not (datos.titulo or "").strip():
        raise HTTPException(status_code=422, detail="El título es obligatorio")
    p = Promocion(comercio_id=comercio.id, activa=True)
    _aplicar_promo(p, datos)
    db.add(p)
    db.commit()
    db.refresh(p)
    return _promo_a_dict(p)


@app.put("/propietario/promociones/{promo_id}")
def propietario_editar_promocion(
    promo_id: int, datos: PromocionIn,
    comercio: Comercio = Depends(comercio_actual), db: Session = Depends(get_db)
):
    p = _promo_del_comercio(db, comercio, promo_id)
    _aplicar_promo(p, datos)
    db.commit()
    db.refresh(p)
    return _promo_a_dict(p)


@app.post("/propietario/promociones/{promo_id}/foto")
def propietario_foto_promocion(
    promo_id: int, file: UploadFile = File(...),
    comercio: Comercio = Depends(comercio_actual), db: Session = Depends(get_db)
):
    p = _promo_del_comercio(db, comercio, promo_id)
    if file.content_type not in ("image/jpeg", "image/png", "image/webp"):
        raise HTTPException(status_code=415, detail="La foto debe ser JPG, PNG o WEBP")
    contenido = file.file.read(_MAX_FOTO_BYTES + 1)
    if len(contenido) > _MAX_FOTO_BYTES:
        raise HTTPException(status_code=413, detail="La foto es demasiado grande (máximo 6 MB)")

    _configurar_cloudinary()
    try:
        resultado = cloudinary.uploader.upload(
            contenido,
            folder=f"comercios/{comercio.id}/promos",
            resource_type="image",
            transformation=[{"width": 1400, "height": 1400, "crop": "limit", "quality": "auto"}],
        )
    except Exception as e:
        print("Error subiendo foto de promoción a Cloudinary:", e)
        raise HTTPException(status_code=502, detail="No se pudo subir la foto. Probá de nuevo.")
    url = resultado.get("secure_url")
    if not url:
        raise HTTPException(status_code=502, detail="No se pudo subir la foto. Probá de nuevo.")

    anterior = p.foto
    p.foto = url
    db.commit()
    if anterior and anterior != url and not _foto_en_uso(db, anterior):
        _borrar_foto_cloudinary(anterior)
    return {"foto": url}


@app.delete("/propietario/promociones/{promo_id}")
def propietario_borrar_promocion(
    promo_id: int, comercio: Comercio = Depends(comercio_actual), db: Session = Depends(get_db)
):
    p = _promo_del_comercio(db, comercio, promo_id)
    foto = p.foto
    db.delete(p)
    db.commit()
    foto_borrada = False
    if foto and not _foto_en_uso(db, foto):
        foto_borrada = _borrar_foto_cloudinary(foto)
    return {"ok": True, "foto_borrada": foto_borrada}

############## FIN PROMOCIONES ##############

############## FIN FASE 1 - ENDPOINTS NUEVOS ##############
###########F I N BackEnd #########################################from pydantic import BaseModel

@app.get("/Usuarios")
async def get_usuarios(db: Session = Depends(get_db)):
    db_usuarios = db.query(Usuario.id).all()
    #db_authors = db.query(Author).options(joinedload(Author.books)).all()
    tags1 = [row[0] for row in db_usuarios] 
    db_usuariosname = db.query(Usuario.nombre).all()
    tat = [row[0] for row in db_usuariosname]
    #Ahora busco los trabajadores
    mi_lista = []
    users=''
    for i in range(0, len(tags1)):
       
       #users = users + str(db.query(Trabajador).get({"id": tags[i]}).id) + ' ' + db.query(Trabajador).get({"id": tags[i]}).nombre + '---'
       users = users +str([ s.id for s in db_usuarios if s.id == tags1[i]]) + '-' + str([ tat[s.id-1] for s in db_usuarios if s.id == tags1[i]]) + '---'
    users = users.split(sep='---', maxsplit=-1)
    return {'Clave y Nombre de Usuario': users}

@app.get("/Usuarios/{id}")
async def get_usuario(id: int, db: Session = Depends(get_db)):
    db_usuario = db.query(Usuario).\
        where(Usuario.id == id).one()
    return db_usuario

#### Actualización
@app.patch("/trabajadoress/{trabajador_id}", response_model=TrabajadorPublic)
def update_trabajador(
    *,
    session: Session = Depends(get_session),
    trabajador_id: int,
    trabajador: TrabajadorUpdate,
):
    db_trabajador = session.get(Trabajador, trabajador_id)
    if not db_trabajador:
        raise HTTPException(status_code=404, detail="Trabajador not found")
    trabajador_data = trabajador.model_dump(exclude_unset=True)
    for key, value in trabajador_data.items():
        setattr(db_trabajador, key, value)
    session.add(db_trabajador)
    session.commit()
    session.refresh(db_trabajador)
    return db_trabajador

@app.patch("/Actualizo registro precio x hora en Tabla Asociativa")
def update_servicio_trabajador(
    *, 
    session: Session = Depends(get_session),
    servicioid: int, trabajadorid: int, 
    serviciotrabajador: Servicios_TrabajadoresUpdate,
):

    db_servicio_trabajador = session.query(Servicios_Trabajadores).get({"servicio_id": servicioid, "trabajador_id": trabajadorid})
    
    if not db_servicio_trabajador:  
        return("No existe ese Servicio con ese Trabajador")
    
    servicio_trabajador_data = serviciotrabajador.model_dump(exclude_unset=True)
    for key, value in servicio_trabajador_data.items():
        setattr(db_servicio_trabajador, key, value)
    session.add(db_servicio_trabajador)
    session.commit()
    session.refresh(db_servicio_trabajador)
    return db_servicio_trabajador
    
    #db.delete(usersi)
    #db.commit()
    #return(usersi)
from fastapi import Query
@app.get("/login_unico/{token}", response_model=TrabajadorSchema)
def login_unico(token: str, db: Session = Depends(get_db)):
    trabajador = db.query(Trabajador).filter(
        func.trim(Trabajador.token) == token.strip() # <-- Limpieza total en ejecución
    ).first()

    if not trabajador:
        raise HTTPException(status_code=404, detail="Trabajador no encontrado o token inválido")

    # ✅ Normalizar foto: nunca devolver None
    if not trabajador.foto or trabajador.foto.strip() == "":
        trabajador.foto = " "
    print(trabajador.token)
    return trabajador
 


####################################################
# 🛠️ TRAMO EXTRAÍDO DEL BACKUP ADAPTADO PARA TU FRONTEND ACTUAL

@app.delete("/trabajadores/{trabajadorid}") # ✅ Escucha la ruta estándar de tu Android
async def delete_trabajador_completo(trabajadorid: int, db: Session = Depends(get_db)):
    
    # 1) Buscar al trabajador en PostgreSQL de forma limpia
    usertr = db.query(Trabajador).filter(Trabajador.id == trabajadorid).first()
    if not usertr:  
        raise HTTPException(status_code=404, detail="No existe ese Trabajador")

    # 2) [DESDE BACKUP] Eliminar foto de Cloudinary si existe antes de borrar el registro
    if usertr.foto and "cloudinary.com" in usertr.foto:
        try:
            # Aseguramos credenciales locales antes de la llamada de destrucción
            cloudinary.config(
                cloud_name='dnlios4ua',
                api_key='747777351831491',
                api_secret='mvqCvHtSJYQHgKhtEwAfsHw93FI',
                secure=True
            )
            public_id = usertr.foto.split("/")[-1].split(".")[0]
            cloudinary.uploader.destroy(public_id)
            print(f"🗑️ Foto vieja eliminada de Cloudinary con éxito: {public_id}")
        except Exception as e:
            print(f"⚠️ Error eliminando foto en Cloudinary: {e}")

    # 3) [DESDE BACKUP] Eliminar opiniones asociadas en cascada
    db.query(Opinion).filter(Opinion.trabajador_id == trabajadorid).delete()

    # 4) [DESDE BACKUP] Eliminar filas en la tabla asociativa servicios_trabajadores
    db.query(Servicios_Trabajadores).filter(
        Servicios_Trabajadores.trabajador_id == trabajadorid
    ).delete()

    # 5) Eliminar el registro único del trabajador e impactar la BD física
    db.delete(usertr)
    db.commit() # 💾 Ejecuta de manera física y definitiva el borrado en Postgres

    return {"status": "success", "msg": "Trabajador, relaciones, opiniones y foto eliminados correctamente"}

#############################
@app.patch("/trabajadores/{trabajador_id}", response_model=TrabajadorPublic)
def update_penales(
    *,
    session: Session = Depends(get_session),
    trabajador_id: int,
    descripcion: str = Query(...)
):
    db_trabajador = session.get(Trabajador, trabajador_id)
    if not db_trabajador:
        raise HTTPException(status_code=404, detail="Trabajador not found")

    # 🔹 Actualizar solo el campo "penales" con lo que llega como "descripcion"
    db_trabajador.penales = descripcion  

    session.add(db_trabajador)
    session.commit()
    session.refresh(db_trabajador)

    return db_trabajador

#############################    
@app.patch("/Modificar_Descripcion_Aviso")
async def modificar_descripcion_aviso(
    trabajador_id: int,
    nombre_servicio: str,
    descripcion: str,
    db: Session = Depends(get_db)
):
    resultado = db.execute(
        text("""
            UPDATE servicios_trabajadores
            SET penales = :descripcion
            WHERE trabajador_id = :t_id
              AND servicio_id = (
                  SELECT id FROM servicios WHERE titulo = :s_titulo LIMIT 1
              )
        """),
        {
            "descripcion": descripcion,
            "t_id": trabajador_id,
            "s_titulo": nombre_servicio
        }
    )

    if resultado.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="El aviso solicitado no existe"
        )

    db.commit()

    return {
        "status": "success",
        "detail": "Descripción del aviso actualizada correctamente"
    }

#############################    
@app.patch("/Modificar_Precio_Aviso")
async def modificar_precio_aviso(
    trabajador_id: int,
    nombre_servicio: str,
    precio: str,
    db: Session = Depends(get_db)
):
    resultado = db.execute(
        text("""
            UPDATE servicios_trabajadores
            SET precio = :precio
            WHERE trabajador_id = :t_id
              AND servicio_id = (
                  SELECT id FROM servicios WHERE titulo = :s_titulo LIMIT 1
              )
        """),
        {
            "precio": precio,
            "t_id": trabajador_id,
            "s_titulo": nombre_servicio
        }
    )

    if resultado.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="El aviso solicitado no existe"
        )

    db.commit()

    return {
        "status": "success",
        "detail": "Precio del aviso actualizado correctamente"
    }

############################# 
@app.put("/Modificar_Foto_Aviso")
async def modificar_foto_aviso(
    trabajador_id: int,
    nombre_servicio: str,
    datos: FotoUpdateSchema,
    db: Session = Depends(get_db)
):
    # 1. Buscamos el aviso individual
    aviso = db.execute(
        text("""
            SELECT st.id
            FROM servicios_trabajadores st
            JOIN servicios s ON st.servicio_id = s.id
            WHERE st.trabajador_id = :t_id
            AND s.titulo = :s_titulo
            LIMIT 1
        """),
        {
            "t_id": trabajador_id,
            "s_titulo": nombre_servicio
        }
    ).fetchone()

    if not aviso:
        raise HTTPException(
            status_code=404,
            detail="El aviso solicitado no existe"
        )

    # 2. Actualizamos exclusivamente la foto del aviso
    db.execute(
        text("""
            UPDATE servicios_trabajadores
            SET foto = :nueva_foto
            WHERE id = :id_aviso
        """),
        {
            "nueva_foto": datos.nueva_foto_url,
            "id_aviso": aviso.id
        }
    )

    db.commit()

    return {
        "status": "success",
        "foto": datos.nueva_foto_url,
        "detail": "Foto del aviso actualizada correctamente"
    }



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
