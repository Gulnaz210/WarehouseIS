from sqlmodel import SQLModel, create_engine, Session

# Адрес локальной базы данных SQLite
DATABASE_URL = "sqlite:///database.db"

# Создание подключения к базе данных
engine = create_engine(
    DATABASE_URL,
    echo=True,
    connect_args={"check_same_thread": False}
)


# Функция создания таблиц
def init_db():
    SQLModel.metadata.create_all(engine)


# Функция для получения сессии базы данных
def get_session():
    with Session(engine) as session:
        yield session
