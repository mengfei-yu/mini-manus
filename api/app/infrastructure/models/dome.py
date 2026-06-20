from datetime import datetime
import uuid

from sqlalchemy import DateTime, PrimaryKeyConstraint, UUID, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base


class Demo(Base):
    """
    Dome 模型, 用于alembic数据迁移
    """

    __tablename__ = "demo"
    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_demos_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID,
        nullable=False,
        primary_key=True,
        server_default=text("uuid_generate_v4()"),
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        server_default=text("''::character varying"),
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        server_default=text("''::text"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP(0)"),
        onupdate=datetime.now,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP(0)"),
    )
