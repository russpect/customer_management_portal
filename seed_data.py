"""
Seed script for Cabot Financial Customer Management System.
Populates normalised SQLite tables with staff users and sample customer/account records.
Account reference numbers start at 10001.
"""
from models import db, Role, User, Customer, Account, Address, PhoneNumber, EmailAddress


def seed_database():
    if Role.query.count() == 0:
        admin_role = Role(
            name='admin',
            description='Full CRUD access on existing customer/account contact details'
        )
        standard_role = Role(
            name='standard',
            description='Read-only access to searched accounts'
        )
        db.session.add(admin_role)
        db.session.add(standard_role)
        db.session.flush()
    else:
        admin_role = Role.query.filter_by(name='admin').first()
        standard_role = Role.query.filter_by(name='standard').first()

    if User.query.count() == 0:
        admin_user = User(
            username='admin',
            role_id=admin_role.id,
            full_name='Admin'
        )
        admin_user.set_password('testadmin123!')

        standard_user = User(
            username='jbloggs',
            role_id=standard_role.id,
            full_name='Joe Bloggs (Standard Agent)'
        )
        standard_user.set_password('testuser123!')

        db.session.add(admin_user)
        db.session.add(standard_user)

    if Account.query.count() == 0:
        seed_records = [
            {
                'ref': 10001,
                'first_name': 'James',
                'last_name': 'Holloway',
                'balance': 2450.75,
                'creditor': 'Barclays Bank UK',
                'addresses': [
                    ('Home', '42 Highfield Road', 'Flat 3B, Kingswood Manor', 'Maidstone', 'Kent', 'ME14 2TF')
                ],
                'phones': [
                    ('Mobile', '07700 900142'),
                    ('Home', '01622 754321'),
                    ('Work', '01622 754300')
                ],
                'emails': [
                    ('Personal', 'james.holloway@example.co.uk')
                ]
            },
            {
                'ref': 10002,
                'first_name': 'Eleanor',
                'last_name': 'Pemberton',
                'balance': 890.20,
                'creditor': 'Santander UK',
                'addresses': [
                    ('Home', '15 Cathedral Close', 'St. Jude Court', 'Canterbury', 'Kent', 'CT1 2EP')
                ],
                'phones': [
                    ('Mobile', '07891 234567'),
                    ('Home', '01227 458920')
                ],
                'emails': [
                    ('Personal', 'e.pemberton@example.co.uk')
                ]
            },
            {
                'ref': 10003,
                'first_name': 'Marcus',
                'last_name': 'Davies',
                'balance': 5120.00,
                'creditor': 'Lloyds Bank PLC',
                'addresses': [
                    ('Home', '88 Victoria Road', 'Meadow View', 'Swindon', 'Wiltshire', 'SN1 3BG')
                ],
                'phones': [
                    ('Mobile', '07700 900222'),
                    ('Home', '01793 612840'),
                    ('Work', '01793 612800')
                ],
                'emails': [
                    ('Personal', 'm.davies@example.co.uk'),
                    ('Work', 'marcus.davies@workmail.co.uk')
                ]
            },
            {
                'ref': 10004,
                'first_name': 'Fiona',
                'last_name': 'MacLeod',
                'balance': 1345.50,
                'creditor': 'HSBC Bank UK',
                'addresses': [
                    ('Home', '77 Buchanan Street', 'Apt 4G, Merchant City', 'Glasgow', 'Lanarkshire', 'G1 3HL')
                ],
                'phones': [
                    ('Mobile', '07712 345678'),
                    ('Home', '0141 332 9811')
                ],
                'emails': [
                    ('Personal', 'fiona.macleod@example.co.uk')
                ]
            },
            {
                'ref': 10005,
                'first_name': 'Oliver',
                'last_name': 'Clarke',
                'balance': 3210.80,
                'creditor': 'NatWest Group',
                'addresses': [
                    ('Home', '122 Park Lane', 'Oakwood Heights', 'Leeds', 'West Yorkshire', 'LS1 2ES')
                ],
                'phones': [
                    ('Mobile', '07945 678901'),
                    ('Home', '0113 243 8900'),
                    ('Work', '0113 243 8999')
                ],
                'emails': [
                    ('Personal', 'oliver.clarke@example.co.uk')
                ]
            },
            {
                'ref': 10006,
                'first_name': 'Priya',
                'last_name': 'Patel',
                'balance': 0.00,
                'creditor': 'Capital One UK',
                'addresses': [
                    ('Home', '19 St. Peters Way', 'Riverside Quarter', 'Northampton', 'Northamptonshire', 'NN1 1SX')
                ],
                'phones': [
                    ('Mobile', '07801 456789'),
                    ('Home', '01604 230910')
                ],
                'emails': [
                    ('Personal', 'priya.patel@example.co.uk')
                ]
            },
            {
                'ref': 10007,
                'first_name': 'David',
                'last_name': 'Walsh',
                'balance': 1875.40,
                'creditor': 'Barclaycard',
                'addresses': [
                    ('Home', '34 Castle Street', '', 'Cardiff', 'South Glamorgan', 'CF10 1BS')
                ],
                'phones': [
                    ('Mobile', '07700 900333'),
                    ('Home', '029 2038 4120')
                ],
                'emails': [
                    ('Personal', 'd.walsh@example.co.uk')
                ]
            },
            {
                'ref': 10008,
                'first_name': 'Charlotte',
                'last_name': 'Wright',
                'balance': 920.00,
                'creditor': 'Halifax Financial',
                'addresses': [
                    ('Home', '56 St. Andrews Walk', 'Orchard Grove', 'St Albans', 'Hertfordshire', 'AL1 1EB')
                ],
                'phones': [
                    ('Mobile', '07733 890123'),
                    ('Home', '01727 854091'),
                    ('Work', '01727 854000')
                ],
                'emails': [
                    ('Personal', 'c.wright@example.co.uk')
                ]
            }
        ]

        for rec in seed_records:
            customer = Customer(
                first_name=rec['first_name'],
                last_name=rec['last_name']
            )
            db.session.add(customer)
            db.session.flush()

            account = Account(
                account_reference=rec['ref'],
                customer_id=customer.id,
                current_balance=rec['balance'],
                original_creditor=rec['creditor']
            )
            db.session.add(account)

            for addr_type, line1, line2, town, county, postcode in rec['addresses']:
                db.session.add(Address(
                    customer_id=customer.id,
                    address_type=addr_type,
                    address_line_1=line1,
                    address_line_2=line2,
                    town=town,
                    county=county,
                    postcode=postcode
                ))

            for p_type, p_num in rec['phones']:
                db.session.add(PhoneNumber(
                    customer_id=customer.id,
                    phone_type=p_type,
                    phone_number=p_num
                ))

            for e_type, e_addr in rec['emails']:
                db.session.add(EmailAddress(
                    customer_id=customer.id,
                    email_type=e_type,
                    email_address=e_addr
                ))

    db.session.commit()
