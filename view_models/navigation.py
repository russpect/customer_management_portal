"""Navigation and session-tab ViewModels shared across all authenticated views."""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class AccountTabViewModel:
    account_reference: int
    customer_name: str


@dataclass(frozen=True)
class NavbarViewModel:
    is_authenticated: bool
    user_id: Optional[int] = None
    full_name: str = ''
    role_name: str = 'guest'
    is_admin: bool = False
    open_tabs: List[AccountTabViewModel] = field(default_factory=list)

    @classmethod
    def guest(cls) -> 'NavbarViewModel':
        return cls(is_authenticated=False)

    @classmethod
    def from_user_and_tabs(cls, user, accounts) -> 'NavbarViewModel':
        if not user:
            return cls.guest()

        tabs = [
            AccountTabViewModel(
                account_reference=acc.account_reference,
                customer_name=acc.customer.full_name,
            )
            for acc in accounts
        ]
        role_name = user.role_name or 'standard'
        return cls(
            is_authenticated=True,
            user_id=user.id,
            full_name=user.full_name,
            role_name=role_name,
            is_admin=(role_name == 'admin'),
            open_tabs=tabs,
        )
