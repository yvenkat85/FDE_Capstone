"""FastAPI entry point, for localhost and for the hosted service."""

import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.ai.gateway import OpenAiClient
from app.api.analysis import router as analysis_router
from app.api.leads import router as leads_router
from app.api.session import router as session_router
from app.env import load_backend_env
from app.integrations.playclay_activities import (
    DEFAULT_ACTIVITY_PATH,
    PlayClayActivitiesClient,
)
from app.integrations.playclay_auth import DEFAULT_LOGIN_URL, PlayClayAuthClient
from app.integrations.playclay_leads import (
    DEFAULT_BASE_URL,
    DEFAULT_LEADS_PATH,
    PlayClayLeadsClient,
)
from app.services.auth import AuthService
from app.store.session_store import SessionStore


def create_app(
    session_store: SessionStore | None = None,
    auth_client: PlayClayAuthClient | None = None,
    leads_client: PlayClayLeadsClient | None = None,
    activities_client: PlayClayActivitiesClient | None = None,
    ai_client: OpenAiClient | None = None,
) -> FastAPI:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
    load_backend_env()
    store = session_store or SessionStore()
    client = auth_client or PlayClayAuthClient(
        login_url=os.environ.get("PLAYCLAY_LOGIN_URL", DEFAULT_LOGIN_URL),
    )
    timeout = float(os.environ.get("PLAYCLAY_TIMEOUT_SECONDS", "5"))
    leads = leads_client or PlayClayLeadsClient(
        base_url=os.environ.get("PLAYCLAY_API_BASE_URL", DEFAULT_BASE_URL),
        path=os.environ.get("PLAYCLAY_LEADS_PATH", DEFAULT_LEADS_PATH),
        timeout=timeout,
    )
    activities = activities_client or PlayClayActivitiesClient(
        base_url=os.environ.get("PLAYCLAY_API_BASE_URL", DEFAULT_BASE_URL),
        path=os.environ.get("PLAYCLAY_ACTIVITY_PATH", DEFAULT_ACTIVITY_PATH),
        timeout=timeout,
    )
    app = FastAPI(title="Lead Analysis", docs_url=None, redoc_url=None)
    app.state.session_store = store
    app.state.auth_service = AuthService(store, client)
    app.state.leads_client = leads
    app.state.activities_client = activities
    app.state.ai_client = ai_client or OpenAiClient()

    allowed_origins = ["http://localhost:4200", "http://127.0.0.1:4200"]
    frontend_origin = os.environ.get("FRONTEND_ORIGIN")
    if frontend_origin:
        allowed_origins = [frontend_origin]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Content-Type"],
    )
    app.include_router(session_router, prefix="/api")
    app.include_router(leads_router, prefix="/api")
    app.include_router(analysis_router, prefix="/api")

    @app.get("/api/health")
    def health() -> dict[str, str | None]:
        # The pipeline compares the commit to know when a new version is live.
        return {"status": "ok", "commit": os.environ.get("RENDER_GIT_COMMIT")}

    return app


app = create_app()
