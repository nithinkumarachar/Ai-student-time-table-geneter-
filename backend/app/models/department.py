from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    code = Column(String(50), nullable=False)

    college_id = Column(
        Integer,
        ForeignKey("colleges.id"),
        nullable=False,
        index=True
    )

    hod_user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
