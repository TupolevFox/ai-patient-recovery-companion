from alembic import context
from app.config import Settings
from app.database import Base, make_engine
from app.models.patient import PatientProfile
from app.models import care  # noqa: F401  registers care tables on Base.metadata

config = Settings()
if context.is_offline_mode():
    context.configure(url=config.database_url, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = make_engine(config.database_url)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()
