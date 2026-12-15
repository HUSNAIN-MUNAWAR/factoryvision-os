from fastapi.testclient import TestClient
from factoryvision.db import init_db,SessionLocal
from factoryvision.models import Site,User
from factoryvision.security import hash_password,create_token
from factoryvision.api import app

def test_health_and_tenant_isolation():
    init_db(); db=SessionLocal(); db.query(Site).delete(); db.query(User).delete(); db.add(Site(tenant_id='a',name='A',location='')); db.add(Site(tenant_id='b',name='B',location='')); db.add(User(tenant_id='a',email='a@x',password_hash=hash_password('pw'),role='admin')); db.commit(); db.close()
    c=TestClient(app); assert c.get('/health').status_code==200
    assert len(c.get('/sites',headers={'X-Tenant-ID':'a'}).json())==1
    assert c.post('/auth/token',json={'email':'a@x','password':'pw'}).status_code==200


def test_operational_routes_require_tenant_bound_bearer_token():
    c=TestClient(app)
    token_response=c.post('/auth/token',json={'email':'a@x','password':'pw'})
    assert token_response.status_code==200
    token=token_response.json()['access_token']
    assert c.get('/sites',headers={'X-Tenant-ID':'a'}).status_code==401
    assert c.get('/sites',headers={'X-Tenant-ID':'b','Authorization':f'Bearer {token}'}).status_code==403
    assert c.get('/sites',headers={'X-Tenant-ID':'a','Authorization':f'Bearer {token}'}).status_code==200


def test_phase_two_operational_posts_require_tenant_bound_bearer_token():
    c=TestClient(app)
    event={'organization':'o','site':'s','line':'l','station':'st','camera':'c','batch':'b','product':'p','track':'1','decision':'pass','confidence':.9,'finding_type':'steel','model_version':'1'}
    requests=[
        ('/integrations/opcua/simulate',event),
        ('/mlops/release-gates/evaluate',{'metrics':{},'requirements':{}}),
        ('/drift/evaluate',{'reference':{'x':[1.]},'current':{'x':[1.]}}),
    ]
    for path,payload in requests:
        assert c.post(path,json=payload).status_code==401
    headers={'X-Tenant-ID':'phase-two','Authorization':f'Bearer {create_token("operator","phase-two","operator")}' }
    for path,payload in requests:
        assert c.post(path,headers=headers,json=payload).status_code==200
