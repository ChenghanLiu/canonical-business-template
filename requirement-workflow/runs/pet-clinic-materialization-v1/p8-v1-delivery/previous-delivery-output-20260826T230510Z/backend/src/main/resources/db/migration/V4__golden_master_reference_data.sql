update users set display_name='Operations Administrator' where username='admin';
update users set display_name='Operations Staff' where username='staff';
update users set display_name='Reference User' where username='user';

update resources set
  name='Shared Equipment Kit',
  category='Equipment',
  description='A reservable resource that demonstrates availability, booking, rental, and order workflows.',
  image_url=null,
  total_quantity=10,
  available_quantity=8
where name='Demo Resource A';

update resources set
  name='Flexible Service Space',
  category='Facility',
  description='A managed space-like resource suitable for future room, venue, service, course, or appointment conversions.',
  image_url=null,
  total_quantity=3,
  available_quantity=3
where name='Demo Resource B';

insert into resources(name,category,description,image_url,status,total_quantity,available_quantity,created_at,updated_at)
select 'Guided Service Session','Service','A service-oriented resource for testing orders, rentals, booking queues, and user activity history.',null,'ACTIVE',6,5,now(6),now(6)
where not exists (select 1 from resources where name='Guided Service Session');

insert into announcements(title,content,published,created_at,updated_at)
select 'Resource operations are available','Browse resources, create requests, and review activity from the account center.',1,now(6),now(6)
where not exists (select 1 from announcements where title='Resource operations are available');

insert into announcements(title,content,published,created_at,updated_at)
select 'Staff review queue is active','Authorized staff can process bookings, rentals, feedback, content, and media from the management workspace.',1,now(6),now(6)
where not exists (select 1 from announcements where title='Staff review queue is active');

update banners set image_url='', title='Comprehensive Operations Platform' where title='Reusable Operations Template';

insert into forum_posts(author_id,title,content,image_url,deleted,created_at,updated_at)
select u.id,'Welcome to the community space','Use this real forum module to publish updates, collect discussion, and verify moderation workflows.',null,0,now(6),now(6)
from users u
where u.username='staff'
  and not exists (select 1 from forum_posts where title='Welcome to the community space');
