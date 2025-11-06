import os
import bcrypt
import uvicorn
from database import db
from fastapi import FastAPI,HTTPException, Depends
from sqlalchemy import Column, Integer, String, text
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel, Field
from middleware import create_token, verify_token
from dotenv import load_dotenv

load_dotenv()
token_time= int(os.getenv("token_time"))
# Base = declarative_base()
app = FastAPI(version = "1.0.0")#fastapi initiated
class User_input(BaseModel):
    name:str = Field(..., example='halimah Akinoso')
    email:str = Field(..., example='halimahakin@gmail.com')
    password: str = Field(..., example="gdg12345")
    

class LoginRequest(BaseModel):
    email: str = Field(..., example="tope@gmail.com")
    password: str = Field(..., example="top123")

class Course_details(BaseModel):
    title: str = Field(..., example="tope@gmail.com")
    level: str = Field(..., example="top123")


@app.get("/")
def root():
    return {"message": "Welcome to the API"}


# ---------- SIGNUP ----------
@app.post("/signup")
def signUp(input: User_input):
    try:
        # Check duplicate email
        duplicate_query = text("SELECT * FROM users WHERE email = :email")
        existing = db.execute(
            duplicate_query, {"email": input.email}).fetchone()

        if existing:
            raise HTTPException(status_code=400, detail="Email already exists")

        # Hash password
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(
            input.password.encode('utf-8'), salt).decode('utf-8')
        print(f"Hashed password: {hashed_password}")

        # Insert new user
        insert_query = text("""
            INSERT INTO users (name, email, password)
            VALUES (:name, :email, :password)
        """)
        db.execute(insert_query, {
            "name": input.name,
            "email": input.email,
            "password": hashed_password
        })
        db.commit()

        return {"message": "User created successfully", "data": {"name": input.name, "email": input.email}}

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

    
    
    # ---------- LOGIN ----------
@app.post("/login")
def login(input: LoginRequest):
    try:
        query = text("SELECT * FROM users WHERE email = :email")
        # Use .mappings() to get dictionary-like result
        result = db.execute(
            query, {"email": input.email}).mappings().fetchone()

        if not result:
            raise HTTPException(
                status_code=401, detail="Invalid email or password")

        # Verify password
        if not bcrypt.checkpw(input.password.encode('utf-8'), result["password"].encode('utf-8')):
            raise HTTPException(
                status_code=401, detail="Invalid email or password")

        # Create token
        encoded_token = create_token(details={
            "email": result["email"],
            "name": result["name"],
            "id":  result["id"]

        }, expiry=token_time)

        return {"message": "Login Successful", "token": encoded_token}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
# #  a------------add hcourse  ----------------------
# @app.post("/courses")
# def addcourse(input:Course_details, user_data = Depends(verify_token)):
#     try:
#         print(user_data)
#         if user_data["userType"] != "admin":
#             raise HTTPException(status_code=401, detail=f"Your are not authorized to add a course")
#         query= text("""INSERT INTO courses (title, level) VALUES(:title, :level)""")
#         db.execute(query,{"title":input.title, "level":input.level})
#         db.commit()
#         return {"Message": "Course created sucessfuly", "data":{"title":input.title, "level":input.level }}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))



# # model for the course
# class courseInput(BaseModel):
#     courseId: int = Field(..., example="2")

# # enroll endpoint   
# @app.post("/enroll")
# def enroll(input:courseInput, user_data = Depends(verify_token)):
#     try:
#         if user_data["userType"] != "student":
#             raise HTTPException(status_code=401, detail={"message":"Your are not authorized to enroll for a course you must be a student"})
#         query= text("""INSERT INTO enrollments (userId,courseId) VALUES(:userId, :courseId)""")
#         db.execute(query,{"userId":user_data["id"], "courseId":input.courseId})
#         db.commit()
#         return {"Message": "Course enroll sucessfuly, with ID:", "data":{"title":input.courseId }}

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e)) 

    
    # ---------- RUN SERVER ----------
if __name__ == "__main__":
    host = os.getenv("host", "127.0.0.1")
    port = int(os.getenv("port") or 8000)
    uvicorn.run(app, host=host, port=port)
