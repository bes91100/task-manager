import os
import socket
import time
from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import SQLAlchemyError, IntegrityError, OperationalError

Base = declarative_base()
url = os.getenv('DATABASE_URL') or URL.create('postgresql+psycopg', username=os.getenv('DB_USER','taskmanager'), password=os.getenv('DB_PASSWORD','taskmanager_lab'), host=os.getenv('DB_HOST','postgres'), database=os.environ['DB_NAME'])
engine = create_engine(url, pool_pre_ping=True, **({'connect_args': {'check_same_thread': False}} if str(url).startswith('sqlite') else {'connect_args': {'connect_timeout': 3}}))
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

def get_db():
    with SessionLocal() as db:
        yield db

def init_db():
    for _ in range(30):
        try:
            with engine.begin() as conn:
                if engine.dialect.name == 'postgresql':
                    conn.execute(text('SELECT pg_advisory_xact_lock(42)'))
                Base.metadata.create_all(conn)
            return
        except OperationalError:
            time.sleep(2)
    raise RuntimeError('Database unavailable')

def remote(service, suffix='', params=None):
    url = os.getenv(service.upper()+'_URL', 'http://'+service+'-service')
    try:
        return httpx.get(f'{url}/api/{service}{suffix}', params=params, timeout=3)
    except httpx.RequestError:
        raise HTTPException(503, f'{service} service unavailable')

def require_exists(service, id):
    r = remote(service, f'/{id}')
    if r.status_code == 404:
        raise HTTPException(400, f'{service} object not found')
    if r.status_code != 200:
        raise HTTPException(503, f'{service} service unavailable')

def require_unreferenced(service, field, id):
    r = remote(service, params={field:id})
    if r.status_code != 200:
        raise HTTPException(503, f'{service} service unavailable')
    if r.json():
        raise HTTPException(409, f'Object referenced by {service}')

def commit(db):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Data conflict')

def create_app(name):
    @asynccontextmanager
    async def lifespan(app):
        init_db()
        yield
        engine.dispose()
    app = FastAPI(title=f'Task Manager: {name}', lifespan=lifespan,
                  docs_url=f'/docs/{name}', openapi_url=f'/openapi/{name}.json')
    @app.middleware('http')
    async def pod_header(request, call_next):
        response = await call_next(request)
        response.headers['X-Served-By'] = socket.gethostname()
        return response
    @app.get('/health')
    def health():
        return {'status':'ok','pod':socket.gethostname()}
    @app.get('/ready')
    def ready():
        try:
            with engine.connect() as conn:
                conn.execute(text('SELECT 1'))
            return {'status':'ready'}
        except SQLAlchemyError:
            raise HTTPException(503, 'Database unavailable')
    return app

def register_crud(app, name, model, input_schema, output_schema, refs=(), dependents=()):
    path = '/api/'+name
    def find(db, id):
        obj = db.get(model, id)
        if obj is None:
            raise HTTPException(404, 'Object not found')
        return obj
    def validate(values):
        for field, service in refs:
            require_exists(service, values[field])
    @app.get(path, response_model=list[output_schema])
    def list_objects(request: Request, db=Depends(get_db)):
        query = db.query(model)
        for field, _ in refs:
            if field in request.query_params:
                try:
                    value = int(request.query_params[field])
                except ValueError:
                    raise HTTPException(422, 'Invalid filter')
                query = query.filter(getattr(model,field)==value)
        return query.order_by(model.id).all()
    @app.get(path+'/{id}', response_model=output_schema)
    def get_object(id:int, db=Depends(get_db)):
        return find(db,id)
    @app.post(path, response_model=output_schema)
    def create_object(data:input_schema, db=Depends(get_db)):
        values = data.model_dump()
        validate(values)
        obj = model(**values)
        db.add(obj)
        commit(db)
        db.refresh(obj)
        return obj
    @app.put(path+'/{id}', response_model=output_schema)
    def update_object(id:int, data:input_schema, db=Depends(get_db)):
        obj = find(db,id)
        values = data.model_dump()
        validate(values)
        for key,value in values.items():
            setattr(obj,key,value)
        commit(db)
        db.refresh(obj)
        return obj
    @app.delete(path+'/{id}')
    def delete_object(id:int, db=Depends(get_db)):
        obj = find(db,id)
        for service,field in dependents:
            require_unreferenced(service,field,id)
        db.delete(obj)
        commit(db)
        return {'ok':True}
