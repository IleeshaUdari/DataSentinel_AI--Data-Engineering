from config import make_engine
from db.models import Base
from api.models import AuditLog

def main():
    engine = make_engine()
    Base.metadata.create_all(engine, tables=[AuditLog.__table__])
    print("Created/verified audit_logs table")

if __name__ == "__main__":
    main()
