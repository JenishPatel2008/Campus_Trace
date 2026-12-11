from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; username:str; email:EmailStr|None=None; full_name:str; role:str

class RegisterIn(BaseModel):
    full_name:str=Field(min_length=2,max_length=120)
    username:str=Field(min_length=3,max_length=40,pattern=r'^[A-Za-z0-9_.-]+$')
    email:EmailStr|None=None
    password:str=Field(min_length=8,max_length=128)

class LoginIn(BaseModel): username:str; password:str

class ReportIn(BaseModel):
    report_type:str=Field(pattern=r'^(lost|found)$')
    item_name:str=Field(min_length=1,max_length=160)
    category:str=Field(min_length=1,max_length=80)
    description:str=Field(min_length=1)
    colour:str|None=None; brand:str|None=None; model:str|None=None
    location:str=Field(min_length=1,max_length=160)
    report_date:str|None=None; image_path:str|None=None

class ReportOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; user_id:int; report_type:str; item_name:str; category:str; description:str; colour:str|None; brand:str|None; model:str|None; location:str; report_date:str|None; image_path:str|None; status:str; created_at:datetime

class ClaimIn(BaseModel):
    report_id:int; claim_description:str=Field(min_length=1); private_identifying_details:str=Field(min_length=1)

class ClaimOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id:int; report_id:int; claimant_user_id:int; claim_description:str; status:str; admin_notes:str|None; created_at:datetime
