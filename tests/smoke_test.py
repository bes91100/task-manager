import os
import uuid
import httpx
import pytest

@pytest.fixture
def api():
    with httpx.Client(base_url=os.getenv('BASE_URL','http://127.0.0.1:8081'), timeout=10) as client:
        yield client

def create(api, name, data):
    r=api.post('/api/'+name,json=data)
    assert r.status_code==200,r.text
    assert r.headers.get('X-Served-By')
    return r.json()['id']

def test_health(api):
    assert api.get('/api/health').json()['status']=='ok'
    for name in ('users','projects','tasks','comments','tags'):
        r=api.get('/api/'+name)
        assert r.status_code==200,r.text
        assert isinstance(r.json(),list)

def test_full_workflow(api):
    suffix=uuid.uuid4().hex
    u={'username':'user_'+suffix,'email':suffix+'@example.com'}
    ids=[]
    try:
        uid=create(api,'users',u); ids.append(('users',uid))
        pid=create(api,'projects',{'name':'Lab','owner_id':uid}); ids.append(('projects',pid))
        tid=create(api,'tasks',{'title':'Deploy','project_id':pid}); ids.append(('tasks',tid))
        cid=create(api,'comments',{'text':'OK','task_id':tid,'user_id':uid}); ids.append(('comments',cid))
        for name,id in ids:
            assert api.get(f'/api/{name}/{id}').json()['id']==id
        r=api.put(f'/api/tasks/{tid}',json={'title':'Deploy','project_id':pid,'status':'done'})
        assert r.status_code==200 and r.json()['status']=='done'
        assert api.delete(f'/api/users/{uid}').status_code==409
    finally:
        for name,id in reversed(ids):
            assert api.delete(f'/api/{name}/{id}').status_code==200
            assert api.get(f'/api/{name}/{id}').status_code==404

def test_invalid_reference(api):
    assert api.post('/api/projects',json={'name':'Invalid','owner_id':-1}).status_code==400
    assert api.post('/api/tasks',json={'title':'Invalid','project_id':-1}).status_code==400

def test_tags(api):
    id=create(api,'tags',{'name':uuid.uuid4().hex})
    try:
        name=uuid.uuid4().hex
        r=api.put(f'/api/tags/{id}',json={'name':name})
        assert r.status_code==200
        assert api.get(f'/api/tags/{id}').json()['name']==name
    finally:
        assert api.delete(f'/api/tags/{id}').status_code==200
