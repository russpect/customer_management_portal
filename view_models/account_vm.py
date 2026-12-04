"""ViewModels for account search and customer account detail pages."""
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass(frozen=True)
class PhoneViewModel:
    id: int
    phone_type: str
    phone_number: str


@dataclass(frozen=True)
class EmailViewModel:
    id: int
    email_type: str
    email_address: str


@dataclass(frozen=True)
class AddressViewModel:
    id: int
    address_type: str
    address_line_1: str
    address_line_2: str
    town: str
    county: str
    postcode: str

    @property
    def locality_line(self) -> str:
        parts = [part for part in (self.town, self.county) if part]
        return ', '.join(parts)


@dataclass(frozen=True)
class AccountDetailViewModel:
    account_reference: int
    formatted_balance: str
    original_creditor: str
    customer_id: int
    first_name: str
    last_name: str
    full_name: str
    phones: List[PhoneViewModel] = field(default_factory=list)
    emails: List[EmailViewModel] = field(default_factory=list)
    addresses: List[AddressViewModel] = field(default_factory=list)

    # Allowed option lists kept in one place for form rendering
    phone_types: Tuple[str, ...] = ('Mobile', 'Home', 'Work')
    email_types: Tuple[str, ...] = ('Personal', 'Work')
    address_types: Tuple[str, ...] = ('Home', 'Correspondence', 'Previous')

    @classmethod
    def from_account(cls, account) -> 'AccountDetailViewModel':
        customer = account.customer
        return cls(
            account_reference=account.account_reference,
            formatted_balance=account.formatted_balance,
            original_creditor=account.original_creditor,
            customer_id=customer.id,
            first_name=customer.first_name,
            last_name=customer.last_name,
            full_name=customer.full_name,
            phones=[
                PhoneViewModel(
                    id=p.id,
                    phone_type=p.phone_type,
                    phone_number=p.phone_number,
                )
                for p in customer.phone_numbers
            ],
            emails=[
                EmailViewModel(
                    id=e.id,
                    email_type=e.email_type,
                    email_address=e.email_address,
                )
                for e in customer.email_addresses
            ],
            addresses=[
                AddressViewModel(
                    id=a.id,
                    address_type=a.address_type,
                    address_line_1=a.address_line_1,
                    address_line_2=a.address_line_2 or '',
                    town=a.town,
                    county=a.county or '',
                    postcode=a.postcode,
                )
                for a in customer.addresses
            ],
        )


@dataclass(frozen=True)
class SearchStateViewModel:
    search_query: str = ''
    not_found: bool = False
    invalid_format: bool = False
