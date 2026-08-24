update permissions set description='Read catalog items' where code='RESOURCE_READ';
update permissions set description='Manage catalog items' where code='RESOURCE_MANAGE';
update permissions set description='Create reservations' where code='BOOKING_CREATE';
update permissions set description='Read own reservations' where code='BOOKING_READ_OWN';
update permissions set description='Read all reservations' where code='BOOKING_READ_ALL';
update permissions set description='Approve or reject reservations' where code='BOOKING_APPROVE';
update permissions set description='Create task-style workflows' where code='RENTAL_CREATE';
update permissions set description='Manage task-style workflow lifecycle' where code='RENTAL_MANAGE';

update announcements
set title='Welcome to the Canonical Business Template',
    content='This content module is intentionally generic and ready for customer-specific announcements.'
where title='Welcome to the Operations Template';

update announcements
set title='Catalog operations are available',
    content='Browse catalog items, create reservations, and review activity from the account center.'
where title='Resource operations are available';

update announcements
set content='Authorized staff can process reservations, tasks, feedback, content, and media from the management workspace.'
where title='Staff review queue is active';

update banners
set title='Canonical Business Platform'
where title in ('Reusable Operations Template', 'Comprehensive Operations Platform');

