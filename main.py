"""
Copyright (C) 2026 Erasmus MC & Leids Universitair Medisch Centrum

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published
by the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

import logging.config
import multiprocessing
import os
from contextlib import asynccontextmanager

import uvicorn
import yaml
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from database import create_db_and_tables
from router import router
from util import relative_path

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

# only load the logging yaml if the file exists, mostly for pyinstaller
if os.path.exists(relative_path("logging.yaml")):
    with open(relative_path("logging.yaml")) as f:
        config = yaml.load(f, Loader=yaml.FullLoader)
        logging.config.dictConfig(config)


app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory=relative_path("static")), name="static")

app.include_router(router)

if __name__ == "__main__":
    multiprocessing.freeze_support()
    uvicorn.run(app, host="0.0.0.0", workers=1, port=8080)