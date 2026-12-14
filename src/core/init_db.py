import importlib

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from src.core.config import settings
from src.core.database import Base, engine
from src.users.models import UserRole
from src.users.repository import UserRepository
from src.users.service import UserService

DEMO_PASSWORD = "PayaPassword123!"

DEMO_USERS: tuple[tuple[str, UserRole, str], ...] = (
    ("student1", UserRole.STUDENT, "دانشجوی نمونه ۱"),
    ("student2", UserRole.STUDENT, "دانشجوی نمونه ۲"),
    ("prof1", UserRole.PROFESSOR, "استاد نمونه"),
    ("staff1", UserRole.FACILITIES_STAFF, "کارمند تأسیسات"),
    ("tech1", UserRole.TECHNICIAN, "تعمیرکار نمونه"),
    ("manager1", UserRole.MANAGER, "مدیر سامانه"),
)

_SQLITE_HISTORY_TRIGGERS = (
    """
    CREATE TRIGGER IF NOT EXISTS trg_report_history_no_update
    BEFORE UPDATE ON report_history
    BEGIN
        SELECT RAISE(ABORT, 'report_history is append-only');
    END;
    """,
    """
    CREATE TRIGGER IF NOT EXISTS trg_report_history_no_delete
    BEFORE DELETE ON report_history
    BEGIN
        SELECT RAISE(ABORT, 'report_history is append-only');
    END;
    """,
)


async def create_tables(target_engine: AsyncEngine = engine) -> None:
    """Create database tables and append-only audit triggers if absent."""
    importlib.import_module("src.users.models")
    importlib.import_module("src.reports.models")
    async with target_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        if target_engine.dialect.name == "sqlite":
            for ddl in _SQLITE_HISTORY_TRIGGERS:
                await conn.execute(text(ddl))


async def init_db(db: AsyncSession) -> None:
    """Seed initial demo accounts in dev mode."""
    if settings.environment != "dev":
        return
    user_service = UserService(repository=UserRepository(db))
    for username, role, display_name in DEMO_USERS:
        await user_service.ensure_user(
            username=username,
            password=DEMO_PASSWORD,
            role=role,
            display_name=display_name,
        )
