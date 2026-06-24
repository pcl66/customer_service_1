import uvicorn
from config.app_config import settings
from infrastructure.logging_config import setup_logging

setup_logging(settings.LOG_LEVEL, settings.LOG_DIR)

def main():
    uvicorn.run("api.app:app", host=settings.APP_HOST, port=settings.APP_PORT, reload=True)


if __name__ == "__main__":
    main()