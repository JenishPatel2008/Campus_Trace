import os, bcrypt
from fastapi import FastAPI, Depends, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware
from .database import Base, engine, get_db
from .models import User, Report, Claim
from .schemas import RegisterIn, LoginIn, UserOut, ReportIn, ReportOut, ClaimIn, ClaimOut
from .matching import find_matches

app=FastAPI(title='Campus Trace API',version='1.0.0')
app.add_middleware(SessionMiddleware,secret_key=os.getenv('CAMPUS_TRACE_SECRET','dev-only-change-me'),same_site='lax',https_only=False)
app.add_middleware(CORSMiddleware,allow_origins=[os.getenv('CAMPUS_TRACE_FRONTEND_ORIGIN','http://localhost:5173')],allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
Base.metadata.create_all(bind=engine)

def safe_user(u): return {'id':u.id,'username':u.username,'email':u.email,'full_name':u.full_name,'role':u.role}
def current_user(request:Request,db:Session=Depends(get_db)):
    uid=request.session.get('user_id'); user=db.get(User,uid) if uid else None
    if not user or not user.is_active: raise HTTPException(401,'Authentication required')
    return user
def admin_only(user=Depends(current_user)):
    if user.role!='admin': raise HTTPException(403,'Administrator access required')
    return user
def report_dict(r): return {'id':r.id,'user_id':r.user_id,'report_type':r.report_type,'item_name':r.item_name,'category':r.category,'description':r.description,'colour':r.colour,'brand':r.brand,'model':r.model,'location':r.location,'report_date':r.report_date,'image_path':r.image_path,'status':r.status,'created_at':r.created_at}

@app.get('/api/health')
def health(): return {'status':'ok','service':'campus-trace-api'}

@app.post('/api/auth/register',response_model=UserOut,status_code=201)
def register(data:RegisterIn,request:Request,db:Session=Depends(get_db)):
    if db.scalar(select(User).where(User.username==data.username)): raise HTTPException(409,'Username is already in use')
    user=User(username=data.username,email=str(data.email) if data.email else None,full_name=data.full_name,password_hash=bcrypt.hashpw(data.password.encode(),bcrypt.gensalt()).decode())
    db.add(user);db.commit();db.refresh(user);request.session['user_id']=user.id;return user

@app.post('/api/auth/login',response_model=UserOut)
def login(data:LoginIn,request:Request,db:Session=Depends(get_db)):
    user=db.scalar(select(User).where(User.username==data.username))
    if not user or not bcrypt.checkpw(data.password.encode(),user.password_hash.encode()): raise HTTPException(401,'Invalid username or password')
    request.session.clear();request.session['user_id']=user.id;return user

@app.post('/api/auth/logout')
def logout(request:Request): request.session.clear(); return {'ok':True}

@app.get('/api/auth/me',response_model=UserOut)
def me(user=Depends(current_user)): return user

@app.get('/api/reports')
def list_reports(report_type:str|None=None,search:str|None=None,db:Session=Depends(get_db)):
    q=select(Report).where(Report.status.not_in(['Closed','Rejected']))
    if report_type:q=q.where(Report.report_type==report_type)
    rows=list(db.scalars(q.order_by(Report.created_at.desc())))
    if search:
        s=search.lower();rows=[r for r in rows if s in f'{r.item_name} {r.category} {r.description} {r.location}'.lower()]
    return [report_dict(r) for r in rows]

@app.get('/api/reports/{report_id}')
def get_report(report_id:int,db:Session=Depends(get_db)):
    r=db.get(Report,report_id)
    if not r:raise HTTPException(404,'Report not found')
    return report_dict(r)

@app.post('/api/reports',status_code=201)
def create_report(data:ReportIn,user=Depends(current_user),db:Session=Depends(get_db)):
    r=Report(user_id=user.id,**data.model_dump());db.add(r);db.commit();db.refresh(r)
    all_reports=[report_dict(x) for x in db.scalars(select(Report)).all()]
    return {'report':report_dict(r),'matches':find_matches(report_dict(r),all_reports)}

@app.put('/api/reports/{report_id}')
def update_report(report_id:int,data:ReportIn,user=Depends(current_user),db:Session=Depends(get_db)):
    r=db.get(Report,report_id)
    if not r:raise HTTPException(404,'Report not found')
    if r.user_id!=user.id and user.role!='admin':raise HTTPException(403,'You can only edit your own report')
    for key,value in data.model_dump().items():setattr(r,key,value)
    db.commit();db.refresh(r);return report_dict(r)

@app.delete('/api/reports/{report_id}',status_code=204)
def delete_report(report_id:int,user=Depends(current_user),db:Session=Depends(get_db)):
    r=db.get(Report,report_id)
    if not r:raise HTTPException(404,'Report not found')
    if r.user_id!=user.id and user.role!='admin':raise HTTPException(403,'You can only delete your own report')
    if r.status.lower() in {'returned','closed'}:raise HTTPException(409,'This report is no longer editable')
    db.delete(r);db.commit();return Response(status_code=204)

@app.get('/api/reports/{report_id}/matches')
def report_matches(report_id:int,db:Session=Depends(get_db)):
    r=db.get(Report,report_id)
    if not r:raise HTTPException(404,'Report not found')
    all_reports=[report_dict(x) for x in db.scalars(select(Report)).all()]
    return find_matches(report_dict(r),all_reports)

@app.post('/api/claims',response_model=ClaimOut,status_code=201)
def create_claim(data:ClaimIn,user=Depends(current_user),db:Session=Depends(get_db)):
    if not db.get(Report,data.report_id):raise HTTPException(404,'Report not found')
    c=Claim(report_id=data.report_id,claimant_user_id=user.id,claim_description=data.claim_description,private_identifying_details=data.private_identifying_details)
    db.add(c);db.commit();db.refresh(c);return c

@app.get('/api/claims/my',response_model=list[ClaimOut])
def my_claims(user=Depends(current_user),db:Session=Depends(get_db)):return list(db.scalars(select(Claim).where(Claim.claimant_user_id==user.id).order_by(Claim.created_at.desc())))

@app.get('/api/admin/claims',response_model=list[ClaimOut])
def admin_claims(user=Depends(admin_only),db:Session=Depends(get_db)):return list(db.scalars(select(Claim).order_by(Claim.created_at.desc())))

@app.put('/api/admin/claims/{claim_id}/status',response_model=ClaimOut)
def update_claim(claim_id:int,status_value:str,user=Depends(admin_only),db:Session=Depends(get_db)):
    if status_value not in {'Approved','Rejected','Request information','Returned'}:raise HTTPException(400,'Invalid claim status')
    c=db.get(Claim,claim_id)
    if not c:raise HTTPException(404,'Claim not found')
    c.status=status_value;c.reviewed_by=user.id
    if status_value=='Returned':c.report.status='Returned'
    db.commit();db.refresh(c);return c

@app.put('/api/admin/reports/{report_id}/status')
def update_report_status(report_id:int,status_value:str,user=Depends(admin_only),db:Session=Depends(get_db)):
    if status_value not in {'Open','Under Review','Returned','Closed','Rejected'}:raise HTTPException(400,'Invalid report status')
    r=db.get(Report,report_id)
    if not r:raise HTTPException(404,'Report not found')
    r.status=status_value;db.commit();return report_dict(r)
