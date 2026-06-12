import uvicorn
from api.app import app
from config.app_config import settings

def main():
    uvicorn.run("api.app:app", host=settings.APP_HOST, port=settings.APP_PORT, reload=True)


if __name__ == "__main__":
    main()