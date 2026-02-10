import uuid
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.scan import Scan, ScanStatus
from app.models.finding import Finding


class ScanService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: uuid.UUID, target_url: str) -> Scan:
        scan = Scan(
            user_id=user_id,
            target_url=target_url,
            status=ScanStatus.PENDING,
            checks_total=12,
        )
        self.db.add(scan)
        await self.db.commit()
        await self.db.refresh(scan)
        return scan

    async def get_by_id(self, scan_id: uuid.UUID) -> Optional[Scan]:
        result = await self.db.execute(
            select(Scan)
            .options(selectinload(Scan.findings))
            .where(Scan.id == scan_id)
        )
        return result.scalar_one_or_none()

    async def list_by_user(
        self, user_id: uuid.UUID, skip: int = 0, limit: int = 20
    ) -> list[Scan]:
        # Subquery to count findings per scan
        findings_count = (
            select(Finding.scan_id, func.count(Finding.id).label("findings_count"))
            .group_by(Finding.scan_id)
            .subquery()
        )

        result = await self.db.execute(
            select(Scan)
            .where(Scan.user_id == user_id)
            .order_by(Scan.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def delete(self, scan: Scan) -> None:
        await self.db.delete(scan)
        await self.db.commit()

    async def update_status(
        self, scan_id: uuid.UUID, status: ScanStatus, **kwargs
    ) -> Optional[Scan]:
        result = await self.db.execute(select(Scan).where(Scan.id == scan_id))
        scan = result.scalar_one_or_none()
        if not scan:
            return None
        scan.status = status
        for key, value in kwargs.items():
            if hasattr(scan, key):
                setattr(scan, key, value)
        await self.db.commit()
        await self.db.refresh(scan)
        return scan

    async def add_finding(self, scan_id: uuid.UUID, **finding_data) -> Finding:
        finding = Finding(scan_id=scan_id, **finding_data)
        self.db.add(finding)
        await self.db.commit()
        await self.db.refresh(finding)
        return finding

    async def increment_checks_completed(self, scan_id: uuid.UUID) -> Optional[Scan]:
        result = await self.db.execute(select(Scan).where(Scan.id == scan_id))
        scan = result.scalar_one_or_none()
        if not scan:
            return None
        scan.checks_completed += 1
        await self.db.commit()
        await self.db.refresh(scan)
        return scan
