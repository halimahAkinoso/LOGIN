from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from pymysql.constants import CLIENT
import os

load_dotenv()

db_url = f'mysql+pymysql://{os.getenv("db_user")}:{os.getenv("db_password")}@{os.getenv("db_host")}:{os.getenv("db_port")}/{os.getenv("db_name")}'

engine = create_engine(
    db_url,
    connect_args={"client_flag": CLIENT.MULTI_STATEMENTS}
)

Session = sessionmaker(bind=engine)
db = Session()


create_table_query = text("""
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL
);

""")





# # create_courses = text("""
# # CREATE TABLE IF NOT EXISTS courses(
# #     id INT AUTO_INCREMENT PRIMARY KEY, 
# #     title VARCHAR(100) NOT NULL,
# #     level VARCHAR(100) NOT NULL
# # );
# # """)

# # create_enrollment = text("""
# # CREATE TABLE IF NOT EXISTS enrollments(
# #     id INT AUTO_INCREMENT PRIMARY KEY,
# #     userId INT,
# #     courseId INT,
# #     FOREIGN KEY (userId) REFERENCES users(id),                     
# #     FOREIGN KEY (courseId) REFERENCES courses(id)                     
# # );
# """)


# # db.execute(create_courses)
# # db.execute(create_enrollment)


db.execute(create_table_query)
print("Tables created successfully")
