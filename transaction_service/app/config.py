from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MYSQL_DATABASE: str = "transactions"
    MYSQL_USER: str = "txuser"
    MYSQL_PASSWORD: str = "txpass"
    RABBITMQ_URL: str = "amqp://guest:guest@rabbitmq:5672/"

    @property
    def DATABASE_URL(self) -> str:
        return f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}@db_transactions:3306/{self.MYSQL_DATABASE}"

    model_config = {"env_file": ".env"}


settings = Settings()
