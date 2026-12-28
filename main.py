""" 
Versión 28/12/2026 depurado por Claude con promos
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

# La conexión a la base se toma SIEMPRE de la variable de entorno DATABASE_URL
# (en Render / Koyeb). No se escriben contraseñas en el código.
DATABASE_URL = os.environ["DATABASE_URL"]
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
    # Foto o logo del comercio (Cloudinary) y horario de atención en texto libre
    foto = Column(String)
    horario = Column(String)
    slug = Column(String)  # nombre corto del link propio: puertostore.com/<slug>
    # Link exclusivo: quien entra por el link propio no ve los demás comercios
    link_exclusivo = Column(Boolean, nullable=False, default=False)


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
    # Promo sobre un producto del comercio (se puede agregar al carrito)
    trabajador_id = Column(Integer, ForeignKey('trabajadores.id'), nullable=True)
    tipo = Column(String)          # precio | descuento | nxm | segunda | combo
    v1 = Column(Numeric(12, 2))    # según el tipo (ver _PROMO_TIPOS)
    v2 = Column(Numeric(12, 2))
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

# 🛠️ TRAMO CORREGIDO PARA BORRAR EN CLOUDINARY SIN ERRORES DE CREDENCIALES



#




### ahora opiniones

### ahora la tabla asociativa con Usuarios
#@app.post("/Relacionar Usuarios con Trabajador - Servicio /", status_code=status.HTTP_201_CREATED)
#async def crear_Relacion_Usuario_Trabajador_Servicio(registro:UsuarioServicioTrabajadorBase, db:db_dependency):
    ##db_registro = Usuarios_Servicios_Trabajadores(**registro.dict())
    
    ##db.add(db_registro)
    ##db.commit()
    ##return "El Alta del Usuario / Trabajador - Servicio / Relacionado se realizó exitosamente"

##17 / 6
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

# 28 octubre 2026 modificado para permitir que un trabajador tenga 2 servicios
# por cada registro en tabla Trabajadores se pueden registrar 2 servicios o más en tabla ServiciosTrabajadores
# al eliminar un trabajador en tabla Trabajadores se eliminan esos trabajadores en tabla Servicios_Trabajadores
# al modificar descripción o foto en tabla Trabajador se visualiza esa modificación en todos los registros



####################################################

####################################################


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

########

########
# 28 octubre 2026 modificado para permitir que un trabajador tenga 2 servicios
# por cada registro en tabla Trabajadores se pueden registrar 2 servicios o más en tabla ServiciosTrabajadores
# al eliminar un trabajador en tabla Trabajadores se eliminan esos trabajadores en tabla Servicios_Trabajadores
# al modificar descripción o foto en tabla Trabajador se visualiza esa modificación en todos los registros



########
### borro registro Servicio

from fastapi import HTTPException, Depends, FastAPI
from sqlalchemy.orm import Session
from sqlalchemy import text  # 👈 Asegura que 'text' esté importado para SQL crudo
import cloudinary
import cloudinary.uploader

# Supongamos que tu app está declarada arriba: app = FastAPI()



#

##############################################
### ahora borro registro Trabajador

 
##############################################
### ahora borro registro de la tabla asociativa
# Mucho laburo
 
#############################################
# 28 octubre 2026 modificado para permitir que un trabajador tenga 2 servicios
# por cada registro en tabla Trabajadores se pueden registrar 2 servicios o más en tabla ServiciosTrabajadores
# al eliminar un trabajador en tabla Trabajadores se eliminan esos trabajadores en tabla Servicios_Trabajadores
# al modificar descripción o foto en tabla Trabajador se visualiza esa modificación en todos los registros
from sqlalchemy import text



from fastapi import Depends
from sqlalchemy.orm import Session
# from models import Opinion

#@app.get("/opiniones_por_trabajador/{trabajador_id}", response_model=list[OpinionOut])
#def opiniones_por_trabajador(trabajador_id: int, db: Session = Depends(get_db)):
 #   opiniones = db.query(Opinion).filter(Opinion.trabajador_id == trabajador_id).order_by(Opinion.fecha.desc()).all()
  #  return opiniones


#@app.get("/opiniones_por_trabajador/{trabajador_id}")
#def opiniones_por_trabajador(trabajador_id: int):
#    return OPINIONES.get(trabajador_id, [])
  


#############################################


##########


#############################################

#############################################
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
####################################################
from typing import Optional
from fastapi import Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session


####################################################
from sqlalchemy import case, func, select


####################################################

####################################################





## 30 de octubre de 2026
## 18 de junio
## 18 de junio


###########F I N BackEnd #########################################



## 18 de junio

###########F I N BackEnd #########################################


############## FASE 1 - ENDPOINTS NUEVOS (los anteriores no se tocaron) ##############

# Comercios activos (para SelectorComercios)
@app.get("/comercios/")
def listar_comercios(db: Session = Depends(get_db)):
    filas = (
        db.query(Comercio.id, Comercio.nombre, Comercio.whatsapp, Comercio.direccion, Comercio.localidad,
                 Comercio.foto, Comercio.horario, Comercio.slug, Comercio.link_exclusivo)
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
            "foto": f[5] or "",
            "horario": f[6] or "",
            "slug": (f[7] or "").strip().lower(),
            "exclusivo": bool(f[8]),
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




# Búsqueda directa de PRODUCTOS de un comercio (la tienda muestra las tarjetas sin pasar por el rubro).
# Orden de prioridad (se devuelve el PRIMER grupo que tenga resultados):
#   1) tienen la PALABRA EXACTA buscada en el nombre o la descripción (ej. "sal" -> "Sal fina…")
#   2) una palabra del NOMBRE empieza con lo buscado (ej. "tarag" -> Taragüí)
#   3) una palabra de la DESCRIPCIÓN empieza con lo buscado (ej. "salam" -> Salame…)
#   4) coinciden por el RUBRO (ej. "beb" -> todos los de Bebidas)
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

    # El cliente escribió el nombre de un rubro (ej. "aderezos" -> "Aderezos y salsas", "post" -> "Postres"):
    # el rubro empieza con lo escrito o, desde 4 letras, alguna palabra del rubro empieza así
    # ("salsa" -> "Aderezos y salsas"). "sal" no cuenta como rubro, para no mezclar con "La Salteña".
    def nombra_rubro(titulo):
        if varias:
            return _todas([titulo], tokens)
        if _norm(titulo).startswith(buscado):
            return True
        return len(buscado) >= 4 and any(p.startswith(buscado) for p in _palabras(titulo))

    del_rubro_nombrado = [f for f in filas if nombra_rubro(f[0])]
    ids_rubro = {f[1] for f in del_rubro_nombrado}

    por_exacta, por_nombre, por_descripcion, del_rubro = [], [], [], []
    for f in filas:
        titulo, nombre, descripcion = f[0], f[2], f[3]
        if palabra_exacta(f"{nombre} {descripcion}"):
            por_exacta.append(f)
        elif (_todas([nombre], tokens) if varias else _coincide(nombre, buscado)):
            por_nombre.append(f)
        elif (_todas([nombre, descripcion], tokens) if varias else _coincide(descripcion, buscado)):
            por_descripcion.append(f)
        elif por_rubro(titulo) or (varias and _todas([titulo, nombre, descripcion], tokens)):
            del_rubro.append(f)

    def ordenar(grupo):
        return sorted(grupo, key=lambda f: (_norm(f[0]), _norm(f[2])))

    # Si hay palabra exacta, se muestran solo esos (ej. "sal": Celusal sí, La Salteña no)
    elegidos = ordenar(por_exacta) or ordenar(por_nombre) or ordenar(por_descripcion) or ordenar(del_rubro)
    if del_rubro_nombrado:
        # Primero todo el rubro nombrado y después los demás productos que mencionan la palabra
        otros = [f for f in elegidos if f[1] not in ids_rubro]
        elegidos = ordenar(del_rubro_nombrado) + otros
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


# Rubros de un comercio (para el link "Ver Rubros" de la tienda), con la cantidad de productos
@app.get("/comercios/{comercio_id}/rubros")
def rubros_de_comercio(comercio_id: int, db: Session = Depends(get_db)):
    filas = (
        db.query(Servicio.titulo, func.count(func.distinct(Comercio_Producto.trabajador_id)))
        .join(Servicios_Trabajadores, Servicios_Trabajadores.servicio_id == Servicio.id)
        .join(Comercio_Producto, Comercio_Producto.trabajador_id == Servicios_Trabajadores.trabajador_id)
        .join(Comercio, Comercio.id == Comercio_Producto.comercio_id)
        .filter(
            Comercio.id == comercio_id,
            Comercio.activo.is_(True),
            Comercio_Producto.activo.is_(True),
        )
        .group_by(Servicio.titulo)
        .all()
    )
    rubros = sorted(filas, key=lambda f: _norm(f[0]))
    return {"rubros": [{"titulo": f[0], "cantidad": f[1]} for f in rubros]}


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
        or db.query(Comercio.id).filter(Comercio.foto == url).first()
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
    horario: Optional[str] = None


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
        "foto": c.foto or "",
        "horario": c.horario or "",
        "slug": (c.slug or "").strip().lower(),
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

    if datos.horario is not None:
        horario = re.sub(r"\s+", " ", datos.horario).strip()
        if len(horario) > 120:
            raise HTTPException(status_code=422, detail="El horario puede tener hasta 120 caracteres")
        c.horario = horario or None

    db.commit()
    db.refresh(c)
    return _comercio_a_dict(c)


# Foto o logo del comercio: se sube a Cloudinary y reemplaza a la anterior (que se borra)
@app.post("/propietario/comercio/foto")
def propietario_foto_comercio(
    file: UploadFile = File(...),
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    if file.content_type not in ("image/jpeg", "image/png", "image/webp"):
        raise HTTPException(status_code=415, detail="La foto debe ser JPG, PNG o WEBP")
    contenido = file.file.read(_MAX_FOTO_BYTES + 1)
    if len(contenido) > _MAX_FOTO_BYTES:
        raise HTTPException(status_code=413, detail="La foto es demasiado grande (máximo 6 MB)")

    _configurar_cloudinary()
    try:
        resultado = cloudinary.uploader.upload(
            contenido,
            folder=f"comercios/{comercio.id}/logo",
            resource_type="image",
            transformation=[{"width": 600, "height": 600, "crop": "limit", "quality": "auto"}],
        )
    except Exception as e:
        print("Error subiendo foto del comercio a Cloudinary:", e)
        raise HTTPException(status_code=502, detail="No se pudo subir la foto. Probá de nuevo.")
    url = resultado.get("secure_url")
    if not url:
        raise HTTPException(status_code=502, detail="No se pudo subir la foto. Probá de nuevo.")

    c = db.query(Comercio).filter(Comercio.id == comercio.id).first()
    anterior = c.foto
    c.foto = url
    db.commit()
    if anterior and anterior != url and not _foto_en_uso(db, anterior):
        _borrar_foto_cloudinary(anterior)
    db.refresh(c)
    return _comercio_a_dict(c)


@app.delete("/propietario/comercio/foto")
def propietario_quitar_foto_comercio(
    comercio: Comercio = Depends(comercio_actual),
    db: Session = Depends(get_db),
):
    c = db.query(Comercio).filter(Comercio.id == comercio.id).first()
    anterior = c.foto
    c.foto = None
    db.commit()
    if anterior and not _foto_en_uso(db, anterior):
        _borrar_foto_cloudinary(anterior)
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
    slug: Optional[str] = None    # nombre corto del link; vacío = se arma solo con el nombre
    whatsapp: Optional[str] = None
    direccion: Optional[str] = None
    localidad: Optional[str] = None


class AdminComercioUpdate(BaseModel):
    activo: Optional[bool] = None
    clave: Optional[str] = None   # nueva clave del panel (por si el comerciante la olvidó)
    slug: Optional[str] = None    # nombre corto del link propio: puertostore.com/<slug>
    exclusivo: Optional[bool] = None  # link exclusivo: quien entra por su link no ve otros comercios


# Palabras que no pueden ser link de un comercio (las usa la propia web)
_SLUG_RESERVADOS = {"admin", "propietario", "assets", "static", "index", "api", "favicon", "robots", "terminos"}


def _slug_desde_nombre(nombre: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", _norm(nombre))[:40]


def _validar_slug(db: Session, slug: str, comercio_id: Optional[int] = None) -> str:
    s = re.sub(r"\s+", "", _norm(slug or ""))
    if not re.fullmatch(r"[a-z0-9-]{2,40}", s):
        raise HTTPException(status_code=422, detail="El link debe tener entre 2 y 40 letras sin tildes, números o guiones (sin espacios)")
    if s in _SLUG_RESERVADOS:
        raise HTTPException(status_code=422, detail="Ese link está reservado por la web. Elegí otro.")
    otro = db.query(Comercio.id).filter(func.lower(Comercio.slug) == s)
    if comercio_id is not None:
        otro = otro.filter(Comercio.id != comercio_id)
    if otro.first():
        raise HTTPException(status_code=409, detail="Ese link ya lo usa otro comercio")
    return s


def _slug_libre(db: Session, base: str) -> Optional[str]:
    """Arma un link libre a partir del nombre: hornoparcero, hornoparcero2, hornoparcero3..."""
    base = base if len(base) >= 2 else ""
    if not base or base in _SLUG_RESERVADOS:
        return None
    usados = {(s or "").lower() for (s,) in db.query(Comercio.slug).all()}
    if base not in usados:
        return base
    for n in range(2, 100):
        if f"{base}{n}" not in usados:
            return f"{base}{n}"
    return None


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
        "slug": (c.slug or "").strip().lower(),
        "exclusivo": bool(c.link_exclusivo),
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

    # Link propio: el que se escribió, o uno armado con el nombre ("Horno Parcero" -> hornoparcero)
    if datos.slug and datos.slug.strip():
        slug = _validar_slug(db, datos.slug)
    else:
        slug = _slug_libre(db, _slug_desde_nombre(nombre))

    sal = secrets.token_hex(16)
    c = Comercio(
        nombre=nombre, whatsapp=whatsapp, direccion=direccion, localidad=localidad, slug=slug,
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
    if datos.slug is not None:
        c.slug = _validar_slug(db, datos.slug, c.id)
    if datos.exclusivo is not None:
        c.link_exclusivo = datos.exclusivo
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
    trabajador_id: Optional[int] = None   # producto común
    promo_id: Optional[int] = None        # o una promoción del comercio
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
    cantidades_promo = {}
    for it in datos.items:
        if it.cantidad < 1 or it.cantidad > 99:
            raise HTTPException(status_code=422, detail="La cantidad de cada producto debe estar entre 1 y 99")
        if it.promo_id is not None:
            cantidades_promo[it.promo_id] = min(99, cantidades_promo.get(it.promo_id, 0) + it.cantidad)
        elif it.trabajador_id is not None:
            cantidades[it.trabajador_id] = min(99, cantidades.get(it.trabajador_id, 0) + it.cantidad)
        else:
            raise HTTPException(status_code=422, detail="Cada ítem del pedido debe ser un producto o una promoción")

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
            Comercio_Producto.trabajador_id.in_(list(cantidades.keys()) or [-1]),
        )
        .all()
    )
    por_id = {f[0]: f for f in filas}
    if any(tid not in por_id for tid in cantidades):
        raise HTTPException(status_code=409, detail="Algunos productos ya no están disponibles en este comercio")

    # Si el producto tiene una promo vigente, se cobra con la promo (la más nueva), aunque
    # se haya agregado desde el buscador o un rubro y no desde la página de promociones.
    promo_de = {}
    if cantidades:
        hoy = _hoy_argentina()
        for p in (
            db.query(Promocion)
            .filter(
                Promocion.comercio_id == comercio.id,
                Promocion.activa.is_(True),
                Promocion.trabajador_id.in_(list(cantidades.keys())),
                (Promocion.hasta.is_(None)) | (Promocion.hasta >= hoy),
            )
            .order_by(Promocion.creada.desc())
            .all()
        ):
            promo_de.setdefault(p.trabajador_id, p)

    total = Decimal(0)
    detalle = []   # (fila, precio_unitario, cantidad, subtotal, nombre_mostrado)
    for tid, cantidad in cantidades.items():
        f = por_id[tid]
        precio = _precio_a_decimal(f[5])
        promo = promo_de.get(tid)
        if promo and promo.tipo in _PROMO_TIPOS:
            subtotal = _total_promo(precio, cantidad, promo.tipo, promo.v1, promo.v2)
            nombre = f"{f[1]} (promo {_etiqueta_promo(promo.tipo, promo.v1, promo.v2)})"
            unitario = (subtotal / cantidad).quantize(Decimal("0.01"))
            # Si con esa cantidad la promo todavía no rinde (ej. 1 unidad en un 3x2), va a precio normal
            if subtotal >= precio * cantidad:
                subtotal, nombre, unitario = precio * cantidad, f[1], precio
        else:
            subtotal, nombre, unitario = precio * cantidad, f[1], precio
        total += subtotal
        detalle.append((f, unitario, cantidad, subtotal, nombre))

    # Promociones: el precio lo calcula el servidor con la regla de la promo (3x2, 2.ª unidad, etc.)
    if cantidades_promo:
        hoy = _hoy_argentina()
        promos = (
            db.query(Promocion)
            .filter(
                Promocion.id.in_(list(cantidades_promo.keys())),
                Promocion.comercio_id == comercio.id,
                Promocion.activa.is_(True),
                Promocion.trabajador_id.isnot(None),
                (Promocion.hasta.is_(None)) | (Promocion.hasta >= hoy),
            )
            .all()
        )
        if len(promos) != len(cantidades_promo):
            raise HTTPException(status_code=409, detail="Alguna promoción ya no está vigente. Revisá tu carrito.")
        productos = _productos_de_promos(db, comercio.id, [p.trabajador_id for p in promos])
        for p in promos:
            prod = productos.get(p.trabajador_id)
            if not prod:
                raise HTTPException(status_code=409, detail="El producto de una promoción ya no está disponible")
            cantidad = cantidades_promo[p.id]
            subtotal = _total_promo(prod["precio"], cantidad, p.tipo, p.v1, p.v2)
            unitario = (subtotal / cantidad).quantize(Decimal("0.01"))
            fila = (prod["id"], prod["nombre"], prod["servicio_id"], prod["rubro"], prod["descripcion"], prod["precio"])
            nombre = f"{prod['nombre']} (promo {_etiqueta_promo(p.tipo, p.v1, p.v2)})"
            total += subtotal
            detalle.append((fila, unitario, cantidad, subtotal, nombre))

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

    for f, precio, cantidad, subtotal, nombre in detalle:
        db.add(Pedido_Item(
            pedido_id=pedido.id, trabajador_id=f[0], servicio_id=f[2], rubro=f[3],
            nombre=nombre, descripcion=f[4], precio_unitario=precio, cantidad=cantidad, subtotal=subtotal,
        ))

    # El pedido ya guarda fecha, ubicación y comercio: no se copia en tracking.
    db.commit()

    return {
        "numero": pedido.id,
        "comercio": comercio.nombre,
        "whatsapp": whatsapp,
        "total": float(total),
        "items": [
            {
                "id": f[0],
                "nombre": nombre,
                "cantidad": cantidad,
                "precio_unitario": float(precio),
                "subtotal": float(subtotal),
            }
            for f, precio, cantidad, subtotal, nombre in detalle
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

# Tipos de promoción (siempre sobre un producto del comercio):
#   precio    v1 = precio de promo por unidad
#   descuento v1 = % de descuento (1 a 90)
#   nxm       v1 = lleva N, v2 = paga M  (ej. 3x2)
#   segunda   v1 = % de descuento en la 2.ª unidad (1 a 100)
#   combo     v1 = cantidad N, v2 = precio total por N  (ej. 12 por $13.000)
_PROMO_TIPOS = ("precio", "descuento", "nxm", "segunda", "combo")
_CENT = Decimal("0.01")


def _hoy_argentina() -> date:
    return datetime.now(timezone(timedelta(hours=-3))).date()


def _dec(x) -> Decimal:
    return Decimal(str(x)) if x is not None else Decimal(0)


def _total_promo(base, cantidad: int, tipo: str, v1, v2) -> Decimal:
    """Total a cobrar por `cantidad` unidades con la promo. La tienda usa la misma regla."""
    base, v1, v2 = _dec(base), _dec(v1), _dec(v2)
    q = int(cantidad)
    if tipo == "precio":
        total = v1 * q
    elif tipo == "descuento":
        total = base * (Decimal(100) - v1) / Decimal(100) * q
    elif tipo == "nxm":
        n, m = int(v1), int(v2)
        total = base * ((q // n) * m + q % n)
    elif tipo == "segunda":
        par = base + base * (Decimal(100) - v1) / Decimal(100)
        total = par * (q // 2) + base * (q % 2)
    elif tipo == "combo":
        n = int(v1)
        total = v2 * (q // n) + base * (q % n)
    else:
        total = base * q
    return total.quantize(_CENT)


def _num(x) -> str:
    d = _dec(x)
    return str(int(d)) if d == d.to_integral_value() else f"{d:.2f}".replace(".", ",")


def _pesos(x) -> str:
    d = _dec(x).quantize(_CENT)
    entero = f"{int(d):,}".replace(",", ".")
    cent = int((d - int(d)) * 100)
    return f"${entero}" + (f",{cent:02d}" if cent else "")


def _etiqueta_promo(tipo, v1, v2) -> str:
    if tipo == "precio":
        return "precio especial"
    if tipo == "descuento":
        return f"{_num(v1)}% OFF"
    if tipo == "nxm":
        return f"{_num(v1)}x{_num(v2)}"
    if tipo == "segunda":
        return "2.ª unidad gratis" if _dec(v1) >= 100 else f"{_num(v1)}% en la 2.ª unidad"
    if tipo == "combo":
        return f"{_num(v1)} por {_pesos(v2)}"
    return "promo"


def _titulo_auto(tipo, v1, v2, producto: str) -> str:
    if tipo == "precio":
        return f"{producto} a {_pesos(v1)}"[:60]
    if tipo == "segunda":
        return f"{_etiqueta_promo(tipo, v1, v2).capitalize()}: {producto}"[:60]
    if tipo == "combo":
        return f"Combo: {_num(v1)} {producto} por {_pesos(v2)}"[:60]
    return f"{_etiqueta_promo(tipo, v1, v2)} en {producto}"[:60]


def _productos_de_promos(db: Session, comercio_id: int, trabajador_ids) -> dict:
    """Nombre, rubro y precio (del comercio) de los productos de sus promociones."""
    ids = [t for t in set(trabajador_ids) if t is not None]
    if not ids:
        return {}
    filas = (
        db.query(
            Trabajador.id, Trabajador.nombre, Servicio.id, Servicio.titulo,
            func.coalesce(Comercio_Producto.descripcion, Servicios_Trabajadores.penales),
            Comercio_Producto.precio,
            func.coalesce(Comercio_Producto.foto, Servicios_Trabajadores.foto),
        )
        .select_from(Comercio_Producto)
        .join(Trabajador, Trabajador.id == Comercio_Producto.trabajador_id)
        .join(Servicios_Trabajadores, Servicios_Trabajadores.trabajador_id == Trabajador.id)
        .join(Servicio, Servicio.id == Servicios_Trabajadores.servicio_id)
        .filter(
            Comercio_Producto.comercio_id == comercio_id,
            Comercio_Producto.activo.is_(True),
            Comercio_Producto.trabajador_id.in_(ids),
        )
        .all()
    )
    return {
        f[0]: {"id": f[0], "nombre": f[1], "servicio_id": f[2], "rubro": f[3], "descripcion": f[4],
               "precio": _precio_a_decimal(f[5]), "foto": f[6] or ""}
        for f in filas
    }


def _promo_a_dict(p: "Promocion", comercio_nombre: Optional[str] = None, comercio_whatsapp=None,
                  producto: Optional[dict] = None) -> dict:
    d = {
        "id": p.id,
        "titulo": p.titulo,
        "texto": p.texto or "",
        "foto": p.foto or "",
        "activa": bool(p.activa),
        "hasta": p.hasta.isoformat() if p.hasta else "",
        "trabajador_id": p.trabajador_id,
        "tipo": p.tipo or "",
        "v1": float(p.v1) if p.v1 is not None else None,
        "v2": float(p.v2) if p.v2 is not None else None,
    }
    if producto:
        d["producto"] = producto["nombre"]
        d["rubro"] = producto["rubro"]
        d["precio_base"] = float(producto["precio"])
        d["foto_producto"] = producto["foto"]
        d["etiqueta"] = _etiqueta_promo(p.tipo, p.v1, p.v2)
    if comercio_nombre is not None:
        d["comercio_id"] = p.comercio_id
        d["comercio"] = comercio_nombre
        d["tiene_whatsapp"] = _whatsapp_internacional(comercio_whatsapp) is not None
    return d


# Tienda: promociones vigentes de UN comercio (cada comercio es independiente)
@app.get("/promociones/")
def promociones_vigentes(comercio_id: int, db: Session = Depends(get_db)):
    # Fecha de Argentina (UTC-3, sin horario de verano): el servidor está en hora UTC y,
    # desde las 21 h, ya "vive" en el día siguiente y ocultaba las promos que vencen hoy.
    hoy = _hoy_argentina()
    consulta = (
        db.query(Promocion, Comercio.nombre, Comercio.whatsapp)
        .join(Comercio, Comercio.id == Promocion.comercio_id)
        .filter(
            Comercio.activo.is_(True),
            Promocion.activa.is_(True),
            Promocion.trabajador_id.isnot(None),
            (Promocion.hasta.is_(None)) | (Promocion.hasta >= hoy),
        )
    )
    consulta = consulta.filter(Promocion.comercio_id == comercio_id)
    filas = consulta.order_by(Promocion.creada.desc()).limit(30).all()
    productos = _productos_de_promos(db, comercio_id, [p.trabajador_id for p, _, _ in filas])
    # Solo las promos cuyo producto sigue a la venta en el comercio
    return {"promociones": [
        _promo_a_dict(p, nombre, wa, productos[p.trabajador_id])
        for p, nombre, wa in filas if p.trabajador_id in productos
    ]}


class PromocionIn(BaseModel):
    titulo: Optional[str] = None
    texto: Optional[str] = None
    activa: Optional[bool] = None
    hasta: Optional[str] = None   # "AAAA-MM-DD" o "" para sin vencimiento
    trabajador_id: Optional[int] = None
    tipo: Optional[str] = None
    v1: Optional[float] = None
    v2: Optional[float] = None


def _aplicar_regla_promo(db: Session, comercio: Comercio, p: "Promocion", datos: PromocionIn):
    """Producto, tipo y valores de la promo: se validan contra el precio del producto en el comercio."""
    tid = datos.trabajador_id if datos.trabajador_id is not None else p.trabajador_id
    tipo = datos.tipo if datos.tipo is not None else p.tipo
    v1 = datos.v1 if datos.v1 is not None else (float(p.v1) if p.v1 is not None else None)
    v2 = datos.v2 if datos.v2 is not None else (float(p.v2) if p.v2 is not None else None)
    if tid is None:
        raise HTTPException(status_code=422, detail="Elegí el producto de la promoción")
    if tipo not in _PROMO_TIPOS:
        raise HTTPException(status_code=422, detail="Elegí el tipo de promoción")
    prod = _productos_de_promos(db, comercio.id, [tid]).get(tid)
    if not prod:
        raise HTTPException(status_code=404, detail="Ese producto no está a la venta en tu comercio")
    base = prod["precio"]
    if base <= 0:
        raise HTTPException(status_code=422, detail="El producto no tiene precio cargado: ponele precio antes de hacer la promo")

    def entero(x, desde, hasta, nombre):
        if x is None or float(x) != int(x) or not (desde <= int(x) <= hasta):
            raise HTTPException(status_code=422, detail=f"{nombre} debe ser un número entero entre {desde} y {hasta}")
        return int(x)

    if tipo == "precio":
        if v1 is None or v1 <= 0 or _dec(v1) >= base:
            raise HTTPException(status_code=422, detail=f"El precio de promo debe ser mayor a 0 y menor al precio normal ({_pesos(base)})")
        v2 = None
    elif tipo == "descuento":
        v1 = entero(v1, 1, 90, "El descuento (%)")
        v2 = None
    elif tipo == "nxm":
        v1 = entero(v1, 2, 10, "Cuántos lleva")
        v2 = entero(v2, 1, v1 - 1, "Cuántos paga")
    elif tipo == "segunda":
        v1 = entero(v1, 1, 100, "El descuento en la 2.ª unidad (%)")
        v2 = None
    elif tipo == "combo":
        v1 = entero(v1, 2, 99, "La cantidad del combo")
        if v2 is None or v2 <= 0 or _dec(v2) >= base * v1:
            raise HTTPException(status_code=422, detail=f"El precio del combo debe ser menor a {v1} unidades a precio normal ({_pesos(base * v1)})")
    p.trabajador_id, p.tipo = tid, tipo
    p.v1 = _dec(v1).quantize(_CENT)
    p.v2 = _dec(v2).quantize(_CENT) if v2 is not None else None
    # Sin título escrito, se arma solo (ej. "3x2 en Empanadas de carne")
    if not (p.titulo or "").strip():
        p.titulo = _titulo_auto(tipo, p.v1, p.v2, prod["nombre"])
    return prod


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
    productos = _productos_de_promos(db, comercio.id, [p.trabajador_id for p in filas])
    return {"promociones": [_promo_a_dict(p, producto=productos.get(p.trabajador_id)) for p in filas]}


@app.post("/propietario/promociones", status_code=status.HTTP_201_CREATED)
def propietario_crear_promocion(
    datos: PromocionIn, comercio: Comercio = Depends(comercio_actual), db: Session = Depends(get_db)
):
    cantidad = db.query(func.count(Promocion.id)).filter(Promocion.comercio_id == comercio.id).scalar() or 0
    if cantidad >= _MAX_PROMOS:
        raise HTTPException(status_code=409, detail=f"Podés tener hasta {_MAX_PROMOS} promociones. Quitá alguna para agregar otra.")
    p = Promocion(comercio_id=comercio.id, activa=True)
    if (datos.titulo or "").strip():
        _aplicar_promo(p, datos)
    else:
        _aplicar_promo(p, datos.copy(update={"titulo": None}))
    prod = _aplicar_regla_promo(db, comercio, p, datos)
    db.add(p)
    db.commit()
    db.refresh(p)
    return _promo_a_dict(p, producto=prod)


@app.put("/propietario/promociones/{promo_id}")
def propietario_editar_promocion(
    promo_id: int, datos: PromocionIn,
    comercio: Comercio = Depends(comercio_actual), db: Session = Depends(get_db)
):
    p = _promo_del_comercio(db, comercio, promo_id)
    if datos.titulo is not None and not datos.titulo.strip():
        p.titulo = ""   # título vacío: se vuelve a armar solo con la regla
        datos = datos.copy(update={"titulo": None})
    _aplicar_promo(p, datos)
    prod = _aplicar_regla_promo(db, comercio, p, datos)
    db.commit()
    db.refresh(p)
    return _promo_a_dict(p, producto=prod)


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



#### Actualización

    
    #db.delete(usersi)
    #db.commit()
    #return(usersi)
from fastapi import Query
 


####################################################
# 🛠️ TRAMO EXTRAÍDO DEL BACKUP ADAPTADO PARA TU FRONTEND ACTUAL


#############################

#############################    

#############################    

############################# 



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
