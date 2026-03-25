from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    DATABASE_URL: str = "sqlite:///./dental.db"
    SECRET_KEY: str = "fallback-secret-key"
    BASE_URL: str = "http://localhost:8000"

    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = ""
    EMAIL_FROM_NAME: str = "SmilePro Dental Clinic"

    CLINIC_NAME: str = "SmilePro Dental Clinic"
    CLINIC_PHONE: str = "+1 (555) 123-4567"
    CLINIC_ADDRESS: str = "123 Dental Avenue, Suite 100, New York, NY 10001"

    # Clinic working hours
    WORK_START_HOUR: int = 9   # 9 AM
    WORK_END_HOUR: int = 18    # 6 PM
    SLOT_INTERVAL_MINUTES: int = 30


settings = Settings()
