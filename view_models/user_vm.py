"""ViewModels for admin user access management."""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class UserRowViewModel:
    id: int
    username: str
    full_name: str
    role_id: int
    role_name: str
    is_admin: bool
    is_active: bool
    is_current_user: bool

    @property
    def role_badge_class(self) -> str:
        if self.is_admin:
            return 'bg-success-subtle text-success'
        return 'bg-warning-subtle text-warning'

    @property
    def status_label(self) -> str:
        return 'Active' if self.is_active else 'Disabled'

    @property
    def status_badge_class(self) -> str:
        return 'status-active' if self.is_active else 'status-review'


@dataclass(frozen=True)
class RoleOptionViewModel:
    id: int
    name: str
    display_name: str


@dataclass(frozen=True)
class UserManagementViewModel:
    users: List[UserRowViewModel] = field(default_factory=list)
    roles: List[RoleOptionViewModel] = field(default_factory=list)
    has_open_tabs: bool = False
    page: int = 1
    total_pages: int = 1
    total_count: Optional[int] = None
    has_prev: bool = False
    has_next: bool = False
    prev_page: Optional[int] = None
    next_page: Optional[int] = None

    @property
    def total_users(self) -> int:
        return self.total_count if self.total_count is not None else len(self.users)

    @classmethod
    def from_records(
        cls,
        users,
        roles,
        current_user_id: Optional[int],
        has_open_tabs: bool,
        page: int = 1,
        total_pages: int = 1,
        total_count: Optional[int] = None,
        has_prev: bool = False,
        has_next: bool = False,
        prev_page: Optional[int] = None,
        next_page: Optional[int] = None,
    ) -> 'UserManagementViewModel':
        user_rows = [
            UserRowViewModel(
                id=u.id,
                username=u.username,
                full_name=u.full_name,
                role_id=u.role_id,
                role_name=u.role_name or 'standard',
                is_admin=u.is_admin,
                is_active=u.is_active,
                is_current_user=(current_user_id is not None and u.id == current_user_id),
            )
            for u in users
        ]
        role_options = [
            RoleOptionViewModel(
                id=r.id,
                name=r.name,
                display_name=r.name.capitalize(),
            )
            for r in roles
        ]
        return cls(
            users=user_rows,
            roles=role_options,
            has_open_tabs=has_open_tabs,
            page=page,
            total_pages=total_pages,
            total_count=total_count,
            has_prev=has_prev,
            has_next=has_next,
            prev_page=prev_page,
            next_page=next_page,
        )
