from pydantic import BaseModel, EmailStr,Field



class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    mobile: str | None
    role: str

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserCreate(UserLogin):
    name: str
    mobile: str | None = Field(None, min_length=10, max_length=15)


class LoginResponse(BaseModel):
    access_token: str   
    token_type: str      
