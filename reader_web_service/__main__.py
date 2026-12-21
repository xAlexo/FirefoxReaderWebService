import asyncio
import os
import re
import threading
from contextlib import asynccontextmanager
from json import dumps

import sentry_sdk
from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from loguru import logger as _log

from reader_web_service import browser_temp
from reader_web_service.browser_pool import BROWSER_QUEUE_TIMEOUT_SECONDS, BrowserBusy, BrowserPool

sentry_sdk.init(os.environ["SENTRY_DSN"])

try:
    import pyroscope

    pyroscope.configure(
        application_name="FirefoxReaderWebService",
        server_address="http://my-pyroscope-server:4040",
    )
except ImportError:
    pass


async def _run_sweep():
    try:
        await asyncio.to_thread(browser_temp.sweep_stale)
    except Exception as e:
        _log.warning(f"browser temporary directory sweep failed: {e}")


def _sweep_loop(stop_event):
    while not stop_event.wait(browser_temp.SWEEP_INTERVAL_SECONDS):
        try:
            browser_temp.sweep_stale()
        except Exception as e:
            _log.warning(f"browser temporary directory sweep failed: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    browser_temp.start_workspace()
    sweeper_stop = threading.Event()
    sweeper = None
    pool = None
    try:
        await _run_sweep()
        thread = threading.Thread(
            target=_sweep_loop,
            args=(sweeper_stop,),
            name="browser-temp-sweeper",
            daemon=True,
        )
        thread.start()
        sweeper = thread
        pool = BrowserPool()
        await pool.start()
        app.state.browser_pool = pool
        yield
    finally:
        if sweeper is not None:
            sweeper_stop.set()
            await asyncio.to_thread(sweeper.join)
        if pool is not None:
            await pool.shutdown()
        browser_temp.shutdown_workspace()


app = FastAPI(lifespan=lifespan)


async def _read_by_firefox(*args):
    try:
        return await app.state.browser_pool.run(*args)
    except BrowserBusy as error:
        raise HTTPException(
            status_code=503,
            detail="Browser capacity is busy; retry later.",
            headers={"Retry-After": str(BROWSER_QUEUE_TIMEOUT_SECONDS)},
        ) from error


@app.get("/ping")
async def ping():
    data = await _read_by_firefox("https://example.com", False)
    if not data:
        return JSONResponse(content=jsonable_encoder({"status": "error"}), status_code=500)
    return {"status": "ok"}


@app.get("/")
async def root(
    url,
):
    data = await _read_by_firefox(url)
    if not data:
        return JSONResponse(
            content=jsonable_encoder(
                {
                    "error": "reader not found",
                }
            ),
            status_code=400,
        )

    data_debug = dumps(data, indent=4, ensure_ascii=False, sort_keys=True, default=str)
    _log.debug(f"data: {data_debug}")
    return JSONResponse(
        content=jsonable_encoder(
            {
                "title": data["title"],
                "html": data["content"],
            }
        )
    )


@app.get("/ip")
async def ip():
    """Return the exit IP address Firefox uses (through Tor/proxy)."""
    data = await _read_by_firefox("https://ip.me", False)
    if not data:
        return JSONResponse(content=jsonable_encoder({"error": "failed to get IP"}), status_code=500)
    # ip.me embeds the IP in <input type="text" name="ip" value="1.2.3.4" ...>
    m = re.search(r'name="ip"\s+value="(\d+\.\d+\.\d+\.\d+)"', data["content"])
    if not m:
        return JSONResponse(content=jsonable_encoder({"error": "could not parse IP"}), status_code=500)
    return {"ip": m.group(1)}


@app.get("/html")
async def html(
    url,
):
    data = await _read_by_firefox(url, False)
    if not data:
        return JSONResponse(
            content=jsonable_encoder(
                {
                    "error": "reader not found",
                }
            ),
            status_code=400,
        )

    return JSONResponse(
        content=jsonable_encoder(
            {
                "title": data["title"],
                "html": data["content"],
            }
        )
    )
